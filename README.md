# Ahead Layer Compiler

[![tests](https://github.com/philipp-gandolfi/ahead-layer-compiler/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/ahead-layer-compiler/actions/workflows/tests.yml)

**A prototype that compiles a coaching staff's own game-plan restrictions onto every situation page that holds the same call, and refuses to guess: unknown inputs stay unknown, and contradictions are withheld.**

Status: `prototype` · Python 3.11 to 3.13 · Standard library only · Fictional team, calls and rules

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/ahead-layer-compiler?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `ahead compile plans/week6.toml states/valid.toml`. A codespace runs on the free monthly hours of your own GitHub account.

With [uv](https://docs.astral.sh/uv/):

```sh
git clone https://github.com/philipp-gandolfi/ahead-layer-compiler
cd ahead-layer-compiler
uv run ahead compile plans/week6.toml states/valid.toml                # one restriction, three pages
uv run ahead compile plans/week6-v2.toml states/unclear.toml           # unclear rules
uv run ahead compile plans/week6-v3.toml states/contradiction.toml     # a contradiction, exit status 1
```

With pip and Python 3.11 or later:

```sh
git clone https://github.com/philipp-gandolfi/ahead-layer-compiler
cd ahead-layer-compiler
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
ahead compile plans/week6.toml states/valid.toml
```

No package beyond Python itself. The compiled pages of all three cases are in [`examples/`](examples/), each with its frozen snapshot.

## What you will see

The staff wrote one rule: *"Lantern 24 needs the second tight end. If he is out, take it off every page."* On game day he is on the inactive list. Lantern 24 (`F-07`) sits on three pages, and the rule reaches all three; *Lantern 24 Swap* (`F-17`) has a similar name but another identifier and stays untouched.

```
## OPENING SCRIPT (P1)
| D-02 | Kite Post       | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | –  |
| F-07 | Lantern 24      | UNAVAILABLE                   | RULE_CONFIRMED     | R1 |
## 3RD & MEDIUM (P2)
| F-07 | Lantern 24      | UNAVAILABLE                   | RULE_CONFIRMED     | R1 |
| F-17 | Lantern 24 Swap | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | –  |
## RED ZONE (P3)
| F-07 | Lantern 24      | UNAVAILABLE                   | RULE_CONFIRMED     | R1 |

Restriction trail
- R1, remove when X-TE2 = out: F-07 UNAVAILABLE on OPENING SCRIPT, 3RD & MEDIUM, RED ZONE.
```

Compiled pages: [valid case](examples/valid/pages.md) · [unclear rules](examples/unclear/pages.md) · [contradiction](examples/contradiction/pages.md)

## The problem

A game plan lists the same call on several pages: the opening script, third and medium, the red zone. When a call depends on a player or a condition, the staff has to strike it everywhere it appears, at the right moment, and keep one current version. A missed occurrence, an unconfirmed status read as available, or two notes that contradict each other are easy to miss under time pressure.

A well-kept call sheet may already handle all of this. The prototype exists to make that testable: does writing the restrictions down once, and compiling them, show anything the ordinary sheet had not already resolved?

## What it does

- **Propagation by exact identity.** A rule names call identifiers, never pages. Its consequence reaches every page that holds the same identifier, with the same reason and rule on every occurrence, and no page that holds a merely similar call.
- **Four states with narrow meanings.**

  | State | Means only | Does not mean |
  |---|---|---|
  | `NOT BLOCKED BY DECLARED RULES` | no declared rule blocks the call | available, advisable, recommended |
  | `UNAVAILABLE` | a declared rule removes it under an established input | impossible for any other reason |
  | `UNKNOWN` | a declared rule depends on an input that is not established | probably fine |
  | `CONFLICT` | two declared rules give incompatible consequences; no state is published | the compiler's choice of a rule |

- **No guessing.** An unknown input marks only the calls that depend on it. A page whose situation is not established is suppressed as a whole. A rule whose input nobody can know in time is excluded and listed.
- **Conflicts come only from the format.** The one incompatible pair is a `remove` and a `require` rule that apply to the same call. The compiler never infers a conflict, a priority or a missing rule from the wording.
- **A closed set of six structural checks.** An empty page, a rule that changes no call, a rule that empties a whole page, two conflicting rules, a rule that does not say what happens while its input is unknown, and a prepared alternative that has nothing left. Nothing else is reported.
- **A frozen snapshot.** Canonical JSON with versions, freeze times, the compiler version, the input state, every state and reason, and SHA-256 hashes of the plan and the snapshot.

It does not call, rank, order or recommend plays, read football meaning into labels, or use any live data, device or feed. The order on every page is the staff's frozen order.

## The three cases

1. **Valid case** ([pages](examples/valid/pages.md)): one restriction removes Lantern 24 from all three pages that hold it; the similar call stays; the prepared alternative for third and medium is still there.
2. **Unclear rules** ([pages](examples/unclear/pages.md)): between series nobody has confirmed the slot receiver, so both Ferry calls become `UNKNOWN` on every page that holds them, while calls without that dependency keep their state. A rule without an unknown-input consequence is reported and its call stays `UNKNOWN`, never "not blocked". A rule that depends on reading the defense during the play is excluded. The two-minute page is suppressed because its situation is not established.
3. **Contradiction** ([pages](examples/contradiction/pages.md)): version 3 adds a rule to open with Kite Post on a wet field, while an earlier rule removes deep shots on a wet field. On a wet day Kite Post shows `CONFLICT` on both pages that hold it, publication is withheld, and the command exits with status 1. The check also finds the conflict before any input is known: `ahead check plans/week6-v3.toml`.

## How to compare it with an ordinary call sheet

[`docs/manual-comparison.md`](docs/manual-comparison.md) describes a paper method for two people: freeze the ordinary sheet first, map it without adding calls, walk through scenarios written in advance, classify every difference as duplicated, unfillable, an increment or a false restriction, and give one verdict per case. A null verdict, "the ordinary sheet was already enough", is binding. The form is [`docs/comparison-form.csv`](docs/comparison-form.csv).

## The plan format

A plan is a TOML file the staff writes; a later version extends an earlier one and can only add. The essentials:

```toml
items = [{ id = "F-07", label = "Lantern 24" }]
pages = [{ id = "P2", label = "3RD & MEDIUM", items = ["F-07", "F-17", "K-03"] }]

[[inputs]]
id = "X-TE2"
description = "second tight end active"
timing = "pregame"                 # pregame, between-series or not-in-time
values = ["active", "out"]

[[rules]]
id = "R1"
text = "Lantern 24 needs the second tight end. If he is out, take it off every page."
input = "X-TE2"
when = "out"
consequence = "remove"             # remove or require
items = ["F-07"]
unknown = "unknown"                # what the items become while the input is unknown
```

An input state sets the values that are established and which pages' situations are known; anything missing is unknown. See [`plans/`](plans/) and [`states/`](states/).

## Run the tests

```sh
uv run python -m unittest -v
```

15 tests: one restriction reaches every page with the same identifier and no similar one; unknown inputs mark only their calls; a page without an established situation is suppressed; an untimely rule is excluded; a missing unknown consequence never reads as not blocked; a contradiction withholds the state on every page, is found before any input is known and exits with status 1; rule order and labels change nothing; the snapshot is byte-identical across runs and carries its own hash; only the closed set of checks is reported; invalid plans are refused; and the examples match the code.

## Status: prototype

The compiler is tested on fictional plans only. No coaching staff has used it, the comparison method has not been run with practitioners, and the format may change. It makes no claim about play quality, points or wins.

## How this was built

Philipp Gandolfi wrote the concept: staff-named situation pages, staff-authored rules, explicit uncertainty, refusal to infer, and an evaluation in which "the ordinary sheet was already enough" is a valid result. The prototype was implemented with Claude and accepted against its 15 tests.

## License

Apache 2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The Harbor City Gulls and every call, page and rule here are fictional and describe no real league, team or person.

## Contact

Philipp Gandolfi · [philipp.gandolfi@gmail.com](mailto:philipp.gandolfi@gmail.com) · [LinkedIn](https://www.linkedin.com/in/grinderxxi)
