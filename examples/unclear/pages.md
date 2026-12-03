# Unclear rules: unknown inputs, a missing consequence and a rule nobody can apply in time

| | |
|---|---|
| Artifact | Harbor City Gulls (fictional), week 6, offense |
| Source version | 1, frozen 2026-10-08T18:00:00Z |
| Mapped version | 2, frozen 2026-10-09T15:00:00Z |
| Input state as of | 2026-10-11T17:42:00Z |
| Compiler | ahead-layer-compiler 0.1.0 |
| Publication | published |

Inputs: `X-TE2` second tight end active: **out**; `X-SLOT` slot receiver cleared for full snaps: **unknown**; `X-FIELD` field condition: **dry**; `X-QB2` backup quarterback dressed: **unknown**; `X-LOOK` defense shows a late safety rotation: **unknown**

States mean only what the declared rules say. `NOT BLOCKED BY DECLARED RULES` is not a recommendation, and the order on each page is the staff's frozen order, not a ranking.

## OPENING SCRIPT (P1)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| D-02 | Kite Post | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| F-02 | Quill Left | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-03 | Ferry Right | **UNKNOWN** | REQUIRED_INPUT_UNKNOWN | R2 |
| F-07 | Lantern 24 | **UNAVAILABLE** | RULE_CONFIRMED | R1 |
| K-11 | Copper Out | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## 3RD & MEDIUM (P2)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| F-07 | Lantern 24 | **UNAVAILABLE** | RULE_CONFIRMED | R1 |
| F-17 | Lantern 24 Swap | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-03 | Ferry Right | **UNKNOWN** | REQUIRED_INPUT_UNKNOWN | R2 |
| K-08 | Ferry Stack | **UNKNOWN** | REQUIRED_INPUT_UNKNOWN | R2 |
| K-11 | Copper Out | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## RED ZONE (P3)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| F-07 | Lantern 24 | **UNAVAILABLE** | RULE_CONFIRMED | R1 |
| R-04 | Anvil Wedge | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-08 | Ferry Stack | **UNKNOWN** | REQUIRED_INPUT_UNKNOWN | R2 |
| F-02 | Quill Left | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## SHORT YARDAGE (P4)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| R-04 | Anvil Wedge | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| R-09 | Anvil Sneak | **UNKNOWN** | UNKNOWN_CONSEQUENCE_MISSING | R4 |
| F-17 | Lantern 24 Swap | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## TWO-MINUTE (P5)

**Page suppressed:** the situation identity is not established (`SITUATION_IDENTITY_UNKNOWN`). No item state is shown.

## Restriction trail

- **R1**, remove when `X-TE2` = out: F-07 UNAVAILABLE on OPENING SCRIPT, 3RD & MEDIUM, RED ZONE. Rule: Lantern 24 needs the second tight end. If he is out, take it off every page.
- **R2**, remove when `X-SLOT` = limited: K-03 UNKNOWN on OPENING SCRIPT, 3RD & MEDIUM; K-08 UNKNOWN on 3RD & MEDIUM, RED ZONE. Rule: Ferry calls need the slot receiver at full speed. If he is limited, take them off.
- **R5**, remove when `X-FIELD` = wet: no effect under this input state. Rule: On a wet field, no deep shots: take Kite Post and Kite Double off.
- **R3** excluded: its input `X-LOOK` cannot be known in time. Rule: If the defense rotates late, drop Kite Double.
- **R4** (new in mapping), remove when `X-QB2` = no: R-09 UNKNOWN on SHORT YARDAGE. Rule: Anvil Sneak only with the backup quarterback dressed.

## Findings

- `UNKNOWN_CONSEQUENCE_MISSING` R4: R4 does not say what its items become while X-QB2 is unknown

## Prepared alternatives

- **A1** backs up 3RD & MEDIUM with SHORT YARDAGE: PREPARED. Trigger: If Lantern 24 is off the board on 3rd and medium, go to the short-yardage page.
