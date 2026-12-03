"""Command line: compile a plan under an input state, check a plan, rebuild the examples."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ahead_layer import __version__
from ahead_layer.compiler import compile_plan, structural_findings
from ahead_layer.model import PlanError, load_plan, load_state
from ahead_layer.render import markdown, snapshot_json

SCENARIOS = {
    "valid": (
        "plans/week6.toml",
        "states/valid.toml",
        "Valid case: one restriction reaches every page that holds the item",
    ),
    "unclear": (
        "plans/week6-v2.toml",
        "states/unclear.toml",
        "Unclear rules: unknown inputs, a missing consequence and a rule nobody can apply in time",
    ),
    "contradiction": (
        "plans/week6-v3.toml",
        "states/contradiction.toml",
        "Contradiction: two rules disagree about the same item",
    ),
}


def parser() -> argparse.ArgumentParser:
    main_parser = argparse.ArgumentParser(
        prog="ahead",
        description="Compile staff-authored game-plan restrictions onto every situation page that holds the "
        "same item. Prototype; fictional plans only. It does not call, rank or recommend plays.",
    )
    main_parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = main_parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    compile_cmd = commands.add_parser("compile", help="compile a plan under an input state")
    compile_cmd.add_argument("plan", type=Path)
    compile_cmd.add_argument("state", type=Path)
    compile_cmd.add_argument("--out", type=Path, metavar="DIR", help="also write pages.md and snapshot.json")
    check = commands.add_parser("check", help="run the structural checks on a plan")
    check.add_argument("plan", type=Path)
    examples = commands.add_parser("examples", help="rebuild the three example scenarios")
    examples.add_argument("--out", type=Path, default=Path("examples"))
    return main_parser


def _write(snapshot, folder: Path, title: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "pages.md").write_text(markdown(snapshot, title), encoding="utf-8")
    (folder / "snapshot.json").write_text(snapshot_json(snapshot), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "check":
            plan = load_plan(args.plan)
            findings = structural_findings(plan)
            for finding in findings:
                print(f"{finding.code} {finding.subject}: {finding.message}")
            print(f"{len(findings)} finding(s) in {plan.artifact}, mapped version {plan.mapped_version}")
            return 1 if findings else 0
        if args.command == "compile":
            plan = load_plan(args.plan)
            snapshot = compile_plan(plan, load_state(args.state, plan))
            print(markdown(snapshot))
            if args.out:
                _write(snapshot, args.out, "")
            return 1 if snapshot.conflicts else 0
        for name, (plan_path, state_path, title) in SCENARIOS.items():
            plan = load_plan(Path(plan_path))
            snapshot = compile_plan(plan, load_state(Path(state_path), plan))
            _write(snapshot, args.out / name, title)
            print(
                f"{name:<14} {'withheld: conflict' if snapshot.conflicts else 'published':<19} "
                f"{len(snapshot.findings)} finding(s) -> {(args.out / name).as_posix()}/"
            )
        return 0
    except (PlanError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
