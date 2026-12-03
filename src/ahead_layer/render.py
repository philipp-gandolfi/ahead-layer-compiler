"""The compiled pages in Markdown, for people, and the frozen snapshot in canonical JSON, for audit."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict

from ahead_layer import COMPILER
from ahead_layer.compiler import CONFLICT, DISPLAY, NOT_BLOCKED, Snapshot
from ahead_layer.model import SCHEMA, Plan


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def plan_hash(plan: Plan) -> str:
    return hashlib.sha256(canonical(asdict(plan)).encode("utf-8")).hexdigest()


def snapshot_json(snapshot: Snapshot) -> str:
    plan, state = snapshot.plan, snapshot.state
    body = {
        "schema": SCHEMA,
        "compiler": COMPILER,
        "artifact": plan.artifact,
        "source_version": plan.source_version,
        "source_frozen_utc": plan.source_frozen_utc,
        "mapped_version": plan.mapped_version,
        "mapped_frozen_utc": plan.mapped_frozen_utc,
        "plan_sha256": plan_hash(plan),
        "state": {
            "as_of_utc": state.as_of_utc,
            "inputs": {spec.id: state.value(spec.id) for spec in plan.inputs},
            "identity": {page.id: state.identity.get(page.id, "unknown") for page in plan.pages},
        },
        "pages": [
            {
                "page": page.page,
                "label": page.label,
                "suppressed": page.suppressed,
                "reason": "SITUATION_IDENTITY_UNKNOWN" if page.suppressed else "",
                "items": [
                    {
                        "item": entry.item,
                        "state": entry.state,
                        "reason": entry.reason,
                        "rules": list(entry.rules),
                    }
                    for entry in page.items
                ],
            }
            for page in snapshot.pages
        ],
        "findings": [asdict(finding) for finding in snapshot.findings],
        "excluded_rules": list(snapshot.excluded),
        "alternatives": [asdict(alternative) for alternative in snapshot.alternatives],
        "publication": "WITHHELD_FOR_CONFLICTS" if snapshot.conflicts else "PUBLISHED",
    }
    body["snapshot_sha256"] = hashlib.sha256(canonical(body).encode("utf-8")).hexdigest()
    return canonical(body)


def _rules(rules: tuple[str, ...]) -> str:
    return ", ".join(rules) if rules else "–"


def markdown(snapshot: Snapshot, title: str = "") -> str:
    plan, state = snapshot.plan, snapshot.state
    labels = {page.id: page.label for page in plan.pages}
    lines = [f"# {title or plan.artifact}", ""]
    lines += [
        "| | |",
        "|---|---|",
        f"| Artifact | {plan.artifact} |",
        f"| Source version | {plan.source_version}, frozen {plan.source_frozen_utc} |",
        f"| Mapped version | {plan.mapped_version}, frozen {plan.mapped_frozen_utc} |",
        f"| Input state as of | {state.as_of_utc} |",
        f"| Compiler | {COMPILER} |",
        f"| Publication | {'withheld: unresolved conflict' if snapshot.conflicts else 'published'} |",
        "",
        "Inputs: "
        + "; ".join(f"`{spec.id}` {spec.description}: **{state.value(spec.id)}**" for spec in plan.inputs),
        "",
        "States mean only what the declared rules say. `NOT BLOCKED BY DECLARED RULES` is not a "
        "recommendation, and the order on each page is the staff's frozen order, not a ranking.",
        "",
    ]
    for page in snapshot.pages:
        lines += [f"## {page.label} ({page.page})", ""]
        if page.suppressed:
            lines += [
                "**Page suppressed:** the situation identity is not established "
                "(`SITUATION_IDENTITY_UNKNOWN`). No item state is shown.",
                "",
            ]
            continue
        lines += ["| Item | Staff label | State | Reason | Rules |", "|---|---|---|---|---|"]
        for entry in page.items:
            shown = DISPLAY[entry.state] if entry.state == NOT_BLOCKED else f"**{DISPLAY[entry.state]}**"
            lines.append(
                f"| {entry.item} | {plan.item(entry.item).label} | {shown} | {entry.reason} | "
                f"{_rules(entry.rules)} |"
            )
        lines.append("")
    lines += ["## Restriction trail", ""]
    trail = []
    for rule in plan.rules:
        if rule.id in snapshot.excluded:
            trail.append(
                f"- **{rule.id}** excluded: its input `{rule.input}` cannot be known in time. "
                f"Rule: {rule.text}"
            )
            continue
        hits = []
        for item_id in rule.items:
            places = [
                (page.label, entry.state)
                for page in snapshot.pages
                for entry in page.items
                if entry.item == item_id and rule.id in entry.rules
            ]
            if places:
                states = sorted({state_name for _, state_name in places})
                where = ", ".join(label for label, _ in places)
                hits.append(f"{item_id} {' / '.join(DISPLAY[s] for s in states)} on {where}")
        new = " (new in mapping)" if rule.new_in_mapping else ""
        effect = "; ".join(hits) if hits else "no effect under this input state"
        trail.append(
            f"- **{rule.id}**{new}, {rule.consequence} when `{rule.input}` = {rule.when}: {effect}. "
            f"Rule: {rule.text}"
        )
    lines += trail + [""]
    lines += ["## Findings", ""]
    if snapshot.findings:
        lines += [f"- `{finding.code}` {finding.subject}: {finding.message}" for finding in snapshot.findings]
    else:
        lines.append("None from the closed set of structural checks.")
    lines.append("")
    if snapshot.alternatives:
        lines += ["## Prepared alternatives", ""]
        for alternative, output in zip(plan.alternatives, snapshot.alternatives, strict=True):
            lines.append(
                f"- **{alternative.id}** backs up {labels[output.backs_up]} with {labels[output.page]}: "
                f"{output.state}. Trigger: {alternative.trigger}"
            )
        lines.append("")
    if snapshot.conflicts:
        items = sorted(
            {entry.item for page in snapshot.pages for entry in page.items if entry.state == CONFLICT}
        )
        lines += [
            "## Unresolved conflict",
            "",
            f"Ordinary state is withheld for {', '.join(items)}. The compiler does not pick a rule by "
            "order, recency or wording; the staff must resolve the conflict in a new version.",
            "",
        ]
    return "\n".join(lines)
