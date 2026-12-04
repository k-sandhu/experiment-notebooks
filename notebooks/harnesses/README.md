# Harness experiments

A model revising a slide deck needs to carry a change in the budget through every affected slide.
A useful result has the right figures, readable text and charts that agree with the recommendation.
Someone still needs to check the deck before using it to make a decision.

In an illustrative example, a title overlaps a chart in the first draft. Asking the model to read
its slide description again may leave the overlap in place. Showing it a picture of the rendered
slide gives it evidence of the problem. That extra review also adds a model call, and a revision
can introduce a different mistake.

The **harness** is the software around the model that supplies inputs and tools and controls what
happens next. It might show a screenshot, run a calculation, reject an invalid edit or pass work
to a helper. These choices change both what the model can check and what the software checks for it.

A check needs to cover the mistake that matters. If a tax workpaper divides the wrong profit
correctly between two owners, checking that the shares add up will pass it. Re-adding the source
books would test a different claim. In record matching, another search of the same list may leave
two addresses tied, while a separate delivery record can supply the missing unit number.

The nine experiments below compare these choices on specific tasks. Each row gives the question
and measured result, with the limit most needed to interpret it. Their scores measure different
things, so they do not form a single ranking of harness designs.

## The experiments

| Experiment | Goal and question | Headline result |
|---|---|---|
| [07. Subagent handoffs](07-subagent-handoff-harness/) | Splitting trip planning among helpers saves time only if the planner can use the wait. On one simulated three-city trip, how do sequential handoffs, parallel helpers and messaging compare with one agent alone? | All seven recorded runs returned the correct total for their assigned task. Sequential handoffs took 120 seconds, parallel helpers with the planner still working took 57 seconds, and one agent took 82 seconds. Each arrangement ran once; extra helper layers added calls and let unsourced weather figures reach the final plan. |
| [12. Tax workpaper review](12-tax-research-harnesses/) | Wrong profit can flow into both owners' returns. On 12 fictional companies, do longer instructions, self-review, checker feedback or an agent framework improve workpapers for two models? | Qwen solved all 24 direct-call workpapers and all 67 readable replies across setups. Gemma got profit wrong in all 96 workpapers, beyond what the checker verified. Qwen's extra steps added five blank replies and 24 framework HTTP errors. This ceiling-and-floor test cannot rank the setups. |
| [19. PowerPoint layout and review](19-powerpoint-harness/) | A revised decision deck needs consistent figures and readable slides. Across three models making 24 decks for two briefs, do layout helpers or screenshot review improve judges' preferences? | GPT-6.1 Sol led every setup with 81.2% to 95.8% win credit. Screenshot review earned 61.1% and layout helpers 38.2%, counting ties as half a win; neither addition met the adoption rule. All decks rendered, but two judging requirements were missing from the makers' briefs. |
| [50. Writing record-matching rules](50-interactive-fuzzy-matching/) | A wrong customer, address or product link can misdirect an order. Can three models use 384 development rows to write reusable cleanup and scoring rules that improve matching on 1,920 hidden rows? | Terra's final rules recovered 923 of 1,260 eligible links, versus 765 for the fuzzy baseline, with 11 false links versus 13. Luna's cleanup recovered 842, but its later scoring rules cut that to 617. Every automatic stage held all 480 deliberately indistinguishable rows; the best overall rules still lost ground on heavily corrupted records. |
| [51. Matching across business systems](51-emulator-fuzzy-matching-harness/) | Reading records through two systems adds integration work. On the same 1,920 synthetic rows, does a matching workflow over local Salesforce and QuickBooks emulators improve decisions, and does model-selected follow-up search help? | A separately authored deterministic policy got 1,617 decisions right, versus 1,578 for Terra's frozen rules, and made seven false links versus 11. On 48 reviewed rows it got 42 right, versus Terra's 40 and Spark's 41 after lookup. Luna scored 14 under strict parsing or 41 after syntax repair. The automatic gain reflects changed matching rules on reused data, not new facts from the connectors. |
| [52. Checking a buyer's earnings workpaper](52-qoe-harness/) | A buyer needs earnings adjustments and cash reconciliations that another analyst can verify. On ten questions in each of three fictional deal rooms, do SQLite totals help four models answer with the required source references? | Checks raised Spark from 27/30 to 30/30 evidence-backed answers and Luna from 14/30 to 17/30. Qwen stayed at 8/30; Wonder Full stayed at 30/30. Spark and Wonder Full tied at the ceiling with checks. The study used prepared text evidence from one fictional business and did not measure analyst time saved. |
| [53. Looking up independent match evidence](53-independent-match-evidence/) | Another record can supply a missing suite or product pack. On 720 fresh synthetic rows, how do fixed-source and most-recent-source lookups compare, and can two models use a chosen lookup better than reconsidering the original evidence? | Choosing the most recent source raised correct decisions from 452 to 675, adding 228 correct links and 18 false links. On 36 paired review rows, lookup raised Terra from 15 to 32 correct and Luna from 15 to 27; the date-based rule got 36/36. Recent stale records caused all 18 new automatic false links in the full set. |
| [54. Checking engineering releases](54-engineering-harness/) | Calculations, drawings and handoff memos must agree after a change. Across 89 fictional packets and five public municipal orders, when do calculators, independent solvers and approval gates improve whole-package acceptance? | On three network-routing revisions, solver assistance reached 3/3 for all five models; Sonnet rose from 0/3 to 3/3. A hash-bound gate blocked 20/20 seeded bad attachment combinations. On five public orders without an issuer register, Terra stayed at 3/5 and Luna at 0/5. Small packs and authored engineering rules limit the result. |
| [55. Inspecting and checking Excel edits](55-complex-excel-harness/) | An input edit must reach reports while preserving formulas and workbook objects. On 30 fresh generated workbooks, does bounded inspection with a checked editor outperform one edit from a fixed preview? | Haiku passed 19/30 direct and 27/30 structured; Luna passed 18/30 and 20/30. Haiku had 11 unreadable direct replies: among readable replies, direct passed 19/19 versus 27/28 structured, reversing that ordering. Structured work used 82 calls per model versus 30, and all cases shared one ledger-to-report design. |

## Choosing where to read next

For a connected sequence, start with [50's matching rules](50-interactive-fuzzy-matching/), then
read [51's two-system workflow](51-emulator-fuzzy-matching-harness/) and
[53's independent verification records](53-independent-match-evidence/). The first tests reusable
repairs, the second adds system reads and candidate searches, and the third tests new evidence
against a second pass with the original evidence. This progression helps separate a better rule
from a lookup that supplies a missing fact.

For software checks, compare [12's tax checker](12-tax-research-harnesses/) with
[54's engineering solvers](54-engineering-harness/). The tax checker could pass internally
consistent wrong profit. The routing solver could enumerate feasible designs from structured
inputs, while the public-order worksheet still depended on the model selecting the right column.
The checks support different claims about the finished work.

## Related experiment on judges

[36. How to build a judging harness](../judges/36-judge-harness/) stays in the judges collection
because its task is grading other models' answers. It compares nine changes around three judges
using 120 selection pairs from a 240-pair exam. No change met the rule for adoption across judges.
High reasoning effort raised Luna from 70.0% to 83.3% on selection, but left 100 of Granite's 120
replies empty. No new design qualified for confirmation on the other half. The result supports
testing settings for each judge and reporting unreadable replies beside wrong verdicts.
