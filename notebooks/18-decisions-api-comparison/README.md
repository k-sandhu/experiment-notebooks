# Four decision models on checks that take several steps

Before paying a supplier invoice, someone checks that the bottom-line total matches the lines above it. Here is a real test case from this study (`ledger-small-4-0`), in whole cents so rounding plays no part:

| Row | Kind | Amount | Status |
|---|---|---:|---|
| 1 | charge | 9 cents | active |
| 2 | credit | 2 cents | active |
| 3 | charge | 8 cents | active |
| 4 | credit | 1 cent | VOID |

The claimed net is 15 cents. Active charges total 17 cents, the active credit subtracts 2 cents, and the VOID row is cancelled, so the answer is yes. Lower the claim to 14 cents and the answer flips to no. Doing the math is the only way to tell them apart: a wrong yes pays a faulty bill, while a wrong no wastes staff review time.

Software teams often hand checks like this to a **decision model**. Instead of writing prose, it reads the facts and fixed options like yes or no, returns a probability for each option, and picks the top one. Calls take about a quarter of a second, cost a fraction of a cent, and let uncertain cases go to a person ([OpenAI's Decisions guide](https://developers.openai.com/api/docs/guides/decisions)).

Testing a yes-or-no model carries a trap: if half the claims are right, always saying "no" still scores 50%. Every case here therefore comes in a twin pair, like the 15-cent and 14-cent claims above, differing in one detail with opposite answers. We compare whole-ledger questions against labelling each row while Python sums, alongside multi-step lookups with no math at all.

## The question and headline results

When a decision model must combine several facts before answering yes or no, how often do four models get it right? Does clearer wording fix ledger errors, or must arithmetic move into code?

We tested OpenAI Decisions (GPT-6 Luna), TypeSafe's Jev 1.14, Inception's Mercury Decide, and Cloudflare's Clef Flash via OpenRouter across 768 broad cases, 288 ledger claims asked six ways, and 768 harder lookups.

- Direct lookups sat at a ceiling: all four models scored 100% in 9 of 24 broad-set groups, so easy checks cannot rank them.
- Model-only ledger checks sat at a floor: across 288 fresh claims, every model-only prompt scored 49.0% to 56.9%, barely above always saying no, and rewording never helped reliably. Labelling each row as add, subtract, or ignore and summing in Python scored 288 of 288 (100.0%) for OpenAI, Jev, and Mercury, and 287 of 288 (99.7%) for Clef Flash.
- Harder lookups separated two leaders: on six chosen levels (384 cases per model), Mercury Decide scored 72.1% and Jev 1.14 scored 70.1%, ahead of OpenAI Decisions at 55.2% with zero unreadable replies for all three. Mercury's 2.1-point edge over Jev spans a 95% range from -1.6 to +6.0 points, so this sample cannot rank them.
- Rate limits dragged down Clef Flash: its host refused 97 of 384 lookup calls, cutting its score to 44.3%. On the 287 cases all four answered, Clef scored 59.2% versus OpenAI's 56.1%.

In practice, never ask a decision model to check a sum alone; label each line and run the math in code. For multi-step lookups, Mercury Decide and Jev 1.14 answered about seven in ten right, beating OpenAI Decisions yet still needing database queries or review before hands-free use.

Main caveat: all items came from fictional Python templates written by the coding assistant, run on one evening (20 October 2026) with 32 pairs per lookup level picked from a 6-pair pilot, so scores reflect clean templates rather than real documents.

![Grouped bars of accuracy for six ledger methods per model near 0.5 for model-only methods and 1.0 for row labels plus Python, beside original-wording accuracy for small and large amounts](figures/followup_ledger_methods.png)

## How the test worked

All items were generated in Python on 20 October 2026, after the latest model release (14 October 2026), and checked by a second parser. Twin pairs shared the same random reference code and option order to block surface shortcuts.

The three suites below cover six broad task families, ledgers of 4 to 16 rows tested six ways plus an offset sweep, and three harder non-math lookups: versioned record joins, overlapping policy rules, and shipment counting. After a parallel lookup run lost 483 of 3,072 calls to connection drops, results use an identical one-at-a-time repeat that kept the same ranking and lost 202 calls, mostly Clef rate limits.

```mermaid
flowchart LR
    G["Python generators<br/>20 Oct 2026"] --> B["Broad set: 768"]
    G --> L["Ledgers: 288 claims<br/>6 methods + offsets"]
    G --> H["Lookups: 768<br/>pilot picks 6/12"]
    B --> M["4 models via OpenRouter<br/>pinned host, 1 attempt"]
    L --> M
    H --> M
    M --> S["Exact scoring & CIs<br/>overall, readable, pairs"]
```

**Accuracy** counts unreadable replies (dropped calls, server errors, or broken probability outputs) as wrong, while **readable accuracy** excludes them. **Pair score** counts a twin pair only when both versions are right, and 95% uncertainty ranges resample whole pairs or ledger groups 5,000 times.

### Worked example: `ledger-small-4-0`

On the opening four-row invoice, OpenAI and Clef answered no to both the 15-cent and 14-cent claims while Jev and Mercury answered yes to both, so none solved the pair. Digit-by-digit subtotals also missed 15 for every model, whereas row labels (add, subtract, add, ignore) let Python compute 9 - 2 + 8 = 15 and score 2 of 2 for all four.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Host & call | Size / precision | Settings | Why included |
|---|---|---|---|---|---|
| OpenAI Decisions | `openai/gpt-6-luna-decisions-20261006` | OpenAI via OpenRouter, no fallback | Not published | Defaults, 1 attempt | Released 2026-10-06 (GPT-6 Luna, cutoff 2026-05-18); USD 0.10 / 1M input tokens |
| Jev 1.14 | `typesafe/jev-1.14-20261014` | TypeSafe, same | Not published | As above | Released 2026-10-14; USD 0.042 / 1M input tokens |
| Mercury Decide | `inception/mercury-decide-20260930` | Inception, same | Not published | As above | Released 2026-09-30; cheapest at USD 0.020 / 1M input tokens |
| Clef Flash | `cloudflare/clef-flash` (unpinned) | PrimeIntellect, same | 9B (Qwen3.5-9B fine-tune); precision unknown | As above | Open-weight 9B (released 2026-10-01); USD 0.021 / 1M tokens, 16,384-token context |

</details>

## Results and visuals

Unreadable reply counts appear in parentheses where non-zero:

| Benchmark or measure | OpenAI Decisions | Jev 1.14 | Mercury Decide | Clef Flash |
|---|---:|---:|---:|---:|
| Broad set, all 768 cases | 74.3% | 74.6% | 79.6% (2) | 74.7% |
| Ledger, original wording (288 claims) | 52.4% | 50.7% (1) | 55.6% | 50.0% (1) |
| Ledger, block sums + model (288 claims) | 56.9% | 53.8% (24) | 51.0% | 53.1% |
| Ledger, row labels + Python (288 claims) | 100.0% | 100.0% | 100.0% | 99.7% |
| Harder lookups, 6 chosen levels (384 cases) | 55.2% | 70.1% | 72.1% | 44.3% (97) |
| Harder lookups, 287 cases all four answered | 56.1% | 71.8% | 74.9% | 59.2% |
| Harder lookups, pairs both right (/ 192) | 30 | 83 | 86 | 22 |
| Median latency (s) / USD per 1,000 calls | 0.255 / 0.0347 | 0.206 / 0.0247 | 0.310 / 0.0067 | 0.206 / 0.0086 |
| At p >= 0.9: accepted / wrong (of 768) | 444 / 20 | 433 / 11 | 488 / 15 | 405 / 44 |

![Four heat maps of broad-set accuracy by task family and level 1 to 4; evidence, routing and most policy cells sit at 100%, while tracking, ledger and graph drop to 19% to 91%](figures/difficulty.png)

Direct lookups hit 100% across evidence, routing, and most policy cells (aside from a level-1 dip for OpenAI and Clef), while multi-step tasks plunged as low as 19%. Mercury Decide led the broad set at 79.6%, driven mainly by stronger parcel tracking.

On the ledger suite in the headline chart, near-50% scores came from repeating one answer. Across 8 large ledgers shifted by up to 10,000 cents, three models rejected all 88 claims including the exact totals, while Mercury accepted the same two ledgers at every offset.

Controls pinpointed why: given the exact net total, every model scored 16 of 16, yet given four exact subtotals to combine themselves they dropped back to 8 to 10 of 16. Row labels plus Python solved the task completely at about 2.5 times the token cost and similar response time.

![Three panels of accuracy across all 12 lookup levels on cases all four models answered, with a 0.5 dotted line and grey bands on pilot-chosen levels](figures/followup_replication.png)

On the shared lookup cases, versioned record joins separated the models most clearly. Mercury stayed above 70% across four links, Jev slid from above 90% on one link to below 60% on four, and OpenAI hovered near a coin flip throughout, answering both twins identically in 152 of 192 pairs.

Overlapping policy rules sat near a 50% floor for every model, topping out at 64.1%. Jev led shipment counting at every level, though a naive shortcut ignoring status updates scored 71.9% at level 1 before failing on harder levels.

![Left: observed accuracy vs mean top-answer probability in ten bins with a calibration diagonal; right: accepted error rate vs share of cases accepted](figures/calibration.png)

Median response times sat between 0.21 and 0.31 seconds (too small a check to rank speed reliably), while OpenAI cost roughly five times as much per thousand calls as Mercury.

The left chart compares stated confidence against real accuracy. All four models were overconfident between 0.6 and 0.9 before lining up near 1.0, and in the right chart Clef let through two to four times as many errors at probability 0.9 or higher. Side checks confirmed 100% accuracy on severity ratings and long-context lookups, though reversing yes/no option order flipped 11 of 48 OpenAI answers.

## Where it went wrong

![Text panels for pair test-tracking-L2-002 showing identical first four swaps, a different fifth swap, correct answers east and south, and every model's wrong answer](figures/error_pair.png)

### Ignoring the decisive swap (`test-tracking-L2-002`)

In the parcel pair above, the first four swaps match and only the fifth changes, sending the coral parcel east in one twin and south in the other. Every model missed both twins: OpenAI and Jev answered west (stopping after swap 2), while Mercury and Clef answered north (stopping before swap 5). Confidence stayed below 0.50, so a 0.90 review threshold would have caught every miss.

### Subtotals collapsing into noise (`ledger-large-16-0`)

On the 16-row ledger with the most block errors (true net 8,025 cents), every model missed all four subtotals. Answers drifted wildly in scale or collapsed into repeated digits: OpenAI returned 1 for a block summing to -338, while Clef returned -2,222 and Mercury returned -1,111.

### Falling for a decoy record (`test:versioned joins:1:1`)

In this single-link join pair, a linked record's newest approved revision holds quantity 85, while a newer unapproved draft lists 94, matching an unrelated record. Jev, Mercury, and Clef accepted 85 and rejected 94, while OpenAI answered yes to both, solving both twins in only 5 of 32 level-1 join pairs versus 28 for Jev and 27 for Mercury.

### Unreadable replies

Most unreadable replies came from Clef's host returning 200 rate-limit errors across the 768 lookup calls, including 97 on the six chosen levels. The rest came from 24 ledger claims where Jev's digit-by-digit subtotal output was malformed, plus scattered server errors and connection drops.

## Takeaways and limitations

What the evidence supports:

- Keep arithmetic out of decision models; row labels plus Python solved 1,151 of 1,152 claims across all four models in one call per invoice.
- Prefer Mercury Decide or Jev 1.14 over OpenAI Decisions for multi-step lookups, but move joins and latest-state filters into database queries since even the leaders missed about 30% of harder cases.
- Test yes-or-no models with twin pairs and shortcut baselines so constant answers cannot hide behind headline scores, and check host rate limits and confidence reliability before deploying Clef Flash.

Limitations:

- Fictional Python templates written by the coding assistant omit real-world reading and layout noise, and modest single-evening samples used one host per model with an unpinned Clef Flash slug.
- Picking lookup levels from a 6-pair pilot landed on two policy levels near a 50% floor and a level-1 counting task with a 71.9% shortcut.
- Two adjustments were made after seeing early results: accepting probability sums within 0.02 of 1.0 (rescaling 133 broad-set replies after one Jev reply summed to 0.99) and replacing the dropped parallel lookup run with a one-at-a-time repeat. See [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Full code and charts live in [18_decisions_api_comparison.ipynb](18_decisions_api_comparison.ipynb). Every raw reply is cached under `data/`, so offline replay costs nothing:

```powershell
python -m pip install -r requirements-replay.txt
jupyter nbconvert --to notebook --execute --inplace 18_decisions_api_comparison.ipynb
```

Live OpenRouter spend totaled USD 0.6957 across 18,678 calls. Fresh runs in a separate copy use `OPENROUTER_API_KEY` with `NB18_LIVE=1` and `NB18_FOLLOWUP_LIVE=1` (USD 5 guard per part). Future work could test natural-language invoices or rendered PDFs, re-run joins and counting at 100 or more pairs per level with a redesigned policy task, and repeat lookups across days and hosts.

Further reading (links checked 20 October 2026):

- [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) (Guo et al., 2017). Calibration checks on broad-set probabilities.
- [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://arxiv.org/abs/2005.04118) (Ribeiro et al., 2020). Minimal-change pairs and shortcut checks.
- [Statistical Comparisons of Classifiers over Multiple Data Sets](https://jmlr.org/papers/v7/demsar06a.html) (Demšar, 2006). Comparing models across selected suites.
- [PAL: Program-aided Language Models](https://arxiv.org/abs/2211.10435) (Gao et al., 2022). Splitting reasoning from code execution.
- [Program of Thoughts Prompting](https://arxiv.org/abs/2211.12588) (Chen et al., 2023). Separating numerical computation from reasoning.
