# Cutting long documents where their sections start

Suppose you ask an AI assistant about NIST SP 800-63B, the US password standard: "What is the minimum length of a password that the user chooses?" The answer sits in section 5.1.1.1: "Memorized secrets SHALL be at least 8 characters in length if chosen by the subscriber." In NIST's wording, a memorized secret is a password or PIN, and the subscriber is the user.

An assistant cannot reread a whole library for every question. Most search-backed tools use retrieval-augmented generation, or RAG ([Lewis et al., 2020](https://arxiv.org/abs/2005.11401)): ahead of time, they split documents into short chunks and turn each chunk into numbers, called an embedding, that capture its topic. When a question arrives, search pulls the closest chunks for a language model.

Where those cuts land matters. A chunk opening at a heading stays on one topic and is easy to verify, while a blind cut blends topics or breaks words in half. Models measure text in tokens (400 tokens equal roughly 240 words). Cutting NIST SP 800-63B every 400 tokens opened the chunk on a page footer, buried the rule near the middle, and broke a word in the next section ("To make allowances for likely mistyping, ver").

A formatting rule spots headings in cleanly numbered standards, where each section starts on its own line. Messier documents break those rules: the IRS Form 1040 instructions run headings straight into body text ("Married Filing Jointly You can check the...") and scatter capitalised non-headings like "CAUTION" boxes and "Yes. Continue" or "No. STOP" steps.

This notebook tests whether paying a lightweight decision model (\$0.10 per million input tokens) to spot section starts beats free baselines under a 400-token cap. Because earlier work ([Qu et al., 2024](https://arxiv.org/abs/2410.13070)) found meaning-based cutting rarely pays off in search, we measured both section alignment and answer retrieval.

## The question and headline results

Do decision-model scores produce chunks that follow real sections better than length cuts, a heading rule, or meaning-change scores, and does search find answers more often? We tested six public documents (386,257 tokens), 711 reference section starts across four outlined documents, and 33 search questions with verbatim answer quotes.

- Decisions ranked section starts best at 0.60 mean average precision, ahead of Headings at 0.43 and Semantic at 0.32 (random guessing scores 0.09 to 0.19).
- Decisions cut within 200 characters (about 30 words) of 84.7% of real starts and mixed sections in only 8.0% of chunks. Fixed 400-token windows hit 28.4% of starts and mixed sections in 46.3% of chunks.
- Search tied across every method at 25 or 26 top-5 hits out of 33 (76% to 79%). Because 21 questions were found by all five cutters and 4 by none, only 8 differed, so this test cannot rank them on retrieval.
- Zero unreadable replies: all 4,528 boundary questions across 144 calls returned valid probabilities between 0 and 1, for \$0.14 total (about \$0.37 per million document tokens).

In practice, Decisions produces clean, verifiable chunks that open at headings, even though search did not beat fixed windows here. Main caveat: all six documents (2017 to 2024) and all 33 questions predated model cutoffs, so section scores are an upper bound and 33 questions can only catch large retrieval gaps.

## How the test worked

Four outlined documents supply the 711 reference starts from PDF bookmarks and numbered headings: Attention Is All You Need, NIST SP 800-63B, RFC 9110, and the 2024 IRS Form 1040 instructions. Berkshire Hathaway's 2023 letter and the IPCC AR6 WGI Summary join them in the search index for 33 [lumen-copilot](https://github.com/k-sandhu/lumen-copilot) questions.

```mermaid
flowchart LR
    docs["6 docs<br/>386,257 tok"] --> ext["9,096 blocks<br/>711 starts"]
    ext --> base["Fixed & Recursive"] --> chunks["5 chunk sets<br/>1,104 to 1,487"]
    ext --> units["4,534 passages<br/>40 to 200 tok"] --> scorers["Headings, Semantic,<br/>Decisions (144 calls)"]
    scorers --> dp["Shared DP<br/>max 400 tok"] --> chunks
    scorers --> ev1["Start AP<br/>522 / 4,036"]
    chunks --> ev2["Structure (711)<br/>& search (33 Qs)"]
```

Two baselines cut by length alone: Fixed tokens takes 400-token windows with 50-token overlap, and Recursive splits on blank lines and sentences up to 400 tokens. The three scored methods group text into short passages, score each passage for whether it starts a section, and pass those scores to a shared optimizer (Shared DP) that chooses the best cuts under 400 tokens while discouraging tiny fragments:

- Headings + DP gives 0.9 when a passage opens with a short, heading-like line and 0.1 otherwise.
- Semantic + DP compares embeddings across each boundary to measure how sharply meaning shifts between neighbouring passages.
- Decisions + DP sends sliding windows of passages to the model and asks a yes/no boundary question for each middle passage, with context on both sides.

We measure three things. Average precision checks how well raw scores rank true starts above ordinary paragraphs, where 1.0 is a perfect ranking. Chunk structure tracks start recall (cuts within 200 characters of real starts) and mixed chunks that cross into a new section past that point.

For search, top-5 recall (`R@5`) counts a hit when a top-5 chunk covers at least half of the answer quote, and `R@1` requires it to rank first. Mean reciprocal rank (`MRR`) rewards higher placement, scoring 1.0 for first place and 0.5 for second.

### Worked example: bm-036 from start to finish

Return to our opening password question (`bm-036`), answered in nested section 5.1.1.1 of NIST SP 800-63B. Decisions scored the parent heading at 0.73, then hesitated on this nested child at 0.28 and dropped its sibling to zero, while Headings gave all three 0.9. Even with that modest score, the optimizer cut cleanly before the section to build a neat 378-token chunk.

| Cutter | Tokens | Answer at | Chunk opens with | Rank |
|---|---:|---:|---|---:|
| Fixed tokens | 400 | 193 | "63b / 5 Authenticator and Verifier Requirements..." | 3 |
| Recursive | 337 | 217 | "This publication is available free of charge from: https://doi.org/..." | 2 |
| Headings + DP | 120 | 13 | "5.1.1.1 Memorized Secret Authenticators" | 1 |
| Semantic + DP | 370 | 103 | "Requirements by Authenticator Type / 5.1.1 Memorized Secrets" | 1 |
| Decisions + DP | 378 | 13 | "5.1.1.1 Memorized Secret Authenticators" | 2 |

All five cutters placed the answer in the top five, so search tied. Yet Decisions + DP and Headings + DP both opened cleanly on section 5.1.1.1, while the length cuts started on a footer or URL.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and call | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| OpenAI Decisions | `openai/gpt-6-luna-decisions` (no dated version recorded) | OpenAI via OpenRouter alpha Decisions endpoint (HTTP) | Not published | Yes/no (`noul`); 40-passage windows, 32 Qs/call, 8 parallel | Method under test (\$0.10 / 1M input tokens) |
| NVIDIA Llama Nemotron Embed VL 1B v2 | `nvidia/llama-nemotron-embed-vl-1b-v2:free` (no revision recorded) | OpenRouter free endpoint (HTTP) | ~1B params; precision not recorded | 512-dim normalised vectors | Free embeddings for Semantic + DP and all search indexes |

Token counts use `tiktoken` (`o200k_base`).

</details>

## Results and visuals

Breaking down Decisions' 0.60 average precision by document, its widest lead over Headings came on messy layouts like the IRS tax guide (0.58 versus 0.19) and NIST SP 800-63B (0.64 versus 0.36). On the cleanly numbered RFC 9110 specification, Headings edged slightly ahead.

![Line chart over passages 150 to 450 of NIST SP 800-63B: the red Decisions probability spikes to near 1 on most grey bars that mark reference section starts, while the blue meaning-change score is lower and rises at many places without a grey bar](figures/boundary_scores_example.png)

In this 300-passage slice of NIST SP 800-63B, grey bars mark 62 true starts, red shows Decisions probabilities, and blue shows meaning-change scores. Across the whole corpus, Decisions behaved like an on/off switch, returning exact zeros or ones on nearly four out of five passages.

Here, 45 of its 48 spikes landed directly on grey bars while the blue line stayed noisier. Two of the three unlabelled spikes were real starts merged into the prior passage, leaving a single false alarm on a threat-table row.

| Cutter | Start recall | Mixed chunks | Chunks (median) | R@1 | R@5 (95% range) | MRR |
|---|---:|---:|---|---:|---|---:|
| Fixed tokens | 28.4% (182/711) | 46.3% (357/973) | 1,104 (400) | 0.33 | 0.76 (0.61 to 0.91) | 0.50 |
| Recursive | 34.0% (223/711) | 37.6% (296/976) | 1,120 (364) | 0.36 | 0.76 (0.61 to 0.88) | 0.53 |
| Headings + DP | 79.8% (527/711) | 8.9% (124/1,246) | 1,398 (288) | 0.42 | 0.79 (0.64 to 0.91) | 0.56 |
| Semantic + DP | 52.2% (409/711) | 23.7% (194/1,160) | 1,318 (311) | 0.49 | 0.79 (0.64 to 0.91) | 0.61 |
| Decisions + DP | **84.7%** (601/711) | **8.0%** (88/1,333) | 1,487 (286) | 0.39 | 0.76 (0.61 to 0.91) | 0.56 |

Nearly half of Fixed-token chunks blended two sections, versus roughly one in twelve for Decisions + DP and Headings + DP. Headings edged ahead on the Transformer paper and RFC 9110, while Decisions pulled far ahead on IRS Form 1040 (86% versus 62% start recall). Cleaner cuts also produced more chunks overall, including 34 Decisions chunks under 50 tokens.

On search, every cutter hit 25 or 26 of 33 answers in its top five, with widely overlapping 95% ranges. Answer quotes stayed unbroken in 100% of Fixed and Semantic chunks and 94% of the rest; against Fixed tokens, Decisions + DP gained three questions and lost three.

## Where it went wrong

### Messy headings on the IRS tax guide

In the IRS tax guide, headings often run straight into body text, so the formatting rule missed 111 of 188 real starts, including "Name Change" (`IRS 96`) and "Married Filing Jointly" (`IRS 116`). It also misfired on "CAUTION" boxes, "Yes." and "No." steps, and repeating page headers. Decisions caught 81 of those missed starts with high confidence while scoring the callouts near zero.

### Nested sub-sections tripped the model

Decisions often hesitated when a child section followed straight after its parent heading, scoring below 0.5 on 27% of back-to-back starts versus 18% after ordinary text. In NIST SP 800-63B, it scored section 5.1.5 at 1.00 yet gave its child sub-section (passage `206`) a zero, and it showed the same blind spot on nested sections of the Transformer paper that Headings caught easily. Asking for a "clearly new topic" likely discouraged child-section cuts.

### Missing labels and reference lists in RFC 9110

Our automated reference labels missed 34 HTTP status-code sections in RFC 9110, such as "15.5.6. 405 Method Not Allowed." Headings caught all 34 and Decisions caught 23; restoring those labels lifts both scores without changing their order. Decisions also made real mistakes there, firing 43 false alarms on bibliography entries.

### Clean tables helped search, while short headers lost to boilerplate

Clean table starts helped in search: on IRS Chart A (`bm-072` and `bm-073`), all three scored cutters opened right at the table title and ranked first, while Fixed windows sank to 16th and 10th.

Isolating short header chunks sometimes let boilerplate outrank the answer. On `bm-091`, Decisions and Headings built a 108-token header chunk that lost to bibliography entries, falling far behind Fixed tokens in 5th place. On `bm-015`, Decisions built the same 111-token chunk as Headings yet fell to 9th instead of 4th because extra front-matter chunks, including "Status of This Memo," ranked ahead of it. Four questions were missed by all five cutters.

## Takeaways and limitations

What the evidence supports:

- Use Decisions scores on messy layouts with run-in headings, callouts, or repeating headers (about \$0.37 per million document tokens).
- Use a free heading rule on cleanly numbered standards and papers, where it matched or beat the model at zero cost.
- Justify section-aligned chunking on cleaner citations and easier verification, not higher search recall alone.
- Enforce a minimum chunk size or filter out short front-matter and bibliography chunks before indexing.

Limitations (details in [`data/PROTOCOL.md`](data/PROTOCOL.md)):

- All six documents (2017 to 2024) and all 33 questions predated model cutoffs, making section scores an upper bound.
- The sample is small (four outlined documents and 33 questions, only 8 differing), leaving top-5 recall ranges roughly 0.30 wide.
- Reference labels missed 34 RFC status-code sections and 90 starts merged past character 120.
- Results reflect one prompt, window size, 400-token cap, and free embedding model; cached replies pin no dated version, and error counts come from replaying the cache later.

## Reproducing and further reading

Full code and outputs are in [02_decisions_api_chunking.ipynb](02_decisions_api_chunking.ipynb). Replay offline from `data/decisions_cache.jsonl` and `data/embeddings_cache.npz`:

```bash
jupyter nbconvert --to notebook --execute --inplace 02_decisions_api_chunking.ipynb
```

The live run spent \$0.1435 across 144 Decisions calls (1,435,206 input tokens) plus 9,326 free embeddings. A fresh run downloads the six sources into `data/docs/`, and cache misses call OpenRouter using `OPENROUTER_API_KEY`. File hashes, timing, and versions live in [`data/PROTOCOL.md`](data/PROTOCOL.md).

Follow-up ideas: test retrieval on a few hundred post-cutoff questions while scoring citation accuracy, fix the RFC and merged-heading labels alongside a numbered-heading prompt, and compare a two-level section hierarchy against LumberChunker.

Further reading (links checked on 17 October 2026):

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) (Lewis et al., 2020). The retrieve-then-generate setup that chunk boundaries serve.
- [Is Semantic Chunking Worth the Computational Cost?](https://arxiv.org/abs/2410.13070) (Qu et al., 2024). Finds semantic chunking's extra compute is not consistently repaid in RAG, matching our flat recall@5.
- [LumberChunker: Long-Form Narrative Document Segmentation](https://arxiv.org/abs/2406.17526) (Duarte et al., 2024). An LLM places boundaries directly where topics shift.
- [Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (Anthropic, 2024). Adds chunk context before indexing instead of moving cuts, reporting 49% fewer top-20 retrieval failures.
