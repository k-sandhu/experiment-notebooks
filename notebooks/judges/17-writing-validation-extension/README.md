# Does a writer's rank depend on which AI judges score it?

Grading hundreds of AI-written drafts by hand is slow, so teams often ask other AI models to act as **judges** that score clarity and accuracy and flag weak lines.

Because models tend to favour writing from their own company ([Panickssery et al., 2024](https://arxiv.org/abs/2404.13076)), a common precaution is to drop same-company judges: OpenAI drafts are scored only by non-OpenAI judges, and Anthropic drafts only by non-Anthropic judges.

That rule can backfire. Suppose Company A's judge is generous and gives about 95 out of 100 to any clear draft, while Company B's judge is strict and gives about 87. If two writers are equally good, dropping same-company judges scores one at 87 and the other at 95, creating an 8-point gap out of thin air. Giving both writers the same two judges, weighted equally, scores both at 91 and shows the tie.

Judges are also asked to flag "AI slop", meaning padded or formulaic prose. In an earlier study here ([notebook 15](../15-analytical-writing-style/)), adding an AI-slop warning and an eight-habit checklist lowered clarity by 1.66 points on unchanged drafts, yet two judges reading the same article rarely flagged the same lines (1 passage versus 13).

## The question and headline results

Does the ranking of six AI writers across 288 new decision documents depend on which judges score them? When fresh judges re-read 204 passages from notebook 15, do they confirm its prose flags, and does an "AI-slop" warning shift scores once the habit checklist stays fixed?

- Dropping same-company judges flipped the winner. Across the 282 drafts scored by all three judges, the outside-company panel placed GPT-6 Astra last of six at 88.21 clarity. Scoring every writer with the same three judges, weighted equally by company, moved Astra to first at 93.10 without changing a word.
- Strictness caused the flip, not favouritism. On every draft, the OpenAI judges scored higher than Claude by 9.01 points on average. Under Claude alone, GPT-6 Astra still came first (88.21 vs 87.92 for Claude Opus 5.5).
- Earlier prose flags rarely held up. Blinded judges found a wording problem in 1.6% of opinions on flagged passages versus 1.2% on unflagged ones; most confirmed concerns were about reasoning, not wording.
- With the habit checklist already present, adding an AI-slop warning shifted clarity by -0.31 points across 55 paired reviews (a 95% range from -0.70 to +0.02), leaving 32 scores unchanged.
- Format failures were rare and tracked separately: 3 of 432 main scoring requests broke format (leaving 282 of 288 drafts complete), and 78 OpenAI replies missing only closing `]}` brackets were repaired.

For a team choosing an AI writer, give every writer the same judges and check each judge's scores on its own, or strictness gaps can pick the winner. The main caveat is that every judgment here comes from an AI model; human reader and editor forms are built, though no human responses have been collected yet.

![Claude vs OpenAI mean clarity per writer showing a ~9-point gap, and writer ranks flipping GPT-6 Astra from last to first](figures/judge_panels.png)

## How the test worked

We generated 24 short business cases in code across six decision types, each with an exact arithmetic answer, rotating across emails, six-slide presentations, web articles, and academic reports. Six AI writers wrote two fresh drafts per case, yielding 288 usable drafts.

Three judges (GPT-6 Astra, GPT-6.1 Sol, and Claude Opus 5.5) scored every draft without knowing the author on **clarity** (the main score), **factual support**, **reasoning**, and **fit to document type** from 0 to 100, plus up to three concerns.

The originally planned **outside-company panel** drops same-company judges, leaving GPT-6 Astra with Claude alone, Claude writers with OpenAI alone, and Muse Wonder Full and DeepSeek V4 Pro with all three judges. A **common panel**, added during analysis, scores every writer with all three judges while averaging the two OpenAI judges first so both companies carry equal weight.

Two follow-up checks tested prose judging. Blinded judges who had neither written nor originally flagged a draft re-read 204 passages from notebook 15 to judge whether any genuine problem existed. Outside-company judges also scored 24 drafts under three prompts: neutral review, an eight-habit checklist, and that checklist plus an "AI-slop" warning. Uncertainty ranges are 95% intervals estimated by resampling the 24 cases 1,000 times.

```mermaid
flowchart TD
    A["24 code-generated cases<br/>6 decision types x 4"] --> D["6 writers x 2 drafts<br/>288 usable drafts"]
    D --> E["3 judges score all drafts<br/>432 requests, 429 readable"]
    E --> I["Outside-company vs<br/>common panel"]
    D --> G["Warning test: 24 drafts x 3 prompts<br/>216 requests, 55 pairs"]
    B0["Notebook 15: 213 drafts"] --> B["108 drafts sampled<br/>96 flagged, 108 unflagged"]
    B --> F["Passage re-check: blinded judges<br/>140 requests, 140 readable"]
```

### Worked example: prompt to two panel scores

Case `F1-1` is an email asking whether to expand a service. With 65 more standard appointments and 18 fewer complex ones at \$41 each, minus \$1,027 in setup costs and a \$400 vendor fee, the net gain is \$500, so the right call is to expand.

Claude Opus 5.5's first draft (`6aab6b1c14691720`) gets the +\$500 math right. GPT-6 Astra gave it 95 for clarity and GPT-6.1 Sol gave it 96 with no concerns, while Claude Opus 5.5 gave its own draft 88 over an unstated fixed-cost assumption in a partial rollout. Dropping same-company judges gives 95.5, whereas the common panel blends that OpenAI average with Claude's 88 to get 91.75. Across all 24 cases, Claude Opus 5.5 averages 95.54 outside-company and 91.73 under the common panel.

<details>
<summary>Models and settings</summary>

| Model | Version recorded | Called through | Precision | Settings | Role |
|---|---|---|---|---|---|
| GPT-6 Astra | `gpt-6-astra` (no date) | OpenAI, `codex exec` | unpublished | Low reasoning | Writer & judge; top OpenAI judge in notebook 15 |
| GPT-6.1 Sol | `gpt-6.1-sol` (no date) | OpenAI, `codex exec` | unpublished | Low reasoning | Second OpenAI judge |
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` | unpublished | Low reasoning | Writer & Claude judge; top Anthropic judge in notebook 15 |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, `claude -p` | unpublished | Low reasoning | Mid-sized Claude writer |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic, `claude -p` | unpublished | Low reasoning | Smallest Claude writer |
| Muse Wonder Full | `muse-wonder-full-1.0` (no date) | Meta, `muse exec` | unpublished | Low reasoning | Writer with no judge company here |
| DeepSeek V4 Pro | `deepseek/deepseek-v4-pro-20260813` | OpenRouter, Sail Research | FP4 | Low reasoning | Open-weight writer with no judge company here |

Model sizes are unpublished. Tools: Codex 0.160.1, Claude Code 2.1.296, `muse exec` 1.4.11 (empty folder, tools off); DeepSeek pinned to Sail Research with fallback off. Judges were limited to OpenAI and Anthropic by design.

</details>

## Results and visuals

### Writer scores under the two panels

| Writer | OpenAI avg | Claude judge | Outside-company (rank) | Common panel (rank) |
|---|---:|---:|---:|---:|
| GPT-6 Astra | 98.00 | 88.21 | 88.21 (6) | 93.10 (1) |
| Claude Opus 5.5 | 95.54 | 87.92 | 95.54 (1) | 91.73 (2) |
| DeepSeek V4 Pro | 96.12 | 86.15 | 92.80 (4) | 91.14 (3) |
| Claude Haiku 5.5 | 95.12 | 86.58 | 95.12 (2) | 90.85 (4) |
| Muse Wonder Full | 95.72 | 85.96 | 92.42 (5) | 90.84 (5) |
| Claude Sonnet 5.5 | 94.94 | 86.71 | 94.94 (3) | 90.82 (6) |

Each judge company puts GPT-6 Astra first on its own (98.00 from OpenAI and 88.21 from Claude). Astra drops to last only when graded solely by the stricter Claude judge while Claude writers are graded solely by OpenAI. The same roughly 9-point gap appears on the neutral writers, Muse Wonder Full and DeepSeek V4 Pro, confirming strictness rather than favouritism. Under the common panel, ranks 3 through 6 span just 0.32 points and are effectively tied.

Other checks align with this picture. Two fresh drafts of the same case by the same writer differed by 1.89 clarity points on average for the same judge, and dropping repaired replies shifts outside-company scores by at most 0.67 points. On length, 76 of 288 drafts missed their target word range, mostly longer articles and reports, while GPT-6 Astra hit the target on all 48 of its drafts.

![Clarity heat map for six unchanged drafts: Claude judge scores 72 to 88 while OpenAI judges score 93 to 100](figures/same_text_examples.png)

On the six unchanged drafts above, Claude scored between 72 and 88 with one to three concerns each, while OpenAI judges gave 93 to 100 with zero concerns on five of six. The widest gap is row 4 (`2881ca4f1e31ec4e`), an Astra report on `F1-4`, where Claude gave 72 for an unsupported causal claim, missing headings, and repetition, versus 95 and 97 from OpenAI.

### Re-checking earlier prose flags

![Blinded opinions on 96 flagged vs 108 unflagged passages: 16.1% vs 5.2% any problem, 1.6% vs 1.2% prose problem](figures/adjudication.png)

Blinded judges rarely confirmed a prose fault: wording issues appeared in 1.6% of opinions on flagged passages versus 1.2% on unflagged ones. Overall concerns were three times higher on flagged lines (16.1% vs 5.2%), yet 29 of those 38 concerns were about reasoning and only 4 were about wording.

On DeepSeek's article (`81f758a9e0933dac`), "The pilot's gross benefit is real" had earlier been flagged as empty emphasis, yet both fresh judges called it a serious reasoning flaw because the draft had just noted other possible causes. The only two flagged passages drawing fresh wording complaints, including a Haiku email (`2144b2f2cfea0a70`), had both copied "seeded arithmetic fixture" from notebook 15's source note.

### Adding an AI-slop warning

![Paired clarity changes: habit list minus neutral at -0.32, warning minus habit list at -0.31 with interval crossing zero](figures/framing.png)

Adding the eight-habit checklist lowered clarity by 0.32 points (a 95% range from -0.62 to -0.06). Adding the AI-slop warning on top shifted clarity by another -0.31 points (-0.70 to +0.02), leaving 32 of 55 pairs unchanged, lowering 14, and raising 9. Excluding repaired replies gives a similar -0.46 shift, showing the warning label itself had little or no reliable effect.

## Where it went wrong

In a web article for case `F5-3` (`4b18caca8fb62c3f`), Claude Opus 5.5 miscalculated a low-scenario test as \$2,820 gross and -\$140 net instead of \$2,940 gross and -\$20 net. All three judges caught the mistake, yet GPT-6.1 Sol made an arithmetic error of its own, writing \$2,960 divided by 112 as \$26.79 instead of \$26.43 (which the draft got right).

Concern lists also do not explain every lost point. On GPT-6 Astra's `F1-1` email (`6d8506c6cd7f46c4`), the draft got the \$500 math and decision right. OpenAI judges gave it 100 and 99 with no concerns, while Claude gave 88 citing only an unfilled `[Your Name]` placeholder.

Fresh judges also split on whether a flagged line was wrong. On an Astra report (`d05f3e6433e13bb5`) mentioning "a seeded arithmetic fixture", Claude Opus 5.5 saw a minor prose flaw for management readers while GPT-6.1 Sol saw no issue for academics, as shown below. Judges disagreed on 8 of 96 flagged passages.

![Left: GPT-6 Astra report passage and earlier flag. Right: Claude Opus 5.5 and GPT-6.1 Sol giving opposite verdicts](figures/error_example.png)

Only 3 of 432 main scoring requests broke the output format (two Sol replies used an invalid category; one Astra reply omitted a draft), and the two follow-up checks had zero format failures. Seventy-eight OpenAI replies missing only closing `]}` brackets were repaired after verifying every inner field was valid.

## Takeaways and limitations

What the evidence supports:

- Score every writer with the same judges and inspect per-judge scores alongside averages.
- Do not drop same-company judges unless the remaining judges share the same scale; here, that rule turned a 9-point strictness gap into a rank reversal.
- Treat AI prose flags cautiously: confirmed issues on flagged lines were mostly unsupported reasoning, and judges' own math needs checking.

Limitations:

- Every rating comes from an AI model; human reader and editor forms are built in `data/human/`, but no responses have been collected yet.
- Only two companies supplied judges (three models total), so an outside-company panel could never balance strictness across both sides.
- The 24 cases are synthetic packets with every number supplied, and each case maps to one format, mixing case and format effects.
- The 204 re-checked passages come from two cases, and the neutral re-check differed from notebook 15's original audit.
- Command-line tools add default settings (comparing configured products, not bare models), and both the common panel and bracket repair were added during analysis ([`data/PROTOCOL.md`](data/PROTOCOL.md)).

## Reproducing and further reading

Full code and outputs are in [17_writing_validation_extension.ipynb](17_writing_validation_extension.ipynb). Re-running replays everything offline from `data/` (1,076 requests, 1,081 attempts):

```bash
jupyter nbconvert --to notebook --execute --inplace 17_writing_validation_extension.ipynb
```

Human forms also use [requirements.txt](requirements.txt). Live collection requires `NB_LIVE=1`, `OPENROUTER_API_KEY`, and signed-in `codex`, `claude`, and `muse` CLIs. OpenRouter spend for DeepSeek V4 Pro was \$0.18; OpenAI, Anthropic, and Meta ran on subscriptions (an estimated \$16.93 at Claude Code list prices).

### Future work

- Collect the prepared human reader and editor responses to test whether Claude's lower scores predict reader accuracy and effort.
- Add judges from two or three more companies scoring every draft to test whether adjusting for strictness prevents rank reversals.
- Compare schema-enforced structured outputs against plain JSON prompts to see if that eliminates missing-bracket replies.

### Further reading

Links checked on 2026-10-22.

- [Best practices for the human evaluation of automatically generated text](https://aclanthology.org/W19-8643/) (van der Lee et al., 2019). Sets out how to design reader tasks and report human evaluations; it guided the reader and editor forms.
- [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/) (Ribeiro et al., 2020). Tests models with structured families of cases; the six decision types follow the same idea of varying the reasoning, not just the numbers.
- [SummEval: Re-evaluating Summarization Evaluation](https://aclanthology.org/2021.tacl-1.24/) (Fabbri et al., 2021). Rates summaries on separate quality dimensions and compares automatic and human scores; here clarity, factual support and reasoning are scored separately for the same reason.
- [The Authenticity Gap in Human Evaluation](https://arxiv.org/abs/2205.11930) (Ethayarajh and Jurafsky, 2022). Shows how averaged ratings can misstate what readers prefer; the same caution applies to averaging judges with different scales.
