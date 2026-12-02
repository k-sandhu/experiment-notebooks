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
