# Protocol history: Notebook 20 (PowerPoint generalization)

This file records the frozen experimental protocol, collection interruptions, provider outages, CLI versions, and spend accounting for `notebooks/20-powerpoint-generalization`.

## 1. Frozen design (2026-10-22)

- Protocol version: `ppt-generalization-1` (`data/protocol.json`, frozen `2026-10-22T15:42:55Z`).
- Compiler version: `ppt-harness-2` (identical to Notebook 19's repaired compiler, preserved in `data/harness_at_freeze.py`).
- Design: 12 fresh eight-slide briefs across 6 deck families (2 variants each: `board_decision`, `research_brief`, `training_lesson`, `product_launch`, `incident_review`, `community_campaign`) and 6 visual styles assigned cyclically (`(family + variant) % 6`).
- Independent fixture author: `qwen/qwen3.5-397b-a17b` (canonical slug `qwen/qwen3.5-397b-a17b-20260216` via OpenRouter; 11 development/final calls, \$0.0893 reported cost). Numeric fixtures and revision arithmetic are deterministic Python code.
- Producers (3): GPT 6.1 Sol (`gpt-6.1-sol` via `codex exec`), Claude Opus 5.5 (`claude-opus-5-5` via `claude -p`), Muse Wonder (`muse-wonder-full-1.0` via `muse exec`). Effort: `medium`, tools disabled, 600 s timeout, 75,000-character output cap.
- Judges (3): GPT 6 Astra (`gpt-6-astra` via `codex exec`), Claude Opus 5.5 (`claude-opus-5-5` via `claude -p`), Muse Wonder (`muse-wonder-full-1.0` via `muse exec`). Screenshot-only evaluation (3 task-card images + 16 slide images) in both presentation orders (`reverse=False` and `reverse=True`).
- Planned schedule: 6 image-reading controls, 72 draft calls, 144 revision calls (144 final decks across 4 conditions: `primitive_text`, `primitive_vision`, `helpers_text`, `helpers_vision`), and 288 matched pairs x 3 judges x 2 orders = 1,728 paired judgment records. Cumulative cap: 2,000 calls (`CONCURRENCY = 6`).
- Failure policy: Invalid final decks lose to rendered decks and tie with other failed decks (recorded as `delivery` outcomes, not judge votes); quality-only sensitivity excludes delivery pairs. No semantic redraws or model retries. Incomplete judge panels stay missing and prevent a complete-study claim.

## 2. Amendment 1: Evidence manifest scope (2026-10-22)

- Stage: During draft collection, before paired judging.
- Change: Restricted `data/manifest.json` to immutable inputs and collected outputs, excluding ignored process logs and derived CSV/JSON analysis tables.
- Impact: Bookkeeping only. Prompts, frozen pairings, compiler, and failure policy unchanged.

## 3. Interruption 1: Disk-space guard (2026-10-22)

- Timestamp: `2026-10-22T17:05:51Z`.
- Cause: Free space on `C:` fell to 0.22 GiB, triggering the frozen 1 GiB disk-space guard before launching new calls.
- Completed at pause: 6/6 image controls (all passed), 72/72 drafts, 111/144 revisions (40 Claude, 31 GPT, 40 Muse, including 1 timed-out Muse revision on `00-board_decision-1/muse/primitive_vision/revision`, key `987eb01d106e9d9a598a1a9f2f892b7067f09ad487498ad6ce902d4133ed588f`), 0/1,728 paired judgments.
- CLI versions at start: `codex-cli 0.160.1`, `claude 2.1.296 (Claude Code)`, `Muse Code 1.4.11 (1.4.11-R6667.1)`.
- Cache SHA-256 at pause: `8c690754261ce69dbfe00b757a75f5288e768cb0b1201a30639900509811ebfc` (189 rows).

## 4. Resume and Interruption 2: Muse subscription quota wall (2026-12-04)

- Resumed on `2026-12-04` with ~138 GiB free on `C:` without modifying `data/harness_at_freeze.py`, prompts, pairings, or any previously cached response.
- CLI versions at resume: `codex-cli 0.160.1` (unchanged), `claude 2.1.332 (Claude Code)`, `Muse Code 1.4.25 (1.4.25-R9361.1)`.
- Langfuse tracing: `http://localhost:3300/api/public/health` timed out (service stopped during this run). Fresh traces can be backfilled with `D:\projects\langfuse\backfill\backfill_traces.py` once Langfuse is running.
- Generation stage (`python harness.py collect --live`): Completed all 33 remaining revisions (8 Claude, 17 GPT, 8 Muse) with zero CLI errors and compiled/rendered all 144 final decks into `data/runs.json`:
  - 137/144 final decks rendered cleanly (`ok`).
  - 7/144 final decks failed delivery (`failed`):
    - `00-board_decision-1` | Claude | `helpers_vision` (`016d06497541b54f`): `Element budget exceeded`
    - `00-board_decision-1` | Claude | `primitive_vision` (`1ab614c571e0038b`): `Element budget exceeded`
    - `00-board_decision-1` | Muse | `primitive_vision` (`cd5abfd3fb8098cf`): `timeout` (from 2026-10-22)
    - `02-training_lesson-1` | GPT | `primitive_text` (`b00ad55896de59eb`): `Element budget exceeded`
    - `04-incident_review-1` | Claude | `primitive_vision` (`2665db9a945039c1`): `Element budget exceeded`
    - `05-community_campaign-0` | Claude | `helpers_text` (`66b8539e4e862fb4`): `Element budget exceeded`
    - `05-community_campaign-0` | Claude | `primitive_vision` (`60cac3c8c502188f`): `Element budget exceeded`
  - Pair schedule breakdown: 262/288 pairs have both decks rendered (1,572 live judge calls needed: 524 per judge) and 26/288 pairs involve at least one failed deck (156 delivery outcomes, 52 per judge slot).
- Paired judging stage (`python harness.py judge-pairs --live`):
  - Claude Opus 5.5 (`claude-opus-5-5`): 524/524 live judgments `ok`, 52 `delivery`, 0 `failed` (100% complete).
  - GPT 6 Astra (`gpt-6-astra`): 524/524 live judgments `ok`, 52 `delivery`, 0 `failed` (100% complete).
  - Muse Wonder (`muse-wonder-full-1.0`): 250/524 live judgments `ok`, 52 `delivery`, 274 `failed`:
    - 1 call (`pair_id=b07820359ade6c48`, `reverse=True`, key `22779f52617956407786eee8709159e7bfce24dfbdfa0ff0ffd3143af45517ca`, collected `2026-12-04T17:10:03Z`) exited with return code 0 and empty stdout (`"\n"`).
    - 273 calls starting at `2026-12-04T17:11:31Z` failed immediately (3-4 s) with a hard provider quota wall: `agent loop failed: model failed: API error 429: Subscription quota exhausted. Your usage window resets at 2026-12-04T21:03:44Z. (rate_limit_error)`.
- Cache state saved at checkpoint:
  - `data/cache.jsonl` SHA-256: `3f634ccf53a692775d866bbbe7ceaf38ee1f0f55cc34cad7a4e0eb420c478ef6` (1,794 rows total: 6 controls, 72 drafts, 144 revisions, 1,572 pair requests including the 273 Muse 429 quota rejections and 1 empty Muse response).
  - Reported spend so far: Claude Opus 5.5 list-price equivalent \$193.71 (\$0.06 controls, \$25.86 generation, \$167.79 paired judging); Qwen3.5-397B-A17B OpenRouter fixture authoring \$0.0893 (11 calls). GPT and Muse dollar costs are not exposed by their CLIs.

## 5. Amendment 2 and Interruption 3: Muse 429 retry pass (2026-12-04 21:08-21:41 UTC)

- After Muse's quota window reset at `2026-12-04T21:03:44Z`, the 273 HTTP 429 subscription-quota rejections from Pass 1 were archived out of `data/cache.jsonl` into `data/muse_429_archive_20261204.jsonl` (SHA-256 `e2ed5feaf9814c7e43b81445fd99531c479ccc522926bd683393036ceedb9536`), retaining the 1 non-quota empty RC 0 Muse response (`22779f52617956407786eee8709159e7bfce24dfbdfa0ff0ffd3143af45517ca`) as an honest model failure. No prompts, models, or frozen pairings changed.
- Launcher race note: on the first parallel startup of `judge-pairs --live` at `21:08:21Z`, 3 concurrent `muse.cmd` workers failed in 1 s inside `.muse-launcher.ps1` (`Move-Item` race on `update-checked-at`). Those 3 launcher-race rows were removed, `muse --version` was run once serially to refresh `update-checked-at`, and `python -u harness.py judge-pairs --live` was restarted cleanly.
- Progress in Pass 2 (`21:09-21:41Z`):
  - **252 of the 273** retried Muse paired judgments succeeded (`ok`), bringing Muse to **502/524 `ok` (95.8%)** + 52 `delivery`.
  - **4** additional Muse calls exited with return code 0 and empty stdout (joining the 1 earlier call for **5 total non-quota empty Muse responses**, keys recorded in `data/runtime.json`).
  - At `2026-12-04T21:39:51Z`, the final **17** Muse calls hit the next 5-hour subscription quota window: `API error 429: Subscription quota exhausted. Your usage window resets at 2026-12-05T02:08:32Z. (rate_limit_error)`.
- Cumulative state saved at checkpoint:
  - Total paired judgments: **1,550/1,572 live judgments `ok` (98.6%)**, **156 `delivery`**, **5 non-quota empty Muse replies**, and **17 Muse HTTP 429 quota rejections** (`1,728` total records).
  - By judge: Claude Opus 5.5 (`524 ok, 52 delivery, 0 failed`), GPT 6 Astra (`524 ok, 52 delivery, 0 failed`), Muse Wonder (`502 ok, 52 delivery, 5 empty RC 0, 17 HTTP 429`).
  - `data/cache.jsonl` SHA-256: `c8646612635f758f2db674cc12508071f7bf30f6e4f8275a76415b72e479f740` (1,794 rows).

## 6. Pass 3: final Muse retry and collection complete (2026-12-05 UTC)

- After the quota reset at `2026-12-05T02:08:32Z`, the 17 HTTP 429 rows from Pass 2 were moved out of `data/cache.jsonl` into `data/muse_429_archive_20261204_pass2.jsonl` (17 rows, SHA-256 `fb8339d280621c0069c38ed573db21b636a1c6dca07dd6f91faa8de502f94188`). The Pass 1 archive `data/muse_429_archive_20261204.jsonl` is unchanged (273 rows, SHA-256 `e2ed5feaf9814c7e43b81445fd99531c479ccc522926bd683393036ceedb9536`). The 5 empty replies with return code 0 stayed in the cache and were not asked again. No prompt, model name, pairing or scoring input changed.
- All 17 retried judgments returned valid replies, collected between `2026-12-05T02:56:22Z` and `2026-12-05T02:59:45Z`. Completion was recorded at `2026-12-05T02:59:46Z`, and `data/manifest.json` was refreshed after it.
- Final records (1,728): 1,567 `ok`, 156 `delivery`, 5 `failed` (empty Muse replies, return code 0). HTTP 429 rows remaining in `data/cache.jsonl`: 0.
- By judge: Claude Opus 5.5 524 ok, 52 delivery, 0 failed; GPT 6 Astra 524 ok, 52 delivery, 0 failed; Muse Wonder 519 ok, 52 delivery, 5 failed.
- Keys of the 5 empty replies are listed in `data/runtime.json` (`resume_20261204_pass2.blocker.non_quota_empty_stdout_keys`) and in `data/unreadable_replies.csv`.
- Final `data/cache.jsonl`: 1,794 rows (6 controls, 72 drafts, 144 revisions, 1,572 pair calls), SHA-256 `814e5ea7bf637a1d33cd79bd98f2a9432a73cd0b1621f6ed0a3bebd7d7414348`. The 290 archived quota refusals are not part of this count.

## 7. Models, CLI versions, tracing and spend

- Producers: `gpt-6.1-sol` (`codex exec`), `claude-opus-5-5` (`claude -p`), `muse-wonder-full-1.0` (`muse exec`). Judges: `gpt-6-astra`, `claude-opus-5-5`, `muse-wonder-full-1.0`. Only the Claude CLI returned a model name (`claude-opus-5-5`, 598 calls); none returned a dated slug.
- CLI versions on 2026-10-22: `codex-cli 0.160.1`, `claude 2.1.296 (Claude Code)`, `Muse Code 1.4.11 (1.4.11-R6667.1)`. Recorded at the 2026-12-04 resume: `codex-cli 0.160.1`, `claude 2.1.332 (Claude Code)`, `Muse Code 1.4.25 (1.4.25-R9361.1)`. No separate version record was made for Pass 2 or Pass 3.
- Fixture author: `qwen/qwen3.5-397b-a17b-20260216` through OpenRouter (providers recorded in `data/author_cache.jsonl`: StreamLake, Parasail, Venice, AtlasCloud).
- Langfuse: the local instance did not answer its health check at the 2026-12-04 resume or at the offline analysis on 2026-12-05 (UTC). The frozen collector has no tracing helper, so no call from this notebook was traced during collection. A backfill with `D:\projects\langfuse\backfill\backfill_traces.py` is still to be run once Langfuse is up.
- Spend: Claude Opus 5.5 list-price equivalent reported by the CLI \$193.71 (\$0.06 controls; \$25.86 generation, of which \$8.27 drafts and \$17.59 revisions; \$167.79 paired judging). Qwen3.5-397B-A17B fixture authoring \$0.0893 (11 calls). GPT and Muse dollar costs are not exposed by their CLIs.

## 8. Analysis record (written after collection)

- The frozen design fixed win credit, the order of averaging, the family-stratified bootstrap, delivery outcomes, the rendered-pairs sensitivity, per-judge, other-vendor, order and style diagnostics, and the six preset example panels.
- Deviation: the frozen failure policy says incomplete judge panels stay missing and prevent a complete-study claim. Five Muse replies are missing, so the three-judge panel is reported as incomplete. The analysis was run anyway: no vote is filled in, and for those five (pair, judge) cells the one returned order is used in the primary average. The earlier notebook draft stopped with an assertion on any missing judgment; that assertion was replaced by explicit status counts.
- Added after seeing the data: analyses that drop the 5 pairs with a missing order, that use only the GPT 6 Astra and Claude judges, and that restrict feature pairs to decks generated in the same session; the end-to-end, unanimous, split-judge and text-overlap examples (chosen after reading results).
- A coding error in the preset panel summaries (they printed credit for the deck without the added feature) was found and fixed before the first commit of the finished analysis. Pooled feature results were computed by separate code and were not affected.
- Offline execution makes no model calls and leaves `data/cache.jsonl` unchanged.
