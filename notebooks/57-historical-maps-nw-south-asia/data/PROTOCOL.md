# Protocol history: Notebook 57 (historical-maps-nw-south-asia)

This file records collection dates, data provenance, agent runs, baseline settings, token-budget recoveries, and spend for Notebook 57.

## 2026-12-12: Study registration and scope

- **Claim issue:** #153 (`Notebook 57: historical-maps-nw-south-asia`), branch `add-57-historical-maps-nw-south-asia`.
- **Geographic window:** `24.5°N` to `40.5°N`, `65.5°E` to `82.5°E`, anchored by 36 localities across 6 sub-regions (`delhi_cis_sutlej`, `punjab_multan`, `indus_peshawar`, `sindh_balochistan`, `kashmir_ladakh`, `tibet_kashgar`).
- **Temporal window:** 1750 to 1850 inclusive (101 annual slices), with 12 milestone benchmark years (`1750, 1758, 1761, 1765, 1783, 1795, 1805, 1809, 1819, 1834, 1841, 1849`).
- **Snapshot convention amendment (2026-12-12):** During cross-source alignment, transition years containing sub-year military conquests (such as the March 29, 1849 British annexation of Punjab and the August-September 1841 Dogra arrival at Lake Manasarovar) created ambiguity when an earlier rule preferred any overlapping `contested` interval. The evaluation rule was fixed to **July 1 (mid-year)** political status across all timelines, zero-shot prompts, and adversarial adjudications.

## 2026-12-12: Downloaded public datasets and archival plates

- **Cliopatria (Seshat Global History Databank):** Downloaded `cliopatria.geojson.zip` from `Seshat-Global-History-Databank/cliopatria` (`main`), filtered to `FromYear <= 1850` and `ToYear >= 1750`, clipped to `[64.5, 24.0, 83.5, 41.0]` (`275` features saved to `data/sources/cliopatria_nw_1750_1850.geojson`, CC BY 4.0). `RELATION` wrapper polygons (such as `(Kingdom of Hawaï'i nominally subject to British Empire)`) and umbrella `(British Empire)` wrappers were excluded when a specific constituent polity (`British East India Company`) was present.
- **`aourednik/historical-basemaps`:** Downloaded `world_1700.geojson`, `world_1715.geojson`, `world_1783.geojson`, `world_1800.geojson`, `world_1815.geojson`, and `world_1880.geojson` from `aourednik/historical-basemaps` (`master`), clipped to the study box (GPL-3.0). Only slices within 5 years of a milestone year were scored (`1783 -> 1783`, `1800 -> 1805`, `1815 -> 1819`).
- **Natural Earth 1:10m / 1:50m cartographic layers:** Clipped rivers, lakes, land, ocean, coastline, and modern reference boundaries from `nvkelso/natural-earth-vector` (Public Domain) saved under `data/geo/`.
- **Archival map plates (9 images, SHA-256 recorded in `data/sources/plates_manifest.json`):**
  - Schwartzberg, *A Historical Atlas of South Asia* (Univ. of Chicago DSAL IIIF): Plates VII.A.1 (`091.tif`), VII.A.2 (`092.tif`), VII.A.3 (`093.tif`), downloaded at 1800px width.
  - *Imperial Gazetteer of India* Atlas (Vol. XXVI, 1931 revised edition, Wikimedia Commons, Public Domain): Plate 28 (`1765`, `1805`) and Plate 29 (`1837`, `1857`).
  - Charles Joppen, *Historical Atlas of India* (1907, Wikimedia Commons, Public Domain): `India in 1751`.
  - James Rennell, *A Map of Hindoostan, or the Mogul Empire* (1788, Wikimedia Commons, Public Domain).
  - Alexander Burnes & John Arrowsmith, *Central Asia* (20 June 1834, Wikimedia Commons / BnF, Public Domain).
  - John Arrowsmith, *Map of the Punjab, Kashmir, Iskardu, & Ladakh* (1849, Wikimedia Commons, Public Domain).

## 2026-12-12: Antigravity subagent workflows

Per owner instruction ("We use antigravity subagents mostly for the research"), historical research, archival plate visual auditing, and adversarial contradiction adjudication were run through Antigravity `run_workflow` subagents (inheriting Gemini 4 Neon with `search_web` and `read_file` tools; subagent sessions do not report token counts or per-call USD pricing):

1. **Phase 1 (Regional historical research):** 6 parallel Antigravity subagents (1 per sub-region, 6m29s wall time) producing 36 contiguous 1750-1850 timelines (238 sovereignty intervals, 0 year gaps), 73 dated wars/treaties/annexations, and 46 diplomatic/campaign links (`data/agent_research/all_regions_research.json`).
2. **Phase 2 (Visual audit of 9 archival map plates):** 5 parallel Antigravity vision subagents (12m29s wall time) inspecting cropped and full plates directly via `read_file` (`data/map_readings/all_archival_readings.json`).
3. **Phase 3 (Adversarial contradiction adjudication):** 2 parallel Antigravity verifier subagents (8m00s wall time) auditing 24 high-contradiction `(locality, year)` cells with fresh `search_web` checks against primary treaties and gazetteers (`data/adjudication/all_adjudications.json`). The adjudicator confirmed 16 Phase-1 entries and corrected 8 (`jalandhar_1765`, `kangra_1765`, `rawalpindi_1765`, `patiala_1805`, `rawalpindi_1849`, `dera_ghazi_khan_1819`, `leh_1783`, `manasarovar_1841`).

## 2026-12-12: Zero-shot baseline runs, recovery, and spend

- **Langfuse tracing:** Checked `http://localhost:3300/api/public/health` before collection; Langfuse was stopped (`LANGFUSE_ON = False`), so tracing was skipped silently per repo rules. All request/response payloads are cached under `data/zeroshot_cache/` and `data/zeroshot_cache_v2/` for later backfill via `python D:\projects\langfuse\backfill\backfill_traces.py`.
- **v1 OpenRouter run (`data/zeroshot_cache/`):** `qwen/qwen3.8-max-0902` (12 batches, `$0.1016`) and `deepseek/deepseek-v4.1-flash-1017` (12 batches, `$0.0036`) were called with `max_tokens=1200`. Both reasoning models spent all 1,200 completion tokens on internal reasoning (`reasoning_tokens=1200`), yielding `0/12` readable JSON outputs.
- **v2 OpenRouter run (`data/zeroshot_cache_v2/`):** Re-ran with `max_tokens=4096` and `reasoning={"effort": "low"}`. `qwen/qwen3.8-max-0902` returned `12/12` readable batches (`72/72` items, `$0.1531`). `deepseek/deepseek-v4.1-flash-1017` still exceeded 4,096 reasoning tokens on `11/12` batches (`6/72` readable items, `$0.0147`); kept in results with unreadable counts reported separately.
- **Codex CLI runs (`data/zeroshot_cache_v2/`):** Called `codex.cmd exec` with `--sandbox read-only -c model_reasoning_effort="low"` and tool-use disabled in prompt. `gpt-6-luna` (`12/12` batches, 38s) and `gpt-6.1-terra` (`12/12` batches, 36s) returned `72/72` readable items each.
- **Hard-24 zero-shot runs (`data/zeroshot_cache_v2/hard24*`):** `gpt-6-luna` and `gpt-6.1-terra` returned `24/24` items in single batches. A single 24-item batch for `qwen/qwen3.8-max-0902` hit `max_tokens=6000` (`$0.0387`, empty); re-running in `4 x 6` item batches succeeded `24/24` (`$0.0711`).
- **Total direct OpenRouter API spend (including v1/single-batch retries):** `$0.3828` (`$0.1052` v1 + `$0.1678` v2 72-item + `$0.1098` hard-24). Codex CLI and Antigravity subagent calls carried no direct per-call API billing.
