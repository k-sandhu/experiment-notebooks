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
