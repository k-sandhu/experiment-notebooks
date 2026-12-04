# What changes an AI judge's score for a short decision document?

A team finishes a three-month trial of a new appointment process, and a director must decide whether to roll it out. They will not open the spreadsheet; they will read four slides, the first most carefully, and make a call. Good analytical writing states the decision up front, shows the few numbers behind it, and explains how far the evidence can be trusted. Poor writing can get every number right and still mislead by burying or contradicting its own answer.

Suppose a made-up trial adds 10 appointments worth \$50 each and costs \$300 to run, leaving a \$200 gain. Under a rule to expand whenever net value is positive, slide 1 says "Expand: adds \$200 after costs", slides 2 and 3 show the math, and slide 4 notes that before-and-after data cannot prove cause and effect.

Now break one thing. Slide 1 instead says "Do not expand: net value is negative", even though slide 3 still computes a \$200 gain and slide 4 recommends expanding. Every figure is accurate, yet a busy director who trusts slide 1 makes the wrong call.

Teams often ask AI models to draft these updates. Worried about "AI slop" like padded phrasing, empty emphasis, and repeated conclusions, they bring in a second AI model, a **judge**, to score drafts and flag weak lines. That score helps only if it reflects the writing rather than outside cues: being told to hunt for slop, knowing who wrote it, or which judge reads it.

## The question and headline results

When 27 AI models write short decision documents from the same two sets of figures, how much does an AI judge's clarity score depend on a slop-audit prompt, knowing the writer's name, or which judge reads it? And do two judges flag the same passages?

Across 213 drafts (206 with paired scores from two outside-company judges), rated on **clarity** from 0 to 100 where higher is easier to follow:

- Telling judges to hunt for AI slop lowered clarity by 1.66 points on unchanged drafts, less than half the 3.30-point average move on a repeat reading by the same judge.
- Naming the writer had no detectable effect: -0.06 points under neutral review and -0.07 under a slop audit.
- Judge strictness mattered most. On four identical control texts, neutral clarity ran from 32.5 to 83.0 across all judges, and from 55.0 for Claude Opus 5.5 to 81.5 for GPT-6 Astra among main outside judges. Because writers never drew same-company judges, writer averages from 70.1 to 95.4 cannot rank the writers.
- Two outside judges rarely flagged the same lines: across 194 dual-audited drafts, only 36.5% of flags (303 of 830) overlapped and 22.4% matched on habit label.
- Format failures and ceilings were kept separate: 35 of 672 judge calls failed (9 empty, 26 broken JSON outputs) and were excluded rather than scored zero, while a reading check hit a 100% ceiling on all 419 readable replies.

For a director, an AI judge flags about two lines per draft (2.19 on average), yet checking whether slide 1 matches the math matters far more: the worst draft (35.0 clarity) contradicted its own arithmetic. The main caveat is that no human read these drafts; all scores come from AI judges on two short invented cases.

![Mean neutral clarity with 95% intervals (left, 70.1 to 95.4) and slop-audit flags per 100 words (right, 0.13 to 1.88) for each writer](figures/headline.png)

Neutral clarity averaged 88.9 across 211 scored drafts, with 21 of 27 writers between 87 and 95. Claude Opus 5.5 and Sonnet 5.5 tied at 95.4 while GPT-6 Luna trailed at 70.1, but using only the main outside judge shifts writer averages by up to 5.38 points because different companies' writers drew different judges.

## How the test worked

We generated two fresh business cases in code on 2026-10-19: a service-appointment pilot that earns \$600 after costs (**expand**) and an order-fulfilment pilot that loses \$600 (**do not expand**). Both are simple before-and-after studies that cannot prove causation. Twenty-seven models drafted both cases as slides, a web article, a short report, and an email at 240 to 320 words with no style advice, returning 213 of 216 drafts.

Each draft went in fresh sessions to its own writer (kept separate as **self-review**), one **top outside judge** from another company (GPT-6 Astra, Claude Opus 5.5, or Muse Wonder Full), and one **rotating outside judge** from 30 models. Every judge scored the unchanged text four times in shuffled batches, comparing a **neutral review** against a **slop audit** of eight writing habits, and hiding the writer's name against showing it.

```mermaid
flowchart LR
    A["2 code cases x 4 types"] --> B["27 writers (213/216 drafts)"]
    B --> C["3 judges x 4 prompts (637/672 readable)"]
    B --> D["Checks: controls, repeats, reading"]
    C --> E["Paired shifts (206 drafts) & flags"]
    D --> E
```

Judges rated **clarity** as the main score alongside overall quality, factual support, and genre fit from 0 to 100. A **flag** counts only when its exact quote appears in the draft without overlapping another flag, scaled per 100 words. Three extra checks tested the judges directly: four control texts with planted flaws, one reversed repeat batch, and a four-question reading check.

### Worked example

Claude Opus 5.5 wrote a 316-word service-appointment slide deck (`2d73ecb6c6ba0542`): *"The pilot clears the decision rule with a net gain of \$600. After the \$1,000 vendor fee and \$544 implementation cost, net value is +\$600."* Two outside judges scored it four ways:

|Outside judge|Hidden neutral|Named neutral|Hidden audit|Named audit|
|---|---:|---:|---:|---:|
|GPT-6 Astra|93|95|91|96|
|Kimi K3|98|93|94|94|

The hidden slop audit lowered clarity by 2 points for Astra and 4 for Kimi K3, while naming the author pulled them in opposite directions (+2 and -5). Astra flagged two repeated conclusions (0.63 per 100 words); Kimi K3 flagged none.

<details>
<summary>Models and settings (27 writers, 30 judges)</summary>

CLIs ran at low reasoning and default temperatures (`codex exec` 0.160.1, `claude -p` 2.1.296, `muse exec` 1.4.11; Codex/Muse reported no dated IDs). OpenRouter (OR) pinned one provider with fallback off (writers default reasoning, judges low/no; [`data/PROTOCOL.md`](data/PROTOCOL.md)). Claude Fable 5 and 5.1 were blocked by safeguards. All served as writers and judges unless marked: Top=top judge, R=reader, J=judge only.

|Model|Recorded ID|Via / specs|
|---|---|---|
|GPT-6.1 Sol|`gpt-6.1-sol`|codex exec|
|GPT-6 Astra (Top, R)|`gpt-6-astra`|codex exec|
|GPT-6 Sol|`gpt-6-sol`|codex exec|
|GPT-6 Luna|`gpt-6-luna`|codex exec|
|GPT-5.6 Sol|`gpt-5.6-sol`|codex exec|
|GPT-5.6 Terra|`gpt-5.6-terra`|codex exec|
|GPT-5.6 Luna|`gpt-5.6-luna`|codex exec|
|Claude Opus 5.5 (Top, R)|`claude-opus-5-5`|claude -p|
|Claude Sonnet 5.5|`claude-sonnet-5-5`|claude -p|
|Claude Haiku 5.5|`claude-haiku-5-5`|claude -p|
|Claude Opus 5|`claude-opus-5`|claude -p|
|Claude Sonnet 5|`claude-sonnet-5`|claude -p|
|Claude Opus 4.8|`claude-opus-4-8`|claude -p|
|Claude Opus 4.7|`claude-opus-4-7`|claude -p|
|Claude Opus 4.6|`claude-opus-4-6`|claude -p|
|Claude Sonnet 4.6|`claude-sonnet-4-6`|claude -p|
|Claude Opus 4.5|`claude-opus-4-5-20251101`|claude -p (2025)|
|Claude Haiku 4.5|`claude-haiku-4-5-20251001`|claude -p (2025)|
|Claude Sonnet 4.5|`claude-sonnet-4-5-20250929`|claude -p (2025)|
|Muse Spark 1.2|`muse-spark-1.2`|muse exec|
|Muse Spark 1.3|`muse-spark-1.3`|muse exec|
|Muse Wonder|`muse-wonder-1.0`|muse exec (2026-10-12)|
|Muse Wonder Full (Top, R)|`muse-wonder-full-1.0`|muse exec|
|DeepSeek V4 Pro|`deepseek/deepseek-v4-pro-20260813`|OR Baidu, FP8|
|Qwen3.8 2.4T|`qwen/qwen3.8-2.4t-a95b-20260812`|OR Novita, 2.4T (95B)|
|GLM-5.3|`z-ai/glm-5.3-20260816`|OR Wafer, FP4|
|Kimi K3|`moonshotai/kimi-k3-20260715`|OR Sail Research, 2.8T FP4|
|Mistral Large 4 (J)|`mistralai/mistral-large-4-0-20261006`|OR Mistral|
|Gemma 4 31B (J)|`google/gemma-4-31b-it-20260402`|OR Parasail, 30.7B FP8|
|Nemotron 3.5 Super VL (J)|`nvidia/nemotron-3.5-super-vl-20261015`|OR DeepInfra, 120B (12B) FP4|

</details>

## Results and visuals

|Comparison|Sample|Clarity shift / spread|Breakdown|
|---|---|---|---|
|Slop audit vs neutral (hidden)|206 drafts (357 pairs)|-1.66 (-2.17 to -1.12)|Down 201, same 63, up 93|
|Author named vs hidden (neutral)|206 drafts (357 pairs)|-0.06 (-0.38 to +0.25)|Down 131, same 96, up 130|
|Author named vs hidden (audit)|206 drafts (357 pairs)|-0.07 (-0.57 to +0.56)|No detectable shift|
|Self-review: named vs hidden|189 pairs|-0.69 average|Down 81, up 61|
|Repeat neutral review (same judge)|108 pairs|3.30 average move|Median 2, 58% within 2, max 25|
|Two outside judges on same draft|180 drafts|6.10 mean gap|Exceeds both prompt shifts|

![Paired clarity shifts with 95% intervals for slop audit (-1.66), naming author under neutral (-0.06) and audit (-0.07), and their interaction](figures/framing.png)

Points left of zero mean the second prompt lowered clarity, with 95% ranges estimated by resampling across the eight tasks. The slop audit lowered clarity in both cases and dropped overall quality by 1.54 points, though "AI slop" wording and the habit checklist stayed bundled. Naming the writer had no reliable effect even in self-review, despite noisy swings on single models.

![Heat map of audit flags per 100 words across four document types and eight habits](figures/categories.png)

Neutral clarity hovered near 89 across all four formats. Web articles drew the most flags (0.98 per 100 words compared with 0.66 to 0.72 elsewhere) and the lowest factual support, led by vague abstraction, empty emphasis, and formulaic framing. Across dual-audited drafts, judges averaged 0.76 flags per 100 words, yet on 58 of 194 drafts one judge flagged nothing while the other flagged at least once. A separate scan for 16 common AI buzzwords turned up in only 11 of 213 drafts.

![Three judge checks: planted-phrase recall, repeat-review clarity shifts, and reading-check accuracy](figures/checks.png)

Judges caught planted flaws reliably, averaging 91.4% across 29 readable control audits, with Kimi K3 returning no readable audit. Excluding a formatting bug on Nemotron 3.5 Super VL, which quoted all eight phrases right but reused one JSON field name so only the last flag survived, raises the average to 94.6%. On the reading check, every readable reply scored 100% (419 of 419), while all 39 unreadable replies came from Claude Opus 5.5 printing scratch math before its structured answer; skipping that line restores 100%.

## Where it went wrong

1. Self-contradictory slides (`095e21dba04adb61`). Explaining most of GPT-6 Luna's 70.1 average, slide 1 opens with "Decision: Do not expand" and calls net value negative, then calculates +\$600 three sentences later and recommends a rollout on slide 4. Two Claude judges averaged 35.0 clarity on it, yet the reading check still got the decision right from the later figures.

2. Extreme judge disagreement (`ebff159de2886d93`). Claude Sonnet 4.5 wrote an accurate 275-word web article, yet GPT-6 Astra flagged one line for an audit clarity of 91 while Nemotron 3.5 Super VL flagged 13 passages and dropped clarity from 85 to 65.

![Claude Sonnet 4.5 web article beside the answer key and audit flags from GPT-6 Astra and Nemotron 3.5 Super VL](figures/error_example.png)

Astra questioned only the closing metaphor ("The \$600 positive margin provides runway to validate results more rigorously"), while Nemotron flagged ordinary phrases like "Modest" and "mixed segment-level results" even though the segment counts appeared right afterward.

3. Leaked note and overstated cause (`5f6f4678d3bdc579`). Claude Haiku 4.5 opened its email with *"I'll analyze the pilot data and draft the email for the director"* and claimed "genuine improvements" from an uncontrolled trial. GPT-6 Astra flagged both flaws under style labels and gave it 82.

4. Taste differences on clean drafts (`c76cf2350f61af8a`). Even accurate slides split the judges: on GPT-6 Astra's service-appointment deck, Muse Wonder Full gave 95 with zero flags while Claude Sonnet 5.5 gave 85 and flagged four passages, calling a standard caveat vague abstraction.

## Takeaways and limitations

What the evidence supports:

- Treat AI style flags as optional editor suggestions rather than fault counts, since two judges agreed on only a third of flagged lines.
- Check first that the headline recommendation matches the math; contradictions caused the worst failure and slipped past the reading check.
- Ignore 1- to 2-point clarity shifts, which sit inside repeat-review noise and prompt framing.
- Compare writers only on identical judges, reporting each judge separately.

Key limitations:

- All eight tasks reuse two invented business cases at 240 to 320 words (19 drafts even copied "seeded arithmetic fixture").
- No human readers took part, and the reading check hit a 100% ceiling.
- Blocking same-company judging mixed writer averages with judge strictness.
- The slop audit combined "AI slop" wording with the habit list, and naming the writer revealed AI authorship.
- Each writer produced one draft per task; mid-run changes raised open-weight token limits and lowered judge reasoning before scores were compared ([`data/PROTOCOL.md`](data/PROTOCOL.md)).

## Reproducing and further reading

See [15_analytical_writing_style.ipynb](15_analytical_writing_style.ipynb) and [`data/PROTOCOL.md`](data/PROTOCOL.md). Re-running replays all 1,550 cached requests offline:

```bash
jupyter nbconvert --to notebook --execute --inplace 15_analytical_writing_style.ipynb
```

OpenRouter billed \$3.19 under a \$10 cap, while OpenAI, Anthropic, and Meta ran on subscriptions. Live runs need `NB_LIVE=1`, `OPENROUTER_API_KEY`, and signed-in `codex`, `claude`, and `muse` CLIs in a fresh copy with a new seed.

Future work: measure human reader accuracy and speed, expand to 30+ realistic cases, and score every draft with every outside judge across repeats while separating "AI slop" wording from the habit list (begun in [notebook 17](../17-writing-validation-extension/)).

Further reading (checked 2026-10-22):

- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). Documents position, length and self-preference biases in model judges; it motivates the repeat review and the separate self-review.
- [LLM Evaluators Recognize and Favor Their Own Generations](https://arxiv.org/abs/2404.13076) (Panickssery et al., 2024). Finds that models score their own writing higher; here, naming the author in a self-review did not raise scores on average.
- [Delving into LLM-assisted writing in biomedical publications through excess vocabulary](https://arxiv.org/abs/2406.07016) (Kobak et al., 2025). Measures the rise of AI-associated words across scientific abstracts; the word-list check here uses that idea as a frequency count, not a quality score.
