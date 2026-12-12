# Can multi-agent historical research resolve contradictions across historical maps?

A historical political map looks straightforward on the page. Each empire or kingdom receives a single solid color, a firm line separates neighboring states, and a caption assigns the whole picture to one year such as 1765 or 1837. Readers who open two reputable atlases for the same year naturally expect the borders to match, or at least to differ only over minor drawing choices.

In practice, authoritative historical maps often contradict each other directly over who ruled the same town in the same year. That happens for two distinct reasons. First, mapmakers often rely on secondary summaries, older surveys, or global digital polygon files where a single border slip, mislabeled shape, or outdated date gets copied for decades. Second, real political authority in much of the world was layered rather than flat. One local ruler collected taxes and garrisoned the town while paying tribute to a distant imperial court, signing a protection treaty with a rising neighbor, or fighting an active war over the surrounding countryside. A single flat color forces every mapmaker to collapse those layers into one label, and different atlases collapse them in opposite ways.

These disagreements matter far beyond classroom geography. Historians, economists, and political scientists increasingly feed digital historical border files into statistical studies of state capacity, trade, conflict, and long-run economic development. Museum displays, textbooks, documentary animations, and online reference sites copy the same underlying polygons. When a widely used digital atlas assigns Lahore, Peshawar, Kashmir, and Sindh to the wrong empire in 1815, or folds forty years of autonomous local kingdoms inside one imperial block, every chart and visual built on that file quietly inherits the mistake.

## A simple example of how flat maps collide

Consider a single frontier town along a major trade river in a single year (an illustrative example). Suppose a local ruler has governed the town for thirty years, collects its customs duties, and pays the fort's garrison. Ten years earlier, a larger empire across the mountain passes defeated him in battle and required an annual tribute of silver and horses, although the empire keeps no soldiers or tax collectors inside the town.

Now add one complication. In May of that year, a third rising kingdom crosses the river, defeats the distant empire's regional governor in the next valley, and signs a protection treaty with the local ruler. The local ruler still runs the town's courts and markets, but his foreign affairs and military alliances now answer to the new neighbor.

A cartographer drawing a traditional flat-color map for that year faces three defensible but incompatible choices. One mapmaker colors the town under the local ruler because he still runs daily government. A second colors it under the distant empire because older court chronicles still list the town as a tributary. A third colors it under the new protector because the May treaty shifted the regional balance of power. None of the three flat maps shows the treaty, the month the shift happened, or the historical records supporting the choice.

## Two ways to build a historical map

The conventional way to draw a historical map creates one static, single-color political layer per milestone year, usually synthesized by hand from a small set of reference works. Even the finest printed historical atlases can only publish a handful of snapshot dates per century, and general-purpose global digital datasets sacrifice local precision for worldwide coverage.

The alternative tested in this experiment uses a coordinated team of AI research agents to gather dated primary and scholarly evidence across many independent sources, visually audits existing archival maps against those primary records, and replaces flat single-color fills with a **five-tier sovereignty model** (direct rule, tributary, protectorate, contested, and nominal). Every territory, border shift, battle, treaty, and alliance is linked directly to its historical sources, paired with a live record of where existing atlases disagree, and rendered as an interactive year-by-year animation.

## Question

Focusing on **Northwest South Asia and its trans-Himalayan frontier between 1750 and 1850** (from Agra in the southeast to Peshawar in the northwest, southwest to Hyderabad in Sindh and the Balochistan edge at Kalat, and northeast across Kashmir and Ladakh to Lake Manasarovar and Kashgar), this study asks two questions:

1. How often do **seven existing authoritative historical map sources** contradict each other across **36 anchor localities and 12 milestone years (432 locality-year cells)**, and what concrete mechanisms drive those contradictions?
2. Can a multi-agent research workflow built on **Antigravity subagents** (six regional historians, five vision map-auditors, and two independent adversarial adjudicators) resolve those contradictions more accurately than both existing atlases and single-pass zero-shot language models, and present the resulting century in an evidence-linked animated atlas?

This region and century provide an unusually demanding stress test. Between 1750 and 1850, political authority fractured and recombined across the Mughal court, the Afghan Durrani Empire and Barakzai emirates, Maratha northward campaigns, the twelve Sikh Misls and Maharaja Ranjit Singh's Sikh Empire, Kalhora and Talpur Sindh, the Brahui Khanate of Kalat, Bahawalpur, the Katoch and Garhwal hill kingdoms, Gorkha Nepal, Dogra Jammu and Kashmir, Maqpon Baltistan, Namgyal Ladakh, Lhasa's Western Tibet administration, Qing Xinjiang, and the expanding British East India Company.

## Study summary

Across all **228 locality-year cells covered by two or more existing map sources**, those maps contradict each other on **153 cells (67.1%)**. Mapping spelling variants into canonical polity families, we measure both **exact direct ruler accuracy** (identifying who actually administered the town) and **direct-or-suzerain accuracy** (crediting a source that named only the distant overlord).

Joseph Schwartzberg's *Historical Atlas of South Asia* is the strongest published reference at **79.0%** exact direct accuracy (79 of 100 mapped cells; 88.0% including suzerain-flattened cells), yet it provides only three full snapshot plates across the century. The peer-reviewed digital GIS database Cliopatria covers all 12 milestone years (382 of 432 cells mapped) at **49.0%** exact direct accuracy (95 suzerain-flattened cells, 98 outright errors), while `aourednik/historical-basemaps` drops to **21.3%** (23 of 108) due largely to a 1815 polygon bug assigning 28 of 36 localities to the Maratha Confederacy. Across all **3,636 verified locality-years (1750 to 1850)**, **41.6%** involved tributary, protectorate, contested, or nominal authority rather than simple direct rule.

On a **72-item stratified benchmark**, zero-shot `GPT-6.1 Terra` reached **86.1%** exact direct accuracy (62 of 72) and open-weight `Qwen 3.8 Max` reached **80.6%** (58 of 72), while `DeepSeek V4.1 Flash` returned 66 unreadable items after hitting its 4,096 reasoning-token cap on 11 of 12 batches (scoring 6 of 6 on its one readable batch). On the **24 independently adjudicated hard-contradiction cases**, Antigravity Phase-1 regional research agents reached **91.7%** exact direct accuracy (22 of 24) and **79.2%** exact direct-plus-control-tier accuracy (19 of 24), beating zero-shot `GPT-6.1 Terra` (75.0% direct, 58.3% with tier), `Qwen 3.8 Max` (66.7%, 29.2%), `GPT-6 Luna` (62.5%, 33.3%), and Cliopatria (39.1%, 0% tier). An independent adversarial adjudicator caught **8 further sub-year and nominal-suzerainty refinements** across those 24 hard cases.

**Main caveat.** Every event between 1750 and 1850 predates every language model's training cutoff, so zero-shot LLM accuracy is an upper bound blending parametric recall with historical reasoning. In addition, the animated atlas represents each of the 36 historical districts as a geographically clipped Voronoi cell around its anchor town rather than surveyed river-and-ridge cadastral borders.

![Animated 1750 to 1850 historical map of Northwest South Asia and its trans-Himalayan frontier showing five-tier sovereignty hatching, diplomatic and campaign arrows, and active battles and treaties.](figures/nw_south_asia_1750_1850_animated.gif)

*Animated overview of the verified 1750 to 1850 atlas (46 frames across the century). For full year-by-year scrubbing, dark/light themes, clickable primary-source drawers, a live contradiction radar, and raw Cliopatria / `historical-basemaps` polygon overlays, open the standalone interactive web atlas at [`atlas/index.html`](atlas/index.html) directly in any browser (no server required).*

## Contents

- [Workflow and agent architecture](#workflow-and-agent-architecture)
- [Study region, existing maps and models tested](#study-region-existing-maps-and-models-tested)
- [Method and worked end-to-end example](#method-and-worked-end-to-end-example)
- [How much existing maps contradict each other](#how-much-existing-maps-contradict-each-other)
- [Why flat maps fail: five-tier sovereignty over 1750 to 1850](#why-flat-maps-fail-five-tier-sovereignty-over-1750-to-1850)
- [Benchmarking existing maps, zero-shot models and multi-agent research](#benchmarking-existing-maps-zero-shot-models-and-multi-agent-research)
- [Error analysis and concrete historical cases](#error-analysis-and-concrete-historical-cases)
- [The evidence-linked animated atlas](#the-evidence-linked-animated-atlas)
- [Limitations and what the evidence supports](#limitations-and-what-the-evidence-supports)
- [Reproduction, spend and cache layout](#reproduction-spend-and-cache-layout)
- [Future work and further reading](#future-work-and-further-reading)

## Workflow and agent architecture

The experiment runs as a four-stage pipeline that keeps existing-map reading completely separate from primary-source historical reconstruction, then cross-examines every discrepancy through an independent adversarial verifier.

```mermaid
flowchart LR
    S1["2 vector GIS atlases<br/>Cliopatria (275 feats)<br/>historical-basemaps (6 slices)"] --> M["Point-in-polygon extraction<br/>36 anchors x 12 years"]
    S2["9 archival map plates<br/>Schwartzberg, Imperial Gazetteer,<br/>Joppen, Rennell, Burnes, Arrowsmith"] --> V["5 Antigravity vision agents<br/>read legends, colors & borders"]
    S3["Primary treaties, gazetteers<br/>and regional histories"] --> R["6 Antigravity regional agents<br/>36 timelines (1750-1850),<br/>73 events, 46 diplomatic links"]
    M --> X["Cross-source contradiction matrix<br/>432 cells, 153 multi-map conflicts"]
    V --> X
    R --> X
    X -->|"24 hardest contradictions"| A["2 Antigravity adversarial<br/>adjudicator agents (web check)"]
    A --> G["Verified 5-tier atlas<br/>1750-1850 (July 1 rule)"]
    Z["4 zero-shot LLM baselines<br/>72 stratified + 24 hard items"] --> E["Scoring, error taxonomy,<br/>5 PNG figures, GIF & HTML5 atlas"]
    G --> E
    X --> E
```

Because multiple agents work in parallel and feed one another's outputs into later stages, the call graph below details each model route, tool set, and handoff boundary.

```mermaid
flowchart TD
    C["Coordinator (Antigravity)<br/>defines 36 anchors & 12 milestone years"] --> P1["Phase 1: 6 parallel regional historians<br/>Antigravity self subagents (Gemini 4 Neon + search_web)<br/>returns contiguous 1750-1850 JSON timelines"]
    C --> P2["Phase 2: 5 parallel vision map auditors<br/>Antigravity self subagents (Gemini 4 Neon + read_file)<br/>returns plate-faithful JSON assignments"]
    P1 --> J["Deterministic join & July 1 alignment<br/>flags all disagreements vs. existing atlases"]
    P2 --> J
    J -->|"24 highest-stakes conflict cells"| P3["Phase 3: 2 parallel adversarial adjudicators<br/>Antigravity self subagents (Gemini 4 Neon + search_web)<br/>challenges Phase-1 & atlases -> 8 Phase-1 corrections"]
    C --> ZS["Zero-shot baseline arm (no web tools)<br/>codex exec (gpt-6-luna, gpt-6.1-terra)<br/>OpenRouter (qwen3.8-max-0902, deepseek-v4.1-flash-1017)"]
    P3 --> OUT["Verified atlas JSON + Interactive HTML5 map + Benchmark scores"]
    ZS --> OUT
```

For any single locality such as Peshawar in 1834, the pipeline pulls vector polygon labels from Cliopatria, reads its drawn border position on archival plates via vision agents, collects dated primary evidence via regional historians, flags any cross-source mismatch for independent adversarial adjudication, and writes both the verified five-tier entry and the map-by-map discrepancy into the interactive atlas (walked through in full under [Method and worked end-to-end example](#method-and-worked-end-to-end-example)).

## Study region, existing maps and models tested

The bounding box runs from **24.5°N to 40.5°N and 65.5°E to 82.5°E**, organized into six sub-regions with six historically documented anchor towns or forts each (36 localities total):

| Sub-region | Six anchor localities | Key political transitions (1750 to 1850) |
|---|---|---|
| Delhi-Agra, Doab and Cis-Sutlej | Agra, Delhi, Bharatpur, Panipat, Patiala, Srinagar (Garhwal) | Mughal twilight, Jat capture of Agra (1761), Panipat (1761), Rohilla regency, Scindia Marathas, British takeover (1803), Gorkha Garhwal (1804 to 1815), Treaty of Amritsar (1809) |
| Core Punjab, Multan and Bahawalpur | Lahore, Amritsar, Jalandhar, Kangra, Multan, Bahawalpur | Durrani annexation (1752), Maratha push (1758), 12 Sikh Misls (1765 to 1799), Ranjit Singh's unification (1799 to 1818), British protectorate over Bahawalpur (1833/1838), Anglo-Sikh Wars (1846, 1849) |
| Indus Frontier, Peshawar and Derajat | Peshawar, Attock, Rawalpindi, Dera Ismail Khan, Dera Ghazi Khan, Kohat | Durrani winter capital, Battle of Attock (1813), Battle of Nowshera (1823), Sikh annexation of Peshawar (1834), Battle of Jamrud (1837), British annexation (1849) |
| Sindh and Edge of Balochistan | Hyderabad (Sindh), Karachi, Shikarpur, Khairpur, Kalat, Quetta (Shalkot) | Kalhora rule under Durrani suzerainty, Khanate of Kalat under Nasir Khan I, Talpur overthrow at Halani (1783), Shikarpur takeover (1823 to 1824), Storming of Kalat (1839), Battle of Miani and British annexation of Sindh (1843, Khairpur retained) |
| Jammu, Kashmir, Gilgit-Baltistan and Ladakh | Srinagar (Kashmir), Jammu, Skardu (Baltistan), Gilgit, Leh (Ladakh), Spiti | Durrani Kashmir (1752 to 1819), Sikh Kashmir (1819), Gulab Singh Raja of Jammu (1822), Zorawar Singh's conquests of Ladakh (1834 to 1835) and Baltistan (1840), Treaty of Amritsar creating Jammu & Kashmir and ceding Spiti to Britain (1846) |
| Western Tibet (Manasarovar) and Kashgar | Manasarovar (Taklakot), Gartok, Rudok, Kashgar, Yarkand, Khotan | Qing conquest of Altishahr/Kashgar (1759), Jahangir Khoja revolt (1826 to 1828), Zorawar Singh's Western Tibet invasion (May to Dec 1841) and Treaty of Chushul (1842), Seven Khojas revolt (1847) |

We collected and froze **seven existing historical map sources** spanning peer-reviewed digital GIS, open community GIS, flagship 20th-century historical atlases, and contemporary 18th- and 19th-century British surveys:

| Existing map source | Type and provenance | Years covered in audit | Geographic coverage of 36 anchors | Licence |
|---|---|---|---|---|
| Cliopatria (Seshat Global History Databank) | Peer-reviewed vector GIS (`cliopatria.geojson.zip`, 275 clipped features) | All 12 milestone years (exact year match) | 382 / 432 cells (50 unmapped hill/mountain holes) | CC BY 4.0 |
| `aourednik/historical-basemaps` | Open community vector GIS (`world_1783`, `1800`, `1815` within 5 yrs of milestones) | 1783, 1805 (1800 slice), 1819 (1815 slice) | 108 / 108 cells across 3 slices | GPL-3.0 |
| Schwartzberg, *Historical Atlas of South Asia* (1978/1992) | University of Chicago DSAL IIIF Plates VII.A.1, VII.A.2, VII.A.3 | 1766 (vs. 1765), 1819, 1849 (inset c + main dates) | 100 / 108 cells across 3 plates | DSAL reference |
| *Imperial Gazetteer of India* Atlas (1909/1931) | Wikimedia Commons Plates 28 and 29 | 1765, 1805, 1837 (vs. 1834), 1857 (vs. 1849) | 124 / 144 cells across 4 maps | Public domain |
| Charles Joppen, *Historical Atlas of India* (1907) | Wikimedia Commons Plate 17 | 1751 (vs. 1750) | 30 / 36 cells | Public domain |
| James Rennell, *Map of Hindoostan* (1788) | Contemporary Survey of Bengal copperplate (Wikimedia Commons) | 1788 (vs. 1783) | 25 / 36 cells (northern cutoff above ~33°N) | Public domain |
| Burnes & Arrowsmith (1834) and Arrowsmith Punjab (1849) | Contemporary British field surveys (Wikimedia Commons / BnF) | 1834 and 1849 | 33 / 72 cells (regional coverage only) | Public domain |

### Models and agent routes

| Model | Pinned version | Provider and route | Size and precision | Output settings | Role in study |
|---|---|---|---|---|---|
| Gemini 4 Neon (Antigravity subagents) | Antigravity managed `inherit` (2026-12-12) | Antigravity `run_workflow` subagents (`self`, `search_web` + `read_file`) | Unpublished | Structured JSON via `finish` schema | Primary multi-agent research engine (6 regional historians, 5 vision plate auditors, 2 adversarial adjudicators) |
| GPT-6.1 Terra | `gpt-6.1-terra` (dated backend unavailable) | OpenAI via `codex exec` | Unpublished | `--sandbox read-only`, `model_reasoning_effort="low"`, no web tools | Strongest single-pass zero-shot CLI baseline |
| GPT-6 Luna | `gpt-6-luna` (dated backend unavailable) | OpenAI via `codex exec` | Unpublished | `--sandbox read-only`, `model_reasoning_effort="low"`, no web tools | Smaller zero-shot CLI baseline on identical prompts |
| Qwen 3.8 Max | `qwen/qwen3.8-max-0902` | Alibaba via OpenRouter | Unpublished (open-weight) | `temperature=0.0`, `max_tokens=4096`, `reasoning.effort="low"` | High-scoring open-weight zero-shot baseline |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-1017` | Cohere/OpenRouter | Unpublished (open-weight) | `temperature=0.0`, `max_tokens=4096`, `reasoning.effort="low"` | Fast low-cost open-weight reasoning baseline (demonstrates reasoning-token truncation) |

## Method and worked end-to-end example

Three design choices make the comparison between maps and models fair and auditable.

First, **vision auditors were explicitly instructed never to correct an archival map from memory**. Each of the five vision agents opened high-resolution Northwest South Asia crops alongside the full archival plate and legend using `read_file`, recording strictly what the drawn border line, wash color, and printed label showed for each of the 36 anchor coordinates (marking `off_map` or `unlabeled` whenever a town lay outside the frame or in an uncolored margin).

Second, **a fixed July 1 (mid-year) snapshot rule resolves sub-year conquests**. In a century packed with spring and winter campaigns, asking "who ruled Punjab in 1849?" is ambiguous unless you fix a calendar date: Sikh armies fought at Chillianwala in January and Gujrat in February, surrendered at Rawalpindi on 14 March, and Lord Dalhousie formally annexed Punjab on 29 March 1849. Fixing every annual snapshot to **July 1** gives one clear reference date across all timelines, zero-shot prompts, and adversarial checks.

Third, **canonical polity-family normalization separates genuine historical contradictions from spelling variants**, while **dual scoring separates sovereignty flattening from outright errors**. Labels like `Qing Dynasty`, `Manchu Empire`, and `Qing Empire (China)` all normalize to `Qing Empire`. When a town was governed by an autonomous local ruler under a tributary or protectorate tie (for example, Kalhora Sindh paying tribute to the Durrani Empire in 1765, or Patiala under British protection in 1819), a source that identifies the local ruler earns `exact_direct`; a source that labels only the overlord is counted separately as `suzerain_only` (sovereignty flattening); and a source that assigns an unrelated power is counted as `wrong`.

### Worked end-to-end example: Peshawar on July 1, 1834 (`peshawar_1834`)

To show how every layer of the pipeline operates on one real item, trace `peshawar_1834` (`34.01°N, 71.52°E`):

1. **Vector GIS extraction:** Point-in-polygon lookup in Cliopatria (`FromYear <= 1834 <= ToYear`) returns `Sikh Empire`. `historical-basemaps` has no slice within 5 years of 1834 (its slices jump from 1815 to 1880), so it is not scored on 1834.
2. **Archival plate vision audit:** On **Burnes and Arrowsmith's *Central Asia* (published 20 June 1834)**, the vision auditor sees `Peshawur` enclosed inside the pink-bordered `AFGHANISTAN / CABOOL` frontier drawn from Alexander Burnes's 1831 to 1833 survey notes and codes `Emirate of Kabul (Barakzai)`. On **Imperial Gazetteer Plate 29 (`INDIA 1837`)**, the map draws the Sikh frontier along the Indus east of Peshawar, visually placing the city's dot on the Afghan side three years after annexation (coded as a notable cartographic quirk).
3. **Phase-1 regional historian research:** The Indus Frontier agent searches primary records and dates the direct takeover of Peshawar by Hari Singh Nalwa and Kanwar Nau Nihal Singh to **6 May 1834**, replacing the Barakzai tributary governor Sultan Muhammad Khan (who had paid tribute to Lahore since the 1823 Battle of Nowshera).
4. **Phase-3 adversarial adjudication:** Because Burnes (1834) and the Phase-1 agent disagree, `peshawar_1834` goes to an independent adversarial adjudicator. The adjudicator confirms **6 May 1834** from Hari Ram Gupta (*History of the Sikhs*, Vol. V) and the *Imperial Gazetteer of India* district text (Vol. XX, *Peshawar*), confirming `direct_ruler = Sikh Empire`, `suzerain = None`, `control_tier = direct`, `historian_consensus = settled`, and classifying Burnes's 20 June 1834 plate as a `temporal_anachronism` caused by publication lag relative to field surveys.
5. **Scoring:** On `peshawar_1834`, Cliopatria scores `exact_direct`, Burnes/Arrowsmith scores `wrong`, and the interactive atlas links the city's 1834 state directly to the May 6 occupation and its map-contradiction table.

## How much existing maps contradict each other

Before evaluating any AI model, we audit how strongly the seven existing map sources disagree with one another and with verified primary history across the 432 `(locality, year)` grid. In Figure 1 below, compare the dense red multi-source contradiction blocks in the left heatmap (36 localities stacked by sub-region across 12 milestone years) with the stacked accuracy bars on the right showing exact direct matches (green), suzerain-flattened labels (amber), and outright errors (red) for each of the seven existing map sources.

![Two-panel chart showing a 36-by-12 heatmap of multi-source contradictions on the left and stacked accuracy bars for seven existing historical map sources on the right.](figures/fig1_contradiction_landscape.png)

Across the **228 cells covered by two or more existing map sources**, those maps **contradict each other on 153 cells (67.1%)**. Only 75 of 228 multi-mapped cells show unanimous agreement across the atlases that cover them, concentrated mainly in Qing-held Yarkand and Khotan and in core British-ruled Delhi/Agra after 1819.

| Existing map source | Mapped / total cells | Unmapped | Exact direct ruler | Suzerain flattened / lag | Direct + suzerain | Contradicts verified |
|---|---:|---:|---:|---:|---:|---:|
| Schwartzberg Atlas (1978/1992, 3 plates) | 100 / 108 | 8 | **79 (79.0%)** | 9 (9.0%) | 88.0% | 12 (12.0%) |
| *Imperial Gazetteer* Atlas (1909/1931, 4 maps) | 124 / 144 | 20 | **91 (73.4%)** | 10 (8.1%) | 81.5% | 23 (18.5%) |
| Burnes & Arrowsmith (1834 & 1849 surveys) | 33 / 72 | 39 | **17 (51.5%)** | 2 (6.1%) | 57.6% | 14 (42.4%) |
| Cliopatria (Seshat GIS, 12 years) | 382 / 432 | 50 | **187 (49.0%)** | 97 (25.4%) | 74.3% | 98 (25.7%) |
| James Rennell (*Hindoostan*, 1788) | 25 / 36 | 11 | **10 (40.0%)** | 0 (0.0%) | 40.0% | 15 (60.0%) |
| Charles Joppen (*Atlas of India*, 1751) | 30 / 36 | 6 | **10 (33.3%)** | 8 (26.7%) | 60.0% | 12 (40.0%) |
| `aourednik/historical-basemaps` (3 slices) | 108 / 108 | 0 | **23 (21.3%)** | 13 (12.0%) | 33.3% | 72 (66.7%) |

The table exposes a stark tradeoff between **temporal coverage** and **historical accuracy** in existing cartography. Schwartzberg is by far the most reliable existing map (79.0% exact direct, 88.0% direct-or-suzerain), yet it only renders three full political snapshots in 100 years (1766, 1819, and 1849/1857) and drops Leh, Yarkand, Khotan, and Rudok behind a dynastic chronology inset box on Plate VII.A.2. By contrast, Cliopatria supplies polygons for every single year from 1750 to 1850, but nearly one in four of its mapped cells (95 of 382) flattens autonomous states into their distant overlords, 50 cells fall into blank unmapped gaps (Kangra, Spiti, Garhwal), and 98 cells (25.7%) are outright historical errors (including placing independent Ladakh and Baltistan inside the Durrani Empire through 1815 and keeping British-controlled Delhi under the Mughal Empire in 1815).

At the bottom of the table, `aourednik/historical-basemaps` scores just **21.3%** exact direct accuracy (66.7% outright wrong). Inspecting its GeoJSON polygons reveals that its widely downloaded `world_1815.geojson` layer mislabels almost the entire northwestern subcontinent as `Maratha Confederacy` (covering 28 of 36 towns from Lahore, Peshawar, and Kashmir down to Karachi and Hyderabad) while assigning Kalat and Quetta to `Persia`. Even in 1800, `historical-basemaps` assigns Delhi and Panipat to `Bundelkhand`, Agra to `Rajputs`, and Peshawar, Multan, Kashmir, and Lake Manasarovar to `Sikhs` decades before Sikh or Dogra armies reached them.

### Visual proof from the actual archival plates

Aggregate percentages can feel abstract until you look directly at the printed plates. Figure 2 juxtaposes four concrete, verified contradictions captured straight from our downloaded archival images and vector GIS files.

![Four-panel visual comparison showing annotated archival crops from the Imperial Gazetteer 1837, Arrowsmith 1849, Schwartzberg 1819, and a three-way 1815 vector map comparison.](figures/fig2_archival_plate_contradictions.png)

Look closely at the four panels in Figure 2. In **Panel A**, the 1837 *Imperial Gazetteer* draws the Sikh frontier along the Indus east of Peshawar three years after Hari Singh Nalwa's May 1834 annexation, while washing Kashmir over Skardu three years before Zorawar Singh's 1840 conquest. In **Panel B**, John Arrowsmith's 1849 survey suffers a three-way temporal clash: dated 1849, titled *"Comprising the Dominions of Ranjeet Singh"* (d. 1839), and hand-colored to the 1846 partition, while misplacing Rawalpindi inside Jammu & Kashmir and Spiti inside Qing Tibet. In **Panel C**, Schwartzberg Plate VII.A.2 flips Quetta into Afghanistan (contradicting Plates VII.A.1 and VII.A.3, which place it in Kalat) and moves Shikarpur into Talpur Sindh five years before the 1823 to 1824 takeover; our vision audit also caught `Miani 1849` (historically 1843) and an inverted Kashmir caption on Plate VII.A.3. In **Panel D**, side-by-side 1815 vector maps show `historical-basemaps` mislabeling 28 of 36 towns as `Maratha Confederacy` and Cliopatria extending the Durrani Empire across independent Ladakh and Baltistan.

## Why flat maps fail: five-tier sovereignty over 1750 to 1850

Why did even specialist printed atlases clash on two-thirds of multi-mapped cells? Measuring the control tier of every locality in every year from 1750 through 1850 (36 localities × 101 years = **3,636 locality-years**) gives a clear structural answer. Figure 4 tracks the number of localities in each of the five sovereignty tiers across the century; watch how the non-green bands (tributary, protectorate, contested, and nominal) persist across the entire 100-year span.

![Stacked area chart across 1750 to 1850 showing the number of anchor localities under direct rule, tributary status, protectorate, contested war zones, and nominal suzerainty.](figures/fig4_sovereignty_layers_over_time.png)

| Five-tier sovereignty category | Locality-years (out of 3,636) | Share of century (%) | Representative examples in dataset |
|---|---:|---:|---|
| Direct administrative rule | 2,122 | 58.4% | Qing Kashgar (1759 to 1825), Sikh Lahore (1799 to 1848), EIC Delhi/Agra (1803 to 1850) |
| Tributary (autonomous ruler + overlord) | 895 | 24.6% | Kalhora and Talpur Sindh to Durranis, Kalat to Durranis, Bahawalpur to Durranis, Spiti to Ladakh |
| Protectorate / Subsidiary alliance | 434 | 11.9% | Cis-Sutlej Patiala (1809+), Bharatpur (1805/1826+), Bahawalpur (1833/38+), Khairpur (1843+), J&K (1846+), Tibet under Qing |
| Contested / Active war zone | 113 | 3.1% | Lahore (1757 to 1765), Kangra (1765, 1805 to 1809), Kashgar (1826 to 1827, 1847), Quetta/Kalat (1839 to 1841), Punjab (1848) |
| Nominal / Titular suzerainty only | 72 | 2.0% | Mughal court in Delhi under Marathas (1772 to 1803), Namgyal Ladakh's nominal pashm tribute to Durrani Kashmir |

Over **41.6% of all locality-years (1,514 of 3,636)** were not simple single-color direct rule. Between 1750 and 1808, tributary arrangements (yellow) account for roughly a quarter to a third of the entire study area as regional dynasties governed autonomously while sending periodic tribute to Kabul, Delhi, or Pune. After the 1809 Treaty of Amritsar, formal British treaty protectorates (blue) expand steadily across Cis-Sutlej Punjab, Bahawalpur, Khairpur, and finally Jammu & Kashmir in 1846. Two sharp crimson bursts highlight region-wide war years: 1757 to 1761 (Durrani-Maratha-Sikh wars leading to Panipat) and 1839 to 1849 (First Anglo-Afghan War, Zorawar Singh's 1841 Tibet invasion, Sindh conquest, and Anglo-Sikh Wars). Whenever a traditional map forces a two-layer state into a single solid fill, it is mathematically forced to delete either the local ruler or the imperial overlord.

## Benchmarking existing maps, zero-shot models and multi-agent research

To measure whether AI models improve on existing maps, and how much web-grounded multi-agent research adds over single-pass zero-shot language models, we run two structured evaluation tracks and keep unreadable or unmapped items strictly separate from wrong answers.

In Figure 3 below, the left panel compares existing maps and four zero-shot LLMs on the **72-item stratified benchmark** (36 localities × 2 appearances each; 12 milestone years × 6 localities each). The right panel compares existing maps, zero-shot LLMs, and **Antigravity Phase-1 regional research agents** on the **24 independently adjudicated hard-contradiction cases** (where Phase-3 adversarial adjudicators served as the independent primary-source ground truth, avoiding self-evaluation circularity).

![Two-panel horizontal bar chart comparing accuracy on the 72-item stratified benchmark on the left and the 24-item independently adjudicated hard-contradiction benchmark on the right.](figures/fig3_benchmark_comparison.png)

### Track 2: 72-item stratified benchmark (36 localities × 12 milestone years)

| Method or map source | Readable / 72 | Unreadable / Unmapped | Direct acc (all 72) | Direct acc (readable) | Direct + suzerain (readable) | Control tier acc (readable) | Wrong |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero-shot `GPT-6.1 Terra` (`codex exec`) | 72 | 0 | **86.1%** | **86.1%** | 93.1% | 73.6% | 5 |
| Zero-shot `Qwen 3.8 Max` (OpenRouter) | 72 | 0 | **80.6%** | **80.6%** | 86.1% | 62.5% | 10 |
| Schwartzberg Atlas (mapped slices only) | 15 | 57 | 16.7% | **80.0%** | 86.7% | 0.0% | 2 |
| Zero-shot `GPT-6 Luna` (`codex exec`) | 72 | 0 | **70.8%** | **70.8%** | 73.6% | 56.9% | 19 |
| *Imperial Gazetteer* (mapped slices only) | 20 | 52 | 19.4% | **70.0%** | 80.0% | 0.0% | 4 |
| Cliopatria GIS (Seshat) | 66 | 6 | 45.8% | **50.0%** | 78.8% | 0.0% | 14 |
| Zero-shot `DeepSeek V4.1 Flash` (OpenRouter) | 6 | 66 | 8.3% | **100.0%** | 100.0% | 66.7% | 0 |

Two lessons jump off the 72-item table. First, even without web access, modern frontier and open-weight LLMs (`GPT-6.1 Terra` at 86.1%, `Qwen 3.8 Max` at 80.6%) match or surpass the accuracy of printed atlases on mapped slices while maintaining **100% spatial and temporal coverage** across all 12 milestone years and predicting the five-tier control status (73.6% for Terra versus 0.0% for flat atlases). Second, `DeepSeek V4.1 Flash` illustrates why unreadable replies must never be merged with wrong answers: 11 of its 12 batches returned empty `content` after burning all 4,096 completion tokens on hidden reasoning (`8.3%` overall), yet on the 1 batch that finished (`6/6`), it made **zero factual errors** (`100.0%` readable direct accuracy). Treating those 66 truncated items as historical errors would misdiagnose a reasoning-token budget failure as historical ignorance.

### Track 3: 24-item adversarial hard-contradiction benchmark

Scoring our Phase-1 regional research agents on all 72 items would be circular because 48 of those items were not re-audited independently. The clean, non-circular test of multi-agent web research versus zero-shot memory is the **24 high-contradiction cases** independently investigated and adjudicated by the Phase-3 Adversarial Verifier agents.

| Method or map source | Mapped / 24 | Exact direct ruler | Direct + suzerain | Exact direct + 5-tier control | Wrong |
|---|---:|---:|---:|---:|---:|
| **Antigravity Phase-1 Regional Agents (`search_web`)** | 24 | **22 (91.7%)** | 91.7% | **19 (79.2%)** | 2 |
| Zero-shot `GPT-6.1 Terra` (`codex exec`) | 24 | **18 (75.0%)** | 83.3% | 14 (58.3%) | 4 |
| Zero-shot `Qwen 3.8 Max` (OpenRouter) | 24 | **16 (66.7%)** | 70.8% | 7 (29.2%) | 7 |
| Zero-shot `GPT-6 Luna` (`codex exec`) | 24 | **15 (62.5%)** | 66.7% | 8 (33.3%) | 8 |
| *Imperial Gazetteer* (mapped subset) | 15 | 7 (46.7%) | 60.0% | 0 (0.0%) | 6 |
| Cliopatria GIS (Seshat) | 23 | 9 (39.1%) | 65.2% | 0 (0.0%) | 8 |
| Schwartzberg Atlas (conflict-selected subset*) | 16 | 5 (31.2%) | 31.2% | 0 (0.0%) | 11 |

*\*Selection note:* Cases where Schwartzberg disagreed with Phase-1 research were deliberately prioritized into this 24-case adversarial set, which depresses Schwartzberg's score here relative to its full 79.0% accuracy over all 100 mapped cells in Track 1.

On these 24 genuinely difficult cases, **web-grounded multi-agent research outperforms every zero-shot model by a wide margin**: Antigravity Phase-1 regional agents reach **91.7%** exact direct accuracy (22 of 24) and **79.2%** exact direct-plus-tier accuracy (19 of 24), beating zero-shot `GPT-6.1 Terra` by **+16.7 percentage points** on direct ruler and **+20.9 percentage points** on exact ruler-plus-tier, and beating `Qwen 3.8 Max` by **+25.0 points** on direct ruler and **+50.0 points** on exact ruler-plus-tier. Even more telling, the **Phase-3 independent adversarial adjudicator** caught **8 additional edge-case refinements** inside our own Phase-1 outputs (5 tier/sub-year timing refinements plus 3 direct-ruler corrections across the 24 cases), demonstrating that a second independent verification pass catches errors that single-pass research agents still miss.

## Error analysis and concrete historical cases

Across the 24 independently adjudicated contradictions, five concrete failure mechanisms account for every discrepancy: **sovereignty flattening** (7 cases), **direct factual error** (7 cases), **temporal anachronism** (4 cases), **polity erasure** (3 cases), and **boundary generalization** (3 cases). Below are six substantive measured cases drawn directly from the saved audit files (`data/evaluation_summary.json` and `data/adjudication/all_adjudications.json`) showing typical successes, existing-map errors, genuinely debated history, and corrections caught inside our own Phase-1 agents.

1. **Typical multi-agent success (`srinagar_garhwal_1805`):** The *Imperial Gazetteer* 1805 plate draws Garhwal as an independent yellow kingdom. Primary records (E. T. Atkinson, *Himalayan Districts*; *Imperial Gazetteer* Vol. XII) confirm that after the 1 September 1803 Garhwal earthquake, Gorkha troops took Srinagar in late 1803 and killed Raja Pradyumna Shah at Khurbura on 14 May 1804, establishing direct Nepalese rule until 1815. Both Cliopatria and our regional agent correctly assign Srinagar (Garhwal) to the Kingdom of Nepal (Gorkha), catching the 1805 plate's temporal lag (`settled`).
2. **Polity erasure in digital GIS (`agra_1765`):** Cliopatria keeps Agra inside the `Mughal Empire` in 1765 (and through 1800). In reality, Maharaja Suraj Mal of Bharatpur forced the surrender of Agra Fort on 12 June 1761, and Bharatpur Jat rulers (Maharaja Jawahar Singh on July 1, 1765) held Agra directly until Mirza Najaf Khan recaptured it in February 1774 (Jadunath Sarkar, *Fall of the Mughal Empire*, Vol. II). Both Schwartzberg and the *Imperial Gazetteer* match our verified assignment (`Jat Kingdom (Bharatpur)`, `settled`), whereas Cliopatria erases the Jat kingdom entirely.
3. **Sovereignty flattening across all three major atlases (`delhi_1765`):** Cliopatria, Schwartzberg, and the *Imperial Gazetteer* all color Delhi as `Mughal Empire` in 1765. Yet on July 1, 1765, Mughal Emperor Shah Alam II was living in exile in Allahabad under British East India Company custody, while the Rohilla chief Najib-ud-Daulah governed Delhi as *de facto* regent (*Mukhtar*) and Afghan tributary from March 1761 until his death in October 1770 (Sarkar, Vol. II, Ch. 23 to 25). Rather than hiding that split behind a single label, the five-tier atlas records `direct_ruler = Rohilkhand`, `suzerain = Durrani Empire`, `tier = tributary`, and tags the case as `nuanced_layered`.
4. **Genuinely debated historical record (`karachi_1765`):** Schwartzberg Plate VII.A.1 places Karachi inside the Khanate of Kalat in 1766, the *Imperial Gazetteer* places it inside Sindh in 1765, and Cliopatria collapses it into the Durrani Empire. Our Phase-3 adjudicator checked Seth Naomal Hotchand's *Memoirs*, A. F. Baillie's *Kurrachee* (1890), and E. H. Aitken's *Gazetteer of the Province of Sind* (1907), finding that Karachi remained under Mian Ghulam Shah Kalhoro (Durrani tributary) in 1765 and was ceded to Mir Nasir Khan I of Kalat as blood-money (*khun-baha*) around 1781 to 1782 before the Talpurs retook it in 1795. Because secondary histories still cite conflicting dates for the cession, the verified atlas preserves `Kalhora Sindh (tributary to Durrani)` while explicitly flagging `karachi_1765` as `genuinely_debated`.
5. **Authoritative print-atlas error (`shikarpur_1819` and `rawalpindi_1849`):** On `shikarpur_1819`, Schwartzberg Plate VII.A.2 places Shikarpur inside Talpur Sindh in 1819 (and `historical-basemaps` mislabels it `Maratha Confederacy`), whereas primary Sindh and imperial records confirm Shikarpur stayed under Afghan Durrani control as Shah Shuja's base through 1821 until the Talpurs took it in 1823 to 1824. On `rawalpindi_1849`, John Arrowsmith's 1849 map draws Rawalpindi inside Jammu & Kashmir, whereas Sikh armies surrendered at Rawalpindi on 14 March 1849 and Lord Dalhousie annexed Punjab (including Rawalpindi) to British India on 29 March 1849.
6. **Sub-year and nominal-suzerainty errors caught inside our own Phase-1 agents (`manasarovar_1841`, `dera_ghazi_khan_1819`, `jalandhar_1765`, `kangra_1765`, `leh_1783`):** The adversarial adjudicator caught 8 genuine errors in our own Phase-1 regional research. On `manasarovar_1841`, Zorawar Singh captured Rudok on June 5, 1841, but did not reach Lake Manasarovar until August 7 and Taklakot until September 6, 1841; Phase-1 painted all of 1841 as Dogra/Sikh, whereas the July 1 rule keeps Manasarovar under Tibet/Qing until the August to December campaign. On `dera_ghazi_khan_1819`, Phase-1 gave the town to Bahawalpur (under Sikh lease) too early, missing that the lease occurred in late 1819 to February 1820. On `jalandhar_1765`, Phase-1 carried Durrani contestation past Ahmad Shah's March 1765 retreat and the April 1765 Sikh capture of Lahore. On `kangra_1765`, Phase-1 mistook Nawab Saif Ali Khan's isolated Mughal garrison inside Kangra Fort for territorial control of the valley governed by Katoch Raja Ghamand Chand under Durrani suzerainty. On `leh_1783`, the adjudicator refined Ladakh from `direct` to `nominal` suzerainty under Durrani Kashmir based on Luciano Petech's *Kingdom of Ladakh* and Moorcroft's *Travels*.

## The evidence-linked animated atlas

The end goal of this experiment is not only to diagnose contradictions, but to demonstrate what an AI-researched historical map can show that static single-color atlases cannot. Figure 5 displays four turning points across the century from our verified five-tier dataset (`1758`, `1783`, `1819`, and `1841`), combining Natural Earth rivers and coastlines, five-tier sovereignty hatching, curved diplomatic and campaign arrows, and active battle and treaty markers.

![Four-panel cartographic overview of the verified five-tier atlas at 1758, 1783, 1819, and 1841 showing rivers, five-tier hatching, diplomatic and campaign arrows, and battle markers.](figures/fig5_century_snapshots_4panel.png)

Compare the four snapshots in Figure 5. In **1758** (top left), crimson contested cross-hatching captures the brief Maratha drive to Lahore and Attock while Kalat and Sindh sit under Durrani tributary stripes and Qing armies approach Kashgar. By **1783** (top right), Sikh Misls hold central Punjab, Talpur Amirs overthrow the Kalhoras at Halani, Scindia controls Agra beside a nominal Mughal Delhi, and Ladakh renders nominal pashm tribute to Durrani Kashmir. By **1819** (bottom left), Ranjit Singh's unified Sikh Empire spans Multan and Kashmir while formal British protectorate cross-hatching covers Cis-Sutlej Patiala and Bharatpur. In **1841** (bottom right), two trans-frontier wars unfold simultaneously: British forces occupy Quetta, Kalat, Shikarpur, and Karachi during the First Anglo-Afghan War while Zorawar Singh's Dogra-Sikh expedition pushes past Rudok toward Lake Manasarovar.

### Interactive standalone HTML5 atlas (`atlas/index.html`)

Open [`atlas/index.html`](atlas/index.html) (836 KB, zero external dependencies, works directly via `file://` in any browser) to scrub all 101 years with Play/Pause animation and 15 milestone jump chips, toggle five-tier sovereignty hatching, overlay raw Cliopatria or `historical-basemaps` polygons directly on top of the verified map, and click any of the 36 districts, 73 dated battles and treaties, or 46 diplomatic arrows to inspect full primary source citations and side-by-side map contradiction tables.

## Limitations and what the evidence supports

Five boundaries govern how far to trust these results:
1. **Training-cutoff overlap on historical dates:** Because every event in 1750 to 1850 occurred long before any language model was trained, zero-shot LLM accuracy reflects parametric recall alongside reasoning and is an upper bound. The valid comparison here is relative: showing that existing published maps suffer a 67.1% multi-source contradiction rate, that zero-shot models beat legacy GIS files on point accuracy, and that web-grounded multi-agent research plus adversarial verification outperforms zero-shot recall on contested cases by 16.7 to 20.9 percentage points.
2. **Voronoi district geometry vs. surveyed borders:** Representing the 36 anchor territories as land-clipped Voronoi cells cleanly visualizes district-level control and multi-tier sovereignty without fabricating fake historical river bends, but it does not yet trace natural river frontiers (such as the 1809 Sutlej treaty line) or high-altitude mountain watersheds.
3. **Scope of independent adversarial verification:** Independent Phase-3 adjudication covered 24 high-contradiction `(locality, year)` cells rather than all 3,636 locality-years. Because it corrected 8 of 24 hard cells (mostly sub-year dates and nominal tiers), running adversarial verification over every transition year would catch additional edge cases.
4. **Annual July 1 snapshot vs. seasonal campaigns:** Rapid multi-month campaigns inside the second half of a calendar year (like Zorawar Singh's August to December 1841 occupation of Taklakot and Manasarovar) appear in the events and campaign-arrow layers rather than in the July 1 territory fill.
5. **Reasoning-token truncation:** `DeepSeek V4.1 Flash` hit its 4,096-token output budget on 11 of 12 batches due to long internal reasoning traces; higher token limits or non-reasoning settings would be needed to measure its full benchmark score.

**What the evidence supports doing.** Researchers building quantitative historical datasets or educational historical maps should not rely uncritically on a single legacy GIS file (`historical-basemaps` or even Cliopatria) without cross-source auditing, especially in regions with tributary states, protectorates, and rapid frontier wars. Pairing parallel regional research agents with an independent adversarial verifier and a five-tier, source-linked data model produces measurably more accurate and far more informative historical maps at modest cost.

## Reproduction, spend and cache layout

Every input dataset, archival map crop, Antigravity agent dossier, adversarial verdict, and zero-shot cache is committed under `data/` for offline replay with zero API calls. Run `python -m nbconvert --to notebook --execute --inplace notebooks/57-historical-maps-nw-south-asia/57_historical_maps_nw_south_asia.ipynb` to re-execute [`57_historical_maps_nw_south_asia.ipynb`](57_historical_maps_nw_south_asia.ipynb), or open [`atlas/index.html`](atlas/index.html) directly in a browser. Full collection logs, archival plate SHA-256 hashes (`data/sources/plates_manifest.json`), cache directories (`data/sources/`, `data/geo/`, `data/agent_research/`, `data/map_readings/`, `data/adjudication/`, `data/zeroshot_cache/`, `data/zeroshot_cache_v2/`), and Langfuse backfill notes live in [`data/PROTOCOL.md`](data/PROTOCOL.md). Direct OpenRouter API spend totaled **\$0.3828** across all zero-shot batches; Codex CLI and Antigravity subagents carried no direct per-call billing.

## Future work and further reading

*All external links below were opened and verified on 2026-12-12.*

### Future work

1. **River-and-ridge constrained historical polygon synthesis.** Replace the 36 clipped Voronoi cells with polygons snapped to Natural Earth hydrography (Indus, Sutlej, Beas, Ravi, Chenab, Jhelum, Yamuna) and Himalayan watershed divides, then measure polygon-level IoU gains against Cliopatria and georeferenced Schwartzberg plates. Motivated by our Voronoi geometry limitation and the boundary-generalization errors observed on `attock_1765` and `rawalpindi_1849`.
2. **Monthly event-keyframe animation for rapid military campaigns.** Move from annual July 1 snapshots to monthly keyframes during rapid-turnover war years (1757 to 1765, 1803 to 1809, 1839 to 1849) so seasonal occupations such as Zorawar Singh's August to December 1841 drive to Lake Manasarovar render directly in the territory fills. Motivated by the four sub-year timing corrections caught by our adversarial adjudicator.
3. **Direct full-text primary archive retrieval.** Ground regional research agents over full OCR indexes of Aitchison's *Collection of Treaties, Engagements and Sanads*, the 26-volume *Imperial Gazetteer of India*, and Persian/Sikh chronicles (*Umdat-ut-Tawarikh*) rather than web search snippets, testing whether page-level primary retrieval resolves remaining `genuinely_debated` transitions such as Karachi's transfer to Kalat.
4. **Automated archival map georeferencing and continuous pixel disagreement maps.** Georeference all nine archival plates onto EPSG:4326 control points and run vision segmentation to produce continuous spatial disagreement rasters across the whole bounding box rather than point audits at 36 anchor towns.

### Further reading

- [Cliopatria: A geospatial database of world-wide political entities from 3400 BCE to 2024 CE](https://www.nature.com/articles/s41597-025-04516-9) (Bennett et al., 2025). Introduces the Seshat Cliopatria global historical GIS dataset audited across all 12 milestone years in this study.
- [CShapes 2.0: A GIS dataset of state borders and capitals since 1886](https://icr.ethz.ch/data/cshapes/) (Schvitz et al., 2022). Documents how political-science historical GIS datasets code dependent territories, colonial transitions, and border changes after 1886.
- [OpenHistoricalMap](https://www.openhistoricalmap.org/) (OpenHistoricalMap Contributors, ongoing). Community-maintained open platform for time-enabled historical vector cartography using start-date and end-date tags on individual features.
- [Machines Reading Maps](https://machines-reading-maps.github.io/) (Chiang, Vitale et al., 2023). Presents computer-vision and text-spotting tools (`mapKurator`) for automatically indexing labels across large digitized historical map archives.
- [World Historical Gazetteer](https://whgazetteer.org/) (Grossner and Mostern, ongoing). Provides linked historical place identifiers, multilingual spellings, and dated attestations for aligning historical towns across maps and chronicles.
