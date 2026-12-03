# A simple manual comparison

The question is not whether the compiled pages look tidier. It is whether they show a restriction, a prepared alternative or a conflict that the ordinary call sheet did not already resolve, without much extra work. A null result is a valid result: a well-kept call sheet may already be enough.

The method needs two people and paper or a spreadsheet: the **author**, who wrote the plan, and a **reviewer**, who did not.

## 1. Freeze the ordinary sheet first

The author builds the ordinary call sheet as usual, with 8 to 12 calls under no more than three of the author's own headers. Record the version, the freeze time and the minutes it took. Nothing on this sheet changes afterwards.

## 2. Map it, then freeze again

The author copies the same calls and headers into the plan format: same identifiers, same pages, same order. Mapping may make a rule explicit, but only over calls already on the sheet, and every added rule is marked `new_in_mapping`. Each rule names its input, when that input can be known (pregame, between series, or not in time) and what its calls become while the input is unknown. Record the minutes for mapping separately and freeze the plan before anyone sees a scenario.

## 3. Walk through the scenarios

For each scenario, an input state written in advance, the reviewer does two things:

1. On the ordinary sheet, mark every call that the sheet itself says should go or is in doubt in that situation.
2. Compile the plan under the same state and put the compiled pages next to the marked sheet.

## 4. Classify every difference

Go through the pages call by call. Each difference gets one label in the [form](comparison-form.csv):

| Label | When to use it |
|---|---|
| `DUPLICATED` | The ordinary sheet already said the same thing, perhaps in other words. |
| `UNFILLABLE` | The rule needs an input that cannot be known in time, or the author cannot answer for it. |
| `INCREMENT_RESTRICTION` | A restriction that the sheet did not state was made explicit before the freeze. |
| `INCREMENT_ALTERNATIVE` | A prepared alternative already on the sheet got the trigger it was missing. |
| `INCREMENT_CONFLICT` | Two rules disagree, and the reviewer agrees the sheet had not resolved it. |
| `FALSE_RESTRICTION` | A compiled page blocks a call that the author would have kept. |

## 5. Give one verdict per case

- `POSITIVE BOUNDED PROCESS INCREMENT`: at least one accepted increment and no false restriction the author cannot explain.
- `NULL — ordinary artifact already sufficient`: mapping added nothing, or only duplicates, and cost time. This verdict is binding for the case.
- `INVALID`: a rule was added after the scenario was seen, or the mapping changed the calls.
- `INCONCLUSIVE`: the reviewer and the author cannot agree on a classification.

No column records yards, points or wins. The comparison is about the plan, not about the result of a game, and one case says nothing about other staffs.
