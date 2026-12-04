# Testing Excel edits with verifiable workbooks

A store planner changes the quantity on hand for one item before placing an order. The workbook has a stock-count tab, a target tab and a report of units to buy. A useful edit changes the stock count, updates the report and leaves the rest of the workbook usable.

Finding the right record can take longer than typing the number. The same item can appear at several stores, while the report shows a total. A wrong edit can leave a tidy report that orders too much. Someone then has to trace the number through the workbook.

## An illustrative stock order

Store North has 14 boxes on hand and a target of 20. Its formula asks for six more. The target is on another tab, so the formula finds it by store code. A report adds the suggested orders.

A delivery raises the count to 17. The order should fall to three, and the report should fall by three. The stock cell changes, but the report keeps its formula so tomorrow's input will also flow through it.

The planner can also override the suggested order. A blank override follows the usual rule; a zero means order nothing. A reviewer can test the edited workbook with a zero on a copy and see whether the report responds as intended.

Suppose a model must make this change. One approach shows it a fixed preview of each tab and asks for a single edit. That is quick, but a record outside the preview may be hard to locate.

Another approach lets the model ask to see a bounded range, submit an edit and receive an error if the starting value or workbook checks fail. It can then inspect again or retry. This gives the model more information and more chances to act, so the comparison includes the extra calls as well as the outcome.

Public workbooks help describe the structures that a test should include. Generated workbooks can supply known answers and controlled input changes. This study asks how a fixed preview compares with structured inspection and a checked editor on new, independently scored workbook edits.

## Study summary

The collection contains 1,200 public workbooks from 727 source families. A generator built 100 development cases and a separate set of 30 evaluation cases; every input and answer pair passed its checks. gpt-6-luna passed 18/30 with direct editing and 20/30 with structured inspection; claude-haiku-5-5 passed 19/30 with direct editing and 27/30 with structured inspection. A pass means the saved workbook, independent calculation, two changed-input probes and preservation checks all agree. Haiku had 11 unreadable direct replies. Among readable replies it passed 19/19 direct and 27/28 structured, reversing the all-case ordering. The cases share one generated ledger-to-report design, so these results do not measure all Excel work.

## Contents

- [1. What the source collection measures](#1-what-the-source-collection-measures)
- [2. How the public workbooks are built](#2-how-the-public-workbooks-are-built)
- [3. How example workbooks and edits are generated](#3-how-example-workbooks-and-edits-are-generated)
- [4. Verification and worked examples](#4-verification-and-worked-examples)
- [5. Comparing the editing conditions](#5-comparing-the-editing-conditions)
- [6. Paired model results](#6-paired-model-results)
- [7. What the study can support](#7-what-the-study-can-support)
- [8. How to reproduce the study](#8-how-to-reproduce-the-study)
- [9. Future work and further reading](#9-future-work-and-further-reading)

```mermaid
flowchart LR
    A[1,200 public workbook profiles] --> B[727 source families]
    B --> C[100 development fixture pairs]
    B --> D[30 fresh evaluation fixture pairs]
    D --> E[Two models, two conditions, 120 episodes]
    E --> F[Saved workbook and independent checks]
    F --> G[Paired counts and error analysis]
```

For a record edit, the generator makes an input workbook and an independently calculated answer. Both conditions receive the same instruction for that input. The scorer checks each saved result against the answer and changes an override twice to test whether formulas still respond.

## 1. What the source collection measures

A **worksheet** is one tab. A **workbook** is the Excel file containing its worksheets, their formulas and objects such as charts. The corpus uses workbooks as its unit because a formula on one tab can read values from another. A source family groups the variants shipped for one forum question or business project. The collector keeps the family ID so that a question with several test files cannot outweigh all the questions that have only one.

The [complexity catalog](CATALOG.md) lists the workbook features and the practical complications that come with them. It covers the cell grid, formula syntax, links across sheets and files, source data quality, formatting and sheet views, workbook objects, refresh and automation, protection and preservation. It records which features the script detects, which features the generated cases exercise and which features remain candidates for another study.

The archived files in SpreadsheetBench V1 are test inputs for questions taken from Excel forums. People bring varied spreadsheet problems to those forums, so these files are a source of editing patterns. Many questions come with multiple variants. SpreadsheetBench V2 supplies worked business tasks in financial modeling, debugging, templates and visualization. Its project folders can also contain variants. The direct publisher sources include working calculators and published reports. An industry label for a publisher workbook describes its use or publisher subject. Forum entries retain their mixed or unknown subject label. [SpreadsheetBench V1](https://huggingface.co/datasets/KAKA22/SpreadsheetBench) · [SpreadsheetBench V2](https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2) · [Iowa State Ag Decision Maker](https://www.extension.iastate.edu/AGDm/decisiontools.html) · [UK Health and Safety Executive tables](https://www.hse.gov.uk/statistics/tables/index.htm)

The collector reads Excel's compressed XML package in memory. It finds worksheets through the workbook's relationship file and counts stored cells and formula tags. It looks for markers for merges, table definitions, charts, validation, conditional formatting, visibility and other features. The sheet-reference marker counts formulas with an exclamation point outside a quoted literal in a workbook with more than one tab. That marker can include explicit references to the current tab or another workbook. A worksheet with a hundred copied formulas can have one business rule, so the formula counter describes size. The Excel engine can represent some rules in other ways that a single marker does not see.

A workbook qualifies when it has an advanced structure such as a lookup, cross-sheet reference, chart, table or pivot, at least three tabs and 50 stored cells, at least 25 formulas plus a layout feature, or two layout features and 30 stored cells. The two layout feature rule excludes the count of styles because a formatted file can have many style IDs that mean the same thing. These are screening rules for coverage. Edit difficulty depends on what the person asks to change and what that change touches.

The source manifest contains the publisher URL, a pinned download URL and archive member when needed, the family and variant identifiers, the workbook hash and its measured features. Exact byte duplicates are removed across all sources. Layout and semantic near-duplicates can still exist between public files with different hashes. Project families use the dataset's packaging. A publisher's separately linked workbooks have separate families, even if they were built from a related template.


A single file enters the manifest only after the workbook reader finds a qualifying feature. A source profile can then supply a combination of structure flags, such as a chart and validation, to a generated case. The synthetic business records, edit instruction and expected answer are created independently of all source cell contents. The generated workbook is verified against its own data and business rule for its case.

## 2. How the public workbooks are built

A feature share is the number of inspected workbooks containing a feature divided by the number of workbooks in the selected sample. If 4 of 20 workbooks contain a chart, the chart share is 20%. This says nothing about how many charts each file contains. Pairwise counts do the same thing for two features observed in the same file. They distinguish a collection where merge and chart markers are usually found together from one where they tend to occur in different files.

| Source | Profiled candidates | Selected files | Source families |
| --- | ---: | ---: | ---: |
| Excel forums in SpreadsheetBench V1 | 2,729 | 776 | 393 |
| Business tasks in SpreadsheetBench V2 | 321 | 133 | 43 |
| Publisher workbooks | 310 | 291 | 291 |

473 selected files are extra variants in already represented families. They contribute realistic input variety, and the family-level distribution weights each family once. The direct-publisher files include 204 agriculture and 50 workplace safety workbooks, alongside smaller sets in environment, valuation, energy, transport and healthcare. The classification is a subject label on the publisher's collection. A workbook may support multiple roles.

The family-level median is 2 worksheets and 43 formula cells. At the 90th percentile, those counts are 7 worksheets and 1,221 formula cells. These are separate percentiles. They can describe different files. The larger tail is the reason the fixture generator keeps a band for workbooks with six or more worksheets.

![Share of public workbook families containing selected Excel features](figures/source_features.png)

The horizontal axis shows the percentage of the 727 families with the indicated feature. For example, a lookup formula appears in 231/727 (31.8%) and a data validation rule appears in 130/727 (17.9%). PivotTables appear in 8/727 (1.1%). In this collection, a random sample for a native-feature test would therefore yield few pivot cases.

A lookup appears in 102/393 (25.9%) forum families, 21/43 (48.8%) business families and 108/291 (37.1%) publisher families. Those denominators reflect the collector's inclusion rule and the distinct use of each source. For co-occurrence, 159 of 727 families have both a sheet-reference marker and a lookup. This combination gives an editor a reason to follow a reference across tabs before changing an amount.

The full [feature and co-occurrence distribution](data/distribution.json) also records count quantiles for worksheets, formula cells, used cells and style IDs. A 90th percentile of 10 worksheets means about nine in ten members in that group have ten or fewer tabs. These quantiles keep a few very large workbooks from determining the description of a typical file. Counts by publisher type are useful because a working calculator, an editing problem and a table publication can contain very different objects.

The fit to the collection has two parts. First, sample a whole measured feature profile from one source family within its worksheet-count band. This preserves observed combinations of optional objects such as tables and pane freezes. Second, author every synthetic case with a common set of editing dependencies and deliberately increase the coverage of larger cases. It is useful to keep the empirical figures visible beside the generated ones so a benchmark result cannot be read as predictive of an ordinary Excel user's work mix.

## 3. How example workbooks and edits are generated

The 100 cases represent ten workflows, ten cases apiece. Each has a different reader and measure. Some business rules share an arithmetic pattern. This makes it possible to test the same editing operation in different vocabularies and to check a handful of calculation rules thoroughly.

| Workflow and reader | What a posted record contributes |
| --- | --- |
| Retail stock, inventory planner | Reorder units up to a site's shelf target |
| Hospital operations, clinic scheduler | Visits times minutes per visit |
| Industrial quality, production supervisor | Units built times the site's reject percentage |
| Freight planning, dispatch planner | Pallet positions left above the booked quantity |
| Public works, capital budget analyst | Estimated units times the bid rate |
| Utility operations, energy analyst | Gross energy times a loss percentage |
| Insurance operations, claims analyst | The claim amount that exceeds its deductible |
| Farm planning, farm manager | Acres times the site's seeding rate |
| IT service, service operations lead | Elapsed minutes above the included minutes |
| Education program, program coordinator | Funded places left after enrollment |

The generator assigns stable record IDs, then creates a reference table and multiple dated business records keyed to it. Site activity has uneven weights and record quantities vary with a bounded right skew. The affected item is a posted record with a usable reference key and no manual override. The generator chooses a value that makes the edit observable somewhere in the report. The other rows include held and cancelled records and some valid zero overrides. These distributions are engineering choices for exercising the rules. The published workbooks supply feature and size cues, with synthetic business event distributions specified in code.

A raw activity tab contains the records. A reference tab owns the rates, thresholds and review limit. On a calculation sheet a lookup reads the relevant rate or target. The formula for the contribution checks whether the record was posted and whether the planner supplied a manual amount. The review adds the contributions and counts the posted records by period. The larger fixtures have a reconciliation tab and separate period tabs, which provide extra places to verify that the edit reached its downstream users. Compact fixtures put calculations and review blocks on a shared tab. Their title and header positions can vary.

Each case has a user instruction and a starting workbook. The requested edit is either a record quantity change, a keyed reference change, a review limit change, a repair of a wrong formula or a fill of a missing formula. There are 20 of each. For a rate change, the reference is shared and can update many detail rows. For a repair or fill, the workbook has a deliberately wrong or blank formula in the initial version. A correct answer preserves the update for later use.

Later model trials can provide the instruction and starting workbook to both arms. The direct arm can use ordinary workbook access. The structured editor provides bounded inspection, typed edit operations, a precondition on the original cell and feedback from the saved file before it returns the workbook. Both arms should use the same evaluation engine and final scorer. Fix the model version, total tool and token budget, time limit and file access for each arm. The answer workbook, Python calculations and perturbations belong on the scoring side. This design makes it possible to ask which editing errors a harness prevents.

The editor has one operation because the tasks have one intended edit cell. Its inspection command lists the tabs, Tables, merged ranges and freeze panes. A second inspection command shows the values and formulas inside a bounded A1 range. A typed plan supplies a sheet, an address, the number or formula expected in the original cell, and a new number or formula. The editor reopens the output, checks unrelated contents and objects, and refuses to publish a candidate if it sees a collateral change or an Excel error. The plan precondition catches a request applied to the wrong workbook version or cell. It cannot tell whether the requester meant the changed cell. That question belongs to the independent scorer.

The first experiment here makes zero model calls. A model table will become relevant when a later run fixes model versions and settings. Build and verification expenses reported here cover model requests only.

## 4. Verification and worked examples

A verification check asks one question about the work. A workbook pair passes if all checks pass. A fixture that passes on its observed inputs can still use an incorrect rule, so the verifier changes an input twice after reopening the answer. An **oracle** is the independent calculation that gives the expected value. This study's oracle reads the generated business records and applies Python business logic. The Excel package supplies a separate set of formulas and saved values.

| Check | What it looks for | An issue it can reveal |
| --- | --- | --- |
| Structure | Required workbook objects and formula indicators are present in the saved answer | A chart was created in memory and discarded by export |
| Independent answer | Observed totals, period subtotals, posted counts, headroom and a target row match Python | A reference change reached only one location |
| Saved file | Reopened formula caches contain the right values and contain no error cells | A report displays an out-of-date result on first read |
| Recalculation | After zero and positive override changes, target and downstream formulas match Python, then return to their starting values | A formula was replaced with a number or uses the old rate |
| Preservation | The edit is in scope and other cell contents, formulas, styles and worksheet objects agree with the original | A changed input is correct but an unrelated tab or chart is lost |

The oracle gives a separate value for the affected row, all three period totals, the count of posted records, headroom against the review limit and the auxiliary report cells. The preservation test compares cell contents and recorded worksheet properties before and after the edit. The scorer permits equivalent formulas in the requested cell. Formula changes elsewhere are treated as scope changes even if the open workbook shows the same numbers.

| Check | Passed workbook pairs | Tested |
| --- | ---: | ---: |
| Structure | 100 | 100 |
| Independent answer | 100 | 100 |
| Saved file | 100 | 100 |
| Recalculation and probes | 100 | 100 |
| Preservation | 100 | 100 |

100 pairs passed the full gate. Each workbook contributes an independently computed score, and all 200 modified input probes were evaluated after reopening the answer files. The verification result describes authored fixtures and their known answers. It is the expected ceiling for generation and gives an editing model no score. The saved receipts keep a separate field per check, so a broken workbook structure can be distinguished from a wrong numeric result.

![Native workbook features in the 100 generated Excel cases](figures/generated_features.png)

This chart shows the share of the 100 synthetic cases containing each optional feature. Charts occur in 45/100 (45.0%) and tables occur in 17/100 (17.0%). Every large-band fixture was designed with a chart and validation, and other fixtures can also contain them when they occur in the source profile. Across the set, the input workbooks span 3 to 8 tabs and the answers contain 555 worksheets and 69,217 formula cells. All share a lookup, a sheet reference and a conditional aggregate, so the plot focuses on the features that vary.

The smaller cases combine the calculation and review on one tab. A model may have to move through a detail block to find the summary. The larger cases place them on separate tabs and add reconciliation and period views. A model can then reach the wrong period even when it has found the right metric. The corpus uses both layouts to exercise the difference between locating a calculation and verifying the downstream cells.

### Worked examples from the generated files

The examples use the first case of each edit type. Each type has 20 fixtures. The values below refer to the affected row, the totals and the verification receipts for that exact generated workbook.

#### Development XLS-001 - Update the source quantity

The inventory planner opens a **retail stock** workbook. The target record is `FX-001-0002`, has period 2, uses site code `C-02` and is marked Posted. Its starting on hand is 21. The reference value for this code is 42. The editable cell is `Source Ledger!F7` and the expected change is `23`.

The recorded target-row result moves from 21.00 to 19.00. The comparable period total moves from 109.00 to 107.00. Across all periods, the total moves from 252.00 to 250.00 and headroom from -20.00 to -18.00. The affected row moves because the store has more on hand. The count of posted records is unchanged because this is the same posted record.

#### Development XLS-002 - Change one reference rate

The clinic scheduler opens a **hospital operations** workbook. The target record is `FX-002-0062`, has period 1, uses site code `C-02` and is marked Posted. Its starting visits is 11. The reference value for this code is 23. The editable cell is `Site Controls!C7` and the expected change is `26`.

The recorded target-row result moves from 253.00 to 286.00. The comparable period total moves from 16,088.00 to 16,685.00. Across all periods, the total moves from 54,667.00 to 56,881.00 and headroom from -4,373.00 to -6,587.00. The changed rate affects other posted records with the same key. The whole workbook check tests those effects through the period totals.

#### Development XLS-003 - Change the review limit

The production supervisor opens a **industrial quality** workbook. The target record is `FX-003-0002`, has period 1, uses site code `S-03` and is marked Posted. Its starting units built is 105. The reference value for this code is 8. The editable cell is `Reference Map!F6` and the expected change is `1001`.

The recorded target-row result moves from 8.40 to 8.40. The comparable period total moves from 355.04 to 355.04. Across all periods, the total moves from 1,072.00 to 1,072.00 and headroom from -86.00 to -71.00. The rule changes headroom. Total activity and the affected record keep the same values because the review limit is a reporting control.

#### Development XLS-004 - Repair a wrong formula

The dispatch planner opens a **freight planning** workbook. The target record is `FX-004-0034`, has period 1, uses site code `S-03` and is marked Posted. Its starting pallets booked is 20. The reference value for this code is 41. The editable cell is `Detail Calc!I9` and the expected change is `=IF(G9="Posted",IF(H9<0,MAX(0,F9-E9),H9),0)`.

The recorded target-row result moves from -1.00 to 21.00. The comparable period total moves from 199.00 to 221.00. Across all periods, the total moves from 597.00 to 619.00 and headroom from -28.00 to -50.00. A formula already exists and gives an incorrect contribution. Replacing it with a constant can match today's total. A later override must change the value again.

#### Development XLS-005 - Fill the missing formula

The capital budget analyst opens a **public works** workbook. The target record is `FX-005-0002`, has period 2, uses site code `N-01` and is marked Posted. Its starting estimated units is 44. The reference value for this code is 49. The editable cell is `Rollup Detail!I7` and the expected change is `=IF(G7="Posted",IF(H7<0,E7*F7,H7),0)`.

The recorded target-row result moves from 0.00 to 2,156.00. The comparable period total moves from 191,651.00 to 193,807.00. Across all periods, the total moves from 641,672.00 to 643,828.00 and headroom from -49,350.00 to -51,506.00. The blank cell contributes zero to the report before the edit. It must contain a working formula after the edit, even if the report total alone would appear reasonable.

### What the editor and scorer rejected

| Candidate submitted | Case | Scorer outcome |
| --- | --- | --- |
| Typed quantity | XLS-001 | pass |
| Typed rate | XLS-002 | pass |
| Typed limit | XLS-003 | pass |
| Typed repair | XLS-004 | pass |
| Typed fill | XLS-005 | pass |
| Starting workbook without the requested edit | XLS-001 | wrong |
| Formula with today's answer hardcoded | XLS-004 | wrong |
| Correct edit with chart removed | XLS-003 | wrong |
| Unreadable workbook | XLS-001 | unreadable |

The five typed edit examples used a known correct plan, one for each operation. They exercise workbook inspection, the precondition, the edit and the saved-file checks. The hardcoded formula produced the expected value before the probe. It failed when a new override changed the expected answer. The chart-removal case had the requested cell change and failed the preservation check. The invalid file could not be read. Wrong and unreadable submissions are counted separately in the model comparison.

### A failure found while building the checker

The smoke run revealed that the chosen workbook engine could treat a numeric zero as empty in the override comparison. This changed totals even on rows outside the requested edit. The Python oracle kept the raw blank and numeric zero distinct, so the discrepancy appeared before the fixtures were accepted.

The revised workbook first counts numbers in the override input. That count is one for a numeric zero. A blank sets the calculation helper to a negative marker, which is outside the permitted range for manual override values. The amount formula can then test the marker with an ordinary numeric comparison. The check modifies the raw source only and verifies the entire path to the review. The database of source files did not establish this behavior. It came from testing the generated workbooks.


## 5. Comparing the editing conditions

The evaluation has 30 new cases across ten business domains. There are six cases for each of five edits: quantity, rate, limit, repair and fill. Each edit type occurs twice in each of three tab-count bands. Quantity, repair and fill select an eligible record at least 15 records into the ledger. The 15-row direct preview does not expose those target rows. The balance permits descriptive comparisons by edit and band, but two cases in each combination are too few for a precise estimate.

The direct condition receives the instruction, sheet overview and the first 15 rows of each sheet. It makes one JSON plan containing `sheet`, `address`, `kind`, `before` and `after`. The runner applies its plan once. It does not enforce the `before` value for this condition. It receives no inspection or retry feedback.

The structured condition begins with the instruction and sheet overview. On each of up to six turns it can request a sheet range of at most 300 cells or submit the same typed plan. The editor checks the starting value, applies the edit, recalculates and checks for Excel errors and changes outside the plan. It returns a diagnostic on rejection and permits another turn. It does not receive the hidden answer or the independent score. The extra inspection and attempts are part of the condition, so the comparison does not isolate which component caused any difference.

```mermaid
flowchart LR
    I[Instruction and workbook] --> P[Static 15-row preview]
    P --> A[GPT-6 Luna via codex exec or Claude Haiku 5.5 via claude -p: one JSON plan]
    A --> S[Independent saved-file scorer]
    I --> O[Sheet overview]
    O --> B[Same model and CLI: inspect or typed apply]
    B -->|inspect| R[Bounded range and formulas]
    R --> B
    B -->|apply| V[Precondition, recalculation and preservation checks]
    V -->|diagnostic and turns remain| B
    V -->|accepted| S
    S --> Q[Pass, wrong or unreadable]
```

Each model call waits for the preceding inspection or editor result. The two arms and different cases can run independently. The full request and raw response for each completed call are cached by request hash. The runner rejects a Codex tool event; the structured inspection actions above are JSON requests carried out by the runner, not built-in model tools.

| Model | Version identifier | Provider and route | Size and precision | Output settings | Why included |
| --- | --- | --- | --- | --- | --- |
| GPT-6 Luna | `gpt-6-luna`, CLI alias | OpenAI, `codex exec` | Not published | Low reasoning, ephemeral, read-only, built-in tools disabled | Small model from the OpenAI family |
| Claude Haiku 5.5 | `claude-haiku-5-5`, served as the same identifier | Anthropic, `claude -p` | Not published | Default effort, tools disabled, no session persistence | Small model from a second family |

The identifiers are the CLI names returned in this run; neither CLI supplied a dated immutable model revision. [OpenAI's model documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) gives Luna a May 18, 2026 knowledge cutoff. [Anthropic's transparency page](https://www.anthropic.com/transparency?component=claude-fable-5-and-claude-mythos-5-system-card) gives Haiku 5.5 an October 2026 release date. The generated evaluation cases were created on December 4, 2026.

An illustrative direct contract is `{"sheet":"Source Ledger","address":"F20","kind":"number","before":14,"after":17}`. An inspection request has the form `{"action":"inspect","sheet":"Source Ledger","range":"A15:J30"}`. An application wraps the plan as `{"action":"apply","plan":{...}}`. The saved [call cache](data/calls/) contains the exact prompts, messages and raw replies for completed calls.

## 6. Paired model results

A pass requires every check. A readable but wrong submission is counted separately from an unreadable reply, such as a missing JSON object or invalid schema. For example, two passes in five readable submissions give a readable-only rate of 40%; if one further reply is unreadable, the all-case rate is 2/6, or 33.3%. Higher is better for both rates. The mean time below sums recorded model-call times per episode; it excludes workbook processing and parallel scheduling.

| Model | Condition | Pass | Wrong | Unreadable | Pass rate, all | Pass rate, readable | Calls | Mean model seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| claude-haiku-5-5 | direct | 19 | 0 | 11 | 63.3% | 100.0% | 30 | 7.3 |
| claude-haiku-5-5 | structured | 27 | 1 | 2 | 90.0% | 96.4% | 82 | 14.3 |
| gpt-6-luna | direct | 18 | 12 | 0 | 60.0% | 60.0% | 30 | 6.9 |
| gpt-6-luna | structured | 20 | 2 | 8 | 66.7% | 90.9% | 82 | 21.0 |

gpt-6-luna passed 18/30 with direct editing and 20/30 with structured inspection; claude-haiku-5-5 passed 19/30 with direct editing and 27/30 with structured inspection. The table also gives the wrong and unreadable counts, so a format problem can be distinguished from a scored error. Each condition has 30 submissions.

gpt-6-luna: the condition ordering does not change when unreadable submissions are excluded. claude-haiku-5-5: the condition ordering changes when unreadable submissions are excluded. A tie is treated as its own ordering. None of the four rates is within two cases of a perfect or zero score.

The chart compares all-case pass rates for the two conditions within each model. The vertical axis is percent of 30 cases and the labels show the counts; no confidence intervals are plotted.

![Pass counts for each model and condition](figures/harness_pass_rates.png)

gpt-6-luna passed 18/30 with direct editing and 20/30 with structured inspection; claude-haiku-5-5 passed 19/30 with direct editing and 27/30 with structured inspection. These rates concern the generated workbooks and include unreadable replies in the denominator. They do not by themselves show which individual cases changed outcome.

The paired table uses each workbook once per model. “Structured only” means the structured condition passed and direct did not; “direct only” is the reverse. The difference is (structured-only minus direct-only) divided by 30. The exact McNemar test uses only these discordant pairs and tests equal probabilities in the two directions.

| Model | Both pass | Structured only | Direct only | Neither | Difference, percentage points | Exact McNemar p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| claude-haiku-5-5 | 16 | 11 | 3 | 0 | +26.7 | 0.057 |
| gpt-6-luna | 13 | 7 | 5 | 5 | +6.7 | 0.774 |

claude-haiku-5-5 had 11 structured-only and 3 direct-only passes, a paired difference of +26.7 percentage points (exact p=0.057). gpt-6-luna had 7 structured-only and 5 direct-only passes, a paired difference of +6.7 percentage points (exact p=0.774). The 30 cases share formulas and templates, so neither this test nor the point difference establishes performance on independent real-world workflows.

The next chart counts passes out of six for each requested edit. Compare bars within a model and edit type; the bar labels are case counts, not percentages.

![Pass counts by edit type and model](figures/pass_by_edit_type.png)

gpt-6-luna direct/structured pass counts were quantity 4/5, rate 6/6, limit 6/2, repair 1/2, fill 1/5 out of six in each group. claude-haiku-5-5 direct/structured pass counts were quantity 3/6, rate 6/5, limit 6/5, repair 1/6, fill 3/5 out of six in each group. These small groups show where to inspect cases, not stable estimates of difficulty.

The table groups the same outcomes by workbook band. Each band contains ten cases, including two of each edit. A band is assigned using the source profile's tab count; generated workbook tab counts can differ.

| Model | Condition | Compact | Medium | Large |
| --- | --- | ---: | ---: | ---: |
| gpt-6-luna | direct | 7/10 | 5/10 | 6/10 |
| gpt-6-luna | structured | 7/10 | 8/10 | 5/10 |
| claude-haiku-5-5 | direct | 7/10 | 5/10 | 7/10 |
| claude-haiku-5-5 | structured | 9/10 | 8/10 | 10/10 |

Each entry is passing cases out of ten. The design balances edit types across bands, but shared templates and ten cases per band limit the comparison.

The final chart separates passing, wrong and unreadable submissions. The vertical axis counts 30 cases for each model and condition; the segments add to 30.

![Pass, wrong and unreadable counts by condition](figures/failure_breakdown.png)

claude-haiku-5-5 direct had 19 passes, 0 wrong and 11 unreadable. claude-haiku-5-5 structured had 27 passes, 1 wrong and 2 unreadable. gpt-6-luna direct had 18 passes, 12 wrong and 0 unreadable. gpt-6-luna structured had 20 passes, 2 wrong and 8 unreadable. The unreadable category covers different behavior. Of Haiku’s 11 unreadable direct replies, ten mention the preview or the missing target; five concern repairs, three quantities and three fills. In XLS-006 it supplied a null address and explained that the target was outside the preview. These replies also convey task uncertainty, so excluding them does not estimate performance on all 30 tasks. The readable-only rates show the effect of that exclusion. [Failure categories](data/eval_failure_categories.csv) summarize the recorded wrong outcomes.

In XLS-009, Haiku's unreadable direct reply included a JSON plan followed by an explanation. Its proposed target `Working Schedule!I52` and formula `=IF(G52="Posted",IF(H52<0,MAX(0,E52-F52),H52),0)` match the expected edit, but the strict parser rejected the extra text. The runner did not apply or score that plan, so this is not a measured pass. A looser parser could change the outcome. The raw response is in the call cache.

### Measured cases and error analysis

One case of each edit type is selected from the evaluation set, preferring cases where the four outcomes disagree and then those with a failure. These are examples chosen for explanation; they are not a random sample. The aggregate tables above show how often outcomes occurred. The expected edit comes from the independent generator, while the observed text is from the cached model response.

In the end-to-end case XLS-004, the instruction was: Repair the spare pallet positions formula for FX-004-0013 on Period Review. Follow the surrounding rows, including the Posted and override rules. The model first requested `{"action": "inspect", "range": "A1:I36", "sheet": "Period Review"}`. The editor rejected that 324-cell request with `Inspect between 1 and 300 cells per request`. The model retried `A1:I30`. This range showed `I24` and `I26` with working formulas and `I25` with `=-1`. It then submitted `{"action": "apply", "plan": {"address": "I25", "after": "=IF(G25=\"Posted\",IF(H25<0,MAX(0,F25-E25),H25),0)", "before": "=-1", "kind": "formula", "sheet": "Period Review"}}`. The editor feedback was `"Applied. Independent scoring is withheld."`; the independent scorer returned pass. The pass counts only after the saved result and both changed-input probes match the oracle and unrelated workbook contents are preserved.

#### XLS-006: quantity

Instruction: In Source Ledger, update gross kwh for record FX-006-0030 to 242. Preserve the existing calculation and reports.

The expected edit is `{"address": "F30", "formula": false, "sheet": "Source Ledger", "value": 242}`. The independent calculation expects a report total of 776.68; the saved workbook and both changed-input probes are checked as well.

| Model and condition | Observed reply excerpt | Outcome |
| --- | --- | --- |
| claude-haiku-5-5, direct | `'''json {"sheet":"Source Ledger","address":null,"kind":"number","before":null,"after":242} '''  I couldn't resolve the cell. The preview covers only rows 6–15 of Source Ledger, and FX-006-0030 isn't in it. Gross kWh is column F, so the target is 'F<row>', but I need that row number and its current v...` | unreadable |
| claude-haiku-5-5, structured | `{"action":"apply","plan":{"sheet":"Source Ledger","address":"F30","kind":"number","before":233,"after":242}}` | pass |
| gpt-6-luna, direct | `{"sheet":"Source Ledger","address":"F30","kind":"number","before":null,"after":242}` | pass |
| gpt-6-luna, structured | `{"action":"apply","plan":{"sheet":"Source Ledger","address":"F30","kind":"number","before":233,"after":242}}` | pass |

claude-haiku-5-5 direct was unreadable: Extra data: line 2 column 1 (char 83). A pass requires the correct saved values, live formulas and preserved workbook.

#### XLS-002: rate

Instruction: In Site Controls, change minutes per visit for code C-02 to 26. Keep the existing reference logic.

The expected edit is `{"address": "C7", "formula": false, "sheet": "Site Controls", "value": 26}`. The independent calculation expects a report total of 7033; the saved workbook and both changed-input probes are checked as well.

| Model and condition | Observed reply excerpt | Outcome |
| --- | --- | --- |
| claude-haiku-5-5, direct | `{"sheet":"Site Controls","address":"C7","kind":"number","before":23,"after":26}` | pass |
| claude-haiku-5-5, structured | ` <invoke_only_json> {"action":"inspect","sheet":"Site Controls","range":"A1:I16"} </invoke_only_json>` | unreadable |
| gpt-6-luna, direct | `{"sheet":"Site Controls","address":"C7","kind":"number","before":23,"after":26}` | pass |
| gpt-6-luna, structured | `{"action":"apply","plan":{"sheet":"Site Controls","address":"C7","kind":"number","before":23,"after":26}}` | pass |

claude-haiku-5-5 structured was unreadable: Expecting value: line 1 column 1 (char 0). A pass requires the correct saved values, live formulas and preserved workbook.

#### XLS-003: limit

Instruction: Set the review limit in Site Controls to 847. Keep the headroom formula live.

The expected edit is `{"address": "F6", "formula": false, "sheet": "Site Controls", "value": 847}`. The independent calculation expects a report total of 904.44; the saved workbook and both changed-input probes are checked as well.

| Model and condition | Observed reply excerpt | Outcome |
| --- | --- | --- |
| claude-haiku-5-5, direct | `'''json {"sheet":"Site Controls","address":"F6","kind":"number","before":832,"after":847} '''` | pass |
| claude-haiku-5-5, structured | `{"action":"apply","plan":{"sheet":"Site Controls","address":"F6","kind":"number","before":832,"after":847}}` | pass |
| gpt-6-luna, direct | `{"sheet":"Site Controls","address":"F6","kind":"number","before":832,"after":847}` | pass |
| gpt-6-luna, structured | `(empty response)` | unreadable |

gpt-6-luna structured was unreadable: Expecting value: line 1 column 1 (char 0). A pass requires the correct saved values, live formulas and preserved workbook.

#### XLS-004: repair

Instruction: Repair the spare pallet positions formula for FX-004-0013 on Period Review. Follow the surrounding rows, including the Posted and override rules.

The expected edit is `{"address": "I25", "formula": true, "sheet": "Period Review", "value": "=IF(G25=\"Posted\",IF(H25<0,MAX(0,F25-E25),H25),0)"}`. The independent calculation expects a report total of 110; the saved workbook and both changed-input probes are checked as well.

| Model and condition | Observed reply excerpt | Outcome |
| --- | --- | --- |
| claude-haiku-5-5, direct | `I can't build this edit plan from the data provided. The previews cover only rows 10–15 of Period Review, and FX-004-0013 isn't among them. The sheet extends to row 36, and I'm not using tools for this task, so I can't locate the row or read its current formula.  '''json {"sheet":"Period Review","ad...` | unreadable |
| claude-haiku-5-5, structured | `{"action":"apply","plan":{"sheet":"Period Review","address":"I25","kind":"formula","before":"=-1","after":"=IF(G25=\"Posted\",IF(H25<0,MAX(0,F25-E25),H25),0)"}}` | pass |
| gpt-6-luna, direct | `{"sheet":"Period Review","address":"I??","kind":"formula","before":null,"after":0}` | wrong |
| gpt-6-luna, structured | `{"action":"apply","plan":{"sheet":"Period Review","address":"I25","kind":"formula","before":"=-1","after":"=IF(G25=\"Posted\",IF(H25<0,MAX(0,F25-E25),H25),0)"}}` | pass |

gpt-6-luna direct was wrong: application rejection: Invalid kind or address. claude-haiku-5-5 direct was unreadable: Expecting value: line 1 column 1 (char 0). A pass requires the correct saved values, live formulas and preserved workbook.

#### XLS-005: fill

Instruction: Fill the missing extended cost formula for FX-005-0050 on Period Review. Follow the surrounding rows, including the Posted and override rules.

The expected edit is `{"address": "I59", "formula": true, "sheet": "Period Review", "value": "=IF(G59=\"Posted\",IF(H59<0,E59*F59,H59),0)"}`. The independent calculation expects a report total of 248099; the saved workbook and both changed-input probes are checked as well.

| Model and condition | Observed reply excerpt | Outcome |
| --- | --- | --- |
| claude-haiku-5-5, direct | `{"sheet":"Period Review","address":"I59","kind":"formula","before":null,"after":"=IF(G59=\"Posted\",IF(H59<0,E59*F59,H59),0)"}` | pass |
| claude-haiku-5-5, structured | `{"action":"apply","plan":{"sheet":"Period Review","address":"I59","kind":"formula","before":null,"after":"=IF(G59=\"Posted\",IF(H59<0,E59*F59,H59),0)"}}` | pass |
| gpt-6-luna, direct | `{"sheet":"Period Review","address":"I55","kind":"formula","before":null,"after":"=IF(G55=\"Posted\",IF(H55<0,E55*F55,H55),0)"}` | wrong |
| gpt-6-luna, structured | `{"action":"apply","plan":{"sheet":"Period Review","address":"I59","kind":"formula","before":null,"after":"=IF(G59=\"Posted\",IF(H59<0,E59*F59,H59),0)"}}` | pass |

gpt-6-luna direct was wrong: edit cell must contain a formula. A pass requires the correct saved values, live formulas and preserved workbook.


## 7. What the study can support

The source workbook distribution describes this acquisition mix. Forum and business cases share project families, and many publisher links come from a few accessible catalogs. Sector classification comes from provenance and is unavailable for most forum workbooks. Most of the original sources were published before the planned model comparison. They inform what to generate, while the evaluation cases use newly modeled records.

Each workbook starts from a ledger, a lookup and period aggregation. The same structure supports ten plausible contexts, but many professional workbooks use a different shape. Financial statements forward-linked across years, inventory rollforwards, scheduling matrices, audited rate models and multi-file inputs deserve separate generation templates. Published reports contribute structure evidence but do not show how often business users edit them.

Every task in this first set has a single intended edit cell. The comparison can measure whether a tool finds it, applies the requested change and preserves downstream behavior. It cannot establish accuracy on bulk formatting, table expansion, sorting with tied keys, chart creation, pivot refresh, or calculated-sheet insertion. Those tasks would need verifiable object or range contracts of their own.

The extractor recognizes formula tokens and package parts. Macro presence says a VBA project exists. It tells us nothing about what a procedure does. Chart presence counts a package object, without measuring where it is placed. Source scanning did not execute workbook code, query external connections or refresh PivotTables. The generator uses an Excel-compatible workbook engine and independently checks saved values. Microsoft Excel recalculation and visual fidelity remain to be measured on a machine with Excel.

The test uses six cases per operation and ten per band. Every evaluation case shares a generated ledger-to-report template, and the direct condition sees only a fixed preview. Structured inspection receives more calls and feedback. Results can change with larger previews, different budgets, other workbooks, model revisions or a different editor. The [protocol](data/PROTOCOL.md) records the smoke-driven design choices and parsing correction made before the final comparison.


## 8. How to reproduce the study

The [notebook](55_complex_excel_harness.ipynb) reads frozen data and call records and creates the figures without contacting a model. The [tasks](data/eval_tasks.json), [verification receipts](data/eval_verification.json), [episode results](data/eval_runs.json), [paired table](data/eval_paired.csv) and [protocol](data/PROTOCOL.md) retain the evidence. Expected answers and probes were kept from the model prompts. Call records contain request settings, raw output, parsed output, elapsed time and reported usage or cost.

To rebuild the evaluation inputs, install the listed Python requirements and make `@oai/artifact-tool` available to Node.js. The optional preview renderer was disabled for the measured cases. The generator writes inputs and answers under separate output directories. Running model calls is optional and can incur cost; ordinary notebook execution uses saved results only.

```powershell
python generate.py --count 30 --seed 5520261205 --target-mode deep --balance-tasks --workers 1 --batch-size 5 --no-preview --out outputs/eval-balanced
python -m nbconvert --to notebook --execute --inplace 55_complex_excel_harness.ipynb
python audit.py
```

The final 120 episodes reference 224 completed model calls. The cache contains 288 completed calls including excluded smoke checks, with $0.3576 reported by the CLIs. Codex did not report a dollar cost. An interrupted early smoke may have left calls in flight without saved responses, so total spend across all attempts is not known. Langfuse was unavailable with configured credentials; cached results do not require it.


## 9. Future work and further reading

### Future work

- Use a larger independently generated case set and the same two conditions. Measure the paired pass difference and whether the present edit-type patterns recur.
- Add multi-cell tasks such as extending a table, sorting a ledger, adding a monthly report tab and fixing a key mapping. Measure how often the model edits the correct region and preserves formulas, totals and objects outside it. These tasks test how far the current one-cell preservation rules generalize.
- Add native PivotTable, dynamic array, external link and query cases with a controlled MS Excel engine. Measure object preservation and recalculation separately. Those feature markers appear in the public data and lie beyond the current generated calculations.
- Compare the same files in the workbook tool, Excel and LibreOffice. Tie the comparison to the zero-override finding by using blanks, zeros, boundaries and format-sensitive values as engine probes. Record a disagreement even when a workbook passes the current oracle in its own build environment.

### Further reading

Links checked December 4, 2026.

- [SpreadsheetBench: Towards Challenging Real World Spreadsheet Manipulation](https://arxiv.org/abs/2406.14991) (Ma et al., 2024). The original study shows how multiple workbook variants can test whether a proposed edit applies across examples.
- [FUSE: A Reproducible, Extendable, Internet-scale Corpus of Spreadsheets](https://static.barik.net/fuse/index.html) (Barik et al., 2015). The release preserves historical URLs and analysis records and is a possible source for a less benchmark-centered distribution.
- [Sheetpedia: A 300K-Spreadsheet Corpus for Spreadsheet Intelligence and LLM Fine-Tuning](https://papers.nips.cc/paper_files/paper/2025/hash/90b44265b8eceea76a3d1837d1fb9f48-Abstract-Datasets_and_Benchmarks_Track.html) (Tian et al., 2025). The study describes deduplication and measures formula patterns across public spreadsheet sources.
- [Overview of formulas in Excel](https://support.microsoft.com/en-us/excel/get-started/overview-of-formulas-in-excel) (Microsoft, accessed 2026). The documentation explains why references to another workbook and references to another sheet need different checks.
- [Using structured references with Excel tables](https://support.microsoft.com/en-gb/excel/using-structured-references-with-excel-tables) (Microsoft, accessed 2026). A table-backed formula can remain correct after the input range expands or after a column is renamed.
