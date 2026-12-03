"""The plan format: items, situation pages, inputs, rules and prepared alternatives.

A plan is a TOML file written by the staff. The compiler never reads football meaning: item and
page labels are carried through for people and ignored by every rule. Identity is exact. Two items
are the same item only if their identifiers are equal, however similar their labels are.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA = "ahead-layer/0.1"
TIMING = ("pregame", "between-series", "not-in-time")
CONSEQUENCES = ("remove", "require")
UNKNOWN_CONSEQUENCES = ("unknown", "unavailable")
#: The only pair of consequences the format declares incompatible. Nothing else is ever a conflict.
INCOMPATIBLE = frozenset({("remove", "require"), ("require", "remove")})


class PlanError(ValueError):
    """The plan or the input state cannot be compiled as written."""


@dataclass(frozen=True)
class Item:
    id: str
    label: str = ""


@dataclass(frozen=True)
class Page:
    id: str
    label: str
    items: tuple[str, ...]


@dataclass(frozen=True)
class Input:
    id: str
    description: str
    timing: str
    values: tuple[str, ...]
    source: str = ""
    role: str = ""


@dataclass(frozen=True)
class Rule:
    id: str
    text: str
    input: str
    when: str
    consequence: str
    items: tuple[str, ...]
    unknown: str | None = None  # what the affected items become while the input is unknown
    new_in_mapping: bool = False


@dataclass(frozen=True)
class Alternative:
    id: str
    trigger: str
    backs_up: str  # page whose failure the alternative answers
    page: str  # existing page the staff prepared as the alternative


@dataclass(frozen=True)
class Plan:
    artifact: str
    source_version: str
    source_frozen_utc: str
    mapped_version: str
    mapped_frozen_utc: str
    items: tuple[Item, ...]
    pages: tuple[Page, ...]
    inputs: tuple[Input, ...]
    rules: tuple[Rule, ...]
    alternatives: tuple[Alternative, ...] = ()

    def item(self, item_id: str) -> Item:
        return next(item for item in self.items if item.id == item_id)

    def page(self, page_id: str) -> Page:
        return next(page for page in self.pages if page.id == page_id)

    def input(self, input_id: str) -> Input:
        return next(spec for spec in self.inputs if spec.id == input_id)


@dataclass(frozen=True)
class State:
    """The admissible input state at one moment: input values and established situation identities."""

    as_of_utc: str
    values: dict[str, str] = field(default_factory=dict)  # input -> value; missing means unknown
    identity: dict[str, str] = field(default_factory=dict)  # page -> "established" or "unknown"

    def value(self, input_id: str) -> str:
        return self.values.get(input_id, "unknown")

    def established(self, page_id: str) -> bool:
        return self.identity.get(page_id, "unknown") == "established"


def _unique(kind: str, ids: list[str]) -> None:
    seen = set()
    for value in ids:
        if value in seen:
            raise PlanError(f"duplicate {kind} id {value!r}")
        seen.add(value)


def _text(entry: dict, key: str, where: str, *, required: bool = True) -> str:
    value = entry.get(key, "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise PlanError(f"{where}: {key!r} must be a non-empty string")
    return value


def plan_from(data: dict) -> Plan:
    if data.get("schema") != SCHEMA:
        raise PlanError(f"schema must be {SCHEMA!r}, got {data.get('schema')!r}")
    items = tuple(Item(_text(e, "id", "item"), e.get("label", "")) for e in data.get("items", []))
    _unique("item", [item.id for item in items])
    known_items = {item.id for item in items}
    pages = []
    for entry in data.get("pages", []):
        where = f"page {entry.get('id')!r}"
        members = tuple(entry.get("items", []))
        unknown = [member for member in members if member not in known_items]
        if unknown:
            raise PlanError(f"{where} lists items that are not in the inventory: {', '.join(unknown)}")
        if len(set(members)) != len(members):
            raise PlanError(f"{where} lists an item twice")
        pages.append(Page(_text(entry, "id", where), _text(entry, "label", where), members))
    _unique("page", [page.id for page in pages])
    inputs = []
    for entry in data.get("inputs", []):
        where = f"input {entry.get('id')!r}"
        timing = _text(entry, "timing", where)
        if timing not in TIMING:
            raise PlanError(f"{where}: timing must be one of {', '.join(TIMING)}")
        values = tuple(entry.get("values", []))
        if len(values) < 2 or "unknown" in values:
            raise PlanError(f"{where}: give at least two values; 'unknown' is reserved")
        inputs.append(
            Input(
                _text(entry, "id", where),
                _text(entry, "description", where),
                timing,
                values,
                entry.get("source", ""),
                entry.get("role", ""),
            )
        )
    _unique("input", [spec.id for spec in inputs])
    known_inputs = {spec.id: spec for spec in inputs}
    rules = []
    for entry in data.get("rules", []):
        where = f"rule {entry.get('id')!r}"
        input_id = _text(entry, "input", where)
        if input_id not in known_inputs:
            raise PlanError(f"{where} depends on an input that is not declared: {input_id!r}")
        when = _text(entry, "when", where)
        if when not in known_inputs[input_id].values:
            raise PlanError(f"{where}: 'when' must be one of {', '.join(known_inputs[input_id].values)}")
        consequence = _text(entry, "consequence", where)
        if consequence not in CONSEQUENCES:
            raise PlanError(f"{where}: consequence must be one of {', '.join(CONSEQUENCES)}")
        targets = tuple(entry.get("items", []))
        if not targets or any(target not in known_items for target in targets):
            raise PlanError(f"{where} must name existing items")
        unknown = entry.get("unknown")
        if unknown is not None and unknown not in UNKNOWN_CONSEQUENCES:
            raise PlanError(f"{where}: unknown must be one of {', '.join(UNKNOWN_CONSEQUENCES)}")
        rules.append(
            Rule(
                _text(entry, "id", where),
                _text(entry, "text", where),
                input_id,
                when,
                consequence,
                targets,
                unknown,
                bool(entry.get("new_in_mapping", False)),
            )
        )
    _unique("rule", [rule.id for rule in rules])
    known_pages = {page.id for page in pages}
    alternatives = []
    for entry in data.get("alternatives", []):
        where = f"alternative {entry.get('id')!r}"
        backs_up, page = _text(entry, "backs_up", where), _text(entry, "page", where)
        if backs_up not in known_pages or page not in known_pages:
            raise PlanError(f"{where} must link existing pages; it cannot invent one")
        alternatives.append(
            Alternative(_text(entry, "id", where), _text(entry, "trigger", where), backs_up, page)
        )
    _unique("alternative", [alternative.id for alternative in alternatives])
    return Plan(
        _text(data, "artifact", "plan"),
        str(data.get("source_version", "")),
        str(data.get("source_frozen_utc", "")),
        str(data.get("mapped_version", "")),
        str(data.get("mapped_frozen_utc", "")),
        items,
        tuple(pages),
        tuple(inputs),
        tuple(rules),
        tuple(alternatives),
    )


def read_plan_data(path: Path) -> dict:
    """Read a plan file. A plan may extend an earlier version: it adds entries but cannot change them."""
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    base_name = data.pop("extends", None)
    if not base_name:
        return data
    base = read_plan_data(path.parent / base_name)
    for key in ("items", "pages", "inputs", "rules", "alternatives"):
        base[key] = base.get(key, []) + data.pop(key, [])
    base.update(data)
    return base


def load_plan(path: Path) -> Plan:
    return plan_from(read_plan_data(path))


def state_from(data: dict, plan: Plan) -> State:
    values = {str(key): str(value) for key, value in data.get("inputs", {}).items()}
    for input_id, value in values.items():
        try:
            spec = plan.input(input_id)
        except StopIteration:
            raise PlanError(f"state sets an input the plan does not declare: {input_id!r}") from None
        if value != "unknown" and value not in spec.values:
            raise PlanError(f"state: {input_id} must be one of {', '.join(spec.values)} or unknown")
    identity = {str(key): str(value) for key, value in data.get("identity", {}).items()}
    for page_id, value in identity.items():
        if page_id not in {page.id for page in plan.pages} or value not in ("established", "unknown"):
            raise PlanError(f"state: identity of page {page_id!r} must be established or unknown")
    return State(str(data.get("as_of_utc", "")), values, identity)


def load_state(path: Path, plan: Plan) -> State:
    with path.open("rb") as handle:
        return state_from(tomllib.load(handle), plan)
