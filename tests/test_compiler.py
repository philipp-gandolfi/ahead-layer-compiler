"""Propagation by exact identity, explicit uncertainty, withheld conflicts and refused inputs."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from ahead_layer import cli
from ahead_layer.compiler import (
    CONFLICT,
    NOT_BLOCKED,
    UNAVAILABLE,
    UNKNOWN,
    compile_plan,
    structural_findings,
)
from ahead_layer.model import PlanError, load_plan, load_state, plan_from, read_plan_data, state_from
from ahead_layer.render import snapshot_json

ROOT = Path(__file__).resolve().parent.parent


def scenario(name: str):
    plan_path, state_path, _ = cli.SCENARIOS[name]
    plan = load_plan(ROOT / plan_path)
    return compile_plan(plan, load_state(ROOT / state_path, plan))


def occurrences(snapshot, item: str) -> dict[str, tuple[str, str, tuple[str, ...]]]:
    return {
        page.page: (entry.state, entry.reason, entry.rules)
        for page in snapshot.pages
        for entry in page.items
        if entry.item == item
    }


class ValidCase(unittest.TestCase):
    def setUp(self) -> None:
        self.snapshot = scenario("valid")

    def test_one_restriction_reaches_every_page_that_holds_the_item(self) -> None:
        self.assertEqual(
            occurrences(self.snapshot, "F-07"),
            {
                "P1": (UNAVAILABLE, "RULE_CONFIRMED", ("R1",)),
                "P2": (UNAVAILABLE, "RULE_CONFIRMED", ("R1",)),
                "P3": (UNAVAILABLE, "RULE_CONFIRMED", ("R1",)),
            },
        )

    def test_a_similar_label_is_not_the_same_item(self) -> None:
        for state, _, rules in occurrences(self.snapshot, "F-17").values():
            self.assertEqual((state, rules), (NOT_BLOCKED, ()))

    def test_every_other_item_stays_not_blocked_and_nothing_is_reordered(self) -> None:
        plan = self.snapshot.plan
        for page, source in zip(self.snapshot.pages, plan.pages, strict=True):
            self.assertEqual([entry.item for entry in page.items], list(source.items))
            for entry in page.items:
                if entry.item != "F-07":
                    self.assertEqual(entry.state, NOT_BLOCKED)
        self.assertEqual(self.snapshot.findings, ())
        self.assertEqual([a.state for a in self.snapshot.alternatives], ["PREPARED"])


class UnclearRules(unittest.TestCase):
    def setUp(self) -> None:
        self.snapshot = scenario("unclear")

    def test_an_unknown_input_marks_only_its_items_unknown_on_every_page(self) -> None:
        self.assertEqual(
            set(occurrences(self.snapshot, "K-03").values()), {(UNKNOWN, "REQUIRED_INPUT_UNKNOWN", ("R2",))}
        )
        self.assertEqual(set(occurrences(self.snapshot, "K-08")), {"P2", "P3"})
        self.assertEqual(occurrences(self.snapshot, "K-11")["P2"][0], NOT_BLOCKED)

    def test_a_page_without_situation_identity_is_suppressed(self) -> None:
        page = next(page for page in self.snapshot.pages if page.page == "P5")
        self.assertTrue(page.suppressed)
        self.assertEqual(page.items, ())

    def test_a_rule_nobody_can_apply_in_time_is_excluded(self) -> None:
        self.assertEqual(self.snapshot.excluded, ("R3",))

    def test_a_missing_unknown_consequence_is_reported_and_never_reads_as_not_blocked(self) -> None:
        self.assertEqual(
            occurrences(self.snapshot, "R-09")["P4"], (UNKNOWN, "UNKNOWN_CONSEQUENCE_MISSING", ("R4",))
        )
        self.assertEqual(
            [(f.code, f.subject) for f in self.snapshot.findings], [("UNKNOWN_CONSEQUENCE_MISSING", "R4")]
        )


class Contradiction(unittest.TestCase):
    def setUp(self) -> None:
        self.snapshot = scenario("contradiction")

    def test_the_conflict_withholds_the_state_on_every_page_with_the_item(self) -> None:
        self.assertEqual(
            set(occurrences(self.snapshot, "D-02").values()), {(CONFLICT, "RULE_CONFLICT", ("R5", "R6"))}
        )
        self.assertEqual(set(occurrences(self.snapshot, "D-02")), {"P1", "P5"})
        self.assertEqual(occurrences(self.snapshot, "D-05")["P5"][0], UNAVAILABLE)
        self.assertTrue(self.snapshot.conflicts)
        self.assertIn('"publication": "WITHHELD_FOR_CONFLICTS"', snapshot_json(self.snapshot))

    def test_the_conflict_is_found_before_any_input_is_known(self) -> None:
        plan = load_plan(ROOT / "plans" / "week6-v3.toml")
        self.assertEqual(
            [(f.code, f.subject) for f in structural_findings(plan)], [("RULE_CONFLICT", "R5 x R6")]
        )

    def test_the_command_signals_the_conflict_with_exit_status_1(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            status = cli.main(
                ["compile", str(ROOT / "plans/week6-v3.toml"), str(ROOT / "states/contradiction.toml")]
            )
        self.assertEqual(status, 1)


class Determinism(unittest.TestCase):
    def test_rule_order_and_labels_do_not_change_any_state(self) -> None:
        data = read_plan_data(ROOT / "plans" / "week6-v3.toml")
        shuffled = copy.deepcopy(data)
        shuffled["rules"].reverse()
        for item in shuffled["items"]:
            item["label"] = "renamed"
        state_data = {
            "as_of_utc": "x",
            "inputs": {"X-FIELD": "wet", "X-TE2": "out"},
            "identity": {f"P{n}": "established" for n in range(1, 6)},
        }
        first, second = plan_from(data), plan_from(shuffled)
        a = compile_plan(first, state_from(state_data, first))
        b = compile_plan(second, state_from(state_data, second))
        self.assertEqual(a.pages, b.pages)
        self.assertEqual(a.findings, b.findings)

    def test_the_snapshot_is_byte_identical_and_carries_its_own_hash(self) -> None:
        text = snapshot_json(scenario("valid"))
        self.assertEqual(text, snapshot_json(scenario("valid")))
        body = json.loads(text)
        claimed = body.pop("snapshot_sha256")
        recomputed = hashlib.sha256(
            (json.dumps(body, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        ).hexdigest()
        self.assertEqual(claimed, recomputed)


class StructuralChecks(unittest.TestCase):
    def base(self) -> dict:
        return {
            "schema": "ahead-layer/0.1",
            "artifact": "test",
            "items": [{"id": "A"}, {"id": "B"}, {"id": "C"}],
            "pages": [
                {"id": "P1", "label": "ONE", "items": ["A", "B"]},
                {"id": "P2", "label": "EMPTY", "items": []},
                {"id": "P3", "label": "THREE", "items": ["C"]},
            ],
            "inputs": [{"id": "X", "description": "x", "timing": "pregame", "values": ["yes", "no"]}],
            "rules": [
                {
                    "id": "R1",
                    "text": "t",
                    "input": "X",
                    "when": "yes",
                    "consequence": "remove",
                    "items": ["A", "B"],
                    "unknown": "unknown",
                },
                {
                    "id": "R2",
                    "text": "t",
                    "input": "X",
                    "when": "yes",
                    "consequence": "remove",
                    "items": ["C"],
                },
            ],
            "alternatives": [{"id": "A1", "trigger": "t", "backs_up": "P3", "page": "P1"}],
        }

    def test_only_the_closed_set_is_reported(self) -> None:
        plan = plan_from(self.base())
        codes = [(f.code, f.subject) for f in structural_findings(plan)]
        self.assertEqual(
            codes,
            [
                ("EMPTY_PAGE", "P2"),
                ("RULE_REMOVES_WHOLE_PAGE", "R1"),
                ("RULE_REMOVES_WHOLE_PAGE", "R2"),
                ("UNKNOWN_CONSEQUENCE_MISSING", "R2"),
            ],
        )
        state = state_from(
            {"inputs": {"X": "yes"}, "identity": {"P1": "established", "P3": "established"}}, plan
        )
        snapshot = compile_plan(plan, state)
        self.assertEqual(snapshot.alternatives[0].state, "ALTERNATIVE_UNAVAILABLE")
        self.assertEqual(snapshot.findings[-1].code, "ALTERNATIVE_UNAVAILABLE")

    def test_invalid_plans_and_states_are_refused(self) -> None:
        cases = {
            "duplicate item": lambda d: d["items"].append({"id": "A"}),
            "unknown item on a page": lambda d: d["pages"][0]["items"].append("Z"),
            "undeclared trigger value": lambda d: d["rules"][0].update(when="maybe"),
            "invented alternative page": lambda d: d["alternatives"][0].update(page="P9"),
            "unknown consequence": lambda d: d["rules"][0].update(consequence="prefer"),
        }
        for label, change in cases.items():
            data = self.base()
            change(data)
            with self.subTest(label), self.assertRaises(PlanError):
                plan_from(data)
        with self.assertRaises(PlanError):
            state_from({"inputs": {"Y": "yes"}}, plan_from(self.base()))


class Examples(unittest.TestCase):
    def test_the_examples_match_the_code(self) -> None:
        with tempfile.TemporaryDirectory() as folder, contextlib.chdir(ROOT):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["examples", "--out", folder]), 0)
            for name in cli.SCENARIOS:
                for file in ("pages.md", "snapshot.json"):
                    with self.subTest(name=name, file=file):
                        fresh = (Path(folder) / name / file).read_text(encoding="utf-8")
                        self.assertEqual(fresh, (ROOT / "examples" / name / file).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
