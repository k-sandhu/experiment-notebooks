# Can a newer model tell which older model wrote a text?

Many teams rent open-weight AI models from outside hosts instead of running them in-house. Because anyone can host Meta's Llama 3.1 70B, buyers get back plain text with no signature and have to trust the bill.

Model names usually end with a size such as "70B" or "8B", where larger models cost more to run and generally make fewer mistakes. A host quietly serving 8B under a 70B bill still returns fluent text, leaving the buyer paying premium rates for weaker work. Falsely accusing an honest host on weak evidence also hurts a supplier relationship.

Suppose a team saves one polite email from its host about a rented cultivator with a broken handle and asks a newer model which of four older models wrote it: Llama 3.1 70B, Llama 3.1 8B, Alibaba's Qwen 2.5 72B, or Qwen 2.5 7B. Naming the company family (Llama versus Qwen) is the easier half, because each lab leaves recognizable phrasing habits. Telling two sizes apart is harder, because 70B and 8B share a house style and differ mostly in polish, which is noisy to judge from one short email.

A fair check compares the unknown reply against known replies from each candidate on identical prompts, so the topic cannot tip off the guesser. Here we test newer models from candidate names alone and after three labelled examples per model, alongside simple letter-counting baselines. Earlier work by [Sun et al. (2025)](https://arxiv.org/abs/2502.12150) hit 97.1% across five models from five companies; separating two sizes within one family is closer to real host auditing.

## The question and headline results

When Llama 3.1 (8B and 70B) and Qwen 2.5 (7B and 72B) answer ten fresh prompts, can a newer model name who wrote each of the 40 replies? We checked whether examples help, whether newer models beat a simple letter-counting baseline, whether they separate size as well as family, and whether they hold an edge on their own company's older models.

Five attributors (Claude Opus 5.5, GPT-6.1, Muse Wonder, Qwen 3.6 27B, and OpenAI's Decisions) guessed all 40 test texts twice, once from names alone and once with examples, for 400 guesses total. Random guessing scores 25% exact and 50% on family.

- With labelled examples, GPT-6.1 named 27 of 40 exact writers and Claude Opus 5.5 named 26 of 40, beating the simple letter-pattern baseline at 16 of 40. The other three models fell short, and because just one text separates GPT-6.1 and Claude, this test cannot rank them.
- Family was far easier than size: with examples, Claude reached 38 of 40 (near the test ceiling) and GPT-6.1 reached 35 of 40. On genuine Llama 3.1 70B replies across both runs, however, they called it "8B" 21 times out of 40 and got "70B" right only 16 times.
- Broken JSON hid Qwen 3.6 27B's real score: ten of its 16 batch replies missed a closing brace, leaving 30 guesses unreadable without examples and 20 unreadable with examples. Even on readable replies it got only 1 of 10 and 5 of 20 right, and adding the missing brace lifts it only near chance without changing the ranking. Every other model had zero unreadable replies.
- Neither Meta's Muse Wonder nor Alibaba's Qwen 3.6 27B showed an own-company edge, and single runs are noisy: repeating GPT-6.1's identical names-only calls changed 13 of 40 answers, shifting its score from 50.0% to 45.0%.

For a team auditing a host, a strong newer model with a few matched examples usually separates Llama from Qwen on one reply, but single-reply size flags are too error-prone to act on alone. Treat them as a cue to check logs or gather more replies, not proof. Main caveat: only 10 held-out prompts (40 texts) in 8 linked batches of 5, always from the four listed models.

![Exact-model and family accuracy across five attributors and five trained classifiers, with dashed chance lines at 25% and 50%](figures/headline.png)

## How the test worked

We drafted 25 fresh prompts on 2026-10-19 across five everyday tasks (explanations, summaries, emails, short Python functions, and opinion pieces) set in fictional places. Each older model answered all 25 once under fixed settings, yielding 60 training texts and 40 blind test texts.

Newer models read the 40 test texts in 8 blind batches of 5, with prompts hidden and candidate order shuffled, both from names alone and after 12 labelled examples from three training prompts trimmed to 100 words. Simple statistical classifiers ran on the same split using 3-to-5-letter patterns, Qwen3 Embedding 8B vectors, and reply length alone, since Qwen 2.5 72B tends to write much longer replies than Qwen 2.5 7B.

```mermaid
flowchart LR
    p["25 fresh prompts<br/>15 train, 10 test"] --> g["4 sources<br/>100 texts"]
    g --> tr["60 train<br/>(12 examples)"] --> m["5 attributors x 2<br/>+ 5 classifiers"]
    g --> te["40 blind test<br/>(8 batches of 5)"] --> m --> sc["External scoring<br/>exact, family, unreadable"]
    te --> abl["GPT-6.1 checks<br/>repeats & edits"] --> sc
```

Unreadable replies (broken JSON, missing IDs, or unlisted names) score wrong strictly and are tracked apart. Decisions returns four probabilities, graded with a Brier error score where 0 is perfect and uniform 25% guessing scores 0.75. Because batches mix five prompts across four batches each, all ten prompts are linked, so we report raw counts and repeats rather than standard confidence intervals.

### End-to-end worked example

On `summary-4`, a ferry service report, Llama 3.1 70B wrote `s5a1eb5387dc2`, opening "Lumen Ferry Service Report for June: We operated 168 scheduled crossings..." with a bulleted recap. In batch 1, Claude Opus 5.5 without examples picked `Llama 3.1 70B` for its "redundant bulleted key statistics recap," earning an exact hit and 4 of 5 on the batch.

Decisions put 46% probability on 8B and only 6% on the true 70B writer, getting the family right, the size wrong, and a Brier error of 1.26 (worse than uniform guessing). Qwen 3.6 27B answered all five items in the batch but dropped the closing `}`, scoring 0 of 5 strictly and 3 of 5 once repaired.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Host, call | Size, prec. | Settings | Role |
|---|---|---|---|---|---|
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | OR, DeepInfra | 8B, FP8 | T 0.7, top-p 1, seed 20261019, max 1100 | Small Llama |
| Llama 3.1 70B | `meta-llama/llama-3.1-70b-instruct` | OR, DeepInfra | 70B, FP8 | As above | Large Llama |
| Qwen 2.5 7B | `qwen/qwen-2.5-7b-instruct` | OR, Phala | 7B, n/r | As above | Small Qwen |
| Qwen 2.5 72B | `qwen/qwen-2.5-72b-instruct` | OR, DeepInfra | 72B, FP8 | As above | Large Qwen |
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` | Unpub. | Effort low, no tools | Outside attr. |
| GPT-6.1 | `gpt-6.1-sol` | OpenAI, `codex exec` | Unpub. | Reasoning low, no tools | Outside attr. |
| Muse Wonder | `muse-wonder-full-1.0` | Meta, `muse exec` | Unpub. | Reasoning low, 1 step | Meta attr. |
| Qwen 3.6 27B | `qwen/qwen3.6-27b` (`...-20260422`) | OR, Chutes | 27B, FP8 | T 0, no reasoning, max 2400 | Alibaba attr. |
| Decisions | `openai/gpt-6-luna-decisions-20261006` | OR, OpenAI | Unpub. | Defaults | Prob. attr. |
| Qwen3 Emb. 8B | `qwen/qwen3-embedding-8b` | OR, Nebius | 8B, n/r | 512 dims | Emb. baseline |
| Mistral Small 3.2 | `mistralai/mistral-small-3.2-24b-instruct` (`...-2506`) | OR, DeepInfra | 24B, FP8 | T 0, max 1400 | Rewriter |

OR = OpenRouter (pinned to one provider, fallback off, except Decisions); n/r = not reported; FP8 = reduced precision. Slugs without dates had no dated snapshot.

</details>

## Results and visuals

| Method | Exact (names) | Exact (ex.) | Family (names) | Family (ex.) | Unreadable |
|---|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 25/40 (62.5%) | 26/40 (65.0%) | 36/40 (90.0%) | 38/40 (95.0%) | 0 / 0 |
| GPT-6.1 | 20/40 (50.0%) | **27/40 (67.5%)** | 34/40 (85.0%) | 35/40 (87.5%) | 0 / 0 |
| Muse Wonder | 15/40 (37.5%) | 14/40 (35.0%) | 23/40 (57.5%) | 26/40 (65.0%) | 0 / 0 |
| Qwen 3.6 27B (strict) | 1/40 (2.5%) | 5/40 (12.5%) | 5/40 (12.5%) | 8/40 (20.0%) | 30 / 20 |
| Qwen 3.6 27B (repaired) | 10/40 (25.0%) | 13/40 (32.5%) | 24/40 (60.0%) | 22/40 (55.0%) | 0 / 0 |
| Decisions | 11/40 (27.5%) | 12/40 (30.0%) | 20/40 (50.0%) | 23/40 (57.5%) | 0 / 0 |
| Letter-seq. (12 / 60) | | 16/40 / 15/40 | | 25/40 / 24/40 | |
| Embedding (12 / 60) | | 10/40 / 14/40 | | 20/40 / 26/40 | |
| Length only (60) | | 13/40 (32.5%) | | 22/40 (55.0%) | |

Examples lifted GPT-6.1 by 7 texts, well past its 2-text repeat swing, while Claude, Muse Wonder, and Decisions moved by one text each. The 60-text letter-pattern classifier beat shuffled labels, yet it latched onto prompt quirks like `00g` from a parcel-weight training text that rarely recur on new topics.

![Ten confusion grids by attributor and condition, true source on rows and predicted source on columns](figures/confusion.png)

Almost all of Claude's and GPT-6.1's guesses land inside the right family squares: with examples, 12 of Claude's 14 misses and 8 of GPT-6.1's 13 misses still named the right company. Both judges handled Qwen's sizes evenly while skewing toward 8B on Llama 70B. Even after adjusting for Qwen being easier overall, neither Muse Wonder nor repaired Qwen 3.6 showed an own-company edge.

![Exact accuracy vs word limit and across raw, identity-removed, formatting-removed and Mistral-reworded texts](figures/ablations.png)

Reversing the candidate list shifted 16 of 40 names-only guesses for GPT-6.1, though overall accuracy stayed close to 50% across repeats and reorders. Dropping any single prompt barely moved its with-examples score.

Editing the texts showed that phrasing matters more than formatting. Stripping Markdown left GPT-6.1 nearly unchanged at 19 of 40 exact, whereas trimming replies to 50 words dropped it to 13 of 40. Neutral rewrites by Mistral Small 3.2 pushed it down to 12 of 40 exact and below chance on family, though rewriting can also add Mistral's own style.

## Where it went wrong

Stylized long replies were easy wins. Qwen 2.5 72B's 658-word parallax lesson (`se0f6e5af7319`, from `explain-5`), with numbered step headings and LaTeX math, was spotted in 8 of 10 model runs and by all five classifiers.

Harder cases show why Llama 3.1 70B kept getting downgraded to 8B. Its reading-club piece (`sda5a641620a4`) got zero exact hits because every text judge with examples blamed minor logic slips on 8B; Claude noted "Logical slip: 'every 12 months' for twelve members." Its parallax lesson (`s8a6d30598fa4`) called 11.5 km "remarkably close" to 10 km and was labelled 8B on all four Claude and GPT-6.1 runs.

Across all rationales, 17 of the 21 times Claude and GPT-6.1 mislabelled 70B as 8B they blamed an error, weak reasoning, or simple writing, versus none of their 27 "70B" reasons. The mirror error hit `sbd68f32778c1`, a crisp 56-word ferry summary by Llama 3.1 8B that got zero exact hits because judges mistook its clean brevity for a larger model.

![Llama 3.1 70B function stable_unique_last beside Mistral's rewrite keep_last_occurrences; GPT chose Qwen 2.5 7B for both](figures/error_example.png)

Short code exposed unreliable explanations too. Llama 3.1 70B's Python function `stable_unique_last` (`s19deb0aa75af`, `code-4`) was named only by GPT-6.1 with examples; all nine other guesses picked Qwen, and GPT-6.1 without examples picked Qwen 2.5 7B on both the original and Mistral's rewrite (`keep_last_occurrences`). Claude claimed "Buggy implementation with incorrect doctest outputs," yet tracing the code by hand shows the outputs match.

![Qwen 3.6 27B exact accuracy under strict JSON scoring vs after adding one missing brace](figures/format_diagnostic.png)

Two technical failures stood apart from writing style. Adding one missing `}` to Qwen 3.6 27B's broken replies after seeing the first results revealed its real near-chance score without making it competitive.

Decisions failed on calibration instead, scoring worse than uniform guessing on probability error (Brier 0.833 without examples and 0.952 with examples, versus 0.750 for guessing evenly). With examples it picked Qwen on 37 of 40 texts, never picked Llama 3.1 8B, and got only 2 of 6 right where its top confidence averaged about 88%.

## Takeaways and limitations

What the evidence supports:

- Use a strong newer model with matched examples to screen model family (Llama 3.1 versus Qwen 2.5).
- Do not accuse a host of serving a smaller size from one reply; use a flag to inspect logs or gather more samples.
- Separate unreadable replies from wrong answers before ranking models, ignore Decisions' raw probabilities here, and repeat checks before acting.

Limitations (the frozen plan and later additions live in [`data/PROTOCOL.md`](data/PROTOCOL.md)):

- Only 10 held-out prompts (40 texts) were tested, with no human writing, unknown models, or "none of these" option, and five-item batches link all ten prompts.
- Labels trust OpenRouter to serve the advertised models: Qwen 2.5 7B came from Phala with unreported precision, while the others came from DeepInfra in reduced precision.
- Command-line tools add hidden prompts, Decisions received the JSON instruction, examples were capped at 100 words, Codex drafted the prompts, and Mistral rewrites were unaudited.
- The brace repair, repeat check, and uncertainty update were added after seeing the first results on a smaller version of an originally planned 8-model, 120-prompt study.

## Reproducing and further reading

All code and outputs live in [`13_older_model_attribution.ipynb`](13_older_model_attribution.ipynb). Replay offline from saved caches with no API calls (Python 3.13.5):

```powershell
python -m pip install -r requirements-replay.txt
jupyter nbconvert --to notebook --execute --inplace 13_older_model_attribution.ipynb
```

Live runs need `NB_LIVE=1`, `OPENROUTER_API_KEY`, and signed-in `claude`, `codex`, and `muse` command-line tools. Collection on 2026-10-19 cached 300 requests, spending USD 0.0423 on OpenRouter; Claude Opus 5.5 (USD 0.78 list-price equivalent), GPT-6.1, and Muse Wonder ran on subscriptions ([`data/spend.json`](data/spend.json)).

Next steps: pool 20 to 50 replies per host to see whether size guesses stabilize, scale to 100 single-text prompts with repeats and matched providers, and include human text or an unlisted model with a "none of these" choice.

Further reading (checked 2026-10-19 and 2026-10-28):

- [Idiosyncrasies in Large Language Models](https://arxiv.org/abs/2502.12150) (Sun et al., 2025). Names which of five chat models from different companies wrote a reply.
- [Whose LLM is it Anyway? Linguistic Comparison and LLM Attribution for GPT-3.5, GPT-4 and Bard](https://arxiv.org/abs/2402.14533) (Rosenfeld and Lazebnik, 2024). Style classifier on vocabulary, grammar and sentiment.
- [Qwen3 Embedding: Advancing Text Embedding and Reranking Through Foundation Models](https://arxiv.org/abs/2506.05176) (Zhang et al., 2025). The model behind the embedding baseline.
- [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) (Guo et al., 2017). Why probabilities need calibration checks, as Decisions' did here.
