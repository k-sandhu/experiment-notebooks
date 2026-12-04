# Cutting long permits and filings into pieces a search can find

A cement plant in Atlanta runs under a 44-page Georgia air permit spelling out its emission limits and inspection duties. Suppose an engineer asks how often the plant's dust filters, called baghouses, must be checked for visible smoke. The answer sits in condition 5.2.1 on page 12: once each day the plant operates.

Teams managing dozens of long permits and utility filings put them behind a search tool. That tool slices each PDF into chunks of a few hundred words, converts chunks and questions into meaning-based number lists called embeddings, and returns the closest matches. Where those cuts land decides whether a reader gets a complete rule or a clipped fragment.

Consider a simplified passage from the Georgia permit under a 400-token cap, roughly 300 words. Section 5.1 sets general monitoring rules, and section 5.2 opens specific rules with condition 5.2.1 on daily baghouse checks. Cutting right before section 5.2 keeps the heading and rule together.

Cutting blindly every 400 tokens can glue an earlier section onto the start of 5.2.1 and push the rest into the next chunk. Yet cutting at every heading brings its own risk: when an answer spans a cover caption and title, or a table row and the next heading, a strict break splits the evidence in two.

Simple cutters split by length or blank lines for free. Content-aware cutters score each paragraph on how likely it is to open a new section, then pass those scores to one shared optimizer under the 400-token cap. This study compares two free rules, a heading detector and a topic-change score, against OpenAI's paid Decisions API, which reads a window of text and estimates a start probability for each paragraph.

## The question and headline results

Across 12 public US regulatory filings covering 1,306 pages and 694,127 tokens, do chunks placed by the Decisions API follow real sections better than free cutters based on length, headings, or topic change? And does cleaner chunking help search find or keep whole the passages behind 276 question-quote pairs?

- On the four bookmarked PDFs covering 506 starts, the Decisions API ranked true starts highest at 0.35 mean average precision, versus 0.21 for headings and 0.20 for topic change, where random order scores about 0.10. Its chunks cut near 77% of starts and mixed two sections in 6% of chunks, versus 26% and 28% for Fixed tokens.
- Search stayed flat across all 12 PDFs: the share of quotes found in the top five hits, called Recall@5, landed between 0.50 and 0.55 for every cutter with overlapping 95% uncertainty ranges of about plus or minus 0.06. All five found the same 86 pairs and missed the same 84.
- Decisions + DP kept 101 of 129 short quotes whole (78%), versus 91% to 93% for the others. One repeated Con Edison cover page caused 18 of its 28 splits; across the 47 distinct short quotes, it kept 41 whole versus 42 to 45.
- All 278 Decisions API calls returned readable probabilities for all 8,713 candidate paragraphs, with zero refusals or format failures.

For the Atlanta cement plant, paying USD 0.39 per million document tokens buys cleaner, section-aligned chunks for reading and citing, without finding the baghouse rule more often than free token cutting.

Main caveat: section scores rely on four PDFs with partial publisher bookmarks, the question bank repeats cover quotes and uses templated prompts, and the filings date from 2021 to 2026 with no recorded model cutoffs, so treat these scores as an upper bound.

## How the test worked

The test set holds 12 public US regulatory PDFs spanning water, air, and waste permits, utility rate filings, a settlement, a vehicle recall, a nursing-home inspection, and a pesticide label. Four PDFs carry usable bookmarks across 506 starts, and 276 of 284 catalog quotes across 142 questions matched the extracted text.

All five cutters share a 400-token cap. Fixed tokens cuts on a fixed stride with overlap, while Recursive splits at blank lines, sentences, and spaces. The three content-aware cutters score the same 8,725 paragraphs for one shared optimizer that penalizes very short chunks: Headings + DP flags short numbered, title-case, or all-caps lines; Semantic + DP scores embedding shifts between neighboring paragraphs; and Decisions + DP sends 40-paragraph windows to OpenRouter, asking 32 yes-or-no start questions per call.

```mermaid
flowchart TD
    docs["12 PDFs (1,306 pages)"] --> ext["Text blocks & 506 bookmarks (4 PDFs)"]
    qs["284 pairs"] --> loc["276 located quotes (116 distinct)"]
    ext --> loc
    ext --> blind["Fixed tokens & Recursive"]
    ext --> paras["8,725 paragraphs -> Headings | Semantic | Decisions (278 calls) -> DP"]
    blind --> idx["5 chunkings (1,987-2,659 chunks), pooled 12-PDF index"]
    paras --> idx
    idx --> eval["Section AP/alignment & Recall@k, MRR, intactness"]
    loc --> eval
```

Boundary ranking is graded with average precision, which runs from about 0.10 at random to 1.0 when every bookmarked start sits at the top. For instance, two true starts at ranks 1 and 3 in ten paragraphs score 0.83. ROC-AUC measures how often a real start outranks a non-start, where 0.5 is random.

On final chunks, start recall checks for a cut within 200 characters of a bookmark, while mixed chunks swallow a bookmark deeper inside. In pooled search across all 12 PDFs, a chunk hits when it comes from the right PDF and covers enough of the quote, tracked by Recall@k, mean reciprocal rank (MRR, the average of 1 divided by the winning rank), and whether short quotes up to 600 characters fit in one chunk.

### Worked example

Question `facility-065-weekly-maintenance-not-daily-ve` on the Georgia permit cites condition 5.2.1 on page 12 on daily baghouse checks. One Decisions API window costing USD 0.0010 scored section 5.1 as a start (`b69: 1`) and section 5.2 as a continuation (`b70: 0`), so Decisions + DP grouped both into one chunk alongside Semantic + DP.

Headings + DP cut cleanly before section 5.2, Recursive opened at 5.2.1, and Fixed tokens caught 5.2.1 near the end of its window. In search, the quote ranked 8th under Semantic + DP, 10th under Decisions + DP, and lower under the rest, missing the top five for every method.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and call | Size | Settings | Role |
|---|---|---|---|---|---|
| OpenAI Decisions API | `openai/gpt-6-luna-decisions` (no dated version in cache) | OpenRouter `/api/alpha/decisions`, HTTP/window | Unpublished | 32 yes/no (`noul`) questions/call | Method under test: boundary probabilities |
| Llama Nemotron Embed VL 1B v2 | `nvidia/llama-nemotron-embed-vl-1b-v2:free` (no dated version) | OpenRouter free endpoint | ~1B params; precision unrecorded | 512-dim normalized vectors | Semantic + DP and search index |

Tokens use `tiktoken` (`o200k_base`). Neither model records a training cutoff in `data/`. Free OpenRouter endpoints may log inputs.

</details>

## Results and visuals

The Decisions API led section-start ranking on three of four bookmarked PDFs, more than tripling random guessing.

| Reader | Mean AP | Mean ROC-AUC | California | Maine | Massachusetts | Con Edison |
|---|---:|---:|---:|---:|---:|---:|
| Decisions API | 0.35 | 0.83 | 0.42 | 0.61 | 0.16 | 0.20 |
| Heading rule | 0.21 | 0.76 | 0.17 | 0.38 | 0.19 | 0.09 |
| Topic change | 0.20 | 0.70 | 0.24 | 0.36 | 0.09 | 0.11 |
| Chance baseline | 0.10 | 0.50 | 0.08 | 0.20 | 0.06 | 0.05 |

![Predicted section-start probabilities for candidate paragraphs 100 to 400 of the California water permit, showing Decisions API in red, Semantic topic change in blue, and 21 bookmarked section starts as grey vertical bands](figures/boundary_scores_example.png)

In paragraphs 100 to 400 of the California permit (`ca-permit-004`), the red Decisions API curve crossed 0.5 at 19 of the 21 grey bookmark bands, compared with 10 for the blue topic-change curve. Red also spikes on 57 unbookmarked lines, mostly glossary terms like "Mixing Zone" in Attachment A.

Massachusetts flipped the order because 47 of its 109 bookmarked paragraphs open with comment replies labelled "Response 1", "Response 2", and so on. The heading rule flagged all 47, whereas Decisions gave 41 low scores and instead flagged unbookmarked lettered headings like "B. UNAUTHORIZED DISCHARGES".

| Method | Start recall | Mixed chunks | Median tokens | <50 tokens | Recall@1 | Recall@5 | MRR | Short intact (pairs) | Distinct intact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed tokens | 26% | 28% | 400 | 0.0% | 0.29 | 0.53 | 0.40 | 118/129 (91%) | 42/47 |
| Recursive | 36% | 21% | 372 | 0.5% | 0.23 | 0.55 | 0.37 | 120/129 (93%) | 45/47 |
| Headings + DP | 68% | 10% | 269 | 0.9% | 0.25 | 0.50 | 0.37 | 119/129 (92%) | 42/47 |
| Semantic + DP | 54% | 14% | 313 | 0.3% | 0.24 | 0.51 | 0.37 | 119/129 (92%) | 44/47 |
| Decisions + DP | 77% | 6% | 298 | 3.2% | 0.22 | 0.50 | 0.35 | 101/129 (78%) | 41/47 |

Decisions + DP nearly tripled Fixed tokens' start recall and cut mixed chunks to 6%, trailing Headings + DP only on Massachusetts. That cleaner alignment yielded shorter chunks and 3.2% tiny chunks under 50 tokens whenever consecutive high scores overrode the short-chunk penalty.

Search stayed flat, and repeated cover pages shifted averages in blocks. All 20 Georgia questions cite its cover page, which other cutters ranked top-five 17 to 19 times versus 6 for Decisions + DP. Excluding the two heavily repeated covers leaves 231 pairs, where Decisions + DP hit 126, right between Recursive and Fixed tokens, and its 28 split short quotes came from only 6 distinct quotes.

## Where it went wrong

### One cover page counted 18 times

Question `coned-adopted-storm-trigger-boundary` and 17 siblings cite Con Edison's cover page: two case captions followed by "JOINT PROPOSAL / November 5, 2025". Decisions scored the second paragraph at 1.0 and split caption from title, causing 18 of its 28 splits. Without that cover, Decisions + DP ties Headings + DP and Semantic + DP at 119 of 129.

### A table row split from its part numbers

On `nhtsa-technical-rust-labor` and three siblings from the vehicle recall notice, the last table row ended with a short part-number block ("LT226A02EX LT226B02EX"). Preprocessing merged that block forward into the next heading, "REPAIR PROCEDURE: 1. Park the vehicle on a flat, level surface". Both Decisions and Headings cut before that paragraph, separating labor code from part numbers because of forward merging.

### A heading separated from its body

On `facility-065-old-permit-revocation-event` from page 23 of the Georgia permit, Decisions scored three consecutive paragraphs at 1.00: the section 7.12 heading, the revocation text beneath it, and section 7.13. That left a 44-token header-only chunk and shows what drove the 3.2% tiny-chunk rate; Recursive, Headings + DP, and Semantic + DP kept section 7.12 whole.

### A clear win and a shared search limit

Decisions caught headings that simple rules missed. On California (`ca-permit-004`), lettered headings such as "B. California Environmental Quality Act (CEQA)" failed the heading rule, while Decisions scored them 1.0 and caught 10 bookmarked starts Headings missed.

Clean cuts still cannot solve multi-part search alone. Question `nh-root-reasoning-007` on New Hampshire needs both a table row reading "Grab" and footnote 5 reading "less than 15 minutes". Only Decisions + DP put the table row in the top five at rank 3, yet every cutter ranked the footnote 7th to 13th, and in 59 to 67 of the 84 shared misses the top hit already came from the right PDF.

## Takeaways and limitations

What the evidence supports:

- Use Decisions + DP when readable, citable section chunks matter on filings with varied headings, at roughly USD 0.39 per million document tokens.
- Skip paid chunking for search recall alone; better queries, per-document filtering, or a stronger embedding model matter more than cut placement.
- Return neighboring chunks with each hit, or add a short overlap, to cover boundary splits; merge short trailing blocks backward; and count distinct quotes so one cover page cannot skew split rates.

Limitations:

- Public filings date from October 2021 to August 2026 with no recorded model cutoffs, so treat these scores as an upper bound.
- Only four of 12 PDFs had usable bookmarks, 50 of 142 questions are pending review, and three cover pages drive 63 of 276 pairs, making uncertainty ranges look narrower than they are.
- Only one free embedding model, one pooled index, one prompt, and one 40-paragraph window were tested without calibration or pinned dates. Distinct-quote counts and per-pair ranks were recounted after the original run from saved caches; see [`data/PROTOCOL.md`](data/PROTOCOL.md) for run history.

## Reproducing and further reading

See [04_industry_document_chunking.ipynb](04_industry_document_chunking.ipynb) for code and outputs. Replay offline from `data/` caches with zero API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 04_industry_document_chunking.ipynb
```

The first run downloads the 12 PDFs into `data/docs/`; cache misses need `OPENROUTER_API_KEY` and root `requirements.txt`. The live run cost USD 0.27 across 278 Decisions calls, or USD 0.39 per million document tokens; embeddings were free. Next tests: add a small overlap or neighbor-chunk return to Decisions + DP, merge short trailing blocks backward, and test plain questions with hand-labelled starts on the eight unbookmarked PDFs.

### Further reading

Links checked on 17 October 2026.

- [Late Chunking: Contextual Chunk Embeddings Using Long-Context Embedding Models](https://arxiv.org/abs/2409.04701) (Günther et al., 2024). Embeds the whole document before splitting, so a chunk's vector keeps context across a boundary, one answer to the split quotes found here.
- [Docling Technical Report](https://arxiv.org/abs/2408.09869) (Auer et al., 2024). Open-source PDF conversion with layout and table-structure models, a candidate for table-aware extraction.
- [Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (Anthropic, 2024). Adds chunk-specific context before indexing instead of moving the boundaries, and reports 49% fewer top-20 retrieval failures.
- [Is Semantic Chunking Worth the Computational Cost?](https://arxiv.org/abs/2410.13070) (Qu et al., 2024). Finds that semantic chunking's extra compute is not consistently repaid in retrieval tasks, in line with the flat recall@5 across cutters here.
