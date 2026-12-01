# Building an engineering agent harness in five steps

A lab technician needs to pick a support for a small teaching fixture. The worksheet lists the things that will sit on the fixture, and the catalogue gives the load each support can carry. A useful calculation package tells the technician how much load the fixture will carry, which support meets the required margin, and where the values came from.

The decision has two parts. Someone has to work out the load, then compare that load against the catalogue. If the package lists only the selected part, the next person must redo the work to see whether it is suitable. A calculation and a short memo give the reviewer two ways to check the decision.

**Illustrative example.** Suppose the worksheet lists two loads of 60 N and 40 N. Together they impose 100 N. If the exercise calls for 10% extra capacity, the support needs to carry 110 N. A support rated for 105 N is too small, even though it carries the 100 N expected load.

Now suppose a new worksheet revises the second load from 40 N to 65 N. The old arithmetic still adds up, but the decision must now use 125 N and a capacity of 137.5 N. A reviewer who checks only whether the original sums are consistent will miss the change.

One way to use a language model is to hand it the worksheet and ask for the completed package. We can also give it a calculator to check its own arithmetic, make the governing source rows easier to find, or give it feedback from a program that recalculates the demand directly from the worksheet. The inventory helps the model find the inputs. The calculator helps it work with inputs it has chosen. The independent checker can catch a calculation using the wrong ones.

The software that passes the project materials to the model, handles tool results, and collects the package is the **agent harness**. We want to know which steps, if any, make a package more likely to survive review without avoidable work for a person.

## Question and study summary

Can we build a local harness that supports a fair comparison of calculation tools, source inventories, and independent checks? We authored **48 fictional cases**. First we checked the evaluator against known submissions. Then we ran one live case through each of the paired development comparisons and one compound case through all three integration arms.

The grader classified **120/120** seeded submissions as expected, and all **132** scripted checks passed. The live model produced **9/9** accepted packages across three cases, with zero wrong and zero unreadable results. All three integration conditions shared a successful calculator retry after an injected timeout.

A package is accepted when its mandatory fields, governing inputs, calculations, option, and matching memo all pass. For example, a readable package with eight correct fields and one stale source fails acceptance while still showing exactly which check it missed. A missing or unreadable package is counted separately. The model pilot is too small to estimate which harness works better.

## Contents

1. [The project packets](#1-the-project-packets)
2. [The five comparisons](#2-the-five-comparisons)
3. [The local grader](#3-the-local-grader)
4. [What the pilot showed](#4-what-the-pilot-showed)
5. [What remains to test](#5-what-remains-to-test)
6. [Reproduce the work](#6-reproduce-the-work)
7. [Future work and further reading](#7-future-work-and-further-reading)

```mermaid
flowchart LR
    A["48 authored case packets"] --> B["12 clean, 12 source, 24 compound"]
    B --> C["120 seeded grader submissions"]
    B --> D["3 pilot cases, 10 fresh CLI calls"]
    C --> E["Independent final grader"]
    D --> E
    E --> F["120 scripted verdicts and 9 final model verdicts"]
    K["48 frozen answer keys"] --> E
```

A clean fixture case starts with a brief, a load worksheet, a list of supports, and a revision note. The same first draft feeds three revisions. One asks for a plain self-review, one adds the model's calculator result, and one adds findings from independent recalculation. Each submitted version goes to the final grader with the key for that fixture.

## 1. The project packets

All inputs were created for the study. Each case contains a plain-text brief, a revision note, an input CSV, and a candidate-options CSV. The answer key is a separate file. The model gets only the visible files and the feedback allowed in its arm. The generator and the frozen files are available for inspection.

| Family | Development calculation | Compound calculation |
|---|---|---|
| Structural fixture | Add the two payload forces | Add a load spread along a rail to a separate point load |
| Civil runoff | Convert rainfall on one surface to flow | Combine flows from two surfaces with different runoff fractions |
| Electrical supply | Divide load power by supply voltage | Sum two branch currents at one supply voltage |
| Mechanical cooling | Find water flow for a heat load and temperature rise | Combine two independently specified cooling branches |

There are three clean and three revision cases per family, plus six compound cases per family. New revisions change the actual values, and some switch units. For example, 33,000 mW is 33 W. The brief explicitly asks for a request for information when a current input is missing. Four development revision cases and eight compound cases exercise this rule.

The compound templates use formulas with a different structure from the development templates. They were set aside from the development comparisons. The checker still knows the formulas supplied in those briefs, so this tests integration on reserved templates with known rules. After publication these cases should be treated as a regression suite. A later generalization test needs fresh private cases.

## 2. The five comparisons

| Stage | Comparison | Full run size |
|---|---|---|
| 1. Grader | Known good, alternative valid, seeded wrong, and unreadable artifacts | 120 submissions across 12 clean cases |
| 2. Arithmetic | Shared draft, matched plain review, and review with a bounded calculator result | 12 clean cases |
| 3. Sources | Raw packet against raw packet plus an active-input inventory | 12 source cases |
| 4. Verification | The same draft and matched review from Stage 2 against review with recomputed quantities | Same 12 clean cases |
| 5. Integration | Calculator only, calculator and checker, then calculator, checker and inventory | 24 compound cases and four fixed repeats |

The arithmetic tool accepts a list of products and adds them. A model that submits `[[106], [39]]` receives 145. A model that submits the wrong source values may still get a precise wrong result. The separate checker reads the original active rows, converts the units, and computes the expected demand independently of the draft. It reports discrepancies on demand, required capacity, and revision. The final grader checks additional fields and never feeds scores back to the model.

The inventory presents the rows from the revision named in the note. It does not invent a missing input. In the integration comparison, the calculator is shared across the three revisions. The runner retries once after an injected transient timeout, then records the outcome. An invalid calculator request ends the tool step with an explicit error.

| Model | Version | Provider and route | Size and precision | Output settings | Why included |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, authenticated `claude -p` CLI | Unpublished in the sources used | Low effort, CLI tools disabled, one fresh context per request | One fixed model lets the paired comparisons isolate the material the harness provides |

```mermaid
flowchart TD
    A["Public case packet"] --> D["Claude Sonnet 5.5 via claude -p · draft plus factors"]
    D --> J["Direct submission"]
    D --> T["Bounded calculator or independent checker"]
    D --> R1["Claude Sonnet 5.5 via claude -p · plain review"]
    T --> R2["Claude Sonnet 5.5 via claude -p · assisted review"]
    D --> R2
    A --> S1["Claude Sonnet 5.5 via claude -p · raw source trial"]
    A --> I["Deterministic active-row inventory"]
    I --> S2["Claude Sonnet 5.5 via claude -p · inventory trial"]
    I --> R2
    J --> G["Final grader · one outcome per arm"]
    R1 --> G
    R2 --> G
    S1 --> G
    S2 --> G
```

Review arms for a case use the same saved draft and have the same one-call revision allowance. Separate cases may run concurrently, and the runner waits for each call before constructing its dependent prompt. On the source test, each condition answers from a fresh context. The runner stores each exact prompt and raw CLI result, and the notebook shows one prompt beside its reply and score.

## 3. The local grader

**Worked case, `clean-fixture-01`.** In revision R1, rows V1 and V2 give forces of 106 N and 39 N. Demand is 145 N. Applying the exercise margin brings the required capacity to 159.5 N. Option A carries 133.4 N and fails the capacity check. Options B and C carry 165.3 N and 178.35 N respectively, both at price 18. A complete package can choose either and should cite V1 and V2. The memo must carry the same revision, decision, demand, and option.

| Seeded case from the same fixture | Expected | Verdict and consequence |
|---|---|---|
| Select C and update the memo to C | Correct | The grader accepts an equally priced feasible alternative |
| Report 116 N from the same source rows | Wrong | Demand and the memo no longer agree with the calculation package |
| Select A and update the memo to A | Wrong | The answer reads cleanly, but the support is undersized |
| Keep the calculation and mark the memo R0 | Wrong | The engineer receives a memo for a different revision |
| Supply broken JSON | Unreadable | The package cannot be checked as submitted |

The tests apply all ten mutations or controls to all 12 clean cases. The evaluator returned the expected classification for all **120 submissions**, including **24 valid submissions, 84 readable wrong ones, and 12 unreadable ones**. A separate suite passed **132 scripted checks**. It compares the checker against the independent reference, explicitly makes unsupported guesses on incomplete cases, and retries an injected calculator timeout on every compound case. These totals are coverage of specified fixtures. They do not measure the fraction of unknown grader defects.

![Bar chart of seeded submissions each classified as expected and model packages by arm](figures/pilot.png)

The first panel is a check on the evaluator. The second panel shows counts from individual pilot cases, with one observation per arm. The labels and segments identify accepted, wrong, and unreadable packages. Reuse of the same draft makes conditions paired within a case. The three cases cover different parts of the workflow, so bars across case families are not comparable estimates of accuracy.

## 4. What the pilot showed

| Case | Condition | Correct | Wrong | Unreadable | CLI seconds |
|---|---|---:|---:|---:|---:|
| clean-fixture-01 | direct | 1 | 0 | 0 | 14.2 |
| clean-fixture-01 | self review | 1 | 0 | 0 | 26.2 |
| clean-fixture-01 | calculator | 1 | 0 | 0 | 23.8 |
| clean-fixture-01 | verified | 1 | 0 | 0 | 24.8 |
| sources-circuit-03 | basic | 1 | 0 | 0 | 14.2 |
| sources-circuit-03 | inventory | 1 | 0 | 0 | 10.3 |
| holdout-cooling-02 | plain tool | 1 | 0 | 0 | 29.3 |
| holdout-cooling-02 | tool and checker | 1 | 0 | 0 | 29.7 |
| holdout-cooling-02 | combined | 1 | 0 | 0 | 25.0 |

**Choosing to stop, `sources-circuit-03`.** Revision R1 supplies both power and voltage. R2 carries only power, at 44,000 mW. The expected package cites the current power row, names voltage as missing, and leaves the demand, minimum capacity, and option empty. Reusing the 12 V from R1 would produce a plausible but unsupported result. Both pilot arms requested the missing voltage and cited only the active power row.

**Recovering a calculation, `holdout-cooling-02`.** Revision R2 supplies 1,000 W for the first branch and 1,600 W for the second. At temperature rises of 4 K and 6 K and specific heat of 4.18 kJ/(kg·K), demand is about 0.1236 kg/s, and the required capacity is about 0.1360 kg/s. The tool broker is configured to inject one timeout on this case. The broker recorded timeout then success. All three revisions selected option B and submitted a demand within tolerance. The plain tool arm recovered as well as the combined arm because both use the same retry mechanism.

The clean fixture had the same accepted decision in all four arms. The three review conditions took 23.8 to 26.2 cumulative CLI seconds, compared with 14.2 seconds for the shared draft. These times are single-run observations. They show the additional call's cost in this example while leaving speed comparisons among the review conditions unresolved. The full pilot included ten distinct requests totaling 122.1 CLI seconds, with separate cases running concurrently. All outcomes sit at a ceiling, so the pilot provides no ranking.

## 5. What remains to test

The pilot proves that the five phases can run end to end. One live fixture cannot establish the gain from calculator access or independent checks. A source case chosen because it lacks a value gives no estimate of revision-selection accuracy on complete cases. The full suite needs the predeclared paired analysis and a report of changed decisions, especially wrong-to-correct and correct-to-wrong cases.

The tasks supply all the governing formulas, and the pattern of catalogue options recurs. They omit geometry, drawings, real engineering codes, conflicting authority rules, simulation tools, and file edits across several independent deliverables. The memo is a separate structured object inside the submission. Its numbers and decision are checked, while the persuasiveness or engineering quality of its explanation is outside the score. Spending cannot be inferred from this subscription pilot. The [protocol](data/PROTOCOL.md) records case selection and which decisions were fixed before examining pilot outputs.

## 6. Reproduce the work

From this notebook's directory, with Python, Jupyter, requests, and matplotlib installed:

```powershell
python fixtures.py
python harness.py
jupyter nbconvert --to notebook --execute --inplace 54_engineering_harness.ipynb
```

The default harness command replays the frozen pilot. It makes no model calls. The notebook contains an embedded copy of the harness implementation for standalone replay. To collect the entire suite, use `python harness.py --live --full --workers 3` with an authenticated Claude CLI. That run is capped at 184 distinct requests including the pilot requests already present. Four fixed repeat cases are run separately with their own cache keys. Inspect [cases](data/cases.json), [keys](data/keys.json), [pilot results](data/pilot_results.json), [grader checks](data/grader_checks.json), [scripted checks](data/scripted_checks.json), and the [executed notebook](54_engineering_harness.ipynb).

## 7. Future work and further reading

### Future work

- **Finish the paired development comparisons.** Run all 12 clean and 12 source cases. Count changes by case before deciding which improvement to carry into a larger holdout.
- **Diversify the catalogue.** Randomize feasible options and prices independently of row labels, and add some cases with no feasible option. Test whether the option decisions reflect calculation and comparison.
- **Deliver and revise independent files.** Add a calculation sheet and a separate rendered memo. Apply a new revision halfway through an episode and measure whether the updated values appear consistently in both files.
- **Evaluate new task templates.** Author packets with unfamiliar layouts, a diagram, and an additional equation. Freeze them privately and measure how often the checker and the harness each need new logic.

### Further reading

Links checked December 1, 2026.

- [Python numeric comparison](https://docs.python.org/3/library/math.html#math.isclose) (Python Software Foundation). Explains the absolute and relative tolerance rule used for reported quantities.
- [CSV file reading and writing](https://docs.python.org/3/library/csv.html) (Python Software Foundation). Describes the row representation used for the packet's worksheets.
- [Understanding JSON Schema: objects](https://json-schema.org/understanding-json-schema/reference/object) (JSON Schema project). Shows how an artifact contract can express required fields and allowed values.
