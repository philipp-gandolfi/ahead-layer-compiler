"""Deterministic compilation of a plan under one input state into a frozen snapshot.

Every rule attaches to item identifiers, never to pages, so a restriction reaches every page that
holds the same item and no page that holds a merely similar one. The state of an item follows a
fixed precedence and never depends on rule order:

    CONFLICT     a confirmed removal and a confirmed requirement apply to the same item
    UNAVAILABLE  a removal rule applies under an established input
    UNKNOWN      a removal rule depends on an input that is not established
    NOT_BLOCKED  no declared rule blocks the item ("NOT BLOCKED BY DECLARED RULES")

A page whose situation identity is not established is suppressed as a whole. Rules whose input
cannot be known in time are excluded from compilation and listed as excluded.
"""

from __future__ import annotations

from dataclasses import dataclass

from ahead_layer.model import INCOMPATIBLE, Plan, Rule, State

NOT_BLOCKED, UNKNOWN, UNAVAILABLE, CONFLICT = "NOT_BLOCKED", "UNKNOWN", "UNAVAILABLE", "CONFLICT"
DISPLAY = {
    NOT_BLOCKED: "NOT BLOCKED BY DECLARED RULES",
    UNKNOWN: "UNKNOWN",
    UNAVAILABLE: "UNAVAILABLE",
    CONFLICT: "CONFLICT",
}
#: Finite reason codes; free text never changes a state.
REASONS = (
    "RULE_CONFIRMED",
    "REQUIRED_INPUT_UNKNOWN",
    "UNKNOWN_CONSEQUENCE_MISSING",
    "RULE_CONFLICT",
    "NO_APPLICABLE_RULE",
    "SITUATION_IDENTITY_UNKNOWN",
    "ALTERNATIVE_UNAVAILABLE",
)
#: The closed set of structural findings. The compiler reports nothing else.
FINDINGS = (
    "EMPTY_PAGE",
    "RULE_CHANGES_NOTHING",
    "RULE_REMOVES_WHOLE_PAGE",
    "RULE_CONFLICT",
    "UNKNOWN_CONSEQUENCE_MISSING",
    "ALTERNATIVE_UNAVAILABLE",
)


@dataclass(frozen=True)
class ItemState:
    item: str
    state: str
    reason: str
    rules: tuple[str, ...]


@dataclass(frozen=True)
class PageOutput:
    page: str
    label: str
    suppressed: bool
    items: tuple[ItemState, ...]  # frozen membership order; empty when suppressed


@dataclass(frozen=True)
class Finding:
    code: str
    subject: str
    message: str


@dataclass(frozen=True)
class AlternativeOutput:
    id: str
    backs_up: str
    page: str
    state: str  # "PREPARED" or "ALTERNATIVE_UNAVAILABLE"


@dataclass(frozen=True)
class Snapshot:
    plan: Plan
    state: State
    pages: tuple[PageOutput, ...]
    findings: tuple[Finding, ...]
    excluded: tuple[str, ...]
    alternatives: tuple[AlternativeOutput, ...]

    @property
    def conflicts(self) -> bool:
        return any(entry.state == CONFLICT for page in self.pages for entry in page.items)


def _admissible(plan: Plan) -> tuple[list[Rule], list[str]]:
    rules, excluded = [], []
    for rule in plan.rules:
        if plan.input(rule.input).timing == "not-in-time":
            excluded.append(rule.id)
        else:
            rules.append(rule)
    return rules, sorted(excluded)


def item_state(item_id: str, rules: list[Rule], state: State) -> ItemState:
    removed, required, unknown, missing = [], [], [], []
    for rule in rules:
        if item_id not in rule.items:
            continue
        value = state.value(rule.input)
        if value == "unknown":
            if rule.consequence != "remove":
                continue
            if rule.unknown is None:
                missing.append(rule.id)
            elif rule.unknown == "unavailable":
                removed.append(rule.id)
            else:
                unknown.append(rule.id)
        elif value == rule.when:
            (removed if rule.consequence == "remove" else required).append(rule.id)
    confirmed = [rule.id for rule in rules if rule.id in removed and state.value(rule.input) != "unknown"]
    if confirmed and required and ("remove", "require") in INCOMPATIBLE:
        return ItemState(item_id, CONFLICT, "RULE_CONFLICT", tuple(sorted(confirmed + required)))
    if removed:
        reason = "RULE_CONFIRMED" if confirmed else "REQUIRED_INPUT_UNKNOWN"
        return ItemState(item_id, UNAVAILABLE, reason, tuple(sorted(removed)))
    if missing:
        return ItemState(item_id, UNKNOWN, "UNKNOWN_CONSEQUENCE_MISSING", tuple(sorted(missing + unknown)))
    if unknown:
        return ItemState(item_id, UNKNOWN, "REQUIRED_INPUT_UNKNOWN", tuple(sorted(unknown)))
    return ItemState(item_id, NOT_BLOCKED, "NO_APPLICABLE_RULE", tuple(sorted(required)))


def structural_findings(plan: Plan) -> list[Finding]:
    """The plan-level checks of the closed set; they do not depend on the input state."""
    findings = []
    on_pages = {item for page in plan.pages for item in page.items}
    for page in plan.pages:
        if not page.items:
            findings.append(Finding("EMPTY_PAGE", page.id, f"page {page.label} has no items"))
    removals = [rule for rule in plan.rules if rule.consequence == "remove"]
    for rule in removals:
        if not set(rule.items) & on_pages:
            findings.append(
                Finding("RULE_CHANGES_NOTHING", rule.id, f"{rule.id} names no item that is on a page")
            )
        for page in plan.pages:
            if page.items and set(page.items) <= set(rule.items):
                findings.append(
                    Finding(
                        "RULE_REMOVES_WHOLE_PAGE",
                        rule.id,
                        f"{rule.id} removes every item of {page.label} when it applies",
                    )
                )
        if rule.unknown is None:
            findings.append(
                Finding(
                    "UNKNOWN_CONSEQUENCE_MISSING",
                    rule.id,
                    f"{rule.id} does not say what its items become while {rule.input} is unknown",
                )
            )
    for remove in removals:
        for require in (rule for rule in plan.rules if rule.consequence == "require"):
            shared = sorted(set(remove.items) & set(require.items))
            same_input = remove.input == require.input
            if shared and (not same_input or remove.when == require.when):
                findings.append(
                    Finding(
                        "RULE_CONFLICT",
                        f"{remove.id} x {require.id}",
                        f"{remove.id} removes and {require.id} requires {', '.join(shared)} "
                        f"when {remove.input} = {remove.when}"
                        + ("" if same_input else f" and {require.input} = {require.when}"),
                    )
                )
    return sorted(findings, key=lambda f: (FINDINGS.index(f.code), f.subject))


def compile_plan(plan: Plan, state: State) -> Snapshot:
    rules, excluded = _admissible(plan)
    states = {item.id: item_state(item.id, rules, state) for item in plan.items}
    pages = []
    for page in plan.pages:
        if not state.established(page.id):
            pages.append(PageOutput(page.id, page.label, True, ()))
        else:
            pages.append(PageOutput(page.id, page.label, False, tuple(states[item] for item in page.items)))
    by_id = {output.page: output for output in pages}
    alternatives, findings = [], structural_findings(plan)
    for alternative in plan.alternatives:
        target = by_id[alternative.page]
        usable = not target.suppressed and any(entry.state == NOT_BLOCKED for entry in target.items)
        alternatives.append(
            AlternativeOutput(
                alternative.id,
                alternative.backs_up,
                alternative.page,
                "PREPARED" if usable else "ALTERNATIVE_UNAVAILABLE",
            )
        )
        if not usable:
            findings.append(
                Finding(
                    "ALTERNATIVE_UNAVAILABLE",
                    alternative.id,
                    f"{alternative.id} points to {target.label}, which has no item not blocked",
                )
            )
    return Snapshot(plan, state, tuple(pages), tuple(findings), tuple(excluded), tuple(alternatives))
