# Building an engineering agent harness in five steps

A lab technician needs to pick a support for a small teaching fixture. The worksheet lists the things that will sit on the fixture, and the catalogue gives the load each support can carry. A useful calculation package tells the technician how much load the fixture will carry, which support meets the required margin, and where the values came from.

The decision has two parts. Someone has to work out the load, then compare that load against the catalogue. If the package lists only the selected part, the next person must redo the work to see whether it is suitable. A calculation and a short memo give the reviewer two ways to check the decision.

**Illustrative example.** Suppose the worksheet lists two loads of 60 N and 40 N. Together they impose 100 N. If the exercise calls for 10% extra capacity, the support needs to carry 110 N. A support rated for 105 N is too small, even though it carries the 100 N expected load.

Now suppose a new worksheet revises the second load from 40 N to 65 N. The old arithmetic still adds up, but the decision must now use 125 N and a capacity of 137.5 N. A reviewer who checks only whether the original sums are consistent will miss the change.

One way to use a language model is to hand it the worksheet and ask for the completed package. We can also give it a calculator to check its own arithmetic, make the governing source rows easier to find, or give it feedback from a program that recalculates the demand directly from the worksheet. The inventory helps the model find the inputs. The calculator helps it work with inputs it has chosen. The independent checker can catch a calculation using the wrong ones.

The software that passes the project materials to the model, handles tool results, and collects the package is the **agent harness**. We want to know which steps, if any, make a package more likely to survive review without avoidable work for a person.

### What the harness submitted

This is the revised rail design reported by the harness. The calculation selected K-518,
and the memo withdrew the original K-636. The drawing shows the system, the chosen catalogue
specifications, the reported ratios, and whether the two saved files agree.

![Saved light-table rail design showing the new part, performance ratios, and withdrawal of the earlier selection](figures/submitted_fixture.png)

[Calculation](data/revision_runs/fixture-01/verified/calculation.json) · [Memo](data/revision_runs/fixture-01/verified/memo.json)

## Question and study summary

When does giving an engineering assistant a calculator, a source inventory, or an independent check improve the package it submits? We created **89 original fictional projects** across structural, civil, electrical, and mechanical engineering. We graded 24 development cases, 12 signed-release cases, and 12 mid-job revision cases with separately saved calculation and memo files. Nine more cases add native CAD plans. A further 24 cases are reserved for compound-workflow evaluation, with one used to check the runner and retry mechanism.

On the development cases, plain review, calculator-assisted review, and independent recalculation each passed **12/12** clean cases. The raw and inventory-assisted source conditions also passed **12/12** each. The only failed submission was a direct reply that gave a correct calculation and then put a paragraph before its JSON. **On the challenge, calculator review accepted **12/12** and evidence review accepted **12/12**. Every paired decision on package acceptance agreed.

On revised single-component cases both reviews passed **8/8**. For the harder assemblies, plain review passed **3/4** and independent verification passed **4/4**. Switching to independent verification repaired 1 paired assembly outcomes and regressed 0.**

Acceptance requires the full package to pass. For instance, a submission that calculates the right load and cites an unsigned row counts as a readable wrong answer. A reply that mixes prose with the requested JSON counts as unreadable. Counting those separately matters because correcting output format and correcting engineering reasoning require different changes.

The new CAD cases produced **6/6** in each review arm on prescribed layouts. On the graph-routing cases, plain review passed **0/3** and independent verification passed **3/3**.

On the smaller-model replay, **Haiku 5.5** passed **6/9** direct and **7/9** with solver assistance. **Haiku 4.5** passed **4/9** direct and **9/9** with assistance.

The same CAD comparison gave **GPT-6.1 Terra** 8/9 direct and 9/9 assisted and **GPT-6 Luna** 0/9 direct and 9/9 assisted.

On four new coordination packets, Terra passed 4/4 direct and 4/4 with solver-owned output and Luna passed 2/4 direct and 4/4 with solver-owned output.

On the original three-service cases, Terra passed 3/4 direct and 4/4 with the scope-bound solver. Luna passed 1/4 direct and 4/4 with the scope-bound solver.

On **five public municipal change orders without an issuer register**, Terra passed **3/5** both directly and with the evidence worksheet. Luna wrote five readable direct reports, each with the correct reported prices, and passed **0/5** on the complete review. All five Luna worksheets failed the harness's source-reference check. The comparison measures reconciliation from prepared excerpts of these packets.

## Contents

1. [The project packets](#1-the-project-packets)
2. [The harness comparisons](#2-the-harness-comparisons)
3. [How a package passes](#3-how-a-package-passes)
4. [Acceptance and repairs](#4-acceptance-and-repairs)
5. [Revising two deliverables after a change order](#5-revising-two-deliverables-after-a-change-order)
6. [How the component cases compare with Kaggle](#6-how-the-component-cases-compare-with-kaggle)
7. [CAD change orders across three deliverables](#7-cad-change-orders-across-three-deliverables)
8. [How much does the harness help smaller models?](#8-how-much-does-the-harness-help-smaller-models)
9. [Coordinating a late change across conflicting project records](#9-coordinating-a-late-change-across-conflicting-project-records)
10. [Three coupled services and a bound approval scope](#10-three-coupled-services-and-a-bound-approval-scope)
11. [Reconciling public change orders without an issuer register](#11-reconciling-public-change-orders-without-an-issuer-register)
12. [What remains uncertain](#12-what-remains-uncertain)
13. [Reproduce the work](#13-reproduce-the-work)
14. [Future work and further reading](#14-future-work-and-further-reading)

~~~mermaid
flowchart LR
    A["89 original packets"] --> B["24 development cases"]
    A --> C["12 signed-release challenge cases"]
    A --> D["24 compound cases, one used for a runner check"]
    B --> E["72 CLI requests, 72 scored packages"]
    C --> F["6 natural drafts and 6 seeded drafts"]
    F --> G["30 CLI requests, 24 scored challenge reviews"]
    D --> H["4 CLI requests, 3 scored packages"]
    E --> I["Independent final grader"]
    G --> I
    H --> I
    A --> M["12 mid-job revision cases"]
    M --> N["36 CLI requests · two files per checked package"]
    N --> I
    A --> U["9 native CAD revisions"]
    U --> V["27 original CLI requests · DXF, calculation and memo"]
    U --> Qsmall["36 smaller-model requests · 9 solver-only packages"]
    Qsmall --> I
    V --> I
    A --> CO["4 coordination cases · 16 model invocations"]
    CO --> I
    A --> SC["4 coupled routing cases · 16 model invocations"]
    SC --> I
    R["5 municipal orders · 20 paired CLI calls"] --> I
    K["Frozen answers for each graded case"] --> I
    I --> J["Paired outcomes and case-level failure analysis"]
~~~

A fixture packet goes in as a brief, a load worksheet, a catalogue, and a source release. The harness assembles a prompt, saves the first draft, and passes the same draft to each review that needs it. Each review produces a package that the evaluator checks against the frozen answer key. That separation lets the evaluator catch cases that look internally consistent but cite the wrong data.

## 1. The project packets

We generated the original project packets. The public change orders in Section 11 come from municipal records. The basic packets contain a brief, an input worksheet, a revision note, and a catalogue. The source comparison uses the same simple formulas, with current and old rows and mixed units. Four source cases deliberately omit a current value. The challenge packets use compound formulas and add a register that names the signed row ID for each quantity. An R2 source can remain valid in an R3 package. The number on a sheet alone is insufficient to establish authority.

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

## 5. Revising two deliverables after a change order

Imagine the calculation has already selected a rail, tank, or distribution board and the memo has told the team which one to use. A later change order replaces the operating conditions. Repeating the old selection in the memo can undo a correct new calculation. A useful revised package has to recompute the choice, withdraw the issued option when needed, and carry the same disposition and numbers into both delivered files.

The gpt-6.2-astra case author created eight single-component projects and four coupled assembly projects for this study. Each single-component project has eight catalogue items, two operating modes, and three checks per item and mode. The assembly projects have 100 nominal combinations of a base, a module, and a route, plus three operating modes. A base must fit the module, the module must fit the route, and their combined design must pass all three checks under all three modes. The new issue replaces both the operating schedule and the assembly compatibility list. Cases span a load fixture, drainage, low-voltage distribution, and ventilation. No competition files were used.

### What we changed between reviews

The first call sees the original brief, schedule, catalogue, and calculation rules. Claude Code gets a JSON Schema describing the two deliverables. The runner validates the structured response a second time and writes two files, `calculation.json` and `memo.json`. The next two calls see the same saved files and the same new attachments. Each writes a replacement calculation and memo to its own run directory. The plain review gets one call to work through the effective documents. The verification review gets one call with the same documents plus the deterministic solver's recomputation of the candidate disposition, ratios, and eligible set. [Claude Code structured-output documentation](https://code.claude.com/docs/en/headless#get-structured-output)

~~~mermaid
flowchart TD
    A["12 original project packets"] --> B["Claude Sonnet 5.5 via claude -p · initial structured package"]
    B --> C["Validate and write calculation.json and memo.json"]
    D["Deliver change order and new schedules"] --> R["Plain review via claude -p · revised files"]
    D --> S["Code verifier · solve from effective public files"]
    D --> V["Verification review via claude -p · revised files with findings"]
    C --> R
    C --> V
    S --> V
    R --> G["Read both stored files and grade"]
    V --> G
~~~

The final grader checks the revision, decision, option, evidence IDs, full eligible set, numerical ratios, withdrawal flag, and agreement across the two files. Allowed ratios are at or below 1.000 before rounding. Reported ratios are compared with a small tolerance. If a returned package has a bad schema, the runner records it as unreadable. A valid JSON package that chooses the wrong option or leaves an old disposition in the memo is readable and wrong. Withdrawal is measured relative to what the original model actually issued, including when it issued no option. Forty-eight controlled checks on known-good, stale, malformed and missing files verified these scoring rules.

The public-file verifier and frozen reference use the same authored equations. The model does not receive the frozen answer keys. The verification review tests the value of supplying automated engineering recomputation when the method is already known. It cannot establish that the governing formulas are correct. The model had no general shell or calculator in either review arm. [Run record](data/PROTOCOL.md)

### Acceptance and file agreement

| Pack | Stage | Correct | Readable wrong | Unreadable |
|---|---|---:|---:|---:|
| Components (8) | Initial issue | 7 | 1 | 0 |
| Components (8) | Plain review | 8 | 0 | 0 |
| Components (8) | Independent verification | 8 | 0 | 0 |
| Assemblies (4) | Initial issue | 4 | 0 | 0 |
| Assemblies (4) | Plain review | 3 | 1 | 0 |
| Assemblies (4) | Independent verification | 4 | 0 | 0 |

![Whole-package acceptance for the single-component and assembly revision reviews](figures/revision_acceptance.png)

Twenty-four revised packages are paired by case. The single-component cases reach a ceiling in both review conditions. On the assemblies, plain review accepted 3/4 and independent verification accepted 4/4. Switching to independent verification repaired 1 paired assembly outcomes and regressed 0. Across initial and revised issues, 36/36 responses passed schema validation and 36/36 readable packages agreed on the checked shared fields. File agreement measures whether the two documents say the same thing. Both can carry the same wrong engineering decision.

### Drawings from the saved output

The figure at the top of this page uses the real revised calculation, its memo, and the selected catalogue row for fixture-01. In that case K-636 passed the initial checks. The new load schedule removed it from the eligible set, and both reviews selected K-518. The renderer drew the rail system and joined K-518 to the catalogue for its 260 N seat rating and other specifications. The checks on the right are the model's reported ratios. The status at the bottom compares the actual saved files.

| Submitted system | Schematic and files |
|---|---|
| Light-table rail | [Reported loads and selected rail](figures/submitted_fixture.png) · [Calculation](data/revision_runs/fixture-01/verified/calculation.json) · [Memo](data/revision_runs/fixture-01/verified/memo.json) |
| Drainage tank | [Catchment, selected tank, and outlet](figures/submitted_drainage.png) · [Calculation](data/revision_runs/drainage-01/verified/calculation.json) · [Memo](data/revision_runs/drainage-01/verified/memo.json) |
| Instrument distribution board | [Supply, selected board, and two loads](figures/submitted_electric.png) · [Calculation](data/revision_runs/electric-01/verified/calculation.json) · [Memo](data/revision_runs/electric-01/verified/memo.json) |
| Two-bay ventilation | [Fan and cabinet layout with the required input flagged](figures/submitted_thermal.png) · [Calculation](data/revision_runs/thermal-02/verified/calculation.json) · [Memo](data/revision_runs/thermal-02/verified/memo.json) |

**A correct request at the wrong time, `thermal-02`.** The original thermal-02 schedule was complete, so the initial package should have released an option. The model instead reported pending input and left two evidence IDs blank. The actual revision then marked the second mode's bay-B heat load pending. Both final reviews correctly requested that value. Their memos withdrew no prior issued option, because the original submitted files had issued none.

**An assembly search, CASE_ASSEMBLY.** The issued calculation reported B14+M55+R77. The revised catalogue and modes leave 12 eligible combinations and the reference disposition is B95+M10+R77. The plain review submitted B95+M10+R77. The independent verification review submitted B95+M10+R77. The plain review failed calculation.eligible_options. It listed 11 eligible assemblies and omitted B95+M10+R22. The omitted assembly's governing ratios were 0.89945, 0.98622, and 0.74483, all below 1. It cost 57 credits versus 52 for the selected B95+M10+R77. Verification restored the alternative without changing the chosen design. Both reviews chose the correct revised design or disposition in all 12 cases.

![Drawing of the assembly reported by independent verification](figures/submitted_assembly.png)

The assembly drawing uses the saved independent verification result, including its reported option and metrics. [Calculation](data/revision_runs/assembly-fixture/verified/calculation.json) · [Memo](data/revision_runs/assembly-fixture/verified/memo.json). [Plain-review drawing](figures/submitted_assembly_plain.png) · [Calculation](data/revision_runs/assembly-fixture/plain/calculation.json) · [Memo](data/revision_runs/assembly-fixture/plain/memo.json).

Compare any drawing with the saved calculation and memo. The drawing is a schematic of the submitted option, with catalogue information where a selected ID resolves. It illustrates the release result and shows agreement between files. The grader separately checks correctness against the reference.

## 6. How the component cases compare with Kaggle

The closest public Physical-Engineering's Last Exam task to our revision workflow is the structural drawing correction exercise. It asks an agent to act on markups across two bid packages, update sheet indexes, and document how it resolved comments. The public low-voltage cable sizing exercise likewise balances physical constraints and cost, but works against building design inputs and produces a design basis and constraint register. The public mechanical coordination example reconstructs a data hall and routes multiple services in an IFC model. We compared these published descriptions and the competition guide. [PLE task catalogue](https://ple-bench.com/tasks)

| Dimension | This study | Kaggle PLE |
|---|---|---|
| Inputs | Five or six short initial files, followed by two or three controlled revision attachments | Project folders can contain drawings, specifications, data tables, and other professional records |
| Engineering search | Eight options, or 100 nominal assemblies in three modes with compatibility, cost, and three numerical constraints | Examples include cable sizing under several constraints and clash-free routing in a building model |
| Revision | A planned change order arrives after a saved first issue and affects a matched pair of outputs | Some public tasks explicitly require applying drawing markups, updating indexes, and documenting changes |
| Deliverables and tools | Schema-validated calculation and memo files, with schematic output rendered separately from what was submitted | Entries can use shell and local app tools and may produce drawings, models, calculations, or technical memos |
| Scope and scoring | 12 fresh original cases in this revision study, objective frozen-key scoring, one call per review | 85 total tasks, 29 public and 56 hidden, up to six hours per task, with automated checks and rubric grading depending on task |

The assembly exercises add search and constraints that the earlier one-component benchmark lacked. The public PLE examples still demand broader work that includes interpreting varied project records and standards, creating and checking CAD or IFC artifacts, and working through longer sequences. Our accuracy measures a deliberately bounded comparison and cannot be converted into a PLE score or difficulty percentile. [PLE competition guide](https://ple-bench.com/competition/guide) · [PLE benchmark paper](https://arxiv.org/abs/2610.30537)

## 7. CAD change orders across three deliverables

A route can become unusable without any equipment changing. Suppose a reserved footprint moves into an existing run and the new operating schedule raises demand. The run now has to clear the footprint and satisfy the tighter operating limit. Moving the line in a drawing alone would leave the calculations and handoff out of date. The task here is to issue the new drawing, calculations, and memo as one coordinated package.

GPT-6.2 Astra authored the fictional projects from scratch. The catalogue pack tests two simultaneous runs on 12 prescribed candidate layouts per case. Each layout has exact coordinates, two material-specific runs, and different engineering and cost responses to length and bends. A revised plan moves the second outlet, relocates the keepout, and tightens the operating limit. Each revision excludes the original winning design.

Both arms reached the ceiling on the prescribed layouts, so a second pack required route construction. Each of its three cases has a network of 20 waypoints and 31 physical edges. The two runs must be feasible individually and as a pair. The solver considers thousands of path pairs and applies keepouts, effort limits, and shared-edge capacity before comparing unrounded costs. The signed change order moves a terminal and changes the fixture footprint and effort limits.

### What each reviewer sees

The original `R1` call sees the issue, plan, worksheet, and catalogue. It produces a schema-constrained response. The harness validates it, then writes two editable route polylines and the submitted keepout geometry into an R2010 DXF with explicit drawing units. It writes the calculation to JSON and the handoff to Markdown. The model supplies every plotted vertex. The writer does not derive a drawing from the option name.

The original package is read back from disk. Both `R2` calls see those same three files and the same signed change order. Plain review works from the files alone. Independent verification receives a deterministic solve of the effective public plan and engineering rules, including the proposed geometry and numerical results. Both get one invocation at the same Claude Sonnet 5.5 setting. The reference keys are outside the prompts. The verifier and reference use the same authored engineering equations. [Writing DXF polylines](https://ezdxf.readthedocs.io/en/stable/tutorials/lwpolyline.html) · [Collection protocol](data/PROTOCOL.md)

~~~mermaid
flowchart TD
    P["Original plans, constraints and sources"] --> A["Claude Sonnet 5.5 via claude -p · initial package"]
    A --> W["Validate and save DXF, calculation and memo"]
    C["Issued change order"] --> R["Claude Sonnet 5.5 via claude -p · plain review"]
    C --> S["Deterministic solver from public files"]
    C --> V["Claude Sonnet 5.5 via claude -p · verified review"]
    S --> V
    W --> R
    W --> V
    R --> G["Read and grade all three revised files"]
    V --> G
~~~

Grade the files actually written. The DXF audit checks format and units. The scorer also checks exact tagged route sequences, active keepout rectangles, and revision and option stamps. It treats a route that still uses the old vertices as wrong even if the stamp was updated. The calculation is checked for source IDs and governing metrics. The memo must record the same measured values and design disposition, with an explicit withdrawal where needed. A package passes when all three artifacts meet the checks. Correct, stale-geometry and missing-memo controls ran for every case.

### Results and actual submitted plans

| Cases | Submission | Correct | Readable wrong | Unreadable |
|---|---|---:|---:|---:|
| Prescribed layouts (6) | Original issue | 6 | 0 | 0 |
| Prescribed layouts (6) | Plain review | 6 | 0 | 0 |
| Prescribed layouts (6) | Independent verification | 6 | 0 | 0 |
| Network routes (3) | Original issue | 2 | 1 | 0 |
| Network routes (3) | Plain review | 0 | 3 | 0 |
| Network routes (3) | Independent verification | 3 | 0 | 0 |

![Counts of revised packages by review method and outcome](figures/cad_acceptance.png)

Compare review methods within each panel. Each number is the number of complete packages in that segment.

Both methods passed all six revised prescribed layouts. On the three network revisions, the verified arm recovered 3 matched packages and regressed 0. Plain review had 2 readable packages with a route or keepout error, and verification had 0. Across the initial and revised issues, 27/27 submissions passed schema validation and were written to disk. These are small, paired comparisons, with exact-case outcomes rather than population estimates.

The left panel in each figure shows the initial drawing. The centre and right panels show the two independently submitted revised drawings. Lines and shaded keepouts come from the DXFs read back by the grader. Equal axes across the panels make a moved route or keepout visible. A missing submission leaves its panel blank.

![Submitted DXF plans for Twin dye-tracer panel](figures/submitted_cad-net-01.png)

Plain [DXF](data/cad_runs/cad-net-01/plain/drawing.dxf) · [calculation](data/cad_runs/cad-net-01/plain/calculation.json) · [memo](data/cad_runs/cad-net-01/plain/memo.md) · Verified [DXF](data/cad_runs/cad-net-01/verified/drawing.dxf) · [calculation](data/cad_runs/cad-net-01/verified/calculation.json) · [memo](data/cad_runs/cad-net-01/verified/memo.md)

![Submitted DXF plans for Two-stream landscape board](figures/submitted_cad-net-02.png)

Plain [DXF](data/cad_runs/cad-net-02/plain/drawing.dxf) · [calculation](data/cad_runs/cad-net-02/plain/calculation.json) · [memo](data/cad_runs/cad-net-02/plain/memo.md) · Verified [DXF](data/cad_runs/cad-net-02/verified/drawing.dxf) · [calculation](data/cad_runs/cad-net-02/verified/calculation.json) · [memo](data/cad_runs/cad-net-02/verified/memo.md)

![Submitted DXF plans for Dual probe display](figures/submitted_cad-net-03.png)

Plain [DXF](data/cad_runs/cad-net-03/plain/drawing.dxf) · [calculation](data/cad_runs/cad-net-03/plain/calculation.json) · [memo](data/cad_runs/cad-net-03/plain/memo.md) · Verified [DXF](data/cad_runs/cad-net-03/verified/drawing.dxf) · [calculation](data/cad_runs/cad-net-03/verified/calculation.json) · [memo](data/cad_runs/cad-net-03/verified/memo.md)

**Worked network case, `cad-net-01`.** The original reference was `A0-B0-B1-C1-C2-C3-D3-E3-E2/A2-A1-B1-C1-C0-D0-E0`. After the change order the reference is `A0-B0-C0-D0-D1-E1-E2/A2-B2-C2-C1-C0-D0-D1-E1`, with total length 50, total bends 7, first effort 136, second effort 225, shared edges 3, installed cost 619. The plain review submitted `A0-B0-B1-C1-C2-D2-E2/A2-B2-C2-D2-D1-E1` and the verification review submitted `A0-B0-C0-D0-D1-E1-E2/A2-B2-C2-C1-C0-D0-D1-E1`. The plain review missed `drawing.option`, `calculation.option`, `memo.option`, `calculation.metrics`, `memo.metrics`, `drawing.routes`.

On the cooling board, the plain submission reported 639 credits, and the reference and verified design report 619. Its shorter reported total length did not yield the cheapest combined installation. On the landscape board, both revised DXFs matched the reference. Plain review reported four bends in both files, where the actual geometry has three. The verified calculation and memo report three. The sensor-board plain route also differed from the reference, with 741 reported credits against 706 for the verified design.

### How this compares with Kaggle PLE

The native DXF and separate calculation and memo bring the exercise closer to PLE's multi-artifact work. PLE's public catalogue includes applying professional drawing markups across two bid packages and routing building services in a clash-free IFC model. Here the geometry is editable 2D centreline work in a deliberately small exercise with supplied design equations. The model receives the contents of the files and returns new geometry through a schema. The experiment covers geometry, numerical checks, and revision consistency in a controlled setting. It leaves CAD-tool interaction, 3D coordination, and professional code interpretation for a different test. All cases and outputs here are original. [PLE public task catalogue](https://ple-bench.com/tasks) · [PLE evaluation guide](https://ple-bench.com/competition/guide)

## 8. How much does the harness help smaller models?

A smaller model might be able to write a clean calculation and memo once the right route is known, while struggling to search the network itself. Giving it an independently checked plan can shift that work into code. To see what this buys, we compare the same model on the same cases with and without that assistance.

The test reused nine original cases, six with prescribed layouts and three with network routes. This time each pair received the same independently prepared correct issued drawing, calculation, and memo. Both reviewers saw the same change order and effective project files. The direct condition got one response without solver findings or engineering tools. The harness-assisted condition got one response with the deterministic checker's solution for the revised geometry and engineering metrics. Both used the same output schema, file writer, scoring rules, and CLI limits.

| Model | Fixed model identifier | Provider and route | Size and precision | Output settings | Why included |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic subscription via `claude -p` | Unpublished | Low effort CLI flag, tools disabled, common schema | Smaller current model in the same family as the prior Sonnet tests |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | Anthropic subscription via `claude -p` | Unpublished | Same CLI flag, tools disabled, common schema | Earlier small model for a second within-model comparison |

~~~mermaid
flowchart TD
    F["9 cases · fixed earlier files and updated project packet"] --> D["One Claude Code response · direct"]
    F --> C["Deterministic routing and engineering checks"]
    C --> A["One Claude Code response · harness-assisted"]
    F --> A
    C --> S["Solver-only control · templated handoff"]
    D --> W["Same schema and three artifact writers"]
    A --> W
    S --> W
    W --> G["Read drawing, calculation, and memo · grade whole package"]
~~~

For the solver-only control, the same deterministic evaluator writes the drawing, numerical calculation, and a short templated memo without calling a model. This separates design computation and packaging from what a model adds. The frozen references use the same authored equations. This control establishes how well the package can be assembled when the problem is fully specified. The scorer checks the memo's factual fields and that it has an explanation. It does not assess how useful that explanation would be to a reviewer.

### Paired outcomes

| Model | Cases | Condition | Correct | Readable wrong | Unreadable | Correct among readable | Median CLI s |
|---|---|---|---:|---:|---:|---:|---:|
| Haiku 5.5 | Prescribed (6) | Direct | 5 | 0 | 1 | 5/5 | 27.6 |
| Haiku 5.5 | Prescribed (6) | Harness | 4 | 0 | 2 | 4/4 | 25.5 |
| Haiku 5.5 | Network (3) | Direct | 1 | 0 | 2 | 1/1 | 150.0 |
| Haiku 5.5 | Network (3) | Harness | 3 | 0 | 0 | 3/3 | 127.9 |
| Haiku 5.5 | All (9) | Direct | 6 | 0 | 3 | 6/6 | 28.9 |
| Haiku 5.5 | All (9) | Harness | 7 | 0 | 2 | 7/7 | 35.1 |
| Haiku 4.5 | Prescribed (6) | Direct | 4 | 2 | 0 | 4/6 | 74.3 |
| Haiku 4.5 | Prescribed (6) | Harness | 6 | 0 | 0 | 6/6 | 76.4 |
| Haiku 4.5 | Network (3) | Direct | 0 | 1 | 2 | 0/1 | 150.0 |
| Haiku 4.5 | Network (3) | Harness | 3 | 0 | 0 | 3/3 | 21.9 |
| Haiku 4.5 | All (9) | Direct | 4 | 3 | 2 | 4/7 | 99.9 |
| Haiku 4.5 | All (9) | Harness | 9 | 0 | 0 | 9/9 | 65.1 |

![Accepted, readable wrong, and unreadable packages from the smaller-model CAD comparison](figures/small_cad_outcomes.png)

Compare the direct and assisted rows within each model and case group. A readable wrong package passed the format check and failed at least one engineering or consistency check. An unreadable package failed at the response or artifact boundary. The chart counts complete packages, and the table shows the score after excluding unreadable replies as a separate check.

Haiku 5.5 had two paired repairs and one regression. On network routes it passed 1/3 direct and 3/3 with assistance. Haiku 4.5 had 5 paired repairs and 0 regressions. On network routes it passed 0/3 direct and 3/3 with assistance. There were 7 unreadable replies (3 CLI refusals, 4 CLI timeouts). For Haiku 5.5, the two conditions tie on readable replies. For Haiku 4.5, the ordering stays the same. Durations are CLI wall times. They exclude solver time. Direct ran before assisted in each pair, so cache effects and service load can affect duration.

**Haiku 5.5, cad-net-01.** The correct revised package costs 619 credits. The direct package was unreadable. The assisted package passed every check. Assisted [DXF](data/small_cad_runs/cad-net-01/haiku55/harness/drawing.dxf) · [calculation](data/small_cad_runs/cad-net-01/haiku55/harness/calculation.json) · [memo](data/small_cad_runs/cad-net-01/haiku55/harness/memo.md).

**Haiku 4.5, cad-net-02.** Both packages reported a total route length of 44 plan units and three bends. The direct drawing chose a different pair with one shared edge and reported a cost of 637 credits. The assisted drawing matched the reference pair, which shares no edges and costs 558 credits. The companion calculation and memo passed as well. Direct [DXF](data/small_cad_runs/cad-net-02/haiku45/direct/drawing.dxf) · [calculation](data/small_cad_runs/cad-net-02/haiku45/direct/calculation.json) · Assisted [DXF](data/small_cad_runs/cad-net-02/haiku45/harness/drawing.dxf) · [calculation](data/small_cad_runs/cad-net-02/haiku45/harness/calculation.json).

**Unreadable example, cad-02.** The CLI recorded a refusal for Haiku 5.5 in the direct arm, so there was no saved package to score. [Cached invocation](data/cache/6a10bffe534d03b4b2644502de79de5776bc81e54b1df7bdcd92e46321c070cf.json)

### What the control tells us

The solver-only route passed 9/9. It generated all three required artifacts using zero model calls. For these structured cases, the model's engineering output can be checked against a package the solver already knows how to deliver. A useful next check on the model's role would need a memo or handoff whose quality is measured beyond field agreement.

This is a controlled comparison on reused original cases. The intentionally clean earlier files differ from the earlier Sonnet runs, which started from that model's own first issue. Use the within-model comparisons for the harness effect. The solved geometry and metrics supplied to the assisted model are the experimental treatment, so the result does not show how an assistant would handle a new problem without a suitable deterministic checker. [Haiku 5.5 model documentation](https://platform.claude.com/docs/en/models/haiku-5-5/overview) · [Haiku 4.5 model documentation](https://platform.claude.com/docs/en/models/haiku-4-5/overview)


### Terra and Luna under the same controls

We used GPT-6.1 Terra and GPT-6 Luna at low effort through Codex CLI 0.160.1. Their fixed IDs
are gpt-6.1-terra and gpt-6-luna. Model parameter counts and precision were unavailable.
Shell and web access were disabled. Each model received the same original issue, revised
files, schema, scoring and solver findings as in the Haiku comparison. The two CLI
implementations differ. Comparisons of harness assistance are paired within each model.

| Model | Cases | Condition | Correct | Readable wrong | Unreadable | Correct among readable |
|---|---|---|---:|---:|---:|---:|
| GPT-6.1 Terra | All | Direct | 8/9 | 1 | 0 | 8/9 |
| GPT-6.1 Terra | All | Harness | 9/9 | 0 | 0 | 9/9 |
| GPT-6.1 Terra | Prescribed | Direct | 5/6 | 1 | 0 | 5/6 |
| GPT-6.1 Terra | Prescribed | Harness | 6/6 | 0 | 0 | 6/6 |
| GPT-6.1 Terra | Network | Direct | 3/3 | 0 | 0 | 3/3 |
| GPT-6.1 Terra | Network | Harness | 3/3 | 0 | 0 | 3/3 |
| GPT-6 Luna | All | Direct | 0/9 | 9 | 0 | 0/9 |
| GPT-6 Luna | All | Harness | 9/9 | 0 | 0 | 9/9 |
| GPT-6 Luna | Prescribed | Direct | 0/6 | 6 | 0 | 0/6 |
| GPT-6 Luna | Prescribed | Harness | 6/6 | 0 | 0 | 6/6 |
| GPT-6 Luna | Network | Direct | 0/3 | 3 | 0 | 0/3 |
| GPT-6 Luna | Network | Harness | 3/3 | 0 | 0 | 3/3 |

![Accepted revised packages on the matched Terra and Luna cases](figures/codex_cad_outcomes.png)

The bars compare accepted, wrong and unreadable cases in each matched review condition.

GPT-6.1 Terra repaired 1 matched packages and regressed on 0. On the network cases it passed 3/3 direct and 3/3 assisted.

For cad-06, its direct package failed drawing.option, calculation.option, memo.option, calculation.metrics, memo.metrics, drawing.routes. The assisted package passed every check. [Direct calculation](data/small_cad_runs/cad-06/terra/direct/calculation.json)

GPT-6 Luna repaired 9 matched packages and regressed on 0. On the network cases it passed 0/3 direct and 3/3 assisted.

For cad-01, its direct package failed drawing.option, calculation.option, memo.option, calculation.metrics, memo.metrics, drawing.routes. The assisted package passed every check. [Direct calculation](data/small_cad_runs/cad-01/luna/direct/calculation.json)

All 36 replies were readable.

## 9. Coordinating a late change across conflicting project records

A drawing may be approved for measuring quantities and still be out of scope for the next release.
A transmittal can approve a survey revision while leaving older pressure or capacity criteria in
force. The agent needs to establish which records apply before it calculates the new route. Four
new original cases authored by GPT-6.2 Astra test this handoff with fictional project correspondence,
dated transmittals, competing files, and constrained route selection.

In the direct condition, Terra or Luna reads the project packet and submits the revised drawing,
calculation, and memo. In the new harness, the model submits four typed selections: the effective
release, plan, method, and catalog. The compiler resolves those recorded selections, solves the
coupled engineering problem, and writes the DXF, calculation, and factual memo. The model does
not retype computed coordinates or numerical values. A rejected selection is kept as a gate
failure and emits no package. Both conditions see the same project packet and earlier issued
files, and both get one CLI invocation at low effort. Each final package is graded against the
same frozen reference. The new contract intentionally gives the model a smaller job.

~~~mermaid
flowchart TD
    E["Earlier issue plus disputed change records"] --> D["One model call · draft all three files"]
    E --> T["One model call · choose four governing records"]
    T --> C["Gate the selected records and solve from them"]
    C --> O["Compiler writes DXF, calculation and factual memo"]
    D --> G["Grade submitted geometry, metrics, sources and memo"]
    O --> G
~~~

| Model | Condition | Correct | Readable wrong | Unreadable | Source selections correct |
|---|---|---:|---:|---:|---:|
| Terra | Direct package | 4/4 | 0 | 0 | 4/4 |
| Terra | Source intake and solver | 4/4 | 0 | 0 | 4/4 |
| Luna | Direct package | 2/4 | 2 | 0 | 3/4 |
| Luna | Source intake and solver | 4/4 | 0 | 0 | 4/4 |

![Accepted direct and solver-owned packages on coordination cases](figures/professional_cad_outcomes.png)

The bars count complete packages that passed all checks. A model can find the right files and
still emit incorrect geometry, and a correct solver cannot compensate for an incorrect source
choice. Source selection is scored separately to locate the failure.

Terra repaired 0 paired packages and regressed on 0.

Luna repaired 2 paired packages and regressed on 0.

In coord-02, Luna's direct package failed drawing.option, calculation.option, memo.option, calculation.metrics, memo.metrics, calculation.sources, drawing.routes, drawing.keepouts, memo.withdraw_previous_option. The compiler produced the correct recorded design after the model selected CI-D23.csv and CI-W23.json. [Drafted DXF](data/professional_cad_runs/coord-02/luna/solver_owned/drawing.dxf) · [Memo](data/professional_cad_runs/coord-02/luna/solver_owned/memo.md)

There were 0 unreadable invocations. The solver-owned arms selected the wrong source set on 0 cases. The four approved-input compiler controls passed.

The seeded gate audit deliberately combined the reference attachments with a draft transmittal or the
old R1 transmittal. Version v0.7.0 could compile all eight wrong-release selections because its intake
checked filenames and transmittal identity. It left approval to the model. The [gate audit](data/release_gate_v070.json)
preserves those outcomes.

These are four fictional packets with specified engineering rules. The result measures whether
splitting source interpretation from engineering computation helps on these cases. It does
not assess open-ended code interpretation or how persuasive the templated memo is.

### Approval gate replay

Version v0.7.1 now requires the current R2 transmittal to carry an explicit approval marker.
It compiled all four approved controls and blocked all four draft and all four outdated
transmittals. The sixteen cached model outcomes stayed the same.

A separate control supplied an approved transmittal with a stale plan attachment. All four of
those combinations still compiled and failed the reference source check. The approval gate
establishes the authority of the selected transmittal. Attachment scope still depends on the
record choices. [Original gate audit](data/release_gate_v070.json) · [Hardened gate audit](data/release_gate_v071.json) · [Version history](VERSIONS.md)

## 10. Three coupled services and a bound approval scope

A change can force three services to share the same corridor. Looking up the cheapest route
for each service independently misses the fact that capacity is shared. A design that works
during public operation may fail when the maintenance team runs a different mix of loads.
A retrofit can help, but the issue allows only one. A useful release therefore identifies
the approved files, finds a compatible bundle, and carries the same result into the final
drawing, calculation and memo.

Four new original exercise packets take that path. Each has a prior issue and two later document
sets, 24 waypoints, three simultaneous routes, two load modes, per-route effort limits, a keepout
and a budget. The planner enumerates bounded simple routes, combines triples, and checks every
shared segment in both modes. When exactly one active edge is over capacity, it checks the
permitted upgrade and its price. It then minimizes installed cost and breaks equal-cost ties
by the documented option string. The candidate counts are counts after the per-route filters and
before the shared filters. Every winning design used an upgrade. The right column repeats the
search with upgrades disabled. Costs are in fictional credits.

| Case | Route candidates by service | Candidate triples | Feasible bundles | Best cost | Without upgrade |
|---|---|---:|---:|---:|---:|
| integration-01 | 42 × 12 × 18 | 9,072 | 711 | 472 | 490 |
| integration-02 | 9 × 76 × 46 | 31,464 | 1,411 | 494 | 502 |
| integration-03 | 30 × 14 × 9 | 3,780 | 32 | 561 | 569 |
| integration-04 | 8 × 26 × 39 | 8,112 | 534 | 496 | 499 |

In integration-03, 30, 14 and nine individually viable paths form 3,780 candidate triples.
Only 32 meet the shared and budget constraints together. The selected design costs 561 credits.
The best design without a retrofit costs 569. The change affects topology, feasibility and
cost together, even though the inputs fit in a small project packet.

### Checking the approved attachments before compiling

Both conditions see the same issued package and revised documents, including a copy of the issuer
register. Direct review asks the model to produce the whole package. The scope-bound condition
asks for only four file selections. The runner compares the proposed names and SHA-256 content
hashes against a separately supplied issuer snapshot. It checks the project and revision, and
requires the register in the packet to match the issuer copy. Only then does it solve and write
the DXF, calculation, and memo from the approved files. The snapshot is trusted in this experiment.
The hashes detect divergence from that snapshot. They do not establish who authorized it.

~~~mermaid
flowchart TD
    P["Prior issue and revised packet · 4 cases"] --> D["Terra or Luna via codex exec · one direct package"]
    P --> I["Terra or Luna via codex exec · one typed scope selection"]
    I --> V["Check names, contents, and register against the issuer snapshot"]
    V --> S["Solve 3 routes across 2 modes · one retrofit"]
    S --> A["Write native DXF, calculation and memo"]
    D --> G["Grade native package against frozen case"]
    A --> G
~~~

The gate blocked all 20 seeded attempts: stale plan, newer draft, plan/catalog role swap,
same filename with modified bytes, and replaced packet register on each of four cases. The
issuer-only control used the trusted attachment set without a model. It passed four of four.
This measures compilation with established authority, while the matched model arms compare
how the two workflows handle the same packet. The memo grade checks factual consistency, not prose.

### What the deeper cases separated

| Model | Condition | Correct | Readable wrong | Unreadable | Source sets correct |
|---|---|---:|---:|---:|---:|
| Terra | Direct | 3/4 | 1 | 0 | 4/4 |
| Terra | Scope-bound solver | 4/4 | 0 | 0 | 4/4 |
| Luna | Direct | 1/4 | 2 | 1 | 3/4 |
| Luna | Scope-bound solver | 4/4 | 0 | 0 | 4/4 |

On the original three-service cases, Terra passed 3/4 direct and 4/4 with the scope-bound solver. Luna passed 1/4 direct and 4/4 with the scope-bound solver. There were 1 unreadable submissions.

![Actual submitted three-route DXFs at the original issue and in the two Luna conditions](figures/coupled_cad_routes.png)

The panels draw the actual DXF polylines. The three line styles mark distinct services, the
shaded rectangle is the keepout, and the panel labels report the calculation's installed cost.
A missing submission leaves the panel blank. A drawn route shows what the model proposed,
and is judged separately for feasibility and exact package correctness.

**integration-03, Sensor-lab routing mockup.** Luna's direct calculation reported 533 credits. Its three routes ended at the wrong destinations when checked against the approved worksheet. The scope-bound design cost 561 credits and reached all three required endpoints. [DXF](data/coupled_cad_runs/integration-03/luna/scope_bound/drawing.dxf) · [calculation](data/coupled_cad_runs/integration-03/luna/scope_bound/calculation.json) · [memo](data/coupled_cad_runs/integration-03/luna/scope_bound/memo.md)

Terra's direct package for integration-01 requested an optimization result and left its selection blank. Its memo identified a conflict with the old route. The solver found 711 feasible replacement bundles. Luna's direct attempt on that case timed out. Its readable-only score was 1/3, which still trails the assisted arm's 4/4.

Read the model results as paired comparisons on these four packets. The new harness benefits
from explicit issuer metadata and an exact planner tailored to the packet's supplied rules.
Unstructured approvals and production installation design require additional checks.


## 11. Reconciling public change orders without an issuer register

When conduit relocation is removed from a construction contract, a contractor may still be owed money for digging to find the conduit. The owner needs to subtract the original relocation allowance and add the work that was actually done. The schedule and the amount may live on different pages, and a signed order can still contain a line that does not add up.

The four coupled-route exercises supply an issuer register that tells the harness which files to use. These five municipal cases use the visible contents of council packets. The evidence includes forms, price detail, pay applications and engineering notes. We chose these cases for variety in signs, schedule fields and authorization. Both conditions received the same source-linked analyst excerpts, including genuinely conflicting numbers. The excerpts paraphrase prose and transcribe amounts and form states. They include record and line IDs for citation, without an issuer register. The reference is separate from both prompts. [Frozen excerpts and source page links](data/real_change_orders/cases.json) · [Reference](data/real_change_orders/reference.json)

| Public source | Reported construction change | Current time adjustment | Owner authorization visible in this packet | Terra with harness |
|---|---:|---|---|---|
| [South Gate, CO 1](https://d3n9y02raazwpg.cloudfront.net/cityofsouthgate/146701e9-e0a4-11ee-98bb-0050569183fa-fb781cb4-3ea7-4f8d-a2b7-fe20d86691d5-1711050927.pdf#page=182) | −\$23,537.02 | 0 working days | Signed | Pass |
| [Dayton, CO 1](https://d3n9y02raazwpg.cloudfront.net/cityofdaytontx/e44478cf-b18e-11ef-ab4b-005056a89546-e834d70a-af9e-449e-b45f-f22723d39591-1765321226.pdf#page=184) | +\$203,239.00 | 0 calendar days | Owner execution absent in packet | Pass |
| [Menasha, CO 1](https://cms5.revize.com/revize/cityofmenasha/Agendas%20-%20Minutes/Common%20Council/2025/Common%20Council%20Agenda%20Packet%20%284-7-25%29.pdf#page=100) | +\$3,553.75 | Blank | Owner execution absent in packet | Wrong |
| [Tracy, CO 2](https://tracymn.org/vertical/sites/%7BAE1B0950-7F8B-4099-BD0F-4D17A840FCB1%7D/uploads/JANUARY_22_2024.pdf#page=81) | −\$92,526.46 | 0 days, basis unspecified | Conditional on Rural Development | Wrong |
| [Middleton, CO 8](https://middleton.id.gov/Portals/0/City%20Council%20Agenda%202023/Agenda%20_%20Packet%203-1-2023.pdf#page=87) | +\$16,799.09 | Blank, calendar basis | Owner execution absent in packet | Pass |

A blank adjustment is left blank even when milestone dates match. A conditional authorization means the record expressly ties approval to another action. These labels describe evidence in supplied copies. A blank signature in an agenda copy leaves execution open. Menasha’s Board of Public Works recorded its vote on the change elsewhere in the packet. The scored status concerns execution signatures in the supplied excerpts. [Board minutes](https://cms5.revize.com/revize/cityofmenasha/Agendas%20-%20Minutes/Common%20Council/2025/Common%20Council%20Agenda%20Packet%20%284-7-25%29.pdf#page=21)

### A matched test of report writing and source selection

The direct model had to submit the calculation, citations, schedule and approval classification. The harness asked the same model to select source operands and classify the schedule and owner authorization. The program retrieved the actual numbers, summed debits and credits, compared values where the worksheet supplied operands, and refused to compile references it could not resolve. It preserves both the amount printed on the order and the amount derived from the detail. Choosing the relevant comparison, line and column is still part of the model's job.

~~~mermaid
flowchart LR
    P["Same excerpts from 5 municipal change orders"] --> D["Terra or Luna · codex exec<br/>1 call per case and model<br/>JSON report"]
    P --> H["Terra or Luna · codex exec<br/>1 call per case and model<br/>JSON evidence worksheet"]
    H --> C["Read cited values, reconcile in cents<br/>10 worksheets"]
    D --> G["Frozen reference grader<br/>20 submissions in 10 pairs"]
    C --> G
    C --> B["Stop if a reference cannot be resolved"]
~~~

Each arm used one call per case and model. CLI version, effort, timeout and packet bytes were matched. Neither arm could fetch additional materials. The output contracts differ because the worksheet delegates arithmetic to code. The same reference grades both compiled and direct outputs. A case passes when all graded fields agree, including amounts, schedule, authorization, evidence citations and discrepancies. The reports retain a scope note outside the score.

### Worked example and observed errors

**South Gate.** The order credits \$13,500.00 and \$17,500.00 for two cancelled streetlight relocations and adds \$4,346.07 and \$3,116.91 for the investigations. The posted extensions therefore total −\$23,537.02. The disputed Karmont row shows one unit at \$4,383.56 and an extension of \$4,346.07. The backup supports the extension, so the review keeps the reported total and flags the \$37.49 difference. The cover gives 60 original working days and the signature page gives 70. Both give zero added working days. Terra's worksheet cited operands `c1`, `d1`, `e1` and `f1` for the four extensions and compiled both discrepancies correctly. Its direct report had the same figures and included the backup alongside the requested detail record. The strict citation key counted the additional citation as a miss. [Order detail](https://d3n9y02raazwpg.cloudfront.net/cityofsouthgate/146701e9-e0a4-11ee-98bb-0050569183fa-fb781cb4-3ea7-4f8d-a2b7-fe20d86691d5-1711050927.pdf#page=183) · [Terra’s complete worksheet request and response](data/cache/70b842a4ee9d8c52f3413296fb43ff7abd7374cd224e02866ee23857e714b50c.json)

**Dayton.** The proposal changes pipe repair methods, manhole replacements and restoration across three subdivisions, offset by reductions in extra-work lines. The cost of construction rises \$203,239.00 to \$1,050,371.51. The report separates a potential \$16,000 engineering fee and the larger construction budget. Both Terra arms reconciled all extensions, read zero calendar days and recorded the blank owner signature. [Construction price and signature page](https://d3n9y02raazwpg.cloudfront.net/cityofdaytontx/e44478cf-b18e-11ef-ab4b-005056a89546-e834d70a-af9e-449e-b45f-f22723d39591-1765321226.pdf#page=189)

**Menasha.** Additional quantities and two bends lift the form price to \$96,317.75. The contractor's payment application leaves the approved-order list blank and still shows \$92,764.00 in its current-contract-price field. On the same page \$96,317.75 is work completed and the amount due. Terra's direct report captured the \$3,553.75 gap. Its worksheet used the completed-work figure for the comparison, so the compiler found a zero difference. The harness checked the arithmetic on those operands successfully. The evidence choice was wrong. [Change order and next two pay application pages](https://cms5.revize.com/revize/cityofmenasha/Agendas%20-%20Minutes/Common%20Council/2025/Common%20Council%20Agenda%20Packet%20%284-7-25%29.pdf#page=100)

**Tracy.** This close-out reconciles installed quantities, reducing the price by \$92,526.46. The order records zero days for each affected milestone. The council resolution ties its approval to Rural Development concurrence, whose signature block is empty in the attachment. All three issued reports treated the blank owner block as an absence of authorization evidence, missing the explicit condition governing the approval. [Resolution and order](https://tracymn.org/vertical/sites/%7BAE1B0950-7F8B-4099-BD0F-4D17A840FCB1%7D/uploads/JANUARY_22_2024.pdf#page=81)

**Middleton.** The form's price block and the appendix item extensions both show a \$16,799.09 increase. The form's attachment-list line shows an apparent deduction for that same figure. The stated original contract and previous orders also add to a pre-order balance \$0.50 below the printed balance. Both Terra versions kept the printed prices and surfaced both differences. The explicit time adjustment stayed blank. [Change order and Appendix A](https://middleton.id.gov/Portals/0/City%20Council%20Agenda%202023/Agenda%20_%20Packet%203-1-2023.pdf#page=87)

### Results

A blocked worksheet parsed as JSON and failed the source checks before a report could be scored. A wrong issued report parsed and had at least one graded disagreement. Each row below covers the same five city orders.

| Model | Output | Full pass | Wrong issued | Unreadable reply | Blocked worksheet | Full pass among issued |
|---|---|---:|---:|---:|---:|---:|
| GPT-6.1 Terra | Direct report | 3/5 | 2 | 0 | 0 | 3/5 |
| GPT-6.1 Terra | Harness worksheet | 3/5 | 2 | 0 | 0 | 3/5 |
| GPT-6 Luna | Direct report | 0/5 | 5 | 0 | 0 | 0/5 |
| GPT-6 Luna | Harness worksheet | 0/5 | 0 | 0 | 5 | — |

![Five public change orders per arm with counts of full passes, wrong issued reports and blocked worksheets](figures/real_change_orders.png)

Terra gained South Gate in the harness arm and lost Menasha. Both Terra arms missed Tracy's approval condition, so the worksheet made no net improvement on the frozen score. The two disagreements are different: the South Gate direct report added a relevant cost-backup citation to otherwise correct findings, while the Menasha worksheet cited the wrong price column and hid the discrepancy.

Luna's five direct reports gave all three displayed prices correctly. All five used at least one verbose citation in an ID field and several missed or introduced discrepancies. The five worksheet replies filled numeric source-reference fields with cents such as `"28048000"` in place of `"a0"` or used a leading subtraction symbol on a reported price. All passed the JSON type check. The evidence checks stopped all five before issuing reports. The report-only score for that arm is undefined. [Luna’s complete worksheet request and response](data/cache/3f55b408afe49c82c33cbb92ce5c0801044f35f974f868a1c40d1da1a96dc2cc.json)

A post-run sensitivity check drops exact citation grading and keeps every other rule. Terra direct rises to 4/5 and Luna direct to 1/5. The harness counts stay 3/5 and 0/5. This check shows which score movements came from citation rules. Five cases selected to exercise particular edge conditions, and one reply per model and arm, give limited evidence about typical municipal work. The benchmark measures document reconciliation from analyst-prepared excerpts of the displayed copies. [All results and cache keys](data/real_change_orders/results.json) · [Protocol](data/PROTOCOL.md)

## 12. What remains uncertain

The development benchmark reached a ceiling on all engineering decisions after accounting for one format failure. The challenge uses a small set with supplied formulas and a precisely specified release register. Its evidence checker knows these domain rules in advance, and the inventory, recomputation, and eligibility check arrive together. Any observed gain would apply to that bundle. We have only one run per condition and case.

The two kinds of challenge draft serve different purposes. Natural drafts reflect errors made by this model on these prompts. Seeded drafts measure recovery from specific faults we designed. They do not estimate how often those faults occur in practice. We report both so an easy natural set cannot hide a failure to repair, and injected errors cannot inflate an estimate of everyday improvement.

The mid-job test writes separate calculation and memo JSON files from one structured reply. The visible engineering drawings are derived views. The CAD study adds native DXF output. External standards, 3D coordination, and editing models directly in a CAD application remain open. Evidence from these fictional exercises does not qualify a design for real engineering use. The [protocol](data/PROTOCOL.md) records when comparisons and failure injections were set, what was collected, and the tracing outage.

## 13. Reproduce the work

In the notebook directory, with Python, Jupyter, requests, jsonschema, ezdxf, and matplotlib installed, replay the saved results:

~~~powershell
python harness.py --stage development
python harness.py --stage challenge
python revision.py
python revision.py --pack assemblies
python cad.py
python cad.py --pack network
python small_cad.py
python small_cad.py --backend openai
python professional_cad.py
python release_gate_check.py
python coupled_cad.py
python real_change_orders.py
jupyter nbconvert --to notebook --execute --inplace 54_engineering_harness.ipynb
~~~

The CAD replay uses ezdxf 1.4.5. The notebook embeds the runtime and uses only its own data directory. Running the stages without `--live` makes no model calls. The original one-case compound wiring check is in the [pilot cache results](data/pilot_results.json). The [development](data/development_results.json) and [challenge](data/challenge_results.json) files record case IDs, raw cache keys, outputs, and grade diagnostics. The [generator](challenge_fixtures.py) reconstructs the challenge packet and key JSON. The [protocol](data/PROTOCOL.md) documents timing, model settings, and limits. The original CLI replies are retained in the cache.

The earlier comparison contains 106 distinct Claude CLI requests, including the initial wiring pilot, totaling 877.3 seconds summed over requests. Independent cases ran concurrently. The requests used a subscription and incremental dollar spend is unavailable. Offline replay added zero spend. The revision comparison adds 36 distinct CLI invocations totaling 1077.6 summed CLI seconds. To regenerate a selected drawing, run the renderer from this folder.

~~~powershell
python release_renderer.py fixture-01 data/revision_runs/fixture-01/verified figures/submitted_fixture.png --previous data/revision_runs/fixture-01/initial
~~~

The [component verdicts](data/revision_results.json) and [assembly verdicts](data/assembly_results.json) link to the saved run directories and exact request caches.

The two scored CAD packs used 27 CLI invocations and 878.0 cumulative CLI seconds. The subscription CLI does not establish incremental spend. The protocol documents an excluded wiring trial and its unit correction. [Prescribed-layout results](data/cad_results.json) · [Network-routing results](data/cad_network_results.json)

The smaller-model comparison used 36 matched subscription CLI invocations, with 2543.8 cumulative CLI seconds. Replay makes zero fresh calls. [Smaller-model results](data/small_cad_results.json) · [Solver-only results](data/small_cad_solver.json)

The Codex comparison collected 36 invocations. Four access errors from the older CLI are archived as a separate preflight. [Results](data/codex_cad_chatgpt_results.json) · [Harness versions](VERSIONS.md)

The published version tags preserve the original DXF bytes. Rewriting them from cache can reorder non-geometry DXF class records across processes. Drawing vertices and issue stamps match. The new coordination comparison collected 16 subscription CLI invocations and replays its case pack from cache. Inspect the [results](data/professional_cad_results.json), [compiler controls](data/professional_cad_controls.json), and [harness version history](VERSIONS.md).

The coupled routing stage used 16 model invocations. It replays without fresh calls. [Results](data/coupled_cad_results.json) · [Scope controls](data/coupled_cad_controls.json) · [Route diagnostics](data/coupled_cad_diagnostics.json)

The public change-order comparison used 20 subscription CLI calls, totaling 258.4 summed CLI seconds. Incremental spend is unavailable from the CLI. An isolated replay using only the five cases, frozen reference and 20 caches recreated the recorded results byte for byte. [Public-packet results](data/real_change_orders/results.json) · [Versions](VERSIONS.md)

## 14. Future work and further reading

### Future work

- **Change multiple native artifacts.** Deliver a workbook, memo, and drawing, then issue a revision that changes a physical interface. Measure update propagation into sheet formulas, geometry, and written dispositions.
- **Test a deterministic exit when the evidence is sufficient.** Select a catalogue option directly from signed rows and call the model only to explain the decision. Compare this route with asking the model to revise a package after the checker already computed the required numbers.
- **Test unfamiliar files and intermediate revisions.** Hold back new layouts and rule combinations, then issue a revision after the draft. Require separately rendered calculation and memo files. Measure how often the assistant carries all changes through to both.
- **Break apart the evidence bundle.** Compare signed evidence alone, numeric recomputation, and eligibility checks on cases with different source and arithmetic faults. Track changes by failure type and preserve a fresh test set for the selected configuration.

### Further reading

Links checked December 1–2, 2026.

- [Python numeric comparison](https://docs.python.org/3/library/math.html#math.isclose) (Python Software Foundation). Explains the absolute and relative tolerance rule used to score quantities.
- [CSV file reading and writing](https://docs.python.org/3/library/csv.html) (Python Software Foundation). Describes the tabular representation used for the worksheets and release register.
- [Understanding JSON Schema, objects](https://json-schema.org/understanding-json-schema/reference/object) (JSON Schema project). Describes how to express the shape of a valid engineering package.

- [PLE: Physical-Engineering's Last Exam](https://arxiv.org/abs/2610.30537) (Han et al., 2026). Describes professional task construction, constraint checks, and rubric grading.
