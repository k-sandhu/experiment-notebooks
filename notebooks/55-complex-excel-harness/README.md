# Building verifiable Excel workbooks for editing experiments

A store planner changes the quantity on hand for one item before placing an order. The workbook already has a page of stock counts, a page of reorder targets and a report of units to buy. A useful edit updates the stock count, carries the change through to the report and leaves the rest of the planner's workbook usable.

Typing the new number takes seconds. Finding the right record can take longer. The same item might appear several times across stores, and the report may show a total by region instead of a row for each item. A wrong edit can leave a tidy report that orders too many units. The person responsible for approving the order then has to trace a number across the file to work out what happened.

## An illustrative stock order

Store North has 14 boxes on hand. Its target is 20 boxes, so the formula asks for six more. The stock count and the target live on different tabs. The formula finds the target using the store code and subtracts the current count. A separate report adds up the suggested orders.

Now suppose a delivery brings the count to 17. The order falls to three, so the report should fall by three as well. The edit is a change to the stock record. The report should keep its formula, so the following day's count can flow through it too.

There is one complication. The planner can override a suggested order. A blank override means to follow the usual rule. An override of zero means to order nothing, even when the store is below target. Both can look empty in a heavily formatted grid, and changing the stock count alone won't reveal whether the formula handles the difference.

A reviewer who knows the starting records can calculate the answer by hand and then put a zero in the override cell on a copy. If the report drops again, the file has passed two different checks. The original edit reached the report, and the report still responds to another input change.

There are two ways to get material for that kind of test. Public workbooks show where people put data, formulas and reports. Their authors rarely publish a complete answer key for an edit you invent. A generated workbook can come with an answer key because the edit and the business rule are part of its design. Its weakness is that the set of generated files only captures the work its author knew to include.

This study uses both approaches. It asks which workbook features can be measured in a collection of public files and whether those measurements can inform 100 new Excel editing cases with checkable answers.

## Study summary

The collection contains **1,200 public workbook files covering 727 source families**. On a one-file-per-family view, 223/727 (30.7%) have a formula with the sheet-reference indicator and 313/727 (43.0%) have merged cells. The generator used the observed combinations of features to assemble 100 new workbook cases across ten work settings. **100 of 100 edit pairs passed** the saved-file, independent business calculation, recalculation and preservation checks. The source mix is weighted toward forum questions and several publisher catalogs. The generated files test a shared ledger-to-report design, and the study used no models.

## Contents

- [1. What the source collection measures](#1-what-the-source-collection-measures)
- [2. How the public workbooks are built](#2-how-the-public-workbooks-are-built)
- [3. How example workbooks and edits are generated](#3-how-example-workbooks-and-edits-are-generated)
- [4. Verification and worked examples](#4-verification-and-worked-examples)
- [5. What the study can support](#5-what-the-study-can-support)
- [6. How to reproduce the study](#6-how-to-reproduce-the-study)
- [7. Future work and further reading](#7-future-work-and-further-reading)

## 1. What the source collection measures

A **worksheet** is one tab. A **workbook** is the Excel file containing its worksheets, their formulas and objects such as charts. The corpus uses workbooks as its unit because a formula on one tab can read values from another. A source family groups the variants shipped for one forum question or business project. The collector keeps the family ID so that a question with several test files cannot outweigh all the questions that have only one.

The [complexity catalog](CATALOG.md) lists the workbook features and the practical complications that come with them. It covers the cell grid, formula syntax, links across sheets and files, source data quality, formatting and sheet views, workbook objects, refresh and automation, protection and preservation. It records which features the script detects, which features the generated cases exercise and which features remain candidates for another study.

The archived files in SpreadsheetBench V1 are test inputs for questions taken from Excel forums. People bring varied spreadsheet problems to those forums, so these files are a source of editing patterns. Many questions come with multiple variants. SpreadsheetBench V2 supplies worked business tasks in financial modeling, debugging, templates and visualization. Its project folders can also contain variants. The direct publisher sources include working calculators and published reports. An industry label for a publisher workbook describes its use or publisher subject. Forum entries retain their mixed or unknown subject label. [SpreadsheetBench V1](https://huggingface.co/datasets/KAKA22/SpreadsheetBench) · [SpreadsheetBench V2](https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2) · [Iowa State Ag Decision Maker](https://www.extension.iastate.edu/AGDm/decisiontools.html) · [UK Health and Safety Executive tables](https://www.hse.gov.uk/statistics/tables/index.htm)

The collector reads Excel's compressed XML package in memory. It finds worksheets through the workbook's relationship file and counts stored cells and formula tags. It looks for markers for merges, table definitions, charts, validation, conditional formatting, visibility and other features. The sheet-reference marker counts formulas with an exclamation point outside a quoted literal in a workbook with more than one tab. That marker can include explicit references to the current tab or another workbook. A worksheet with a hundred copied formulas can have one business rule, so the formula counter describes size. The Excel engine can represent some rules in other ways that a single marker does not see.

A workbook qualifies when it has an advanced structure such as a lookup, cross-sheet reference, chart, table or pivot, at least three tabs and 50 stored cells, at least 25 formulas plus a layout feature, or two layout features and 30 stored cells. The two layout feature rule excludes the count of styles because a formatted file can have many style IDs that mean the same thing. These are screening rules for coverage. Edit difficulty depends on what the person asks to change and what that change touches.

The source manifest contains the publisher URL, a pinned download URL and archive member when needed, the family and variant identifiers, the workbook hash and its measured features. Exact byte duplicates are removed across all sources. Layout and semantic near-duplicates can still exist between public files with different hashes. Project families use the dataset's packaging. A publisher's separately linked workbooks have separate families, even if they were built from a related template.

```mermaid
flowchart LR
    A["Public Excel files and feature markers"] --> B["URL and hash manifest of 1,200 workbook files"]
    B --> C["First qualifying file in each source family"]
    C --> D["Tab counts and combinations of Excel features"]
    D --> E["100 generated workbooks with instructions"]
    E --> F["100 paired answer workbooks"]
    E --> G["Independent calculation from typed inputs"]
    F --> H["Saved values, recalculation and edit scope checks"]
    G --> H
    H --> I["One verification receipt per case"]
```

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

The editor has one operation because the tasks have one intended edit cell. Its inspection command lists the tabs, Tables, merged ranges and freeze panes. A second inspection command shows the values and formulas inside a bounded A1 range. A typed plan supplies a sheet, an address, the number or formula expected in the original cell, and a new number or formula. The editor reopens the output, checks unrelated contents and objects, and refuses to publish a candidate if it sees a collateral change or an Excel error. The plan precondition catches a request applied to the wrong workbook version or cell. It cannot tell whether the user meant the changed cell. That question belongs to the independent scorer.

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

#### XLS-001 Â· Update the source quantity

The inventory planner opens a **retail stock** workbook. The target record is `FX-001-0002`, has period 2, uses site code `C-02` and is marked Posted. Its starting on hand is 21. The reference value for this code is 42. The editable cell is `Source Ledger!F7` and the expected change is `23`.

The recorded target-row result moves from 21.00 to 19.00. The comparable period total moves from 109.00 to 107.00. Across all periods, the total moves from 252.00 to 250.00 and headroom from -20.00 to -18.00. The affected row moves because the store has more on hand. The count of posted records is unchanged because this is the same posted record.

#### XLS-002 Â· Change one reference rate

The clinic scheduler opens a **hospital operations** workbook. The target record is `FX-002-0062`, has period 1, uses site code `C-02` and is marked Posted. Its starting visits is 11. The reference value for this code is 23. The editable cell is `Site Controls!C7` and the expected change is `26`.

The recorded target-row result moves from 253.00 to 286.00. The comparable period total moves from 16,088.00 to 16,685.00. Across all periods, the total moves from 54,667.00 to 56,881.00 and headroom from -4,373.00 to -6,587.00. The changed rate affects other posted records with the same key. The whole workbook check tests those effects through the period totals.

#### XLS-003 Â· Change the review limit

The production supervisor opens a **industrial quality** workbook. The target record is `FX-003-0002`, has period 1, uses site code `S-03` and is marked Posted. Its starting units built is 105. The reference value for this code is 8. The editable cell is `Reference Map!F6` and the expected change is `1001`.

The recorded target-row result moves from 8.40 to 8.40. The comparable period total moves from 355.04 to 355.04. Across all periods, the total moves from 1,072.00 to 1,072.00 and headroom from -86.00 to -71.00. The rule changes headroom. Total activity and the affected record keep the same values because the review limit is a reporting control.

#### XLS-004 Â· Repair a wrong formula

The dispatch planner opens a **freight planning** workbook. The target record is `FX-004-0034`, has period 1, uses site code `S-03` and is marked Posted. Its starting pallets booked is 20. The reference value for this code is 41. The editable cell is `Detail Calc!I9` and the expected change is `=IF(G9="Posted",IF(H9<0,MAX(0,F9-E9),H9),0)`.

The recorded target-row result moves from -1.00 to 21.00. The comparable period total moves from 199.00 to 221.00. Across all periods, the total moves from 597.00 to 619.00 and headroom from -28.00 to -50.00. A formula already exists and gives an incorrect contribution. Replacing it with a constant can match today's total. A later override must change the value again.

#### XLS-005 Â· Fill the missing formula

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

The five typed edit examples used a known correct plan, one for each operation. They exercise workbook inspection, the precondition, the edit and the saved-file checks. The hardcoded formula produced the expected value before the probe. It failed when a new override changed the expected answer. The chart-removal case had the requested cell change and failed the preservation check. The invalid file could not be read. In a later comparison, these would count separately as wrong and unreadable submissions.

### A failure found while building the checker

The smoke run revealed that the chosen workbook engine could treat a numeric zero as empty in the override comparison. This changed totals even on rows outside the requested edit. The Python oracle kept the raw blank and numeric zero distinct, so the discrepancy appeared before the fixtures were accepted.

The revised workbook first counts numbers in the override input. That count is one for a numeric zero. A blank sets the calculation helper to a negative marker, which is outside the permitted range for manual override values. The amount formula can then test the marker with an ordinary numeric comparison. The check modifies the raw source only and verifies the entire path to the review. The database of source files did not establish this behavior. It came from testing the generated workbooks.

## 5. What the study can support

The source workbook distribution describes this acquisition mix. Forum and business cases share project families, and many publisher links come from a few accessible catalogs. Sector classification comes from provenance and is unavailable for most forum workbooks. Most of the original sources were published before the planned model comparison. They inform what to generate, while the evaluation cases use newly modeled records.

Each workbook starts from a ledger, a lookup and period aggregation. The same structure supports ten plausible contexts, but many professional workbooks use a different shape. Financial statements forward-linked across years, inventory rollforwards, scheduling matrices, audited rate models and multi-file inputs deserve separate generation templates. Published reports contribute structure evidence but do not show how often business users edit them.

Every task in this first set has a single intended edit cell. The comparison can measure whether a tool finds it, applies the requested change and preserves downstream behavior. It cannot establish accuracy on bulk formatting, table expansion, sorting with tied keys, chart creation, pivot refresh, or calculated-sheet insertion. Those tasks would need verifiable object or range contracts of their own.

The extractor recognizes formula tokens and package parts. Macro presence says a VBA project exists. It tells us nothing about what a procedure does. Chart presence counts a package object, without measuring where it is placed. Source scanning did not execute workbook code, query external connections or refresh PivotTables. The generator uses an Excel-compatible workbook engine and independently checks saved values. Microsoft Excel recalculation and visual fidelity remain to be measured on a machine with Excel.

### Measuring a paired comparison

For each case, give both arms the same instruction and read access to the same input workbook. Hold the model version and overall budget fixed. Start each run in a fresh workspace so the direct arm cannot see the structured plan or the other arm's file. The structured editor's precondition and error messages can inform another attempt within the same limit. In both arms the final submission is a saved XLSX file.

Report the share of all submitted tasks that pass all checks, the count of readable but wrong workbooks and the count of unreadable submissions. Count a timeout or missing file as unreadable. Also show the pass rate among readable workbooks. Compare the two arms by case: count how many pass in both, pass with only one and pass in neither. A difference of five percentage points across 100 paired cases is five additional successes after subtracting the cases where the other arm wins. Show variation by operation and tab band, and use the workflow as a grouping unit when estimating uncertainty. The workflows share formula patterns, so an interval based on 100 fully independent templates would be too confident.

The development fixtures are useful for testing the mechanics of an editor and scorer. A paired model run should use a new seed, keep the expected results and probes out of the model-visible folder, and include complexity bands and task types with enough cases to interpret paired disagreements. Any more expansive native Excel coverage should be measured by feature, because a package can preserve a filter while losing a pivot cache.

## 6. How to reproduce the study

Run the [notebook](55_complex_excel_harness.ipynb) in this directory to recreate the figures and profile tables from the frozen source manifest and verification receipts. The notebook uses the local data files and makes no network requests. Python requirements are in [requirements.txt](requirements.txt).

The source collector downloads the public workbooks into memory and saves the profile records. Archived sources are pinned to a release. Direct publisher URLs can change, so compare their new checksums against the manifest before treating a refresh as the same study.

```powershell
python collect.py --target 1200
```

The generator uses Node.js and the workspace-bundled `@oai/artifact-tool` package. Make that package resolvable from this directory by linking the bundled `node_modules` directory. The saved inputs and answers are in separate subdirectories of the output directory. On this Windows workspace, the link was a junction to
`$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules`.
The Node.js version was 22.17.0 and the spreadsheet engine package version was 2.8.129. The seed and profile sampling are fixed by default. The artifact exporter can set ZIP metadata on export, so compare the verification results and workbook content for reproduction.

```powershell
python generate.py --count 100 --out outputs/full
python generate.py --out outputs/full --case 1 --candidate outputs/full/answers/XLS-001.xlsx
python check_editor.py --out outputs/full
python -m nbconvert --to notebook --execute --inplace 55_complex_excel_harness.ipynb
```

To inspect a workbook before editing, run:

```powershell
python edit_workbook.py inspect outputs/full/inputs/XLS-001.xlsx
```

A bounded inspection takes `--sheet "Activity Log" --range B5:I12` with the actual sheet and cell addresses from the workbook. A plan JSON object has `sheet`, `address`, `kind` (`number` or `formula`), `before` (the current value, formula text or null) and `after`. Run `python edit_workbook.py apply INPUT PLAN OUTPUT` with an unused output path. The editor needs the instruction, workbook and plan. It does not read the expected output or verification receipts.

The saved [source manifest](data/source_manifest.jsonl), [collection receipt](data/collection_receipt.json), [editing instructions](data/edit_tasks.json), [verification results](data/synthetic_verification.json) and [scorer controls](data/scorer_controls.json) give the item-level evidence. [Protocol and run history](data/PROTOCOL.md)

## 7. Future work and further reading

### Future work

- Use two fast models on a new 100-case seed, each with direct workbook access and the same comparison harness. Record paired whole-workbook pass, wrong and unreadable outcomes, runtime and spend. Use the current operation mix as a starting point and report repair and fill errors separately from input updates.
- Add multi-cell tasks such as extending a table, sorting a ledger, adding a monthly report tab and fixing a key mapping. Measure how often the model edits the correct region and preserves formulas, totals and objects outside it. These tasks test how far the current one-cell preservation rules generalize.
- Add native PivotTable, dynamic array, external link and query cases with a controlled MS Excel engine. Measure object preservation and recalculation separately. Those feature markers appear in the public data and lie beyond the current generated calculations.
- Compare the same files in the workbook tool, Excel and LibreOffice. Tie the comparison to the zero-override finding by using blanks, zeros, boundaries and format-sensitive values as engine probes. Record a disagreement even when a workbook passes the current oracle in its own build environment.

### Further reading

Links checked December 2, 2026.

- [SpreadsheetBench: Towards Challenging Real World Spreadsheet Manipulation](https://arxiv.org/abs/2406.14991) (Ma et al., 2024). The original study shows how multiple workbook variants can test whether a proposed edit applies across examples.
- [FUSE: A Reproducible, Extendable, Internet-scale Corpus of Spreadsheets](https://static.barik.net/fuse/index.html) (Barik et al., 2015). The release preserves historical URLs and analysis records and is a possible source for a less benchmark-centered distribution.
- [Sheetpedia: A 300K-Spreadsheet Corpus for Spreadsheet Intelligence and LLM Fine-Tuning](https://papers.nips.cc/paper_files/paper/2025/hash/90b44265b8eceea76a3d1837d1fb9f48-Abstract-Datasets_and_Benchmarks_Track.html) (Tian et al., 2025). The study describes deduplication and measures formula patterns across public spreadsheet sources.
- [Overview of formulas in Excel](https://support.microsoft.com/en-us/excel/get-started/overview-of-formulas-in-excel) (Microsoft, accessed 2026). The documentation explains why references to another workbook and references to another sheet need different checks.
- [Using structured references with Excel tables](https://support.microsoft.com/en-gb/excel/using-structured-references-with-excel-tables) (Microsoft, accessed 2026). A table-backed formula can remain correct after the input range expands or after a column is renamed.
