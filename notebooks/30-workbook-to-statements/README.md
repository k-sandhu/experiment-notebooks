# Turning twenty differently built workbooks into one set of financial statements

*Every company, person and number here is fictional. The Tarnwell Group and its subsidiaries were invented for this experiment, and all workbooks were generated in Python.*

A corporate group owns subsidiaries worldwide: a factory in Germany, a sales office in Kenya, a software team in India. Each year, every subsidiary sends head office a spreadsheet holding its income statement, balance sheet and cash flow statement. Head office converts each file into one standard house template so auditors, lenders and the board can compare them side by side with exact figures.

Those workbooks rarely share a layout. Years arrive in different orders, labels switch languages ("Turnover", "Umsatzerlöse", "Chiffre d'affaires net"), and expenses appear as negatives, in brackets or as positive amounts under a cost heading. Finance teams usually copy them by hand.

Consider a simple UK case. The group template has a line called "Trade receivables" for money customers owe. The UK balance sheet lists "Trade debtors 16,671" under "£'000", so 16,671 thousand pounds goes straight onto that line.

Now add one twist. Under UK rules, "Deferred tax asset 272" sits inside "Debtors", while the group template gives deferred tax its own line. Leaving the 272 out breaks the balance sheet, so an arithmetic check catches it at once. Folding it into trade receivables keeps every total intact, leaving a neat page with a quiet error only a reviewer notices.

Fixed keyword scripts break on new layouts. Here we test having a language model write a small Python conversion program per workbook, guarded by automated field checks and a visual review of the finished PDF by a second vision model. Because a repair loop might alter numbers when a workbook itself does not add up, two files include deliberate source errors to test whether the loop flags bad inputs instead of forcing a tie.

## The question and headline results

If a language model writes a conversion program for each of 20 differently built workbooks, guarded by field checks and visual PDF review, how many statements come out exact, which check catches which mistake, and does the loop keep source figures intact when a workbook itself is wrong?

- The fixed keyword mapper got 3 of 20 statements right, only the three layouts it was built on, and 236 of 1,122 amounts (21%) across the 17 unseen files.
- With automated checks, Claude Sonnet 5.5 and GPT-6.1 Sol each finished at 20 of 20 exact statements across all 66 amounts and headings, with zero silent errors.
- On try one, Sonnet got all 20 right (two needed one repair for a label warning), while GPT-6.1 Sol got 16 right and zero wrong outputs; its other four scripts stopped with errors rather than guess, and one repair fixed each.
- Both models preserved source numbers on the two error-seeded files (`TW-CH01` and `TW-KE01`) and declared the exact differences.
- In a follow-up planting 20 mistakes into Sonnet's statements, field checks caught all 8 arithmetic-breaking errors and 0 of 12 total-preserving ones; Claude Opus 5.5's visual review caught 19 of 20, including 11 of 12 total-preserving errors, with zero false alarms.

Both models hit the ceiling of 20 out of 20, where a 95% range still runs from roughly 84% to 100%, so this test cannot rank them on final accuracy; only GPT-6.1 Sol's four first-attempt crashes separate them.

For finance teams, per-workbook scripts gated by field checks stop wrong figures from going out, while visual review catches quiet errors that still add up. Main caveat: this is one run per model on 20 synthetic workbooks, showing which check catches which failure rather than guaranteeing a production error rate.

![Stacked horizontal bars by method and stage across 20 statements, showing keyword mapper failures, first-attempt model differences, and 20 right passing with zero silent errors after checks.](figures/outcomes_by_stage.png)

## How the test worked

The fictional Tarnwell Group has a 26-entity register with lookalike pairs such as "Tarnwell Inc." and "Tarnwell Holdings (US) Inc.". Twenty subsidiaries across 18 countries, 16 currencies and six languages submit 20 distinct workbooks, generated fresh in Python on 29 October 2026 so none appeared in training data.

The layouts mirror common reporting headaches: side-by-side balance sheets, hidden draft columns, stale draft tabs, an Australian export mixed with New Zealand rows, numbers stored as text, and units from single units to Indian lakhs and Japanese millions.

![Four layouts: TW-UK02 with notes and deferred tax in debtors, TW-DE01 side-by-side balance sheet, TW-ZA01 merged labels and hidden draft column, and TW-AU01 interleaved Australia and New Zealand rows.](figures/workbook_layouts.png)

The template holds 33 input lines across two years (66 amounts) and computes every subtotal itself. A statement counts as right only if all 66 amounts match the true answers within rounding and the heading (entity code, currency, unit and dates) is exact.

Without seeing the true answers, field checks verify cell tracing, signs, non-empty outputs, accounting ties (balance sheet, cash and retained earnings), printed subtotals and column coverage so no number in a read column is silently skipped. When a workbook itself contains an arithmetic mistake, a script passes with exceptions only by keeping the source numbers intact and declaring the exact difference.

```mermaid
flowchart TD
    A["20 workbooks<br/>fresh data + answers"] --> B["Profiler<br/>sheets, merged/hidden cells as text"]
    B --> C["Writer: Sonnet 5.5 or GPT-6.1 Sol<br/>writes extract(path)"]
    C --> D["Sandboxed run + field checks<br/>static check, 60 s limit"]
    D -->|"fail: up to 3 repairs"| C
    D -->|"pass / exceptions"| E["Fixed template -> 2-page PDF"]
    E --> F["Visual review: Opus 5.5<br/>2 page images + workbook text"]
    F -->|"high/medium issue: 1 repair"| C
    F -->|"no issue"| G["Final PDF + scoring<br/>66 amounts + heading"]
```

Neither writing model has tools, and the harness blocks unsafe imports, file writes and hardcoded amounts before running code on a private copy. The baseline keyword mapper was tuned on three files (`TW-UK01`, `TW-KE01` and `TW-SE01`) and then frozen across all 20.

### Worked example: the Kenyan workbook (`TW-KE01`)

Tarnwell East Africa Limited (in thousands of shillings) contains a printed subtotal with two swapped digits:

```text
R11: A="Administrative salaries"        | B=18075 | C=18083
R12: A="Office premises costs"          | B=55847 | C=48179
R13: A="Other administrative expenses"  | B=20820 | C=22257
R14: A="Total administrative expenses"  | B=97442 | C=88519
R16: A="Profit from operations"         | B=99948 | C=193839
```

Sonnet 5.5's script summed the three expense lines to 94,742 against the printed 97,442, a gap of 2,700. Because operating profit in row 16 tied to the individual lines, it kept every figure untouched and declared a source exception of +2,700. The PDF carried a gold review banner, passed visual review and matched all 66 amounts; GPT-6.1 Sol did the same on try one.

![Two-page final PDF for Tarnwell East Africa Limited (TW-KE01) with a gold review banner on page 1.](figures/example_statement.png)

<details>
<summary>Models and settings</summary>

| Model | Version | Provider, how called | Size, precision | Settings | Why included |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` (Claude Code 2.1.296) | Anthropic, `claude -p`, no tools | not published | medium effort | writes/repairs adapters (Anthropic) |
| GPT-6.1 Sol | `gpt-6.1-sol` (codex-cli 0.160.1) | OpenAI, `codex exec`, tools off | not published | medium reasoning | writes/repairs adapters (OpenAI) |
| Claude Opus 5.5 | `claude-opus-5-5` (Claude Code 2.1.296) | Anthropic, `claude -p` + 2 images | not published | medium effort | reviews PDFs (distinct vision model) |

</details>

## Results and visuals

| Method and stage | Right (of 20) | Program error | Wrong output | Amounts right (of 1,320) | Issued | Silent errors |
|---|---|---|---|---|---|---|
| Keyword mapper | 3 | 0 | 17 | 434 (32.9%) | 0 | 0 |
| Claude Sonnet 5.5, first attempt | 20 | 0 | 0 | 1,320 | 18 | 0 |
| Claude Sonnet 5.5, final | 20 | 0 | 0 | 1,320 | 20 | 0 |
| GPT-6.1 Sol, first attempt | 16 | 4 | 0 | 1,056 | 15 | 0 |
| GPT-6.1 Sol, final | 20 | 0 | 0 | 1,320 | 20 | 0 |

All 40 final statements matched the true answers across 2,640 amounts and 40 headings, with 36 passing outright and 4 with declared exceptions, including `TW-CH01` where cash flow sat CHF 37,000 below balance-sheet cash. Opus 5.5 raised zero false alarms on any correct PDF, noting only a harmless font glitch on both Japanese files (`TW-JP01`) where missing characters turned footer text into question marks.

Because no wrong number reached a PDF in the main run, a follow-up planted 20 mistakes into Sonnet's correct statements across five types, four files each: a near-duplicate entity code, a wrong unit heading, a line folded into a neighbour under the same subtotal, a prior-year value in the current year, and a flipped sign on other operating income or foreign-exchange effects.

![Five-by-two grid of detections across 4 planted cases per type for field checks versus visual review.](figures/planted_mistakes.png)

Field checks caught all 8 arithmetic-breaking mistakes and none of the 12 that preserved totals. Visual review caught 19 of 20 overall, including 11 of 12 total-preserving mistakes, pinpointing payroll payables folded into trade payables on `TW-BR01`, millions mislabelled as thousands on `TW-JP01`, a sister company name on `TW-DE01` and a flipped foreign-exchange loss on `TW-CH01`.

## Where it went wrong

### Fixed rules broke on unseen layouts

Across the 17 unseen files, the keyword mapper got 886 of 1,122 amounts wrong. Most errors came from skipping foreign labels, reading the wrong year or note column on files like `TW-NL01` and `TW-UK02`, or missing unit changes such as Indian lakhs on `TW-IN01` and millions on `TW-JP01`. On `TW-AE01` it even summed a stale draft tab with the final balance sheet, though balance and empty-output checks blocked all 17 wrong outputs from being issued.

### Strict parsing caused GPT-6.1 Sol's four crashes

GPT-6.1 Sol's four first-attempt failures were program crashes rather than wrong answers. On the French income statement and `TW-BR01`, its scripts rejected numbers stored as text (`21 154 756` and `246.786`), and on `TW-UK01` and `TW-CH01` they stopped when a units line repeated mid-sheet. Failing loudly beat silently misreading `246.786` by 1,000x, and one repair pass fixed all four.

### Column checks flagged harmless year headers

On `TW-MX01`, both models mapped every amount right on try one yet tripped column coverage because year labels (`2025` and `2024`) sat in numeric columns; Sonnet hit a similar flag on `TW-CH01` for an unlisted profit row. Marking those rows as ignored cleared each file in one repair pass.

### One planted entity swap slipped past visual review

On `TW-US01`, the planted test swapped the entity code to sister holding company "Tarnwell Holdings (US) Inc." while the workbook read "Tarnwell, Inc.". Field checks passed because the entity existed with the same currency, and Opus 5.5 logged the mismatch only as a low-severity note rather than blocking the PDF. Pairing visual review with a simple name-similarity check against the entity register would flag lookalike names for human review.

## Takeaways and limitations

What the evidence supports doing:

- Write a traceable conversion script per layout so every printed figure cites its source cells.
- Gate every output with accounting, tracing and coverage checks, refusing to issue on failure.
- Keep visual PDF review for total-preserving mistakes, paired with a name-similarity check against the entity register.
- Forbid forcing ties and give scripts a structured exception path to preserve and flag flawed source files.

Limitations:

- All 20 workbooks, checks and the keyword mapper were created for this study; real packs add uncached formulas, comments, multi-entity sheets, currency translation, intercompany balances, disclosure notes and IFRS 18 changes.
- Twenty files and one run per model leave wide uncertainty (16 of 20 spans a 95% range of roughly 58% to 92%), and four planted cases per type cannot pin down visual-review miss rates.
- Opus 5.5 shares a vendor with Sonnet 5.5, so a third-vendor reviewer would better test independence; the static check and temporary folder are also lighter than a container sandbox.
- Two harness tweaks followed a four-file pilot, and the planted-mistakes test was added after seeing zero wrong PDFs; full history lives in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Frozen inputs, true answers, scripts, PDFs and cached replies live in `data/`. Replay offline from cache with no API keys using [30_workbook_to_statements.ipynb](30_workbook_to_statements.ipynb):

```bash
jupyter nbconvert --to notebook --execute --inplace 30_workbook_to_statements.ipynb
```

Each statement took 1 to 3 minutes and about USD 0.20 in API cost with Sonnet. Total Claude list spend was USD 7.73 (including USD 2.25 for the planted-mistakes follow-up), while GPT-6.1 Sol ran on a subscription; full call counts and token logs live in the notebook and [`data/PROTOCOL.md`](data/PROTOCOL.md). Set `NB_LIVE=1` with logged-in `claude` and `codex` CLIs to run live.

Future work:

- Plant dozens of total-preserving line swaps with a third-vendor reviewer to measure visual-review reliability.
- Reuse each final conversion script unchanged on next year's workbook with minor layout drift.
- Test smaller open-weight models and multi-thousand-row files to verify whether checks still block every failure when accuracy drops.

### Further reading

Links checked on 29 October 2026.

- [SpreadsheetLLM: Encoding Spreadsheets for Large Language Models](https://arxiv.org/abs/2407.09025) (Dong et al., 2024). Compresses spreadsheets so a language model can read them; this experiment's profiler is the uncompressed version of that step.
- [SheetCopilot: Bringing Software Productivity to the Next Level through Large Language Models](https://arxiv.org/abs/2305.19308) (Li et al., 2023). A model that operates spreadsheet software through predefined actions, an alternative to writing a conversion program.
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651) (Madaan et al., 2023). Improves outputs by having a model critique and revise its own work; the loop here revises from external checks instead.
- [Specification gaming: the flip side of AI ingenuity](https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/) (Krakovna et al., 2020). Explains how a system can satisfy a stated objective in an unintended way, the risk that the source-error workbooks test.
