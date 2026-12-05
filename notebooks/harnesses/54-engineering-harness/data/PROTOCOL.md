# Engineering harness protocol

## 2026-12-01 · Initial design and pilot

Notebook 54 (claim #144) implements five stages of one harness study. All 48 packets were generated specifically for this study from fictional lab and classroom scenarios. The four basic templates were reserved for development and four compound templates for held-out evaluation. The published keys are passed only to the local evaluator. The packet generator was authored with OpenAI Codex. The pilot runs Anthropic Claude Sonnet 5.5 with low effort through the authenticated subscription CLI, using the explicit `claude-sonnet-5-5` identifier. Anthropic does not report parameter count or precision in the materials used here. The repo previously recorded this version on November 18, 2026. A public training cutoff or independently dated snapshot was not established for the CLI identifier.

Cases are generated deterministically. Options are constructed from the reference demand to ensure one undersized option, two reasonable ties, and one more expensive feasible choice. The public files do not explain how the options were generated. Since the option pattern nevertheless recurs, choosing B or C is an easy shortcut and option accuracy alone is weak evidence. Twelve basic cases test the grader and arithmetic comparison, twelve basic cases with file revisions test source selection, and 24 compound cases make up the holdout. Missing information occurs in four source cases and eight holdout cases. The pilot IDs were selected in the code before inspecting outputs, to cover a clean fixture, a missing active value in a circuit, and a two-branch cooling case with an injected calculator timeout.

The primary outcome is acceptance of the whole package. Keep readable wrong answers and unreadable outcomes in separate columns. Stage 2 uses one shared draft and a matched review without or with calculator feedback. Stage 3 compares the packet as given with the packet plus a deterministic source inventory. Stage 4 uses the same Stage 2 draft and plain review, and adds independent recalculation feedback. Stage 5 compares calculator only, calculator plus independent checker, and both plus the inventory. The center arm was fixed as the checker arm for the wiring pilot, before any evidence existed to select a winner. Any choice of the best individual improvement for a later held-out evaluation should be made on the development sets first and frozen here before collecting the holdout. Endpoints were defined while building the runner. This pilot was not independently preregistered.

The calculator is a bounded sum of products. It accepts model-specified factors, so its result can still be wrong when the model selected the wrong inputs or formula. On holdout IDs ending in 02 or 05, the broker injects one timeout and retries once. It neither silently retries model failures nor treats malformed operands as transient. The checker parses the public packet and recomputes revision, demand, and required capacity, using the exercise formulas. The scorer looks up the frozen key and scores the final package separately, including the option, source IDs, and memo consistency. It does not assess the prose quality of the memo or evaluate engineering code compliance.

The default CLI run only reads cached replies. A full live run can use up to 184 fresh calls across 48 cases and four fixed repeats. The pilot cap is 10 calls. Each fresh call gets a 75-second CLI deadline, low effort, a tool-free model context, and a fresh temporary working directory. Save the full prompt and CLI result with timing and errors to `cache/`, keyed by the SHA-256 hash of request settings and content. The subscription CLI does not establish incremental dollar spend. Its reported cost field is retained in the raw reply for audit and is not treated as a charge. The notebook replays offline. If Langfuse is reachable and configured, the collector sends cache misses via OTLP.

Fixtures exercise simplified classroom formulas and revision histories. They use no client data or Kaggle material. The trial compares prompt-based file delivery and mediated arithmetic. It does not test direct file or shell access, real codes or standards, CAD, drawings, or licensed engineering decisions.


## Pilot collection and replay

Ten distinct subscription CLI requests produced nine scored packages on three pilot cases. The CLI confirmed the requested model identifier on all ten replies. All packages were readable and accepted. The integration case logged one calculator timeout followed by a successful retry, shared across its three arms. The separate grader and scripted checks completed on the full fixture set. The live pilot did not collect the full model comparison.

Langfuse could not connect to its local health endpoint during collection. A scoped backfill attempt also received connection refused. All ten requests and replies are preserved in the local cache.

## Development comparison

Before fetching the remaining development replies, select all 12 clean and all
12 source cases. Preserve the pilot prompts, scorer, shared drafts, and fixed
model settings. Compare calculator and verification against the matched plain
review on the clean set. Compare the inventory against the raw packet on the
source set. Count paired repairs and regressions, final package correctness,
wrong versus unreadable outcomes, and their failed checks. The original compound
holdout stays outside this development run. The three-case pilot has already
been seen, so development comparisons are exploratory.

## Signed-release and installed-cost challenge

The clean development set reached a ceiling in all three review conditions.
One direct draft was unreadable. For a separate exploratory stress test, freeze
12 new packets from seed 5402 with four compound classroom formulas, varied
catalog IDs, near-threshold capacity, installed prices, and row-by-row signed
release registers. Four packets have a qualifying option, four have no feasible
option, and four have an unsigned, pending input. Six reviews start from
natural model drafts and six use a deliberately flawed matching artifact with a
stale reference, unsupported option, or invented input. Cases and faults were
fixed before asking the model to revise them. The original compound-case
holdout remains outside this comparison apart from its previously logged
single wiring case.

Compare the calculator plus plain review with the same calculator, signed
input inventory, independent demand recomputation, and an installed-cost
eligibility check. Give both arms their own one-call revision from exactly the
same starting artifact. Count correct, wrong and unreadable separately. Compare
paired repairs and regressions for model and seeded drafts separately. This is
a bundle comparison. The six intentionally wrong drafts measure recovery from
prescribed faults. The two challenge conditions share starting evidence,
including the calculator result computed from the draft's factors. The
independent feedback recomputes from public files. It has no access to the
answer key.

### Outcomes and cache ledger

The development run used 66 fresh requests and reused six pilot requests.
One direct draft correctly calculated 2.25 A but prefixed its JSON with prose.
All three review conditions produced accepted replies on that same case.
The scoring parser was retained. A final-line diagnostic accepted the cached
draft, raising direct development acceptance from 11/12 to 12/12.

The signed-release run used 30 distinct fresh requests. Both review conditions
passed all twelve cases. The six natural first drafts passed before either
review, and both conditions corrected all six starting faults. There were no
regressions. The development run and challenge overlapped briefly, so the
initial process-level glob counted seven development files written during the
challenge. The ledger now counts distinct request keys used by each stage.

The collection contains 106 distinct subscription CLI replies, including
four requests for the original compound wiring check. The evaluator
reuses the same strict parser and caches offline. Incremental subscription
spend is unavailable.

Langfuse remained unavailable during both iterations. The scoped backfill again received connection refused. The raw CLI reply cache is complete.

## Mid-job revision study

Eight original fictional exercises were authored with the gpt-6.2-astra
subagent on December 1, 2026. Two each cover a load fixture, drainage
system, low-voltage distribution, and a thermal system. Two operating
modes interact with three constraints and eight candidate options in each
revision. Freeze cases, grading tolerances, and comparison before collecting
model output. All original releases authorize a selection. The updated
release requires four replacements, leaves three catalogues without an
eligible option, and asks for a pending input once.

Use Claude Sonnet 5.5 at low effort via the subscription Claude Code CLI.
Allow one CLI invocation for the initial package and one per R2 arm on
the same earlier files, for 24 invocations. The CLI receives a JSON
Schema and is bounded by four turns and 150 seconds. Validate locally
before materializing calculation.json and memo.json. The R1 call never
sees the R2 attachments. Each reviewer sees both actual R1 files and
the same change order. Verification adds a domain-specific deterministic
solver reading only public documents, including its selected option,
constraint maxima, and eligible set. It has no access to the frozen
reference or to future responses. The final grader reads both files
independently and uses the frozen key. The reference was generated
with the same domain equations as the live verifier. This comparison
isolates the value of supplying a trusted recomputation under known
formulas. It does not independently validate those formulas.

Primary outcome is whole-package acceptance on R2 by matched case.
Secondary outcomes are valid structure, numerical checks, choice,
withdrawal, and agreement between files. Report readable wrong and
unreadable packages separately. Score withdrawal relative to the
recorded R1 calculation's choice, so a wrong initial choice does not
remove the obligation to retract it when the revised disposition changes.

## 2026-12-02 · Coupled assemblies after the single-component ceiling

Both reviews accepted all eight revised component cases. The initial
phase accepted seven. To obtain a more demanding original test, freeze
another four gpt-6.2-astra-authored cases with three jointly chosen
component types, competing modes, and a compatibility and availability
overlay that arrives with the change order. Preserve the same model,
schema, rollout, review budget, and outcomes. Analyze the two packs
separately. Twelve additional CLI invocations are planned, one initial
call plus two matched review calls for each assembly case. The study
continues to use only original fixtures, with published PLE descriptions
consulted strictly for comparison.

### Mid-job revision results and recording

The two packs used 36 distinct subscription CLI invocations, all of which
emitted locally valid structured output. All saved calculation and memo
pairs agreed on revision, design decision, option and reported ratios.
The eight revised component cases passed in both arms. The four revised
assembly cases produced 3/4 for plain review and 4/4 for independent
verification. Both selected the correct option or disposition on all 12
cases. The only matched difference involved a missing eligible alternative
in the plain assembly-fixture calculation. There were no wrong choices
after revision. The initial thermal-02 issue incorrectly claimed it
needed an input, so neither correct revised memo had an earlier issued
option to withdraw. The scoped Langfuse backfill received connection
refused. Raw responses and separate output files were saved locally.

## 2026-12-02 · Native CAD revision study

GPT-6.2 Astra authored six original routing projects, two each for
chilled-water teaching loops, gravity channels and sensor conduits.
Each project has a signed revision that changes spatial constraints and
numerical demand. Compare one plain review with one independently
verified review using the same saved R1 drawing, calculation and memo
and the same effective public files. Use Claude Sonnet 5.5 at low effort
and the existing schema-bounded subscription CLI. Budget 18 invocations,
one R1 and two R2 calls per case. The verifier reads only public files
and supplies its recomputed route, keepout and numerical results.
The frozen reference shares the verifier's exercise equations.

The schema constrains the geometric entities and artifact data. Write
the model's values directly to a metre-unit R2010 DXF, JSON calculation
and Markdown memo, with no geometry inferred from the selected option.
Open and grade all three files after writing. Score exact tagged vertex
sequences within 0.0001 m, active rectangular boundaries, governing
metrics, source IDs, and withdrawal of the prior option. Separate
unreadable packages from readable wrong results. Check each case with
correct reference files, stale DXF geometry and a missing memo before
collection. The PLE task catalogue serves as comparison only.

### Pre-collection unit correction and harder candidate sets

The aborted four-candidate wiring trial assigned metre units by default,
while the authored briefs declared centimetres or decimetres. Its cached
responses and frozen packets are preserved for audit and excluded from the
comparison. The corrected requests use the authored plan units without
converting vertices. DXF units are written explicitly and checked when the
file is read. The vertex tolerance is 0.0001 of the declared plan unit.

Before collecting the corrected requests, expand each case to 12 candidate
assemblies. Eight are feasible initially and five are feasible after the
revision. The new candidates vary clearances, lengths, bends, prices and
capacity. Confirm all 12 releases have a unique winner and each revised
winner differs from the original. All primary outcomes and the matched
review protocol stay as declared above.

### Graph-routing cases after the catalogue ceiling

The six corrected catalogue cases passed in both R2 arms. Freeze
three additional GPT-6.2 Astra cases with 20 waypoints and 31 physical
edges each. The model must build two routes from the active graph,
avoidable keepouts, and authored shared-edge and capacity constraints.
A change order alters the network geometry and numerical conditions.
The deterministic solver enumerates thousands of route pairs and
ranks jointly feasible pairs by the documented unrounded cost. The
published test remains paired at one equal-budget invocation per arm.
Nine additional CLI invocations are planned. Keep catalogue and graph
results separate. A graph path contains all visited nodes even when
two consecutive segments are collinear.

### Native CAD collection and results

The excluded wiring trial left 12 cached calls. Its requests and frozen
case packets remain in the repository. The two corrected packs collected
27 schema-valid packages. Both corrected catalogue reviews passed all six
revisions. Verified review passed all three network revisions and plain
review passed none. Two plain drawing plans differed from the reference,
and the third matched the DXF but reported four bends instead of three in
both the calculation and memo. All three pairs therefore changed from
incorrect to correct under independent verification. Both arms received
the same original files and one review invocation. The verifier supplied
the solved plan and calculated figures from the public case files. Offline
replay recreates the three native artifacts per run.

Langfuse was unavailable for native CAD collection. A scoped backfill attempt
received connection refused. Both scored packs and the excluded wiring
calls are preserved in the local reply cache.

## Smaller-model CAD comparison

Before collection, fix the nine previously authored CAD cases: six
prescribed layouts and three constructed routes. Both arms for each
model receive exactly the same effective public documents and previously
issued artifacts. An independently written reference R1 package serves
as the common issue, so this study does not inherit a different R1 model
error per provider or arm. The direct condition receives no engineering
tools, review, or solver findings. The harness-assisted condition adds
the deterministic made-from-public-files solution. Each gets one CLI
invocation with the same output schema and limits. The schema, DXF writer,
and final scorer are common experimental infrastructure.

Use Claude Haiku 5.5 and fixed Claude Haiku 4.5 dated 2025-10-01 through
Claude Code. Check CLI model metadata before accepting an outcome. Both
use the same CLI low-effort flag and the CAD schema defaults. Start with
the first measured case as a route check, then run all nine cases
per supported model. The total budget is 36 scored model invocations.
Store raw cache records and grade emitted files with the existing scorer.
A zero-call solver-only control materializes those same three artifacts
with a templated memo. This control tests whether a model adds to the
scored outcome when the engineering computation is already specified.
The scorer checks factual memo fields and requires nonempty prose, so it
does not measure the value added by natural-language explanations.
Report paired corrections and regressions, readable wrong and unreadable
packages, accuracy on readable packages, and CLI duration separately
by model, arm, and case type. These cases were used with Sonnet already.
The small-model answers have not been inspected before this collection.

### Smaller-model results and replay

Haiku 5.5 passed 6/9 direct and 7/9 with solver assistance. All
available packages passed. Two direct network calls timed out and three
calls across the two conditions returned CLI refusals. No cause was
established for the refusals. The assisted condition repaired both
direct timeouts on the matched network cases and regressed once due
to a refusal on a prescribed layout.

Haiku 4.5 passed 4/9 direct and 9/9 assisted, with five repairs and
zero regressions. The direct run had two timeouts and three readable
wrong packages. Both models' assisted network runs passed 3/3.
The solver-only control passed 9/9. Its short memo is templated
and no prose-quality distinction is claimed. One preflight case
confirmed each pinned CLI model and is included in the final counts
from cache. There were 36 distinct model invocations. No retries
were added to the paired outcomes. The CLI was run under a subscription,
so incremental spend is unavailable. The notebook and runner replay
from cache. The local Langfuse service refused the backfill connection.

## Terra and Luna paired CAD comparison

Replay the same nine cases and the same frozen prior issues, prompts,
schema, deterministic verification, and grader as the Haiku experiment.
Use GPT-6.1 Terra (gpt-6.1-terra) and GPT-6 Luna (gpt-6-luna) at low
effort through codex exec. Disable shell and web access and use ephemeral
read-only sessions. Match one direct and one verifier-assisted invocation,
with a 150-second timeout. Confirm the selected model from the CLI
banner. Record 36 results and retain each submitted artifact and raw
response. The Claude and Codex CLIs enforce their schema through their
own mechanisms. Harness effects are within-model comparisons. The
first case in each model also checks route availability; its cached
responses will count in the final nine.

The preflight used app-bundled Codex CLI 0.142.4 and its existing ChatGPT
login. The response service returned model_not_found with subreason
model_not_in_accessible_catalog for both IDs in both conditions. This
operational outcome yielded no model answers. Preserve all four requests
and replies under version v0.6.0 before testing any alternative route.

The installed npm Codex CLI 0.160.1 accepts both pins under the same
ChatGPT login. Its two first-case pairs confirmed the requested model
in the banner and returned structured replies. Use that CLI for the
full matched comparison, reusing these first responses. The older
CLI's four access errors stay outside the scores.

Collection on Codex CLI 0.160.1 completed all 36 matched invocations.
Terra scored 8/9 direct and 9/9 assisted. Luna scored 0/9 direct and
9/9 assisted. All responses were readable. Luna's nine direct packages
all disagreed with a numerical reference. Eight also selected a
different design and emitted different route geometry. Offline replay
verified the original settings, responses, and submitted files.

## Version v0.7.0 · Source intake and solver-owned deliverables

After the fixed nine-case test, GPT-6.2 Astra authored four original
coordination packets. Each has an earlier issue, alternative layouts,
worksheets and catalogs, and competing written transmittals. The next
approved plan changes the route. Some governing records stay at their
earlier issue, and newer files can be superseded, priced for review,
or held. There is no single machine-ready approved record list in the
prompt. The author verified that the four new cases regenerate, and
each approved revised design changes the route pair.

Freeze these packets and compare one direct package request with one
typed source-selection request per model and case. Use the same Terra
and Luna pins, CLI version and one-call budget. Both see the same
attached files and prior issued package. The new harness validates
the four IDs, resolves the selected files, solves without the answer
key, and owns the drawing, calculation and templated factual memo.
Score the source choices and final package separately. Preserve
invalid selections and unreadable responses. Four controls compile
from the reference source IDs. No general shell or web tool is used.
Budget 16 new CLI invocations. The memos are graded for facts and
consistency, rather than for prose quality.

The four new packets contain 24 waypoints, 37 directed or bidirectional
segments and 16 project files at revision time. Terra passed 4/4 in both
conditions. Luna passed 2/4 direct and 4/4 when it selected the inputs
and the solver wrote all three files. All tested model outputs were
readable. The four reference-source compiler controls passed.

The gate audit reused approved engineering attachments with three
transmittal types per case. The v0.7.0 compiler returned packages for
all 12 attempts, including four drafts and four outdated releases. The
frozen scorer flags the wrong transmittal, but the writer was not yet
prevented from issuing it. These are controlled gate checks, separate
from the 16 model calls.

## Version v0.7.1 · Approved R2 transmittal required

Gate the compile step on the project's R2 header and the explicit
approval marker in these authored transmittals. Replay the identical
16 cached model calls and four reference-source controls. Score files
and preserve the originally submitted DXFs at their tagged versions.
Replay regenerated file content yielded the same geometry and issue
stamps, although ezdxf reordered two non-geometry class records.

In the repeated seeded audit, all four approved transmittals compiled,
and all eight draft or outdated transmittals were blocked. A further
four stale-plan selections paired with a valid approved transmittal
still compiled and failed the source reference. The gate validates
transmittal approval. It cannot establish attachment scope from the
free-form coordination messages.

Langfuse was unavailable. A scoped backfill received connection refused.
All requested model replies are preserved with their complete requests.

## Version v0.8.0 · Coupled services and attachment scope

Freeze four original coordination cases before the model calls. The cases
require three simultaneous routes, two operating modes, shared capacity,
individual effort limits, keepout geometry, a hard budget, and at most
one permitted edge upgrade. Check the optimal design against a rerun
with upgrades disabled and preserve the candidate and feasible-bundle
counts. The prior issued drawing, calculation, and memo are common to
both conditions.

Compare one direct package request with one typed source-selection
request per case for GPT-6.1 Terra and GPT-6 Luna. Use the same project
documents, earlier issue, CLI version, reasoning effort, and per-call
limit. The typed path checks its selection against the case's separately
supplied issuer snapshot before computing and writing the package.
The issuer register is visible in both conditions. It does not give
route or cost answers. Assume the snapshot was supplied by the issuer.
Filenames and SHA-256 hashes bind the snapshot to the project records.
This is an integrity and scope check.

The primary outcome is exact-package acceptance on the four cases per
model. Score source selection, unreadable replies, and issued files
separately. Budget 16 fresh codex exec invocations on the existing
subscription. The issuer-only controls solve without a model. The seeded
tests cover a stale plan, a newer draft, a plan/catalog role swap,
changed contents under the same filename, and a changed packet-side
register per case. A correct scope must compile and every seeded
wrong-scope request must stop before solving. Save the exact matched
requests and submitted artifacts.

The scored run used 16 invocations. Terra passed 3/4 direct and 4/4
scope-bound. Luna passed 1/4 direct and 4/4 scope-bound. One direct
Luna invocation timed out. Its readable-only score was 1/3. Both
scope-bound arms selected four of four correct source sets.

All 20 seeded requests outside the approved scope were blocked and
all four issuer-only controls passed. The revised cases have 3,780
to 31,464 candidate triples and 32 to 1,411 feasible bundles. All
four cost optima use the single permitted upgrade. Prohibiting it
raises the minimum by 18, 8, 8 and 3 fictional credits respectively.

An isolated replay with only the frozen packets and 16 response files
produced the same results, controls, and native artifact contents,
without adding requests. Langfuse backfill was unavailable locally.
The version tag preserves the original submitted drawing files.

## Public change-order packets without an issuer register (v0.9.0)

2026-12-02, before model calls. Freeze five public agenda packet excerpts
and a hand-checked reference, including South Gate CO 1 Final, Dayton
CO 1, Menasha CO 1 Final, Tracy CO 2 and Middleton CO 8. These selected
records exercise genuine document inconsistencies, incomplete authority,
credits, prior orders and missing time data. Web links, physical PDF
pages, and hashes of the downloaded source files are in cases.json.
Review was scoped to the supplied snapshots. OCR, PDF layout reading,
browsing and field selection from full packets are outside the test.
The supplied excerpts preserve competing claims. They are analyst
paraphrases and factual table transcriptions, with neutral location
IDs. Neither condition sees an issuer register or the answer file.

Run Terra (gpt-6.1-terra) and Luna (gpt-6-luna) once per case and
condition. The 20 calls use Codex CLI 0.160.1, low effort, a 150 s timeout,
no tools, no web access and equal packet content. Both requests use a
required JSON schema. The direct arm writes the report. The harness
arm selects source operands and enters schedule and signature facts.
Local code reads source signs, computes arithmetic and rejects invalid
or unsupported references. The worksheet step still depends on the
model to choose the right sources and to surface applicable disputes.
No remediation passes or replacement calls for a scored fault.

The primary outcome is all graded fields correct, including reported
money, independent cost tie-out, time, authority, citations, and checked
exceptions. A note describing actual scope travels in each report and
is unscored. On South Gate any of three records stating the current
zero-day extension is acceptable schedule evidence. Report incorrect
readable reports, invalid or unavailable replies, and blocked worksheets
separately, including the pass fraction among scored issued reports.
Preserve the complete requests and materialized reports. Use the
existing subscription and record invocation counts since the CLI does
not expose marginal dollar cost.

2026-12-02, after collection. All 20 calls returned JSON that met the
declared shapes. Terra passed 3/5 in each arm. South Gate was a harness
gain under the strict citation key and Menasha was a loss. Luna passed
0/5 in each arm. Its direct reports were wrong on at least one graded
field and all five assisted worksheets were blocked before issuance for
invalid source-reference syntax. The 15 issued reports had all three
displayed price fields correct. Post-run sensitivity dropping only exact
citation grading gave Terra 4/5 direct and 3/5 assisted, and Luna 1/5
direct and 0/5 assisted. The primary scoring and prompts are frozen.

Pre-collection Git object IDs were inputs 976ed238cdb823db8e651f6240983bc0a09fb308,
reference aa3e923b2e1f6ce8399a54e0b63d9a1144d01bd4 and runner
ac44252ffa30e546e8fca88c41c8cb53fff56500. The case hash covers the downloaded
PDF and not a model input. The model input is the frozen transcription.

Verified that all 10 pairs saw identical source text and equal CLI
settings. Five hand-checked worksheets compiled to the frozen reference.
Eight invalid operand, source, schedule or row-check controls were
blocked. The isolated replay from the five cases, reference and 20 caches
reproduced results.json byte for byte. Calls took 258.4 cumulative CLI
seconds. Incremental subscription spend is unavailable. Tracing
backfill could not reach the local Langfuse service on port 3300.
