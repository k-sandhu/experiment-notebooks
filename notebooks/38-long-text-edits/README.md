# How should a model send back its edits to a long document?

Suppose you maintain a 40-page regulation, about 12,000 words long, and one number is wrong: comments are due within 30 days where the text should say 45. Asking a language model to fix it is easy. The harder question is what format it should send back.

The simplest option is the whole edited document, ready to replace the old file. Yet to change two characters, the model has to rewrite all 12,000 words. That takes two or three minutes, bills you for a full draft, and creates 12,000 chances for unrequested edits like a straightened quote, a reworded phrase, or a dropped paragraph. Nobody wants to reread 40 pages just to confirm that one number moved.

The alternative is to return only the edit and let code merge it so untouched pages stay safe. On an illustrative five-paragraph notice changing 30 to 45, a search-and-replace block looks like this:

```
<<<<<<< SEARCH
received within 30 days
=======
received within 45 days
>>>>>>> REPLACE
```

Now add one complication. Suppose paragraph four says "the agency’s address" with a curly apostrophe, and the model quotes it with a straight one (`the agency's address`). An exact match fails loudly. A forgiving merger can ignore quote styles or pick the closest passage, but if "within 30 days" also appears in paragraph five, a loose match can quietly edit the wrong place. A failed edit announces itself, whereas a misplaced edit looks finished. A middle path keeps matching strict and sends any error message back to the model for one retry.

Getting an edit safely into a long file therefore depends on two choices: the reply format and the merge method.

## The question and headline results

When a language model edits a long document, which reply format and merge method most often produce the exact expected file, and what do they cost in time, output length, and unintended changes?

- Find-and-replace pairs led out of 180 requests per format: JSON reached 84% and SEARCH/REPLACE reached 82% on exact match, rising to 86% and 85% with one retry. Whole rewrites, forgiving unified diffs, and line-number edits sat close behind near 80%, while edit sketches and OpenAI's patch format lagged far behind.
- Format failures and wrong answers split sharply. Find-and-replace had just 1 unreadable reply in 360 tries, failing mostly when it missed occurrences during global renames. Strict unified diffs (31 unreadable) and OpenAI patches (66 and 86 unreadable across two prompt wordings) broke down visibly over blank lines or repeated headings.
- Speed and merge code separated the leaders. Find-and-replace stayed near 17 seconds at every file length, while whole rewrites stretched to nearly two minutes on long files and diffs took around 70 seconds. Merging SEARCH/REPLACE blocks with Claude Haiku 5.5 instead of code dropped exact matches from 148 to 103.
- Model choice mattered more than format, and the top model hit the ceiling. GPT-6.1 Sol scored 36 of 36 exact on whole rewrites, SEARCH/REPLACE with retry, and forgiving diffs, so this test cannot rank them for it.

In the 40-page regulation case, find-and-replace with exact matching and one retry fixes the number in seconds while keeping untouched text intact in 97% of replies. The exception is renaming a term everywhere across a file, where find-and-replace fell to around half while whole rewrites led at 84%. The main caveat is that every task supplied the exact target text, and choosing a stronger model matters more than choosing a format.

![Exact match rate out of 180 requests per format under strict and forgiving pipelines, with 95% intervals and per-model markers.](figures/formats_by_model.png)

## How the test worked

Nine fresh US Federal Register rules published between 19 and 29 October 2026 keep memorisation out of the test. Converted to Markdown with one paragraph per line, they run from 1,842 to 12,762 words across three short, three medium, and three long files. Each file receives four edit tasks: one phrase change, a six-edit mix of swaps, deletions, insertions, and a move, a global abbreviation rename, and a list of up to 20 phrase changes.

Five models answered all 36 requests across eight prompts, covering seven formats plus OpenAI's own published patch wording, and all 20 code mergers passed automated self-tests beforehand. After light whitespace cleanup, each merged file is scored as exact if it matches the expected document, wrong if at least one edit landed but errors remain, or unreadable if the reply was empty, broken, or matched nothing.

```mermaid
flowchart TD
    fr["137 Federal Register rules<br/>19-29 Oct 2026"] --> docs["9 Markdown docs<br/>1,842 to 12,762 words"]
    docs --> tasks["36 requests (241 edits)<br/>exact expected output"]
    tasks --> gen["1,440 first replies<br/>5 models x 8 prompts"]
    gen --> det["20 code mergers"]
    gen -->|"strict failed"| retry["439 retries"] --> det
    gen -->|"sketch, S/R, diff"| llm["525 Haiku merges"]
    det --> score["Score: exact / wrong / unreadable"]
    llm --> score
```

### End-to-end worked example

On `2026-21949_one`, the shortest Coast Guard notice, the request changes `of 1995 (44` to `of 2000 (44`. GPT-6.1 Sol's SEARCH/REPLACE reply took just 25 tokens and merged cleanly on the first try.

Its unified diff used 325 tokens and got the line location and new text right, but dropped a trailing blank context line so the header promised 7 old lines and supplied only 6. Plain `git apply` rejected it as corrupt (`unreadable`), and after seeing that error on retry, GPT-6.1 Sol restored the blank line and produced the exact document.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and call | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| GPT-6.1 Sol | `gpt-6.1-sol` | OpenAI, `codex exec` (0.160.1), tools off | Not published | Reasoning medium | Large OpenAI model trained on `apply_patch` |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, `claude -p`, tools off | Not published | Effort medium, 48k max output | Mid-size Anthropic model built for exact replacement |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic, `claude -p` | Not published | Effort medium (editor), low (merger) | Small fast model tested as editor and merger |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-20261017` | DeepInfra via OpenRouter | MIT, 763B total, FP8 | Reasoning medium, temp 1 | Large, low-cost open-weight model |
| Qwen3.8 27B | `qwen/qwen3.8-27b-20260814` | Near AI via OpenRouter | Apache 2.0, 27.8B dense, FP8 | Reasoning medium, temp 1 | Mid-size open-weight model fitting one GPU |

</details>

## Results and visuals

The table compares each format's strict setup (strictest code merger, no retry) against its forgiving setup (looser merger where available, plus one retry), out of 180 requests.

| Format | Strict: exact (wrong, unreadable) | Forgiving: exact (wrong, unreadable) | Exact ignoring blank lines |
|---|---|---|---|
| JSON find-and-replace | 151 / 180, 84% (28, 1) | 153, 85% (26, 1) | 153 |
| SEARCH/REPLACE blocks | 148, 82% (32, 0) | 150, 83% (30, 0) | 150 |
| Whole document | 146, 81% (34, 0) | 146, 81% (34, 0) | 146 |
| Unified diff | 74, 41% (75, 31) | 142, 79% (30, 8) | 148 |
| Line-number edits | 141, 78% (39, 0) | 141, 78% (39, 0) | 153 |
| Edit sketch | 105, 58% (72, 3) | 115, 64% (64, 1) | 118 |
| OpenAI patch, study wording | 39, 22% (75, 66) | 106, 59% (65, 9) | 107 |
| OpenAI patch, OpenAI's wording | 10, 6% (84, 86) | 87, 48% (79, 14) | 87 |

Accuracy alone cannot separate the top three formats because their 95% uncertainty ranges overlap widely. Below GPT-6.1 Sol's ceiling, JSON beat whole rewrites most clearly for Qwen3.8 27B (75% vs 44%) and Claude Haiku 5.5 (86% vs 78%), while DeepSeek V4.1 Flash preferred rewrites (89% vs 75%).

![Exact, wrong, and unreadable shares across merge methods for each format out of 180 requests.](figures/merge_methods.png)

Exact, tolerant, and fuzzy matching scored identically on find-and-replace (151 for JSON, 148 for SEARCH/REPLACE) because models copied source text verbatim. Fuzzy matching rescued nothing, while one retry on exact match lifted them to 154 and 153.

Diffs and patches relied heavily on forgiving mergers: plain `git apply` rejected 57 of 180 unified diffs over dropped blank lines, while GNU `patch` and fuzzy matching recovered most of them. OpenAI's patch format failed strictly whenever models repeated a section heading from `@@` in context, and asking Claude Haiku 5.5 to merge SEARCH/REPLACE blocks instead of code failed largely because Haiku skipped blocks on 20-edit tasks.

![Median output tokens (log scale) and median seconds per reply by format and document length.](figures/output_and_time.png)

Find-and-replace stayed steady at 16 to 20 seconds and around 1,500 output tokens at every file length, while whole rewrites grew from 31 seconds on short notices to 115 seconds on long regulations.

Unified diffs and patches took 49 to 90 seconds despite short visible replies because models burned tens of thousands of hidden thinking tokens counting lines and checking context. Qwen3.8 27B even stopped without producing a diff on 15 of 36 requests, and plain `git apply` needed retries on half of all diffs compared with just 15 retries across 360 find-and-replace replies.

![Heat maps of exact match rate by format and edit bundle (45 requests per cell) for forgiving and strict pipelines.](figures/bundles.png)

Task type split the leading formats cleanly. Find-and-replace hit 100% on single edits and 20-edit lists and nearly 90% on mixed edits, yet dropped to roughly half (47% to 51%) on global renames, where whole rewrites led at 84%.

Code mergers also protected untouched text. Across forgiving code methods, untouched paragraphs changed in about 9% of readable replies (usually just one or two), compared with 20% of long whole rewrites averaging 26 altered paragraphs and a third of long Haiku-merged edit sketches.

## Where it went wrong

![Three silent error examples comparing input, model output, and merged result: Qwen3.8 27B straightened quotes, GPT-6.1 Sol misplaced sketch, and Haiku merge keeping 1995.](figures/examples_silent_errors.png)

### Silent rename omissions

On `2026-21949_rename`, Claude Haiku 5.5 was asked to replace 10 occurrences of "COTP" with "COTA" in SEARCH/REPLACE blocks. It wrote 8 valid blocks that merged cleanly and quietly left two behind; missed occurrences during renames caused 24 of the 30 wrong SEARCH/REPLACE documents.

### Straightened quotes on a long rewrite

On `2026-22093_one`, Qwen3.8 27B made the single requested edit cleanly and then straightened all 104 curly quotation marks across 38 untouched paragraphs. Overall, Qwen altered untouched text in 56% of its rewrites, versus 0% to 8% for the other four models.

### A misplaced sketch anchor

On `2026-21686_many20`, GPT-6.1 Sol returned an edit sketch whose shortened passage began with `(ii) [Reserved]`, a line appearing on both line 183 and line 189. The anchor merger matched the earlier line and silently erased three paragraphs while applying all 20 edits.

### A merge model overriding an unusual edit

On `2026-21949_one`, GPT-6.1 Sol returned a valid SEARCH/REPLACE block changing "Paperwork Reduction Act of 1995" to "of 2000", yet Claude Haiku 5.5 quietly kept "1995" during merging, deferring to its memory of the real law. Across SEARCH/REPLACE replies, Haiku dropped 14% of number edits and 10% of word edits, compared with 0% for exact code matching.

## Takeaways and limitations

What the evidence supports:

- Use JSON or SEARCH/REPLACE find-and-replace pairs with exact matching and one retry on failed blocks. Skip fuzzy matching, which rescued nothing here and risks silent misplacement.
- Add a post-merge check for global renames to catch leftover occurrences of the old term, and offer a replace-all option.
- Apply unified diffs with GNU `patch`, `git apply --recount`, or context search rather than plain `git apply`, tolerate repeated `@@` headings in OpenAI prose patches, and avoid merging short edit blocks with a small model.

Limitations:

- Every edit supplied the exact target text, including a few factually odd date or text changes, so this tests placement accuracy rather than writing judgement.
- With 9 documents, 36 requests, and 5 models (one run each), format scores carry roughly a 6 percentage point uncertainty margin, and somewhat wider because requests share the same nine files.
- All files were formal prose with one paragraph per line and few repeated lines; source code or hard-wrapped files may behave differently.
- Each format used one prompt wording except OpenAI's patch, where changing the wording shifted strict accuracy from 22% to 6%. Three adjustments were added after seeing early replies (OpenAI's wording and repeated-heading tolerance, a final newline on raw diffs plus `git apply --recount`, and two edge-case rename strings); see [data/PROTOCOL.md](data/PROTOCOL.md).

## Reproducing and further reading

All code, caches, and tables live in [38_long_text_edits.ipynb](38_long_text_edits.ipynb) and `data/`. Replay offline from `data/cache_*.jsonl.gz` (needs `git`, and GNU `patch` for that method):

```bash
jupyter nbconvert --to notebook --execute --inplace 38_long_text_edits.ipynb
```

The study made 2,404 model calls in total (one merge call failed four times), totalling USD 51.91 at Claude list prices and USD 7.17 on OpenRouter, with GPT-6.1 Sol run under a Codex subscription; per-model breakdowns are in the notebook. Set `NB_LIVE=1` with `claude`, `codex`, and `OPENROUTER_API_KEY` for live calls.

### Future work

- Test free-form edits ("shorten this paragraph") where the model writes the new text itself.
- Add `"replace_all": true` to JSON find-and-replace and re-test global renames against whole rewrites.
- Test code files and hard-wrapped Markdown with repeated lines, using multiple samples per request.

### Further reading

Links checked on 30 October 2026.

- [Diff-XYZ: A Benchmark for Evaluating Diff Understanding](https://arxiv.org/abs/2510.12487) (Glukhov et al., 2025). Tests models on applying, reversing and generating code diffs in several formats and finds search-replace best for large models, the closest published comparison to this study's code-free one.
- [Fuzzy Patch](https://neil.fraser.name/writing/patch/) (Fraser, 2006). Explains why line-based context matching can apply a patch in the wrong place and proposes character-level fuzzy matching weighted by expected location, the trade-off this study's fuzzy methods face.
- [Unified diffs make GPT-4 Turbo 3X less lazy](https://aider.chat/docs/unified-diffs.html) (Gauthier, 2023). Aider's account of switching a model from SEARCH/REPLACE blocks to a simplified diff, and of applying diffs flexibly, ignoring line numbers.
- [Editing files at 1000 tokens per second](https://cursor.com/blog/instant-apply) (Sanger, 2024). Why one code editor has a model rewrite the whole file and speeds that up with speculative decoding instead of asking for diffs.
