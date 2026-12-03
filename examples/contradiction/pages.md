# Contradiction: two rules disagree about the same item

| | |
|---|---|
| Artifact | Harbor City Gulls (fictional), week 6, offense |
| Source version | 1, frozen 2026-10-08T18:00:00Z |
| Mapped version | 3, frozen 2026-10-10T09:00:00Z |
| Input state as of | 2026-10-11T15:30:00Z |
| Compiler | ahead-layer-compiler 0.1.0 |
| Publication | withheld: unresolved conflict |

Inputs: `X-TE2` second tight end active: **active**; `X-SLOT` slot receiver cleared for full snaps: **cleared**; `X-FIELD` field condition: **wet**

States mean only what the declared rules say. `NOT BLOCKED BY DECLARED RULES` is not a recommendation, and the order on each page is the staff's frozen order, not a ranking.

## OPENING SCRIPT (P1)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| D-02 | Kite Post | **CONFLICT** | RULE_CONFLICT | R5, R6 |
| F-02 | Quill Left | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-03 | Ferry Right | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| F-07 | Lantern 24 | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-11 | Copper Out | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## 3RD & MEDIUM (P2)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| F-07 | Lantern 24 | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| F-17 | Lantern 24 Swap | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-03 | Ferry Right | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-08 | Ferry Stack | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-11 | Copper Out | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## RED ZONE (P3)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| F-07 | Lantern 24 | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| R-04 | Anvil Wedge | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| K-08 | Ferry Stack | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| F-02 | Quill Left | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## SHORT YARDAGE (P4)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| R-04 | Anvil Wedge | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| R-09 | Anvil Sneak | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| F-17 | Lantern 24 Swap | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## TWO-MINUTE (P5)

| Item | Staff label | State | Reason | Rules |
|---|---|---|---|---|
| T-01 | Tin Roof | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| T-06 | Tin Clock | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |
| D-05 | Kite Double | **UNAVAILABLE** | RULE_CONFIRMED | R5 |
| D-02 | Kite Post | **CONFLICT** | RULE_CONFLICT | R5, R6 |
| K-03 | Ferry Right | NOT BLOCKED BY DECLARED RULES | NO_APPLICABLE_RULE | – |

## Restriction trail

- **R1**, remove when `X-TE2` = out: no effect under this input state. Rule: Lantern 24 needs the second tight end. If he is out, take it off every page.
- **R2**, remove when `X-SLOT` = limited: no effect under this input state. Rule: Ferry calls need the slot receiver at full speed. If he is limited, take them off.
- **R5**, remove when `X-FIELD` = wet: D-02 CONFLICT on OPENING SCRIPT, TWO-MINUTE; D-05 UNAVAILABLE on TWO-MINUTE. Rule: On a wet field, no deep shots: take Kite Post and Kite Double off.
- **R6** (new in mapping), require when `X-FIELD` = wet: D-02 CONFLICT on OPENING SCRIPT, TWO-MINUTE. Rule: On a wet field, open with Kite Post to test the corners.

## Findings

- `RULE_CONFLICT` R5 x R6: R5 removes and R6 requires D-02 when X-FIELD = wet

## Prepared alternatives

- **A1** backs up 3RD & MEDIUM with SHORT YARDAGE: PREPARED. Trigger: If Lantern 24 is off the board on 3rd and medium, go to the short-yardage page.

## Unresolved conflict

Ordinary state is withheld for D-02. The compiler does not pick a rule by order, recency or wording; the staff must resolve the conflict in a new version.
