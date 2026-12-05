# When does an agent harness improve engineering deliverables?

A lab technician needs to pick a support for a small teaching fixture. A worksheet lists the loads sitting on the fixture, and a catalogue lists the capacity and price of each support. A useful calculation package states the total load, shows which support meets the required safety margin, and cites the exact worksheet rows the numbers came from.

The job has two parts. Someone has to find the governing inputs and work out the demand, then carry that decision into every file handed to the next person. If the package states only a part number, a reviewer has to redo the work from scratch to check whether the choice is safe. Delivering both a calculation and a short handoff memo gives the reviewer two documents that must agree.

## An illustrative example

Suppose a worksheet lists two loads of 60 N and 40 N. Together they impose 100 N. If the specification requires 10% extra capacity, the support must carry at least 110 N. A support rated for 105 N fails the requirement, even though it carries the 100 N expected load.

Now add one complication. A change order arrives and raises the second load from 40 N to 65 N. The old arithmetic still adds up on paper, and the old memo still sounds consistent, but the design now requires 125 N of demand and 137.5 N of capacity. A check that only verifies the old sums will miss the change; a revision that updates the calculation without withdrawing the old part in the memo leaves conflicting instructions on the floor.

One way to use a language model on this work is to hand it the project files and ask directly for the finished package. Another way is to build software around the model, called an **agent harness**, that adds structured checks: a calculator for arithmetic, an inventory of which rows are signed and active, an independent program that solves the engineering rules from the project files, or a gate that refuses to compile a release unless the selected files match an approved list.

Each extra step changes who does what. A calculator removes arithmetic slips on numbers the model already picked. An independent solver removes combinatorial search errors when constraints and routes interact. A file-authority gate blocks stale or draft documents before a release is written. None of those steps can rescue a mistake if the model chooses the wrong source number in an unstructured document with no approval register.

## The question

When does adding a calculator, a source inventory, an independent solver, or an approval gate make an engineering assistant produce more acceptable packages, and where do those harness checks stop helping?

To test the boundary from simple worksheets up to multi-file CAD revisions and real public records, this study builds 89 original fictional engineering packets across structural, civil, electrical and mechanical work, plus 5 public municipal construction change orders. Across five language models (`Claude Sonnet 5.5`, `Claude Haiku 5.5`, `Claude Haiku 4.5`, `GPT-6.1 Terra` and `GPT-6 Luna`), paired runs compare direct or plain-review submissions against harness-assisted submissions on the exact same starting packets.

## Study summary

A submission **passes** only when the whole package is valid: every deliverable file parses cleanly, cites the governing source records, meets every engineering and budget constraint, and agrees across the drawing, calculation and memo. A reply that breaks the output schema or times out is counted as **unreadable**, separately from a **readable wrong** package that parses cleanly but misses an engineering, citation or consistency check.

- On bounded calculation packs (12 clean development cases, 12 mixed-revision source cases, 12 signed-release challenge cases, 8 single-component change orders and 6 prescribed CAD layouts), Claude Sonnet 5.5 sat at a ceiling and passed every graded review both with and without extra checks (**50/50** across those review arms; its only miss was 1 direct-draft format error on `clean-circuit-01` where prose preceded valid JSON). On the 4 harder coupled-assembly revisions, independent verification nudged Sonnet 5.5 from **3/4 to 4/4**.
- On 3 multi-route CAD network revisions requiring a native DXF drawing, calculation and memo, combinatorial search separated the harness sharply: plain/direct review failed most or all cases for four of the five models while solver assistance reached **3/3** for every model. Sonnet 5.5 rose from **0/3 to 3/3**, Haiku 5.5 from **1/3 to 3/3**, Haiku 4.5 from **0/3 to 3/3**, and GPT-6 Luna from **0/3 to 3/3** (**0/9 to 9/9** across all 9 CAD cases; GPT-6.1 Terra rose from **8/9 to 9/9**).
- On 4 coordination cases with conflicting transmittals and 4 coupled three-service routing cases, splitting source selection from solver-owned compilation lifted Luna from **2/4 to 4/4** (coordination) and **1/4 to 4/4** (three-service), and Terra from **3/4 to 4/4** (three-service). The hash-bound approval gate blocked **20/20** seeded tampered, stale or draft attachment combinations.
- On 5 real public municipal change orders with no issuer register, delegating arithmetic to a reconciliation worksheet gave no net gain: Terra passed **3/5** directly and **3/5** with the harness (gaining South Gate, losing Menasha by selecting the wrong price column, and missing Tracy's conditional approval in both arms; dropping strict citation matching leaves direct at 4/5 vs harness at 3/5). Luna passed **0/5** in both arms, writing correct headline prices directly while all 5 harness worksheets were blocked because it placed dollar amounts in source-ID fields.

In practice, an engineering harness pays off when the math or route search is hard and the governing inputs can be verified against a known schema or register. When authority and column meaning must be interpreted from messy documents without a register, the harness can stop malformed outputs from shipping, but accuracy still depends on the model choosing the right evidence. The main caveats are small case counts per pack (3 to 12 cases), single runs per condition, synthetic equations shared by the solver and reference on fictional packets, and analyst-prepared excerpts rather than full PDF parsing on the municipal orders.

### What a submitted release looks like

Below is a real revised light-table rail package produced by the harness on `fixture-01`. After the change order invalidated the earlier `K-636` rail, the revised calculation selected `K-518` and the memo withdrew `K-636`. The drawing renders the reported loads, catalogue specifications, governing ratios and cross-file agreement check directly from the saved JSON files.

![Saved light-table rail design showing the new part K-518, performance ratios, and withdrawal of K-636](figures/submitted_fixture.png)

Source artifacts: [Calculation](data/revision_runs/fixture-01/verified/calculation.json) · [Memo](data/revision_runs/fixture-01/verified/memo.json)

## Contents

1. [The test packets and how a package passes](#1-the-test-packets-and-how-a-package-passes)
2. [The models and harness designs](#2-the-models-and-harness-designs)
3. [Bounded calculations and mid-job revisions](#3-bounded-calculations-and-mid-job-revisions)
4. [Native CAD routing across five models](#4-native-cad-routing-across-five-models)
5. [Conflicting records, three-service routing and approval gates](#5-conflicting-records-three-service-routing-and-approval-gates)
6. [Public municipal change orders without an issuer register](#6-public-municipal-change-orders-without-an-issuer-register)
7. [Worked cases and error analysis](#7-worked-cases-and-error-analysis)
8. [Scope, Kaggle PLE comparison and limitations](#8-scope-kaggle-ple-comparison-and-limitations)
9. [How to reproduce](#9-how-to-reproduce)
10. [Future work and further reading](#10-future-work-and-further-reading)

```mermaid
flowchart LR
    A["89 original fictional packets<br/>+ 5 municipal change orders"] --> B["Bounded calculations<br/>24 dev + 12 challenge + 1 wiring check"]
    A --> C["Two-file change orders<br/>8 component + 4 assembly cases"]
    A --> D["Native CAD revisions<br/>6 prescribed + 3 network cases"]
    A --> E["Authority & coupled routing<br/>4 coordination + 4 three-service cases"]
    A --> F["Public change orders<br/>5 city council packets"]
    B --> G["106 Claude CLI calls"]
    C --> H["36 Claude CLI calls"]
    D --> I["99 CLI calls across 5 models<br/>+ 9 solver-only controls"]
    E --> J["32 Codex CLI calls<br/>+ 36 gate-audit controls"]
    F --> K["20 Codex CLI calls"]
    G & H & I & J & K --> L["Independent frozen-key grader<br/>whole-package pass, wrong, unreadable, blocked"]
```

A single case enters as a project brief, input tables, catalogue and release documents. The harness runs matched model arms on the exact same starting packet (and, in review stages, the exact same saved initial draft), writes the submitted files to disk, and hands those files to an independent frozen-key grader that never enters the model prompt.

## 1. The test packets and how a package passes

The benchmark spans six progressively harder problem families. All 89 fictional packets were authored specifically for this study (so no model could have seen them before training), with reference keys stored outside every prompt. The 5 municipal change orders come from public U.S. city council agenda packets chosen for variety in signs, schedule fields and authorization language.

| Pack | Cases | Engineering task | Deliverables graded | Authority and constraints |
|---|---:|---|---|---|
| Clean & source development | 24 | Single-formula load, runoff, current or cooling demand across 4 disciplines | One JSON calculation + memo object | Mixed revisions, mixed units, 4 missing-input cases |
| Signed-release challenge | 12 | Compound formulas (distributed + point load, multi-surface runoff, two-branch current/cooling) | One JSON calculation + memo object | Signed release register where an older R2 row can outrank an unsigned R3 row; 4 feasible, 4 infeasible, 4 pending-input |
| Two-file change orders | 12 | 8 single-component (8 options, 2 modes, 3 checks) and 4 coupled assemblies (100 base-module-route combinations, 3 modes) | Separate `calculation.json` and `memo.json` | Mid-job change order replaces operating schedule and compatibility list; must withdraw superseded part |
| Native CAD revisions | 9 | 6 prescribed 2-route layouts (12 candidates) and 3 open 20-waypoint, 31-edge routing networks | Native R2010 `drawing.dxf`, `calculation.json`, `memo.md` | Keepout zones, effort limits, shared-edge capacity, exact coordinates and unrounded cost ranking |
| Coordination & coupled routing | 8 | 4 conflicting-record route revisions and 4 three-service, 24-waypoint, 2-mode routing packets with one permitted retrofit | Native `drawing.dxf`, `calculation.json`, `memo.md` | Draft vs approved transmittals; SHA-256 issuer register snapshot on the 4 three-service cases |
| Public municipal change orders | 5 | Reconcile contract price changes, unit extensions, schedule days and owner execution | Structured reconciliation report (cents, days, citations, discrepancies) | No issuer register; analyst-prepared excerpts from real city council PDFs with genuine clerical conflicts |

### How a package is scored

Every synthetic pack uses an independent deterministic grader checked against controlled seeded suites (120 seeded submissions plus 132 scripted checks on development cases, 48 controls on two-file revisions, stale-geometry and missing-memo controls on every CAD case, and 36 seeded tampered/stale gate controls across coordination and three-service packs).

**Whole-package acceptance** requires every graded field and file to pass: governing source IDs, engineering quantities (within tight numerical tolerance, with eligibility checked at full precision), optimal feasible choice (allowing tied minimum-cost options), exact DXF units and polyline coordinates where applicable, explicit withdrawal of any superseded issue, and agreement between the drawing, calculation and memo.

**Unreadable replies** are timeouts, refusals, or broken/extra text outside the required schema. They are counted apart from **readable wrong** packages (valid files with an engineering, citation or consistency error) and **blocked worksheets** (valid JSON that an approval or source-reference gate intentionally refused to compile).

**End-to-end worked case, `challenge-fixture-01`.** In this structural challenge packet, signed R2 row `ROW-284514` governs rail length for an R3 package, yielding 264 N of demand and a 290.4 N minimum capacity. Candidate `VS-91` costs 27 credits installed but carries only 290.2548 N, failing the full-precision limit. `QX-70` carries enough at 42 credits, while `HM-53` carries enough at 41 credits and is the cheapest eligible option. The initial draft picked `HM-53` with the right load, but cited unsigned `ROW-890718`. Both calculator review and evidence review corrected the citation to `ROW-284514`, turning a readable wrong draft into a passing package.

## 2. The models and harness designs

All five models were called strictly through their subscription CLIs (`claude -p` or `codex exec`) with CLI tools, shell access and web access disabled, low reasoning effort, and a fresh context per call. Model comparisons are always paired within the same model and CLI so harness gains are never confounded with CLI differences.

| Model | Pinned version | Provider and route | Size and precision | Output settings | Why included |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic via `claude -p` | Unpublished | Low effort, tools off, JSON Schema | Fixed strong model for the full progression from worksheets to CAD revisions |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic via `claude -p` | Unpublished | Low effort, tools off, JSON Schema | Current smaller Anthropic model to test whether solver assistance narrows the gap |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | Anthropic via `claude -p` | Unpublished | Low effort, tools off, JSON Schema | Earlier small Anthropic model for a second within-family harness comparison |
| GPT-6.1 Terra | `gpt-6.1-terra` (Codex CLI 0.160.1) | OpenAI via `codex exec` | Unpublished | Low effort, shell/web off, JSON Schema | Strong cross-vendor model across CAD, coordination, coupled routing and public orders |
| GPT-6 Luna | `gpt-6-luna` (Codex CLI 0.160.1) | OpenAI via `codex exec` | Unpublished | Low effort, shell/web off, JSON Schema | Compact OpenAI model to measure how far solver-owned compilation lifts a weaker baseline |

### How the harness steps differ

Across the experiment, the harness moves progressively more deterministic work out of the model's prompt and into verified code:

1. Direct or plain review hands the model the project packet (and prior saved files on revisions) and asks for the finished deliverables in one call.
2. A bounded calculator gives the model a sum-of-products calculation result on the numbers it picked; if the model selected the wrong row, the calculator still returns a precise wrong answer.
3. An independent solver or checker parses the public project files, converts units, checks signed-row authority, enumerates feasible assemblies or routes, and passes the verified engineering findings to the model before it writes the deliverables.
4. Typed source intake with an approval gate and compiler reverses the contract: the model chooses only the four governing file IDs (release, plan, method, catalogue), a deterministic gate verifies approval markers and SHA-256 content hashes against the issuer snapshot, and the compiler solves the engineering problem and writes the DXF, calculation and memo directly so the model never retypes coordinates or totals.
5. An evidence worksheet (with no issuer register) asks the model to select source operand IDs and classify schedule and authorization state from real municipal excerpts; code then sums in integer cents, checks discrepancies, and blocks compilation if any cited reference cannot be resolved.

```mermaid
flowchart TD
    P["Project packet & prior release"] --> D["Direct / plain review<br/>model drafts all deliverables"]
    P --> S["Independent solver / checker<br/>computes feasible design from public files"]
    S --> V["Solver-assisted review<br/>model writes deliverables using findings"]
    P --> T["Typed source intake<br/>model selects governing record IDs only"]
    T --> G["Approval & hash gate<br/>blocks stale, draft, tampered or unresolved IDs"]
    G --> C["Deterministic compiler<br/>solves & writes DXF, calculation, memo"]
    D & V & C --> E["Frozen-key whole-package grader"]
```

## 3. Bounded calculations and mid-job revisions

The first question is whether extra harness layers improve a strong model (`Claude Sonnet 5.5`) on structured worksheets and two-file change orders. In the challenge pack, 6 cases start from natural Claude drafts and 6 start from deliberately seeded defective drafts (2 citing an unsigned row, 2 picking an ineligible option, 2 inventing a value for a pending input) so the test can still observe repairs when natural drafts rarely fail.

| Pack | Condition | Correct | Readable wrong | Unreadable | Repaired / Regressed |
|---|---|---:|---:|---:|---:|
| Clean development (12) | Direct draft | 11 | 0 | 1 | - |
| Clean development (12) | Plain review | 12 | 0 | 0 | 1 / 0 |
| Clean development (12) | Calculator review | 12 | 0 | 0 | 1 / 0 |
| Clean development (12) | Independent recalculation | 12 | 0 | 0 | 1 / 0 |
| Source development (12) | Raw packet | 12 | 0 | 0 | - |
| Source development (12) | Active-row inventory | 12 | 0 | 0 | 0 / 0 |
| Signed-release challenge, natural (6) | Calculator review | 6 | 0 | 0 | 0 / 0 |
| Signed-release challenge, natural (6) | Evidence review | 6 | 0 | 0 | 0 / 0 |
| Signed-release challenge, seeded (6) | Calculator review | 6 | 0 | 0 | 6 / 0 |
| Signed-release challenge, seeded (6) | Evidence review | 6 | 0 | 0 | 6 / 0 |
| Single-component revisions (8) | Initial issue | 7 | 1 | 0 | - |
| Single-component revisions (8) | Plain review | 8 | 0 | 0 | 1 / 0 |
| Single-component revisions (8) | Independent verification | 8 | 0 | 0 | 1 / 0 |
| Coupled-assembly revisions (4) | Initial issue | 4 | 0 | 0 | - |
| Coupled-assembly revisions (4) | Plain review | 3 | 1 | 0 | 0 / 1 |
| Coupled-assembly revisions (4) | Independent verification | 4 | 0 | 0 | 1 / 0 (vs plain) |

Compare bars within each group in the two charts below; different packs have different starting drafts, so compare arms side by side within a pack rather than across packs.

![Paired acceptance for development cases and signed-release challenge reviews](figures/comparison.png)

![Whole-package acceptance for single-component and coupled-assembly two-file revisions](figures/revision_acceptance.png)

**Ceiling finding.** Across all 48 bounded calculation and single-component revision reviews, Claude Sonnet 5.5 sat at a ceiling: **12/12** in every clean and source arm, **12/12** in both challenge arms (repairing all 6 seeded faults with calculator review alone and with evidence review), and **8/8** in both single-component revision arms. The lone direct-draft miss (`clean-circuit-01`) was a format failure rather than an engineering error, and a separate wiring check on `holdout-cooling-02` verified that the tool broker recovered from an injected timeout across all three configurations.

On the 4 coupled-assembly revisions (100 nominal combinations across 3 operating modes), 36/36 initial and revised responses passed schema validation and cross-file agreement. Both review arms selected the right winning design on all 4 assemblies, but plain review omitted 1 of 12 eligible alternatives on `assembly-fixture`, dropping its whole-package pass rate to **3/4** against **4/4** for independent verification.

![Drawing of the coupled assembly reported by independent verification on assembly-fixture](figures/submitted_assembly.png)

Verified assembly artifacts: [Calculation](data/revision_runs/assembly-fixture/verified/calculation.json) · [Memo](data/revision_runs/assembly-fixture/verified/memo.json) · [Plain-review drawing](figures/submitted_assembly_plain.png). Additional submitted two-file schematics: [Drainage tank](figures/submitted_drainage.png) · [Distribution board](figures/submitted_electric.png) · [Two-bay ventilation](figures/submitted_thermal.png).

## 4. Native CAD routing across five models

Once a change order requires updating three coupled artifacts (`drawing.dxf`, `calculation.json` and `memo.md`), the gap between plain review and solver-assisted review opens sharply. The 9 CAD cases split into 6 **prescribed layouts** (choosing from 12 pre-defined route pairs) and 3 **network routing cases** (constructing two feasible, non-conflicting polylines across a 20-waypoint, 31-edge graph under moved terminals, keepout rectangles, effort limits and shared-edge capacities).

For Sonnet 5.5, both R2 arms revised Sonnet's own R1 issue. For the four comparison models (`Haiku 5.5`, `Haiku 4.5`, `GPT-6.1 Terra` and `GPT-6 Luna`), every arm started from the same clean R1 issue so the direct-vs-assisted effect is strictly paired within each model. A **solver-only control** also compiled all 9 packages with zero model calls and passed **9/9**, confirming that the authored equations completely determine the graded fields.

| Model | Pack | Direct / plain pass | Direct wrong / unread. | Harness pass | Harness wrong / unread. | Direct vs harness (readable only) |
|---|---|---:|---:|---:|---:|---:|
| Claude Sonnet 5.5 | Prescribed (6) | 6/6 | 0 / 0 | 6/6 | 0 / 0 | 6/6 vs 6/6 |
| Claude Sonnet 5.5 | Network (3) | **0/3** | 3 / 0 | **3/3** | 0 / 0 | 0/3 vs 3/3 |
| Claude Haiku 5.5 | Prescribed (6) | 5/6 | 0 / 1 | 4/6 | 0 / 2 | 5/5 vs 4/4 |
| Claude Haiku 5.5 | Network (3) | **1/3** | 0 / 2 | **3/3** | 0 / 0 | 1/1 vs 3/3 |
| Claude Haiku 4.5 | Prescribed (6) | 4/6 | 2 / 0 | 6/6 | 0 / 0 | 4/6 vs 6/6 |
| Claude Haiku 4.5 | Network (3) | **0/3** | 1 / 2 | **3/3** | 0 / 0 | 0/1 vs 3/3 |
| GPT-6.1 Terra | Prescribed (6) | 5/6 | 1 / 0 | 6/6 | 0 / 0 | 5/6 vs 6/6 |
| GPT-6.1 Terra | Network (3) | **3/3** | 0 / 0 | **3/3** | 0 / 0 | 3/3 vs 3/3 |
| GPT-6 Luna | Prescribed (6) | **0/6** | 6 / 0 | **6/6** | 0 / 0 | 0/6 vs 6/6 |
| GPT-6 Luna | Network (3) | **0/3** | 3 / 0 | **3/3** | 0 / 0 | 0/3 vs 3/3 |
| Solver-only control | All (9) | - | - | **9/9** | 0 / 0 | 9/9 |

Compare direct and assisted bars within each model in the three figures below; green is accepted, amber/red is readable wrong, and grey is unreadable (CLI timeouts or refusals).

![Counts of revised CAD packages for Sonnet 5.5 on prescribed layouts and network routes](figures/cad_acceptance.png)

![Accepted, readable wrong, and unreadable packages for Haiku 5.5 and Haiku 4.5 on the 9 CAD cases](figures/small_cad_outcomes.png)

![Accepted revised CAD packages for GPT-6.1 Terra and GPT-6 Luna under matched controls](figures/codex_cad_outcomes.png)

**What the CAD comparison shows.** Prescribed layouts remained at or near the ceiling for Sonnet 5.5 (6/6) and Terra (5/6 direct, 6/6 assisted), while Luna failed every prescribed case directly (0/6) and passed every one with solver assistance (6/6). On network routing, solver assistance lifted **every** struggling model to **3/3**: Sonnet 5.5 repaired 3/3 with 0 regressions, Haiku 4.5 repaired 5/9 overall (0/3 to 3/3 on network, median CLI time dropping from 99.9 s to 65.1 s), and Luna repaired 9/9 overall (all 36 Codex replies were readable). Haiku 5.5 was the one case where format/transport failures mattered: 5 of its 18 calls were unreadable (3 CLI refusals and 2 timeouts), so on readable replies both arms tied at 100% (6/6 direct vs 7/7 assisted), though assistance eliminated its network timeouts (1/3 to 3/3).

The panel below shows the actual DXF polylines read back by the grader on `cad-net-01` (initial issue on the left, plain review in the middle, solver-verified review on the right). Links for all three network drawings: [cad-net-01 plain/verified DXFs](data/cad_runs/cad-net-01/), [cad-net-02 figure](figures/submitted_cad-net-02.png), [cad-net-03 figure](figures/submitted_cad-net-03.png).

![Submitted DXF plans for cad-net-01 comparing initial issue, plain review, and verified review](figures/submitted_cad-net-01.png)

## 5. Conflicting records, three-service routing and approval gates

Passing solver output to a model still asks the model to transcribe coordinates and totals cleanly, and it assumes the harness already knows which files are authoritative. Two harder four-case packs test what happens when project records conflict and the harness flips the division of labor: the model submits only four typed file selections, an approval gate checks those selections, and the compiler solves and writes the DXF, calculation and memo directly.

The coordination pack (4 cases) pairs conflicting project correspondence, draft vs approved transmittals, and competing route files. The coupled three-service pack (4 cases) scales the routing graph to 24 waypoints, 3 simultaneous routes sharing corridor capacity across 2 operating modes, a keepout, a budget, and 1 permitted edge retrofit. Across the 4 three-service cases, per-route filtering yields 3,780 to 31,464 candidate triples, of which only 32 to 1,411 satisfy every shared constraint (e.g., `integration-03` narrows 3,780 triples down to 32 feasible bundles, cutting best cost from 569 without retrofit to 561 with one retrofit). Here the gate checks both filenames and SHA-256 content hashes against a trusted issuer snapshot.

| Pack | Model | Condition | Full pass | Readable wrong | Unreadable | Source selections correct |
|---|---|---|---:|---:|---:|---:|
| Coordination (4) | GPT-6.1 Terra | Direct package | 4/4 | 0 | 0 | 4/4 |
| Coordination (4) | GPT-6.1 Terra | Source intake + compiler | 4/4 | 0 | 0 | 4/4 |
| Coordination (4) | GPT-6 Luna | Direct package | **2/4** | 2 | 0 | 3/4 |
| Coordination (4) | GPT-6 Luna | Source intake + compiler | **4/4** | 0 | 0 | 4/4 |
| Three-service (4) | GPT-6.1 Terra | Direct package | **3/4** | 1 | 0 | 4/4 |
| Three-service (4) | GPT-6.1 Terra | Scope-bound compiler | **4/4** | 0 | 0 | 4/4 |
| Three-service (4) | GPT-6 Luna | Direct package | **1/4** | 2 | 1 | 3/4 |
| Three-service (4) | GPT-6 Luna | Scope-bound compiler | **4/4** | 0 | 0 | 4/4 |

![Accepted direct and solver-owned packages on the 4 coordination cases](figures/professional_cad_outcomes.png)

![Actual submitted three-route DXFs for Luna on the coupled routing cases](figures/coupled_cad_routes.png)

**What the approval-gate audits proved.** Checking filenames alone is not enough. Under harness `v0.7.0`, the intake gate checked filenames and transmittal IDs but left approval status to the model, so all 8 seeded wrong-release combinations (draft or old R1 transmittals paired with reference attachments) still compiled ([v0.7.0 gate audit](data/release_gate_v070.json)). Hardening the gate in `v0.7.1` to require an explicit R2 approval marker blocked all 8 wrong transmittals while compiling all 4 approved controls, though an approved transmittal paired with a stale attachment still compiled ([v0.7.1 gate audit](data/release_gate_v071.json)). Binding both filenames and SHA-256 hashes to the issuer snapshot on the three-service pack closed that remaining gap, blocking **20/20** seeded tamper attempts (stale plan, newer draft, plan/catalogue swap, modified bytes, and replaced packet register across all 4 cases). An issuer-only control passed 4/4 without calling a model.

## 6. Public municipal change orders without an issuer register

Every synthetic test above had clean equations and an authoritative file register. The final pack removes both crutches using **5 public U.S. municipal construction change orders** from city council agenda packets. Both arms receive identical analyst-prepared, source-linked excerpts with record and line IDs (and genuine clerical discrepancies from the real PDFs), but **no issuer register**. The direct arm writes the complete reconciliation JSON; the harness arm fills an evidence worksheet citing source operand IDs, and code reconciles the arithmetic in integer cents and blocks any worksheet whose references do not resolve.

| Public municipal order | Reported price change | Schedule adjustment | Visible owner execution | Terra direct | Terra harness |
|---|---:|---|---|---|---|
| [South Gate, CO 1](https://d3n9y02raazwpg.cloudfront.net/cityofsouthgate/146701e9-e0a4-11ee-98bb-0050569183fa-fb781cb4-3ea7-4f8d-a2b7-fe20d86691d5-1711050927.pdf#page=182) | -\$23,537.02 | 0 working days | Signed | Wrong (extra citation) | Pass |
| [Dayton, CO 1](https://d3n9y02raazwpg.cloudfront.net/cityofdaytontx/e44478cf-b18e-11ef-ab4b-005056a89546-e834d70a-af9e-449e-b45f-f22723d39591-1765321226.pdf#page=184) | +\$203,239.00 | 0 calendar days | Absent in packet | Pass | Pass |
| [Menasha, CO 1](https://cms5.revize.com/revize/cityofmenasha/Agendas%20-%20Minutes/Common%20Council/2025/Common%20Council%20Agenda%20Packet%20%284-7-25%29.pdf#page=100) | +\$3,553.75 | Blank | Absent in packet | Pass | Wrong (wrong column) |
| [Tracy, CO 2](https://tracymn.org/vertical/sites/%7BAE1B0950-7F8B-4099-BD0F-4D17A840FCB1%7D/uploads/JANUARY_22_2024.pdf#page=81) | -\$92,526.46 | 0 days, basis unspecified | Conditional on Rural Development | Wrong (missed condition) | Wrong (missed condition) |
| [Middleton, CO 8](https://middleton.id.gov/Portals/0/City%20Council%20Agenda%202023/Agenda%20_%20Packet%203-1-2023.pdf#page=87) | +\$16,799.09 | Blank, calendar basis | Absent in packet | Pass | Pass |

| Model | Condition | Full pass | Wrong issued | Unreadable reply | Blocked worksheet | Full pass among issued |
|---|---|---:|---:|---:|---:|---:|
| GPT-6.1 Terra | Direct report | **3/5** | 2 | 0 | 0 | 3/5 |
| GPT-6.1 Terra | Harness worksheet | **3/5** | 2 | 0 | 0 | 3/5 |
| GPT-6 Luna | Direct report | **0/5** | 5 | 0 | 0 | 0/5 |
| GPT-6 Luna | Harness worksheet | **0/5** | 0 | 0 | **5** | n/a |

![Counts of full passes, wrong issued reports, and blocked worksheets on the 5 public municipal change orders](figures/real_change_orders.png)

**Why the harness did not raise scores here.** Without an issuer register, choosing *which* column or clause governs is the hard part, not adding cents. Terra tied at **3/5** across both arms: its harness worksheet passed South Gate (where its direct report had all correct figures but failed strict citation matching by adding a backup record), but lost Menasha by pointing the compiler at the completed-work column instead of the current-contract-price column, hiding a real \$3,553.75 discrepancy. Both Terra arms missed Tracy's conditional approval tied to Rural Development concurrence. In a sensitivity check that drops exact citation matching while keeping all amount, schedule, discrepancy and authorization checks, Terra direct rises to **4/5** while Terra harness stays **3/5** (and Luna direct rises from 0/5 to 1/5).

Luna's five direct reports got every headline price right, but every report used verbose text in ID fields or missed discrepancies. In the harness arm, Luna passed JSON validation on all 5 calls, then failed the source-reference gate on all 5 by writing cent totals like `"28048000"` where operand IDs like `"a0"` were required. The gate prevented 5 broken reports from being issued, but could not turn them into valid reconciliations.

## 7. Worked cases and error analysis

The cases below were selected to cover every distinct failure boundary observed across the study: format failures, missed alternatives, suboptimal routing, CLI refusals, wrong endpoints, wrong source columns, and blocked worksheets.

### Correct math ruined by extra prose (`clean-circuit-01`, Sonnet 5.5 direct)

The source gave 27 W and 12 V (2.25 A demand, 2.475 A required, option B eligible). Sonnet computed the right numbers and wrote a valid JSON object, but prepended a sentence beginning `"Demand = 27 / 12 = 2.25 A."` The strict single-object parser marked it unreadable (11/12 direct); parsing the trailing JSON line restores 12/12. Separating format failures prevents confusing a formatting habit with an engineering error.

### Omitted eligible alternative (`assembly-fixture`, Sonnet 5.5 plain review)

After the change order, 12 of 100 assemblies remained eligible and both arms picked the cheapest valid option `B95+M10+R77` (52 credits). Plain review listed only 11 eligible combinations, dropping `B95+M10+R22` (57 credits, governing ratios 0.89945, 0.98622, 0.74483, all at or below 1.000). Independent verification restored the complete eligible set.

### Suboptimal CAD routing and bend-counting slips (`cad-net-01` and `cad-net-02`)

On `cad-net-01`, the reference route pair cost 619 credits (`A0-B0-C0-D0-D1-E1-E2/A2-B2-C2-C1-C0-D0-D1-E1`). Sonnet's plain review drew a shorter-looking route costing 639 credits and failed 6 package checks, while verified review matched 619 ([plain](data/cad_runs/cad-net-01/plain/calculation.json) · [verified](data/cad_runs/cad-net-01/verified/calculation.json)). On `cad-net-02`, Sonnet's plain DXF matched the reference geometry but miscounted 4 bends instead of 3 in both calculation and memo, while Haiku 4.5's direct DXF chose a route sharing an edge at 637 credits versus the verified 558-credit solution ([Haiku 4.5 direct](data/small_cad_runs/cad-net-02/haiku45/direct/calculation.json) · [assisted](data/small_cad_runs/cad-net-02/haiku45/harness/calculation.json)).

### CLI refusal outside engineering skill (`cad-02`, Haiku 5.5 direct)

The CLI returned a refusal with no deliverable to score ([cached invocation](data/cache/6a10bffe534d03b4b2644502de79de5776bc81e54b1df7bdcd92e46321c070cf.json)). Together with 4 CLI timeouts across Haiku 5.5 and 4.5, transport and refusal failures accounted for 7 of 36 smaller-model CAD calls.

### Wrong destinations vs scope-bound compiler (`coord-02` and `integration-03`, Luna)

On `coord-02`, Luna's direct package failed 9 checks across geometry, sources and withdrawal; under typed source intake it selected `CI-D23.csv` and `CI-W23.json` and the compiler produced a passing release ([DXF](data/professional_cad_runs/coord-02/luna/solver_owned/drawing.dxf) · [memo](data/professional_cad_runs/coord-02/luna/solver_owned/memo.md)). On `integration-03`, Luna's direct package reported 533 credits but terminated all three routes at the wrong endpoints; the scope-bound compiler produced the valid 561-credit bundle ([DXF](data/coupled_cad_runs/integration-03/luna/scope_bound/drawing.dxf) · [calculation](data/coupled_cad_runs/integration-03/luna/scope_bound/calculation.json)). On `integration-01`, Terra's direct memo spotted a route conflict and left its selection blank even though 711 valid bundles existed, and Luna's direct call timed out.

### Arithmetic verified on the wrong column (`Menasha, CO 1`, Terra harness)

The pay application left the approved-order list blank and showed \$92,764.00 as current contract price while showing \$96,317.75 as completed work due. Terra's direct report caught the \$3,553.75 discrepancy. Its harness worksheet pointed the compiler at the completed-work column, so the compiler accurately computed a \$0.00 difference on the wrong operand ([source packet](https://cms5.revize.com/revize/cityofmenasha/Agendas%20-%20Minutes/Common%20Council/2025/Common%20Council%20Agenda%20Packet%20%284-7-25%29.pdf#page=100)).

### Missed conditional authorization and blocked IDs (`Tracy, CO 2` and Luna worksheets)

Tracy's council resolution tied approval to Rural Development concurrence, whose signature line was blank; all three issued reports treated the blank block as ordinary missing execution instead of conditional approval ([source](https://tracymn.org/vertical/sites/%7BAE1B0950-7F8B-4099-BD0F-4D17A840FCB1%7D/uploads/JANUARY_22_2024.pdf#page=81)). Meanwhile all 5 Luna worksheets put cent values like `"28048000"` in source-ID fields and were stopped by the gate before release ([Luna cached reply](data/cache/3f55b408afe49c82c33cbb92ce5c0801044f35f974f868a1c40d1da1a96dc2cc.json)).

## 8. Scope, Kaggle PLE comparison and limitations

Because several tasks echo the public [Physical-Engineering's Last Exam (PLE)](https://ple-bench.com/tasks) catalogue (drawing markups, cable sizing under constraints, multi-service routing), the table below clarifies what this bounded benchmark shares with PLE and what it leaves out.

| Dimension | This study | Kaggle PLE |
|---|---|---|
| Inputs | Short synthetic project packets (5 to 8 files) or analyst-prepared excerpts of 5 public council PDFs | Full professional project folders with drawings, specifications, data tables and standards |
| Engineering search | Up to 100 assemblies or 31,464 three-route triples under supplied equations and explicit rules | Open-ended multi-constraint design and clash-free 3D IFC routing |
| Deliverables and tools | Schema-validated JSON, Markdown and 2D R2010 DXF; single call per arm with shell/CAD tools disabled | Multi-hour sessions (up to 6 hours) with shell and local engineering software |
| Scope and scoring | 3 to 12 cases per pack, exact frozen-key checks on factual fields | 85 tasks (29 public, 56 hidden) combining automated checks and rubric grading |

### Limitations

Each pack holds 3 to 12 cases with one CLI call per condition, so exact paired outcomes show where a harness helps or breaks rather than population accuracy rates. On the synthetic packs, the solver and frozen reference implement the same authored equations; those packs measure the value of offloading known engineering math and authority checks to code, not whether a model can derive governing equations or interpret building codes from scratch.

The grader checks that memos report the exact numbers, options and withdrawal flags required, not whether their prose is persuasive to a human engineer. Several arms bundle inventory, recalculation and eligibility checks together, and the 5 municipal orders test reconciliation from prepared source-linked excerpts rather than raw multi-hundred-page PDF ingestion. None of these results qualify a model or harness for real engineering sign-off. See [data/PROTOCOL.md](data/PROTOCOL.md) and [VERSIONS.md](VERSIONS.md) for preregistered comparisons, harness version changes and the local tracing outage record.

## 9. How to reproduce

All 293 live CLI invocations across the study used Claude Code and Codex CLI subscriptions (incremental dollar spend is unavailable from the CLIs; 4 preflight Codex errors from an older CLI version are archived separately). Replaying from the committed caches makes **zero model calls** and incurs **\$0 spend**.

| Stage | Calls | Summed CLI s | Saved results and artifacts | Replay command |
|---|---:|---:|---|---|
| Development, challenge & wiring check | 106 | 877.3 | [development](data/development_results.json) · [challenge](data/challenge_results.json) · [wiring check](data/pilot_results.json) | `python harness.py --stage development` and `--stage challenge` |
| Two-file revisions (components & assemblies) | 36 | 1,077.6 | [components](data/revision_results.json) · [assemblies](data/assembly_results.json) | `python revision.py` and `python revision.py --pack assemblies` |
| Native CAD revisions (Sonnet 5.5) | 27 | 878.0 | [prescribed](data/cad_results.json) · [network](data/cad_network_results.json) | `python cad.py` and `python cad.py --pack network` |
| Smaller-model & Codex CAD (Haiku, Terra, Luna) | 72 | 2,543.8 (Haiku) | [Haiku](data/small_cad_results.json) · [solver](data/small_cad_solver.json) · [Codex](data/codex_cad_chatgpt_results.json) | `python small_cad.py` and `python small_cad.py --backend openai` |
| Conflicting records & approval gate | 16 | - | [coordination](data/professional_cad_results.json) · [controls](data/professional_cad_controls.json) | `python professional_cad.py` and `python release_gate_check.py` |
| Three-service coupled routing | 16 | - | [coupled](data/coupled_cad_results.json) · [controls](data/coupled_cad_controls.json) · [diagnostics](data/coupled_cad_diagnostics.json) | `python coupled_cad.py` |
| Public municipal change orders | 20 | 258.4 | [municipal results](data/real_change_orders/results.json) · [cases](data/real_change_orders/cases.json) | `python real_change_orders.py` |

With Python, Jupyter, `requests`, `jsonschema`, `ezdxf` (1.4.5) and `matplotlib` installed, run all replay stages and re-execute [54_engineering_harness.ipynb](54_engineering_harness.ipynb) from `notebooks/harnesses/54-engineering-harness/`:

```powershell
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
```

To regenerate an individual release schematic from saved JSON outputs:

```powershell
python release_renderer.py fixture-01 data/revision_runs/fixture-01/verified figures/submitted_fixture.png --previous data/revision_runs/fixture-01/initial
```

Note that re-saving DXF files from cache can reorder non-geometry DXF class records across processes while keeping all drawing vertices, keepouts and issue stamps identical. Full protocol history, seeds and cache manifests live in [data/PROTOCOL.md](data/PROTOCOL.md) and [VERSIONS.md](VERSIONS.md).

## 10. Future work and further reading

### Future work

- Extend multi-file revisions to include a live spreadsheet workbook alongside the drawing and memo, then measure whether formula updates propagate cleanly across all three native formats after a physical interface change (motivated by the 36/36 JSON file agreement vs real-world CAD/workbook drift).
- Test a deterministic exit when signed source rows already fix the choice, calling the model only to draft an explanation and comparing human-rated memo quality against solver-assisted drafting (motivated by the 9/9 solver-only CAD control).
- Separate the bundled evidence checks on harder packets by testing signed-row inventories, independent arithmetic recomputation and eligibility verification one at a time across distinct fault types (motivated by the tied 12/12 challenge ceiling).
- Scale the public municipal change-order benchmark from 5 excerpted cases to 25 or more raw PDF agenda packets with a structured column-verification step, testing whether explicit column-header checks catch errors like Menasha's completed-work mix-up and Tracy's conditional approval.

### Further reading

Links checked December 1 to 2, 2026.

- [PLE: Physical-Engineering's Last Exam](https://arxiv.org/abs/2610.30537) (Han et al., 2026). Describes professional engineering task construction, multi-constraint checks and rubric grading referenced in Section 8.
- [PLE public task catalogue and guide](https://ple-bench.com/tasks) (PLE benchmark team, 2026). Lists the public drawing-markup, cable-sizing and IFC routing tasks compared against this study's bounded packs.
- [Claude Code structured output documentation](https://code.claude.com/docs/en/headless#get-structured-output) (Anthropic, 2026). Documents the headless JSON Schema contract used for the Claude CLI calls.
- [ezdxf LWPolyline tutorial](https://ezdxf.readthedocs.io/en/stable/tutorials/lwpolyline.html) (Moitzi, 2026). Documents the R2010 DXF polyline representation used to write and audit native route drawings.
- [Understanding JSON Schema: Objects](https://json-schema.org/understanding-json-schema/reference/object) (JSON Schema project). Explains the object-validation rules used to separate schema-level unreadable replies from engineering errors.
