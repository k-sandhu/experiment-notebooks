# Making useful practice examples from fictional orders

A language model can learn from practice examples made of a task, the records needed to solve it, and a checked answer. Writing more questions alone is not enough. A wrong answer teaches the wrong lesson, so keeping the underlying records lets us inspect, correct, or reject mistakes before anything enters a training set.

Consider a simple illustration. A fictional customer orders 50 notebooks, and the task is to report how many are still owed. The warehouse ships 20, leaving 30 still to send. Then 6 delivered notebooks are returned and must be replaced, bringing the balance owed to 36.

Reading only the order and shipment misses the return and gives a plausible but wrong answer of 30. In code, we can generate much longer fictional order histories whose exact answers are known beforehand, then test how well a model reads them.

When a model misses one of these histories, two straightforward ways exist to collect a correction. A fresh retry starts a new conversation with the same records and no mention of the earlier attempt. Feedback repair shows the same records, the previous answer, and a verified list of which fields failed, without giving away the right values. Checking answers and deciding which ones to keep is called curation, and running both follow-ups on the same mistakes isolates the effect of that feedback.

## The question and headline results

When a model makes a verified mistake on a fictional purchase-order history, does showing its previous answer plus a checked list of failed fields produce more exact corrections than starting fresh?

- Across 1,024 fresh orders solved by GPT-6.1 Sol without tools, 291 had all seven values right (28.42%), 732 gave readable wrong answers, and 1 failed from a service error. A separate 96-order audit scored 17 right (17.71%).
- From the 732 value failures, 600 were selected in advance; runner interruptions left 5 incomplete, leaving 595 complete pairs.
- Fresh retry fixed 187 of 595 failed orders (31.43%), while feedback repair fixed 174 (29.24%), or 2.18 fewer per 100 mistakes (95% uncertainty range: -7.06 to +2.69 percentage points).
- Unreadable follow-ups were rare (0 for fresh retry, 2 for feedback repair) and did not change the outcome: 187 of 595 versus 174 of 593 on readable replies.

Because the uncertainty range crosses zero, neither method shows a clear advantage, even across every possible outcome for the 5 incomplete pairs. For an order-reconciliation pipeline without tools, feeding back failed-field flags does not beat starting over. Running both follow-ups still grows the curated pool from 291 to 579 unique accepted orders (288 added), because the two methods often fix different mistakes. The main caveat is that one synthetic generator built every clean-text history, and no model was trained on the result.

![Original accuracy and recovery on selected failures](figures/scale_v5/baseline_recovery.png)

The left panel shows accuracy across all original orders; the right panel shows recovery among the 595 selected failures where both follow-ups finished.

## How the test worked

Every packet was generated on October 26, 2026, after the April 30, 2026 knowledge cutoff in the [official Sol documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol) (checked October 30, 2026). Each clean-text packet holds a signed order, approvals, box-to-unit conversions, shipments, pricing plans, and dated revisions up to an October 26 noon cutoff.

A small pilot fixed 192 base shipments per packet so mistakes were frequent without making the task unsolvable, and independent readers verified all 2,144 candidate packets beforehand. Original solving gathered 732 value failures across 1,024 orders; 600 were frozen in advance, a 96-order audit ran separately, and both follow-ups ran in randomized waves without seeing each other's replies.

```mermaid
flowchart LR
    gen["Frozen generator<br/>2,144 audited packets"] --> orig["Sol originals<br/>1,024 collection + 96 audit"]
    orig --> sel["732 value failures<br/>600 frozen cases selected"]
    sel --> fresh["Fresh retry<br/>600 calls, packet only"]
    sel --> rep["Feedback repair<br/>600 calls, packet + old answer + failed fields"]
    fresh --> score["595 complete pairs + 5 incomplete<br/>exact 7-field check + 512-case sensitivity"]
    rep --> score
```

A reply scores 1 only when its JSON has valid types and all seven values match the answer key: `order_id`, `sku`, `quantity_units` (open individual items), `unit_price_cents`, `currency`, `ship_date`, and `status`. Full acceptance also checks source citations; missing even one field scores 0. Because both follow-ups run on the same failed orders, the comparison turns on the cases where one method succeeds and the other misses.

### End-to-end worked example

Take order `account-074a1188e8f04b897e2d` (`PO-207405`, SKU `CLP-696`). Following the cutoff rules gives 128,057 approved units, minus 13,587 shipped, plus 470 returned (such as `RB-09`, which reopens 12 units from 4 returned boxes). That leaves **114,940** open units at **488** cents EUR per unit.

Sol's original reply got six fields right but returned `115147` for `quantity_units`, 207 units too high, scoring 0. Fresh retry saw only the packet and returned exact `114940`. Feedback repair saw the packet, the old answer, and a verified flag marking `quantity_units` wrong, and also returned `114940`. Both were accepted.

![Audited quantity calculation for account-074a1188e8f04b897e2d](figures/scale_v5/quantity_audit.png)

This panel for `account-074a1188e8f04b897e2d` compares the true balance of 114,940 units against the original error of 115,147, alongside sample event revisions.

<details>
<summary>Models and settings</summary>

| Model and role | Pinned version or version limit | Provider and call path | Size and precision | Output settings | Why included |
| --- | --- | --- | --- | --- | --- |
| GPT Sol (measured solver) | Requested `gpt-6.1-sol`; mutable provider alias, immutable revision unavailable | OpenAI; `codex exec` | Not published | High reasoning; one source per request; tools disabled; 900-second timeout | Solver compared under fresh retry and feedback repair |
| GPT Luna (process reviewer) | `gpt-6-luna` alias; immutable revision unavailable | OpenAI; `spawn_agent`, outside measured calls | Not published | High reasoning; source and process review | Independent process review; no task scores |

</details>

## Results and visuals

The table separates readable wrong answers from unreadable service failures across the original runs and the 595 complete pairs.

| Split or paired arm | Cases | All values right | Readable wrong | Unreadable | Right / readable | Accepted |
| --- | --- | --- | --- | --- | --- | --- |
| Collection originals | 1,024 | 291 (28.42%) | 732 | 1 | 291 / 1,023 | 291 |
| Fixed separate audit | 96 | 17 (17.71%) | 79 | 0 | 17 / 96 | 17 |
| Paired fresh retry | 595 | 187 (31.43%) | 408 | 0 | 187 / 595 | 187 |
| Paired feedback repair | 595 | 174 (29.24%) | 419 | 2 | 174 / 593 | 174 |

![Fresh and repair outcomes paired by source](figures/scale_v5/paired_outcomes.png)

Both arms fixed 73 orders and both missed 307, leaving 215 disagreements: 114 solved only by fresh retry and 101 only by feedback repair. That 13-order gap (-2.18 percentage points, 95% range -7.06 to +2.69) is inconclusive rather than proof of a tie, since 600 pairs could still miss a modest real difference. Under every possible outcome for the 5 incomplete pairs, the gap stays between -2.83 and -1.33 points.

![Absolute quantity and price errors across attempts](figures/scale_v5/numeric_errors.png)

Every readable mistake came from a single field: `quantity_units`. There were zero formatting errors, zero citation-only failures, and zero cases where a follow-up broke another field. Original quantity misses were small (typical error 0.23%, often exact box multiples of 144 or 288 units), plus 27 blank `null` answers counted as wrong.

Both follow-ups shrank the typical miss, lowering the median error from 261.5 units on originals to 100 on fresh retry and 144 on feedback repair. Still, roughly a third of retries drifted farther off than the original mistake: 179 of 595 fresh retries and 200 of 595 feedback repairs.

![Original failures and correction recovery by source variant](figures/scale_v5/variants.png)

The generator produced six overlapping styles of order history, such as dated unit-of-measure returns and combined revisions. Original error rates stayed high across every style, and leaving out any single style keeps the repair-minus-fresh gap between -3.14 and -0.83 percentage points.

## Where it went wrong

On `account-04b27b4fa2393a9f71af` (expected `106,637` units), the original guess was `106,733`, just 96 units high. Fresh retry drifted farther off to `107,756`, while feedback repair found the exact total of `106,637`, one of 101 orders fixed only by repair.

On `account-017a38e832643e3a2fe9` (expected `112,176` units), the roles flipped. The original answer was `112,392`, 216 units too high. Fresh retry hit `112,176` exactly, while feedback repair overshot in the other direction to `111,676`, one of 114 orders fixed only by fresh retry.

On `account-003eac90d881ec416885` (expected `106,403` units), neither follow-up passed. The original answer was `106,547` and fresh retry worsened to `107,261`. Feedback repair landed at `106,409`, just 6 units off, yet exact scoring still gave it 0 as one of 307 double failures.

On `account-76ca8ca6e2213c08af21`, a timeout hid a right answer. Feedback repair hit the 900-second limit and counted as unreadable, even though its partial saved output already held the right quantity (`114380`) and price (`331`), matching all seven expected values. The only other unreadable repair call hit a provider capacity error, showing why service failures belong separate from wrong answers.

## Takeaways and limitations

What the evidence supports:

- Do not assume failed-field feedback beats a fresh retry on long text ledgers; here it recovered 2.18 fewer orders per 100 mistakes, within noise of zero.
- Running both follow-ups grows unique accepted orders from 291 to 579, though a two-fresh-retry control is still needed to test equal two-call budgets.
- Separate unreadable service failures from wrong-value errors, and check whether retries worsen numeric error on cases that still fail.

Limitations:

- One synthetic generator built every clean-text, active order with complete rules, limiting transfer to real records or independent generators.
- Tools were disabled, so errors reflect text-only arithmetic rather than Sol using a calculator or query tool.
- Feedback repair saw both the previous answer and verified wrong-field flags, so this test cannot separate those two pieces, and real workflows often lack an automatic checker.
- `gpt-6.1-sol` is a mutable alias, and runner interruptions left 5 of 600 pairs incomplete (logged in [data/scale_v5/PROTOCOL.md](data/scale_v5/PROTOCOL.md)).
- No model was trained on the curated records, and the generator already knew every answer, so this measures correction yield rather than training gain.

## Reproducing and further reading

All code, audits, and cached calls live in [23_synthetic_data_curation.ipynb](23_synthetic_data_curation.ipynb). Normal execution replays from `data/scale_v5/` with no API calls (live demo off by default):

```powershell
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=1200 --inplace 23_synthetic_data_curation.ipynb
```

Usage logs cover 2,309 main request slots (missing for 11); dollar spend is unavailable, not zero. An earlier 45-pair study stays unpooled in `data/high_v4/`.

<details>
<summary>Request counts, tokens, and saved files</summary>

| Main request group | Request slots | Input tokens | Output tokens | Median seconds/request |
| --- | --- | --- | --- | --- |
| Original | 1,024 | 69,222,792 | 6,721,158 | 123.64 |
| Audit | 96 | 6,810,409 | 640,294 | 136.65 |
| Fresh retry | 600 | 39,995,645 | 3,956,451 | 118.66 |
| Feedback repair | 600 | 38,952,474 | 4,116,351 | 125.37 |

- Protocol and amendments: [data/scale_v5/PROTOCOL.md](data/scale_v5/PROTOCOL.md)
- Detailed usage record: [data/scale_v5/presentation_results/run_records.md](data/scale_v5/presentation_results/run_records.md)
- Missing-outcome completions: [data/scale_v5/presentation_results/missing_outcome_analysis.json](data/scale_v5/presentation_results/missing_outcome_analysis.json)
- Deduplicated accepted corpus (579 orders): [data/scale_v5/main/exports/curated_unique.jsonl.gz](data/scale_v5/main/exports/curated_unique.jsonl.gz)

</details>

### Future work

- Compare two fresh retries against fresh retry plus feedback repair under one two-call budget to measure unique accepted yield.
- Add an old-answer-only arm and a calculator-enabled arm on matched sources to isolate why quantity errors persist.
- Train models on curated corrections versus fresh examples under equal budgets and evaluate on unseen records from separate generators.

### Further reading

Links were checked on October 30, 2026.

- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) (Huang et al., 2024). Studies correction without external feedback; this experiment supplies externally verified failed-field labels.
- [Absolute Zero: Reinforced Self-play Reasoning with Zero Data](https://arxiv.org/abs/2505.03335) (Zhao et al., 2025). Uses executable tasks and verification in a training loop; this experiment stops at data collection and curation.
- [Self-Instruct: Aligning Language Models with Self-Generated Instructions](https://aclanthology.org/2023.acl-long.754/) (Wang et al., 2023). Describes generated instruction examples and filtering, an earlier setting for the data-selection questions here.
- [Deduplicating Training Data Makes Language Models Better](https://aclanthology.org/2022.acl-long.577/) (Lee et al., 2022). Explains why repeated records and split overlap need explicit accounting when preparing data.
- [McNemar's test documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html) (statsmodels developers, checked 2026). Defines the exact binomial test used to compare the two outcomes on each selected failed case.
