
# Protocol history

## 2026-12-01 initial design

Freeze three newly authored versions of the same Halcyon advisory firm, each with eight customers, 36 months of operating records and a limited subsequent review through November 29, 2026. The cases share lineage. Import the roster from the fictional emulators project at commit 75fa6a9ca95fae0285e14f900199f6f992d5258c, seed emulators and October 16 anchor. Codex authored new scenario rules and document templates. No real company data or public transactions are used.

Compare three paired cases with ten fixed questions each. One request per case and arm. The prompt asks for one structured record per question and original source IDs. Both arms receive the same complete buyer evidence. The checks arm also sees fixed SQLite views of selected numeric inputs. The answer key stays out of both prompts. Measure first attempts only.

Parse plain JSON. A missing or invalid record, failed call, or invalid root is unreadable. The primary score requires the correct status and exact USD amount or null follow-up, the named sources needed to verify the result, and no invalid source ID. Evidence credit checks source references mechanically. Reasons are inspected qualitatively. Report amount/status separately, unreadable separately, and rates among readable items. No inference from 30 correlated questions to a population is planned. Provider wall time is diagnostic.

## 2026-12-01 model amendment before Qwen responses

The initial issue proposed GPT-6 Luna and a development batch was launched. The repository calls for different vendors for authored fixtures and measured responses, so the primary comparison uses Alibaba Qwen3.5-9B via OpenRouter, dated permaslug qwen/qwen3.5-9b-20260310 and DeepInfra bf16 with no fallback. Use temperature 0, reasoning off, JSON object response mode and a 2,800-token output cap. The Qwen smoke request returned READY and cost USD 0.0000019. No case, scoring, or evidence changes were made for this change. Report only Qwen for the measured comparison. See the cache and run ledger for billing.

## 2026-12-01 output-format pilot and recovery

All six full-history Qwen requests hit the 2,800-token cap and produced incomplete JSON. Both arms scored 0/30 with 30 unreadable claims each under the fixed parser. At least one response contained a correct answer with relevant source IDs before truncation. The pilot requests, responses and cost are preserved in cache_format_pilot. We did not repair or silently extract truncated JSON.

For the subsequent comparison, both arms receive the same closed-period window relevant to the prespecified questions. The model receives 12 P&L rows, eight September invoice rows and the September balance snapshot. The full 36-month data and journal details remain local for validation. All other source tables and contract extracts remain in both prompts. Move the questions to the end, request bare source IDs and one short reason per answer, and raise the cap to 4,500 tokens. No gold amounts, questions, SQLite calculations or rubric were changed. The new comparison used up to six fresh calls and remains exploratory because the change followed inspection of the first responses.

The Luna development attempts returned no final agent messages. They are archived separately in cache_development and supply no comparison scores. The launcher smoke succeeded through the installed command wrapper. Neither launcher usage nor a per-request dollar amount is available for the failed development attempts.

## 2026-12-01 execution and verification

The measured run completed all six Qwen calls on DeepInfra with no fallback. Billed spend was USD 0.00250925. The initial Qwen format pilot cost USD 0.02058770. With the Qwen smoke call, reported spend was USD 0.02309885. Deterministic fixture regeneration, request hashes, all 60 item scores, chart generation and offline notebook execution were checked.

Langfuse health timed out. The scoped backfill dry run identified 18 archived case attempts. Its six empty outputs correspond to the failed Luna development attempts.
The scoped live backfill exited before upload because localhost:3300 refused the health connection. The archived calls remain available for backfill when the service returns.

## 2026-12-01 user-requested model comparison, before collection

Use the identical buyer prompts, SQLite checks, case questions, parser and answer key with GPT-6 Luna, Muse Spark 1.3, and Muse Wonder Full 1.0. Spark is the lighter Muse configuration and Wonder Full is the stronger comparison. Use each vendor CLI at low reasoning effort. The OpenRouter Qwen run used reasoning disabled and JSON object mode. The CLI runs rely on the prompt for JSON, so cross-model comparisons include route and settings. Retain one answer per case and arm and at most eighteen fresh case calls. Launch in empty temporary directories. Muse uses the empty preset and a one-step cap. Record tool use as a failed run if observed. Use the npm Codex launcher that accepts Luna on the current account. The alias exposes no dated revision in the CLI result. The Luna row uses OpenAI-authored fixtures at the owner's request, with a pre-existing table and rubric, so it is an explicitly same-vendor comparison. All three route smokes returned the requested fixed word without seeing any case evidence. The failed initial Luna development requests remain archived separately.

All 18 new calls completed. Both Muse versions returned the contributor suffix in provider events. Luna's launcher returned the requested alias without an independent serving revision. One Luna claim with status answered and a null amount was unreadable under the original parser. There were no malformed case-level envelopes. The CLIs supplied token counts but no per-call dollar charges. Langfuse was still unreachable. The dry run recognized all 36 archived case attempts across the measured and development caches.
