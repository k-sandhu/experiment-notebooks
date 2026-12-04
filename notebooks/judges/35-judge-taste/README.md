# Teaching a judge one editor's taste

Anyone who edits writing faces the same choice all day: given two versions of a paragraph with the same facts, which one stays? Teams using language models to rewrite documentation cannot review every page by hand, so they often ask a second model, called a judge, to pick the better draft.

General writing sense is not enough. The judge needs to match the team's own editor. Otherwise the editor still has to recheck its picks, rewriters tuned against it drift from house style, and judge-labelled pairs teach the next model the wrong habits.

Style guides only go so far. Suppose a weather-app editor bans hype words like "best-in-class" and all-caps emphasis, and asks for numbers instead of vague claims:

> Version 1: Our best-in-class forecasts are MORE ACCURATE than ever.
>
> Version 2: Our forecasts were right about rain on 86 of 100 days last summer.

The style guide settles that choice right away. Now look at a second made-up pair where both drafts obey every rule:

> Version 1: The rain chance is calculated from many forecast runs and shown as a percentage.
>
> Version 2: The rain chance is the share of forecast runs that show rain, so 30% means 3 runs in 10.

No written rule decides this pair. One editor picks Version 2 because it explains what the percentage means, while another might prefer Version 1 for brevity. That pattern beyond written rules is editorial taste. A human assistant learns it from the style guide, past edits, similar past choices, or a short summary, and this test puts each option into a judge's prompt.

## The question and headline results

We tested four judges on 42 paragraph pairs from eight held-out READMEs: two large models, Claude Opus 5.5 and GPT-6.1 Sol, and two small ones, Claude Haiku 5.5 and Qwen3.5-9B. Every pair ran in both A/B orders across six kinds of guidance, giving 2,016 judgments in total.

- Showing eight similar past edits lifted Opus from 73% to 92% agreement and Sol from 60% to 82%. Pasting the written style guide alone did almost nothing (71% and 68%).
- Eight random past edits worked nearly as well as similar ones, reaching 86% for Opus and 77% for Sol. A short summary rubric helped Opus (86%) but barely moved Sol (66%).
- Both small models ignored guidance and favoured whichever draft appeared second, leaving Haiku near 60% and Qwen near the 50% coin-flip floor.
- Format failures (65 of 2,016 strict calls, 47 lenient) did not change the ranking, and no judge hit a ceiling, since even Opus missed 4 of 42 pairs in at least one order.

Main caveat: all 42 pairs came from eight files (nearly half from notebook 26), the owner merged whole files rather than isolated paragraphs, and 40 of the 42 accepted rewrites came from Claude, blending editorial taste with one rewriter's habits.

![Agreement with the editor's accepted version for four judges under six kinds of guidance. Opus and Sol rise with past choices; Haiku and Qwen stay between 43 and 63 percent.](figures/agreement.png)

## How the test worked

Every pair came from 28 recent README rewrites merged in late October 2026, after every judge's training cutoff. To isolate style from factual changes, an automated matcher paired paragraphs within the same section only when numbers and model or dataset names stayed unchanged, yielding 88 pairs split cleanly by file into training and test sets.

```mermaid
flowchart LR
    G["28 README rewrites<br/>27-30 Oct 2026"] --> P["Content checks<br/>441 to 88 pairs"]
    P --> T["46 train (7 files)"]
    P --> H["42 test (8 files)"]
    T --> E["8 examples or<br/>Opus rubric"]
    E --> J["4 judges x 6 guidances<br/>x 2 orders = 2,016 calls"]
    H --> J
    J --> S["Cached replies<br/>strict & lenient"]
```

Each prompt showed two excerpts labelled A and B and asked which was better written for newcomers, expecting a short JSON choice and reason. Across six setups, only the guidance changed: none, the written style guide in `AGENTS.md`, eight random past edits, eight similar past edits matched by shared words, a 740-word rubric distilled once by Opus 5.5 in [`data/rubric_v1.md`](data/rubric_v1.md), or rules plus eight random edits.

**Agreement** is the share of all 84 calls per setup that pick the accepted draft, counting unreadable replies as misses while also tracking readable-only accuracy and **right in both orders**. Strict scoring required clean JSON and at most two sentences, lenient scoring allowed code fences or longer reasons without guessing from free prose, and the 95% ranges on the charts come from resampling whole pairs.

### Worked example (notebook 15, PR #79)

Both drafts list the same eight writing habits and follow every written rule. The earlier draft walks through counting mechanics for duplicate or missing quotes, while the accepted rewrite cuts those mechanics and explains what the audit actually measures ("The slop audit therefore changes two things at once... Its effect on scores is the effect of both together."). When shown eight similar past edits with the earlier draft as A and the accepted rewrite as B, Opus 5.5 replied:

```json
{"better": "B", "confidence": 68, "reason": "B explains what the list means for interpreting results (the audit changes two things at once, so its effect is confounded), giving the newcomer a reason the detail matters, much as the editor preferred concrete, quoted, purposeful versions. A piles procedural rules (quotes, duplicate spans, absent quotes) into dense jargon that a newcomer can't easily follow, which the editor tends to reject."}
```

That reply passed strict checks and matched the editor in both orders. Sol also got both orders right, Haiku split its vote (picking Earlier first for "operational precision"), and Qwen picked Earlier both times.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider / CLI | Size | Settings | Role |
|---|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` (`anthropic/claude-opus-5.5-20260921`) | Anthropic, `claude -p` | N/A | medium effort; tools off; safe mode; no session | strongest Anthropic judge; wrote rubric; rewriter vendor |
| Claude Haiku 5.5 | `claude-haiku-5-5` (`anthropic/claude-haiku-5.5-20261007`) | Anthropic, `claude -p` | N/A | same as Opus | cheap same-vendor judge |
| GPT-6.1 Sol | `gpt-6.1-sol` (`openai/gpt-6.1-sol-20260929`) | OpenAI, `codex exec` | N/A | medium effort; fresh session; config/docs off; tools off | strong different-vendor judge |
| Qwen3.5-9B | `qwen/qwen3.5-9b-20260310`, HF rev `c2022362` | OpenRouter, PrimeIntellect (no fallback) | 9B BF16 | medium reasoning; temp 0; 8,192 tokens (16,384 retry) | cheap open-weight judge (Apache-2.0) |

CLIs: Claude Code 2.1.296, codex-cli 0.160.1.

</details>

## Results and visuals

The table shows strict agreement across all 84 calls per setup, plus both-orders accuracy and wrong/unreadable counts for the baseline and top guidance:

| Guidance | Opus 5.5 | Sol | Haiku 5.5 | Qwen3.5-9B |
|---|---|---|---|---|
| No guidance | 72.6% (61/84) | 59.5% (50) | 61.9% (52) | 45.2% (38) |
| Written rules | 71.4% (60) | 67.9% (57) | 59.5% (50) | 46.4% (39) |
| 8 random past choices | 85.7% (72) | 77.4% (65) | 57.1% (48) | 46.4% (39) |
| 8 similar past choices | **91.7% (77)** | **82.1% (69)** | 63.1% (53) | 42.9% (36) |
| Distilled rubric | 85.7% (72) | 65.5% (55) | 52.4% (44) | 50.0% (42) |
| Rules + 8 random choices | 82.1% (69) | 73.8% (62) | 60.7% (51) | 54.8% (46) |
| Both orders right (none / 8 similar) | 28 / 38 of 42 | 21 / 30 of 42 | 17 / 18 of 42 | 9 / 10 of 42 |
| Wrong, unreadable (none / 8 similar) | 22,1 / 6,1 | 34,0 / 15,0 | 29,3 / 29,2 | 44,2 / 46,2 |

Lenient formatting rules and readable-only scoring preserve the exact same ranking. Lenient parsing rescues 14 minor Opus slips, while dropping unreadable replies lifts Qwen most under written rules (46% to 53%), still near chance.

![Change in agreement compared with no guidance, for each judge and each kind of guidance, with 95% intervals. Opus and Sol gain 13 to 23 points with past choices; Haiku and Qwen stay near zero.](figures/paired_changes.png)

Compared with no guidance, eight similar past edits improved Opus on 11 pairs without worsening any (+19 points), and improved Sol on 15 while worsening 2 (+23 points). Adding written rules on top of random examples trailed random examples alone by 4 points for both models, within noise.

The gains hold even without notebook 26: dropping all 20 pairs from that file still lifts Opus from 68% to 84% and Sol from 57% to 77%. On a notebook 26 bullet replacing "external timestamp anchor" with "outside timestamp", both large judges preferred the technical phrase unguided, then flipped to plain wording in both orders once shown past edits.

### Simple text checks and length bias

Simple text checks echo what the editor rewards. A rule-break counter tied on every pair, and picking the shorter draft (43%) or shorter sentences (24%) did poorly. One check added after seeing the first results did much better: picking the draft with fewer long words matched 35 of 42 pairs (83%), mirroring the judges' own reasons, which praised plain wording most often.

Without guidance, every judge favoured longer passages and lost accuracy whenever the editor cut text. Past edits largely fixed that bias for the large models, lifting agreement on shortened drafts to 89% for Opus and 75% for Sol.

### Order bias, unreadable replies and authorship

![Left: how often each judge chose the same text in both orders. Right: how often each judge chose the version shown second. Opus and Sol stay near 50 percent; Haiku and Qwen favour the second version.](figures/order_bias.png)

Order flips explain why the small judges stalled near 50%. Opus and Sol stayed consistent across A/B swaps on roughly four in five pairs or more, whereas Haiku and Qwen flipped often and picked slot B up to 68% and 77% of the time, cancelling their accuracy back toward chance.

Nearly all unreadable replies came from Qwen (26, mostly empty or failed calls) and Haiku (24). Most of Haiku's failures came from unescaped quotes inside JSON strings, and reading those by hand showed an almost even split between earlier and accepted drafts. Opus had 14 minor slips rescued by lenient parsing, and Sol had 1 failed call.

Commit logs credit 40 of the 42 accepted drafts to Claude, while earlier drafts came mostly from unattributed commits plus a handful from Codex and Claude. On the 6 Codex-earlier pairs, Sol still picked Claude's accepted version 11 of 12 times unguided, though Opus's unguided lead over Sol (73% vs 60%) cannot rule out self-preference.

## Where it went wrong

Under eight similar past edits, 3 pairs had only 1 of 8 judgments in agreement, 5 had 4 of 8, and 5 had all 8. Four cases show the main failure patterns.

![The notebook 27 caption pair, earlier and accepted versions side by side, with each judge's choices.](figures/example_p35_423116db367e7c1c.png)

In a figure caption from notebook 27 (`p35_423116db367e7c1c`), only 1 of 8 judgments agreed with the editor. Both Opus and Sol rejected the accepted caption as one dense sentence, missing that it defined colours and labels ("arm" and "policy") from the unseen chart above it.

A paragraph on measured cases from notebook 24 brought out a real tradeoff, with 2 of 8 judgments agreeing. The editor stripped process assurances and log filenames into one long sentence, so most judges sided with the clearer earlier draft while only Sol and Opus once each noticed the habit of cutting procedural detail.

On a root README pair, 7 of 8 judgments picked the earlier version, and the judges were right. The matcher had dropped a moved third paragraph ("This repo collects such experiments...") with no numbers or model names, leaving the accepted side incomplete; a later audit flagged 2 pairing mistakes like this in the test set and 11 in the training pool.

A software paragraph from notebook 27 split large and small models cleanly, with 4 of 8 judgments agreeing. Shown past edits, Opus and Sol switched in both orders toward the accepted draft describing what the agent could do, while Haiku and Qwen kept preferring the earlier draft for its "architectural reasoning."

## Takeaways and limitations

What the evidence supports:

- Give a strong judge real past edits instead of a style guide alone; eight random examples worked nearly as well as similarity-selected ones.
- Try a simple text rule before calling a large model; counting long words matched 83% here and could pre-filter easy edits once tested on new writing.
- Test any distilled rubric on the exact judge you plan to run, since Opus's rubric cut prompt length 40% while keeping 86% on Opus, yet fell to 66% on Sol.
- Do not rely on small judges on a single pass; run both A/B orders and flag flips for review.

Key limitations (full history in [`data/PROTOCOL.md`](data/PROTOCOL.md)):

- The test set is small and clustered across eight technical READMEs (20 pairs from notebook 26), leaving wide 10 to 13 point uncertainty ranges.
- Whole files were merged at once and 40 of 42 accepted drafts came from Claude, blending editorial taste with one rewriter's habits.
- Auditing flagged pairing mistakes in both splits: 2 non-rewrite test pairs (removing them lifts top scores to 94% Opus and 85% Sol) and 11 noisy training pairs.
- Judges saw isolated passages without surrounding document text or figures, and each prompt ran once per order.

## Reproducing and further reading

All code, cached outputs, and figures are in [`35_judge_taste.ipynb`](35_judge_taste.ipynb). Replay every judgment offline from [`data/cache/`](data/cache/) with no API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 35_judge_taste.ipynb
```

Live runs use `NB_LIVE=1` (`NB_PROFILE=full`, capped by `NB_MAX_CALLS`), sending 2,240 requests across all phases in 2.4 hours. OpenRouter spend for Qwen3.5-9B was USD 0.39, while the CLI subscription models were roughly USD 29.53 at list prices, with past examples raising prompt cost 1.5x to 2.5x.

Useful next steps would collect 100 or more blind paragraph-level choices across Claude, Codex, and human drafts, test wider example counts and stronger retrieval, and try fine-tuned small judges or surrounding section context.

Further reading (links checked on 30 October 2026):

- [What Makes Good In-Context Examples for GPT-3?](https://arxiv.org/abs/2101.06804) (Liu et al., 2021). Similarity-selected examples beat random ones on several tasks; here the 5 to 6 point gap was within noise.
- [Can LLM be a Personalized Judge?](https://arxiv.org/abs/2406.11657) (Dong et al., 2024). Predicting individual preferences from descriptions proved less reliable than assumed; this study uses past decisions instead.
- [Prometheus: Inducing Fine-grained Evaluation Capability in Language Models](https://arxiv.org/abs/2310.08491) (Kim et al., 2023). Trains an open judge on custom rubrics; here a distilled rubric helped only Opus.
- [LLM Evaluators Recognize and Favor Their Own Generations](https://arxiv.org/abs/2404.13076) (Panickssery et al., 2024). Shows judges can favour their own model's text, a confound this study cannot rule out for Opus.
