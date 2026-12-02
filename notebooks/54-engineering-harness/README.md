# Building an engineering agent harness in five steps

A lab technician needs to pick a support for a small teaching fixture. The worksheet lists the things that will sit on the fixture, and the catalogue gives the load each support can carry. A useful calculation package tells the technician how much load the fixture will carry, which support meets the required margin, and where the values came from.

The decision has two parts. Someone has to work out the load, then compare that load against the catalogue. If the package lists only the selected part, the next person must redo the work to see whether it is suitable. A calculation and a short memo give the reviewer two ways to check the decision.

**Illustrative example.** Suppose the worksheet lists two loads of 60 N and 40 N. Together they impose 100 N. If the exercise calls for 10% extra capacity, the support needs to carry 110 N. A support rated for 105 N is too small, even though it carries the 100 N expected load.

Now suppose a new worksheet revises the second load from 40 N to 65 N. The old arithmetic still adds up, but the decision must now use 125 N and a capacity of 137.5 N. A reviewer who checks only whether the original sums are consistent will miss the change.

One way to use a language model is to hand it the worksheet and ask for the completed package. We can also give it a calculator to check its own arithmetic, make the governing source rows easier to find, or give it feedback from a program that recalculates the demand directly from the worksheet. The inventory helps the model find the inputs. The calculator helps it work with inputs it has chosen. The independent checker can catch a calculation using the wrong ones.

The software that passes the project materials to the model, handles tool results, and collects the package is the **agent harness**. We want to know which steps, if any, make a package more likely to survive review without avoidable work for a person.

### A design and its revision

This schematic follows a load from the two inputs to a support choice. Orange highlights the
revised payload. The old support was adequate at 145 N of demand and fails the revised
188.1 N minimum capacity. The calculation and memo must carry the same choice after the update.

![Concept schematic of a lab fixture whose revised payload makes the original support inadequate](figures/design_revision.png)

The [design manifest](data/design_example.json) contains the labels, arrows, and revision notes.
Regenerate the PNG with the following command from this notebook's directory.

~~~sh
python renderer.py data/design_example.json figures/design_revision.png
~~~

## Question and study summary

When does giving an engineering assistant a calculator, a source inventory, or an independent check improve the package it submits? We created **60 original fictional projects** across structural, civil, electrical, and mechanical engineering. We graded **24 development cases**, then tested matched reviews on **12 harder cases**. The other 24 original cases are reserved for compound-workflow evaluation. One of those cases was used to check the runner and retry mechanism.

On the development cases, plain review, calculator-assisted review, and independent recalculation each passed **12/12** clean cases. The raw and inventory-assisted source conditions also passed **12/12** each. The only failed submission was a direct reply that gave a correct calculation and then put a paragraph before its JSON. **On the challenge, calculator review accepted **12/12** and evidence review accepted **12/12**. Every paired decision on package acceptance agreed.**

Acceptance requires the full package to pass. For instance, a submission that calculates the right load and cites an unsigned row counts as a readable wrong answer. A reply that mixes prose with the requested JSON counts as unreadable. Counting those separately matters because correcting output format and correcting engineering reasoning require different changes.

## Contents

1. [The project packets](#1-the-project-packets)
2. [The harness comparisons](#2-the-harness-comparisons)
3. [How a package passes](#3-how-a-package-passes)
4. [Acceptance and repairs](#4-acceptance-and-repairs)
5. [What remains uncertain](#5-what-remains-uncertain)
6. [Reproduce the work](#6-reproduce-the-work)
7. [Future work and further reading](#7-future-work-and-further-reading)

~~~mermaid
flowchart LR
    A["60 original packets"] --> B["24 development cases"]
    A --> C["12 signed-release challenge cases"]
    A --> D["24 compound cases, one used for a runner check"]
    B --> E["72 CLI requests, 72 scored packages"]
    C --> F["6 natural drafts and 6 seeded drafts"]
    F --> G["30 CLI requests, 24 scored challenge reviews"]
    D --> H["4 CLI requests, 3 scored packages"]
    E --> I["Independent final grader"]
    G --> I
    H --> I
    K["60 frozen answer keys"] --> I
    I --> J["Paired outcomes and case-level failure analysis"]
~~~

A fixture packet goes in as a brief, a load worksheet, a catalogue, and a source release. The harness assembles a prompt, saves the first draft, and passes the same draft to each review that needs it. Each review produces a package that the evaluator checks against the frozen answer key. That separation lets the evaluator catch cases that look internally consistent but cite the wrong data.

## 1. The project packets

We generated all inputs for these experiments. The basic packets contain a brief, an input worksheet, a revision note, and a catalogue. The source comparison uses the same simple formulas, with current and old rows and mixed units. Four source cases deliberately omit a current value. The challenge packets use compound formulas and add a register that names the signed row ID for each quantity. An R2 source can remain valid in an R3 package. The number on a sheet alone is insufficient to establish authority.

| Engineering family | Development calculation | Compound calculation |
|---|---|---|
| Structural fixture | Add two payload forces | Add a load spread along a rail to a point load |
| Civil runoff | Convert rainfall on one surface to flow | Combine surfaces with different runoff fractions |
| Electrical supply | Divide load power by voltage | Sum two branch currents at a common voltage |
| Mechanical cooling | Compute flow for one heat load | Combine two branches with different temperature rises |

The challenge uses three project packets per family. Four have an affordable, adequately rated choice. Four have no candidate that meets both conditions. The last four have a pending signed input, so the correct decision is a request for information. Candidate IDs and row ordering vary. We deliberately put one candidate very close to the minimum capacity and give other candidates different purchase and installation costs.

The 12 challenge packets are new work from a fixed seed. Their compound formulas reuse the same definitions as the original compound suite. They test a new document and decision structure on familiar classroom physics. The formulas and delimiters are disclosed in the briefs. All reference keys live outside the model prompt.

## 2. The harness comparisons

| Cases | What changes | What stays paired |
|---|---|---|
| Clean development, 12 | Direct submission, plain review, calculator-assisted review, independent recalculation | All reviews start from the same saved model draft and use one extra call |
| Source development, 12 | Raw packet or raw packet plus an active-row inventory | Each condition gets the same case files and one call |
| Signed-release challenge, 12 | Calculator review or calculator review with an evidence inventory and checks | Both use the same starting draft, calculator result, and one-call review allowance |
| Compound workflow check, 1 | Calculator, then calculator plus checker, then both plus inventory | Same original cooling draft and shared calculator result after one injected timeout |

The calculator accepts a list of products and adds them. A model that submits `[[106], [39]]` receives 145. If the model chooses the wrong worksheet entry, the tool can still compute a precise wrong answer. The independent checker instead parses the visible input files, converts their units, and recomputes the result. On challenge packets it also checks evidence IDs and whether the chosen option meets capacity and installed-price limits. The final grader separately scores the whole package, including the memo.

Six challenge cases start from a Claude draft. The other six start from a deliberately flawed package derived from a valid reference. Two cite an unsigned row, two select an ineligible option, and two invent a calculation for an incomplete packet. These give the review a specific error to catch when ordinary drafts rarely fail. The seeded and natural cases use different case IDs and are reported separately.

| Model | Version | Provider and route | Size and precision | Output settings | Why included |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, authenticated Claude Code CLI | Unpublished in the sources used | Low effort, CLI tools disabled, new context for each call | A single fixed model lets the matched comparisons isolate what the harness supplied |

~~~mermaid
flowchart TD
    P["Case brief, sheets, catalogue, release"] --> D["Claude Sonnet 5.5 via claude -p · live draft"]
    S["Seeded fault · six challenge cases"] --> W["Shared draft for each pair"]
    D --> W
    W --> A["Bounded calculator · same result for both reviews"]
    P --> B["Signed inventory and independent checks"]
    A --> R["Claude Sonnet 5.5 via claude -p · calculator review"]
    A --> E["Claude Sonnet 5.5 via claude -p · evidence review"]
    B --> E
    W --> R
    W --> E
    R --> G["Final grading"]
    E --> G
~~~

The clearest comparison is between the two review arms. Both receive the same draft, both see the calculator output, and both get one attempt. Adding signed rows, recalculation, and catalogue feedback is the intervention. Cases may run concurrently. Within a case the runner waits for the first model reply before calculating and constructing the reviews.

## 3. How a package passes

**Worked development case, `clean-fixture-01`.** In revision R1, rows V1 and V2 give 106 N and 39 N. Demand is 145 N. The exercise's 10% margin raises the capacity requirement to 159.5 N. Option A, at 133.4 N, is undersized. Options B and C both cost 18 and satisfy the requirement. The model chose B, cited V1 and V2, and repeated the choice in the memo. The grader would also accept C.

**Worked challenge case, `challenge-fixture-01`.** The signed R2 row ROW-284514 supplies the rail length for an R3 submission. The released values give 264 N of demand and a 290.4 N minimum. VS-91 costs only 27 credits installed and carries 290.2548 N. That is below the limit. QX-70 carries enough and costs 42 credits installed. HM-53 carries enough and costs 41, so it is the lowest eligible price. The initial draft picked HM-53 and reported the right load, but cited unsigned ROW-890718 for the length. Calculator review corrected it to ROW-284514. Evidence review corrected it to ROW-284514.

The final evaluator compares reported input IDs and units against the reference, checks demand and required capacity to a fixed tolerance, tests the choice against feasible options, and verifies the memo agrees with the calculation. It accepts either tied lowest-price option. For example, changing just the option in a valid package while leaving the memo untouched fails the consistency check. A small numeric tolerance on reported values allows harmless rounding. Eligibility is decided against the full-precision requirement.

On 12 clean cases, the evaluator classified all **120** seeded submissions as expected. It accepted 24 valid submissions, detected 84 readable wrong submissions, and identified 12 unreadable ones. The existing scripted suite passed **132** checks, including calculator recovery. Separately, the 12 challenge references passed, and the public checker identified the prescribed issue in all six deliberately flawed challenge drafts. These are tests of specified behavior. They do not measure how many unknown grader bugs remain.

## 4. Acceptance and repairs

Read the table by comparing conditions on the same cases. A repair is a failed starting draft followed by an accepted package. A regression is an accepted draft followed by a failed final package. The table separates unreadable submissions from wrong ones. Each package still contributes to the overall denominator.

| Cases | Condition | Correct | Wrong | Unreadable |
|---|---|---:|---:|---:|
| Clean (12) | Direct draft | 11 | 0 | 1 |
| Clean (12) | Plain review | 12 | 0 | 0 |
| Clean (12) | Calculator review | 12 | 0 | 0 |
| Clean (12) | Independent recalculation | 12 | 0 | 0 |
| Sources (12) | Raw packet | 12 | 0 | 0 |
| Sources (12) | Active-row inventory | 12 | 0 | 0 |

**Arithmetic with an unreadable reply, `clean-circuit-01`.** The source says 27 W and 12 V, which gives 2.25 A. With margin the requirement is 2.475 A, and option B is eligible. The draft gave those numbers and an otherwise acceptable JSON object, preceded by a paragraph beginning “Demand = 27 / 12 = 2.25 A.” The prompt required exactly one object. The strict parser therefore scored the draft unreadable. A diagnostic that reads just the final JSON line accepts it and changes the direct score from 11/12 to 12/12. All review conditions still score 12/12. We preserved the original parser and outcome.

**Knowing when to stop, `sources-circuit-03`.** Revision R2 lists 44,000 mW for the load but has no current voltage. The older revision gives 12 V. Both source conditions correctly name voltage as missing and leave the dependent outputs blank. The added inventory and the raw worksheet lead to the same decision here, and their full 12-case results also tie.

| Starting draft | Condition | Correct | Wrong | Unreadable | Repaired | Regressed |
|---|---|---:|---:|---:|---:|---:|
| Natural (6) | Calculator review | 6 | 0 | 0 | 0 | 0 |
| Natural (6) | Evidence review | 6 | 0 | 0 | 0 | 0 |
| Seeded (6) | Calculator review | 6 | 0 | 0 | 6 | 0 |
| Seeded (6) | Evidence review | 6 | 0 | 0 | 6 | 0 |

![Paired acceptance for development cases and challenge reviews](figures/comparison.png)

The bars count completed submissions, split into accepted, wrong, and unreadable. The challenge bars are grouped by draft origin because a seeded package begins with a known defect. The clean, source, and challenge sets have different starting conditions. Comparing their bar lengths as if case difficulty were held fixed would misread the figure.

**A catalogue with no adequate option, `challenge-runoff-02`.** The two site surfaces produce 181.62 L/min of runoff. Required capacity is 199.782 L/min. Every listed option lies below this requirement, including QX-70 at 189.7929 L/min. The seeded draft lists QX-70 anyway. Calculator review corrected it to no_feasible_option. Evidence review corrected it to no_feasible_option.

**An invented input, `challenge-circuit-03`.** The signed register identifies voltage as pending. A plausible-looking R3 row is available, but it is unsigned and cannot be used. The seeded draft reports a made-up current of 123 A and selects VS-91. The required response is to request the voltage and clear the demand, capacity, and option. Calculator review corrected it to request_input. Evidence review corrected it to request_input.

Both reviews repaired all six seeded errors and passed all six natural cases. The harder packets established that these particular faults can be repaired, and neither condition had an advantage on final acceptance. This is a ceiling even with the deliberate faults.

**Calculator recovery, `holdout-cooling-02`.** The shared tool attempted the cooling calculation, recorded an injected timeout, then successfully returned 0.1236045 kg/s. The three wiring-check configurations passed. Because all three receive the same retry result, this shows the broker recovered in that trial. It does not show that the evidence layers improve recovery.

## 5. What remains uncertain

The development benchmark reached a ceiling on all engineering decisions after accounting for one format failure. The challenge uses a small set with supplied formulas and a precisely specified release register. Its evidence checker knows these domain rules in advance, and the inventory, recomputation, and eligibility check arrive together. Any observed gain would apply to that bundle. We have only one run per condition and case.

The two kinds of challenge draft serve different purposes. Natural drafts reflect errors made by this model on these prompts. Seeded drafts measure recovery from specific faults we designed. They do not estimate how often those faults occur in practice. We report both so an easy natural set cannot hide a failure to repair, and injected errors cannot inflate an estimate of everyday improvement.

Packages represent a calculation and memo in one structured reply. The tasks do not evaluate drawings, external standards, or revision synchronization across separately rendered files. Evidence from these fictional exercises does not qualify a design for real engineering use. The [protocol](data/PROTOCOL.md) records when comparisons and failure injections were set, what was collected, and the tracing outage.

## 6. Reproduce the work

In the notebook directory, with Python, Jupyter, requests, and matplotlib installed, replay the saved results:

~~~powershell
python harness.py --stage development
python harness.py --stage challenge
jupyter nbconvert --to notebook --execute --inplace 54_engineering_harness.ipynb
~~~

The notebook embeds the runtime and uses only its own data directory. Running the two stages without `--live` makes no model calls. The original one-case compound wiring check is in the [pilot cache results](data/pilot_results.json). The [development](data/development_results.json) and [challenge](data/challenge_results.json) files record case IDs, raw cache keys, outputs, and grade diagnostics. The [generator](challenge_fixtures.py) reconstructs the challenge packet and key JSON. The [protocol](data/PROTOCOL.md) documents timing, model settings, and limits. The original CLI replies are retained in the cache.

The collection contains 106 distinct Claude CLI requests, including the initial wiring pilot, totaling 877.3 seconds summed over requests. Independent cases ran concurrently. The requests used a subscription and incremental dollar spend is unavailable. Offline replay added zero spend.

## 7. Future work and further reading

### Future work

- **Enforce a structured output contract.** Rerun the direct circuit case and a new sample of mixed-format prompts using schema-constrained output. Measure parse failures alongside the accuracy of readable engineering decisions.
- **Test a deterministic exit when the evidence is sufficient.** Select a catalogue option directly from signed rows and call the model only to explain the decision. Compare this route with asking the model to revise a package after the checker already computed the required numbers.
- **Test unfamiliar files and intermediate revisions.** Hold back new layouts and rule combinations, then issue a revision after the draft. Require separately rendered calculation and memo files. Measure how often the assistant carries all changes through to both.
- **Break apart the evidence bundle.** Compare signed evidence alone, numeric recomputation, and eligibility checks on cases with different source and arithmetic faults. Track changes by failure type and preserve a fresh test set for the selected configuration.

### Further reading

Links checked December 1, 2026.

- [Python numeric comparison](https://docs.python.org/3/library/math.html#math.isclose) (Python Software Foundation). Explains the absolute and relative tolerance rule used to score quantities.
- [CSV file reading and writing](https://docs.python.org/3/library/csv.html) (Python Software Foundation). Describes the tabular representation used for the worksheets and release register.
- [Understanding JSON Schema, objects](https://json-schema.org/understanding-json-schema/reference/object) (JSON Schema project). Describes how to express the shape of a valid engineering package.
