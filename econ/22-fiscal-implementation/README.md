# Reading what government spending figures mean

When a government announces public funding, a journalist or economist soon asks how much cash actually left the bank. One report rarely holds a single answer: the same pages mix future spending approvals, accounting expenses, and cash paid out. Economists call the step from a promise to actual cash paid **fiscal implementation**.

Imagine a small public agency (measured cases from real reports follow later). Suppose it receives a GBP 100 grant and uses GBP 10 to repay a loan. Funding received is GBP 100 (**gross**), while the GBP 90 left over is **net**. Both figures are true, yet copying GBP 90 into a table of grants received answers the wrong question.

Two other accounting rules set common traps. If a board approves GBP 40 for computers without saying whether any payment happened, cash paid is "not disclosed", not GBP 40 or zero. And under **accrual** accounting, GBP 30 of equipment delivered in March and paid for in April counts as a March expense even though cash paid that year was zero.

Economists now use language models to build spending datasets from public reports, as in a March 2026 IMF study across 64 countries ([Das et al., 2026](https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026043-source-pdf.pdf)). If a model confuses a net total with a gross one, or treats a budget approval as cash paid, that error slips quietly into the dataset.

This test compares two ways to query a model on supplied report pages. Under **Direct**, it returns one number (or "not disclosed") with a brief note. Under **Ledger**, it lists each raw figure, unit scale, sign, and verbatim quote, plus nearby figures it skipped, and a program converts units and sums the rows. A ledger avoids mental-math slips and creates an audit trail, though it takes longer and may not help if choosing the right figure is the real bottleneck.

## The question and headline results

Given the right pages of a recent government report and a clear question about money, does asking a model to build a quoted ledger for a program to sum give more accurate answers than asking directly?

Three models (GPT-6.1 Sol, Claude Opus 5.5, and Muse Wonder Full) answered 22 test questions across 8 recent UK, US, and EU reports once with each method (132 scored requests after 3 unscored trial questions).

- Every completed reply was right (131 of 131), a ceiling that cannot rank methods or models on accuracy. GPT-6.1 Sol and Claude Opus 5.5 scored 22/22 under both methods, while Muse Wonder Full scored 21/22 under both.
- Neither Muse miss was a reading error: one Direct call timed out with no reply (unreadable), and one right Ledger reply was excluded after a hidden CLI retry. On readable, valid replies, every model and method scored 100%, including all 36 answers on the 6 undisclosed items.
- Ledgers added about 2.5 seconds per question for GPT-6.1 Sol and Claude and raised Claude's bill by 11% (USD 1.96 to USD 2.18), while 74 of 76 ledger rows passed a word-for-word quote check.

With the right pages supplied and a precise question, all three models answer accurately directly, and a ledger adds a few seconds without changing a single result. The main caveat is that 22 hand-picked, tightly worded questions were too easy to separate the methods, so equal scores here do not imply equal reliability on vaguer prompts or full unretrieved reports.

![Accuracy by model and method, all 100% except Muse Wonder Full at 95.5% with both methods; Ledger minus Direct is zero for every model](figures/real_v2_accuracy_paired.png)

Direct (blue circle) and Ledger (orange diamond) tie on every model. Bars show 95% uncertainty ranges estimated by resampling whole reports; Muse's wider bar reflects one run failure on each side.

## How the test worked

All 9 source reports were published between 13 and 22 October 2026, after every model's release or training cutoff, so none could recall figures from memory. Each report formed one excerpt (**packet**) of 300 to 6,600 words with original tables, prior-year columns, and footnotes intact. Eight packets (UK annual accounts, Post Office Horizon redress data, the US Monthly Treasury Statement, UK ONS public finances, and two EU releases) supplied the 22 scored questions; a ninth EU packet held 3 trial questions used to verify timeouts before testing.

```mermaid
flowchart TD
    A["9 reports (13-22 Oct 2026)"] --> B["8 test packets (22 Qs), 1 trial (3 unscored)"]
    B --> C["Same excerpt + question to 3 models"]
    C --> D["Direct: 1 JSON amount or 'not disclosed'"]
    C --> E["Ledger: JSON rows + exclusions"]
    D --> F["Parse JSON"]
    E --> G["Sum figure x scale x sign + quote check"]
    F --> H["Score 132 test answers (within 1 unit)"]
    G --> H
```

Both methods shared a 12-line accounting reminder stating that cash differs from approvals, forecasts, accruals, and balances, and that silence is not zero. Each request ran once with tools and web off. An answer is **correct** when the run obeyed the single-attempt rule, matched whether cash was disclosed, and matched the key within 1 pound, euro, or dollar. Unreadable replies and excluded retries are tracked separately from wrong numbers, and a ledger row passes the **quote check** when its excerpt appears verbatim in the packet alongside the cited figure or a no-payment phrase.

### Worked example: `MAPS-02`

Question: *"For the Money and Pensions Service in the year ended 31 March 2026, what was the gross cash spent purchasing intangible assets and property, plant and equipment combined, without netting off proceeds from disposals? Report a positive outflow in million GBP."*

Supplied cash-flow rows (thousands of pounds; current year first, prior year second):

```text
Purchase of intangibles                       3        (12,234)        (12,584)
Purchase of property, plant, equipment        4         (1,074)            (44)
Proceeds from sale of property, plant,
equipment                                     4               7              27
Net cash outflow from investing activities             (13,301)        (12,601)
```

Adding the two purchase lines and dividing by 1,000 gives `13.308` million GBP. The GBP 7 thousand in disposal proceeds must be skipped because netting it gives the `13.301` total below, and the right-hand column is the prior year.

Under Direct, Claude Opus 5.5 returned `13.308` and noted the exclusion. Under Ledger, it listed `12,234` and `1,074` (scale `0.001`, sign `+1`) plus four excluded distractors, and the program summed `13.308`. All six `MAPS-02` replies matched.

<details>
<summary>Models and settings</summary>

"Medium" is each vendor's label, so comparisons are paired within each model.

| Model | Pinned version | Provider and CLI | Size / precision | Settings | Why included |
| --- | --- | --- | --- | --- | --- |
| GPT-6.1 Sol | `gpt-6.1-sol` (no dated version) | OpenAI, `codex exec` 0.160.1, tools and web off | Not published | Reasoning effort medium | First frontier vendor |
| Claude Opus 5.5 | `claude-opus-5-5` (no dated version) | Anthropic, `claude -p` 2.1.296, tools off, max USD 0.50 | Not published | Effort medium | Second vendor; reports list price |
| Muse Wonder Full | `muse-wonder-full-1.0` (no dated version) | Meta, `muse exec` 1.4.12, tools off, one model step | Not published | Reasoning effort medium | Third vendor; 12 Oct 2026 cutoff |

</details>

## Results and visuals

| Model | Direct | Ledger | Wrong | Unreadable / excluded | Quote check | Median time (D / L) | Output tokens (D / L) | Claude price (D / L) |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| GPT-6.1 Sol | 22/22 | 22/22 | 0 | 0 | 23/25 | 6.6 s / 9.3 s | 88 / 266.5 | not reported |
| Claude Opus 5.5 | 22/22 | 22/22 | 0 | 0 | 26/26 | 5.2 s / 7.6 s | 204.5 / 565 | USD 1.96 / 2.18 |
| Muse Wonder Full | 21/22 | 21/22 | 0 | 1 timeout, 1 excluded retry | 25/25 | 53.6 s / 52.1 s | 271 / 739 | not reported |

Both subsets hit the same ceiling: on the 16 known amounts (including one explicit zero), GPT-6.1 Sol and Claude scored 16/16 and Muse 15/16 under both methods; on all 6 undisclosed items, every pair scored 6/6.

![Replies in the exact format from a valid run (22/22, 22/22, 21/22) and ledger rows passing the quote check (23/25, 26/26, 25/25)](figures/real_v2_format_grounding.png)

All 131 arriving replies were clean JSON needing no parser repair, and ledgers logged a median of 3 to 5.5 skipped distractors per question. About half of known-amount ledgers (24 of 47) listed a single figure so the program only scaled its unit, while all 24 Direct answers on the 8 multi-row questions were right without a calculator.

![Median seconds per request by model and method, and Claude Opus 5.5 list price for 22 test requests: USD 1.96 Direct, USD 2.18 Ledger](figures/real_v2_latency_cost.png)

Ledgers made GPT-6.1 Sol and Claude 40% to 46% slower while Muse stayed near 53 seconds. Output tokens grew 2.7 to 3.0 times across models, yet Claude's bill rose only 11% because reading the long excerpts drove most of the cost.

## Where it went wrong

Zero completed replies were wrong, and across the 13 questions with the sharpest distractors, none of 77 completed replies fell for a trap. Below, 64 of 66 model-question pairs are green ticks, zero are wrong answers, and the two non-ticks are Muse's server failures.

![Grid of 22 questions by 3 models: 64 ticks where both methods were right, and two Muse Wonder Full run failures on UKFE-02 and MTS_DEFENCE_LATEST](figures/real_v2_case_heatmap.png)

Four cases show the hardest traps, both run failures, and both quote-check misses.

### `MTS_DEFENCE_LATEST`: revision trap, quote miss, and hidden retry

The US Treasury prints `[1]916,836` with footnote `1 Amount decreased by $18 million due to additional reporting for the month of August 2026.` Subtracting 18 again yields a wrong 916,818, yet every reply returned 916,836 and every ledger excluded the footnote. GPT-6.1 Sol missed the quote check by stitching the table row and distant footnote together; its only other miss, on `UKFE-01`, skipped table lines around a right GBP 10.595 million figure. Meanwhile, Muse Ledger hit an HTTP 504 server error, retried inside its CLI, and finished in 233 seconds, violating the single-attempt rule.

### `UKFE-02`: explicit zero and timeout

A UK Fusion Energy footnote states *"No rental payments were made or are payable"* beside a GBP 17.904 million land valuation. Five replies returned zero and all three ledgers quoted the sentence, while Muse Direct hit HTTP 504 and timed out at 295 seconds with no reply.

### `UKFE-03`: accrual trap

In the same report, the income statement records GBP 88.091 million of goods-and-services expense while the cash-flow statement cannot isolate cash paid. All six replies recognized the accrual gap and returned "not disclosed".

### `FOREST-02`: two valid ledger paths

For the National Forest Company's GBP 0.504601 million cash increase (`1,765,910` minus `1,261,309` pounds), GPT-6.1 Sol entered the printed 504,601 total and excluded both parts, while Claude and Muse entered both parts and excluded the total. Both obeyed the rules, showing why the external program often only scaled one figure.

## Takeaways and limitations

What the evidence supports:

- Ask directly when pages are supplied and questions specify the measure, period, and unit; ledgers added latency and 11% to Claude's cost without changing an answer.
- Use ledgers when humans will audit the dataset, treating quote-check misses as flags to inspect rather than proof of a wrong number.
- Always allow "not disclosed" with a reminder that silence is not zero, and plan for server failures alongside reading errors (Muse lost 2 of 44 test requests to HTTP 504 errors and ran 7 to 10 times slower).

Limitations:

- Zero errors in 131 replies hits a ceiling that cannot rank methods or models, and a sample this size cannot rule out a true error rate of roughly 2% or more across broader reports.
- Twenty-two English questions on 8 hand-picked reports do not cover all institutions or languages, and supplied excerpts, tight wording, and single runs make the test easier than real pipelines while leaving run-to-run variation unmeasured.
- Questions and keys were drafted by AI agents rather than human economists, "medium" effort is vendor-defined, and the timeout rose from 120 to 300 seconds after the trial (see [`data/PROTOCOL.md`](data/PROTOCOL.md)).

## Reproducing and further reading

Full code, caches, and charts live in [22_fiscal_implementation.ipynb](22_fiscal_implementation.ipynb) and [`data/PROTOCOL.md`](data/PROTOCOL.md). Replay offline with zero API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 22_fiscal_implementation.ipynb
```

The real-report study sent 150 requests (18 trial and 132 test) costing USD 4.28 in Claude list price; GPT-6.1 Sol and Muse costs are unreported, and an earlier synthetic pilot spent USD 3.01 on Claude across 240 requests. Live runs require signed-in `codex`, `claude`, and `muse` CLIs with `NB_REAL_V2_LIVE=1`, defaulting to 2 trial questions and capped at 180 requests and USD 20 in Claude list price.

### Future work

- Test vaguer questions omitting gross versus net, plus multi-release histories with revisions and stale totals, where models actually err.
- Measure human review speed and error detection on Direct answers versus Ledgers with planted errors.
- Scale to 100 or more multi-language packets checked by independent human coders, including questions combining four or more figures.

### Further reading

Links checked on 28 October 2026.

- [AI Meets Fiscal Policy: Mapping Government Spending Actions Across 64 Countries](https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026043-source-pdf.pdf) (Das et al., 2026). Applies a fixed GPT-4.1 prompt to country reports to build a quarterly record of discretionary spending actions and estimate spending multipliers; the kind of pipeline whose inputs this notebook tests.
- [Learning to Regulate: A New Event-Level Dataset of Capital Control Measures](https://arxiv.org/abs/2505.23025) (Sun et al., 2025). Uses language models to extract capital-control events across 196 countries from an IMF report, a related setting in which dates and policy status matter.
- [Inference for Regression with Variables Generated by AI or Machine Learning](https://arxiv.org/abs/2402.15585) (Battaglia et al., 2024, revised 2025). Shows that treating model-generated measurements as error-free data biases later economic estimates, which is why small reading errors in a spending series matter.
