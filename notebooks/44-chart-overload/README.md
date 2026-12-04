# When a model is given more than one chart can show, what does it leave out?

Imagine an analyst at a meal-kit company who needs one chart for Thursday's pricing meeting. In April, the Family plan rose from \$79 to \$89 a week, and the committee wants to decide in a ten-second glance whether to reverse the increase.

Two facts decide that call: Family cancellations more than doubled after April, from about 3% to 6.5% a month, and September covers only half a month, so its low rate is not a recovery. The notes also hold true details that do not affect the decision, such as Couple being the largest plan and Vegetarian growing fastest.

Handing that table and notes to an AI model invites two opposite mistakes. Either the chart crowds the slide with point labels, legends and extra panels, or it looks tidy while dropping the September warning or the cancellation rates.

In a simplified illustrative case with just three notes, a cluttered chart plots four bright lines with 48 point labels and a Vegetarian footnote while skipping September. A useful chart puts Family in red against one grey average line, states the finding in the title, prints the before-and-after rates, flags September and leaves Vegetarian off.

You can guide a model across five escalating prompt levels, from a bare request up to quoting the key notes or showing the model its own chart to revise. This study tests what each step buys.

[![Interactive explainer: What an AI model leaves off a chart](https://k-sandhu.github.io/visual-explainer-skills/examples/44-chart-overload/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=44-chart-overload)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=44-chart-overload): An AI model makes one chart for a ten-second look at a meeting. Slide from a bare request to fuller instructions and see how many labels and key numbers survive.*

## The question and headline results

Given a data table and notes with more true facts than one chart should show, does an AI model keep what the decision needs and leave the rest off?

Three models (Claude Opus 5.5, Muse Wonder Full and DeepSeek V4.1 Flash) drew 180 matplotlib charts across 12 fictional briefs. Each chart was checked with automated label counts, an image-only quiz taken by a neutral vision reader (Kimi K3.1 Pro), and blind ratings from three judge models (Claude Opus 5.5, Muse Wonder Full and neutral GPT-6.1 Sol).

Bare requests (L0) averaged 15.4 labels per chart, and stating the decision alone (L1) barely thinned them to 12.1. Six general design rules (L2) cut labels to 5.3 and removed legends, yet models dropped 32% of critical numbers and quiz accuracy fell from 84% to 57%.

Only quoting the three priority notes and asking to omit the rest (L3) gave both focus and completeness: 7.4 labels, almost no extra trivia, and 96% of critical numbers right (a 0.98 critical score against 1.00 for reference charts). Showing a model its own L2 chart to revise (L4) left accuracy flat at 60%, though it fixed visual bugs and cut judge-listed drawing errors from 0.89 to 0.39 per chart.

Format failures did not affect these results: all 180 charts rendered (178 first try, 2 after one repair), all 384 reader replies parsed, and 575 of 576 judge replies parsed. Main message (89% to 100%) and caveat handling (89% to 97%) sat near the ceiling and cannot rank the levels.

Back in the meal-kit meeting, clean and complete charts arrived only when the prompt named which notes mattered. The person asking still had to do the editing.

The main caveat is the AI reader itself. Kimi K3.1 Pro inspects tiny labels at full resolution and got the main message on all 36 bare-request charts, even one with 118 labels. A person glancing at a slide for ten seconds would lose far more to clutter, as judges' clarity scores reflect (3.7 out of 5 at L0 versus 4.5 at L2).

![Headline results: labels drop from 6 to 24 at L0 to about 5 at L2 and 6 to 8 at L3; critical score dips at L2 (0.73 to 0.87) and peaks at L3 (0.94 to 1.00).](figures/headline.png)

## How the test worked

Twelve synthetic briefs (B01 to B12) were generated in code so no model had seen them and every quiz answer had exact ground truth. Each pairs a business or public-sector decision with a table of 24 to 220 rows and ten unlabelled notes in mixed order: two critical facts, one critical caveat and seven secondary notes.

Prompts asked for one 10 by 6 inch matplotlib chart across five levels:

- L0 (bare request): "Make a chart from this."
- L1 (purpose): adds the audience, decision and ten-second slide setting.
- L2 (design rules): adds six habits (headline finding title, needed data only, one highlight colour against grey, sparse number labels, brief caveat, honest single-axis scales).
- L3 (priorities): quotes the three critical notes and asks to leave the rest off.
- L4 (look and revise): shows the model its own L2 code and PNG to improve.

Twelve author-drawn reference charts verified the quiz, averaging 4.1 labels and a 1.00 critical score. Finished charts were measured by automated counts of matplotlib annotations ("labels"), legends and overlaps; a two-step image-only quiz to Kimi K3.1 Pro; and blind ratings from three judges seeing the full brief.

The critical score averages main message (0 or 1), caveat handled (0 or 1, crediting omitted incomplete data) and share of critical numbers read accurately. Getting the message, handling the caveat and reading 2 of 4 numbers gives (1 + 1 + 0.5) / 3 = 0.83.

```mermaid
flowchart LR
    A["12 briefs"] --> B["3 makers<br/>144 drafts (L0-L3)"]
    B --> C["Run matplotlib<br/>PNG + counts"]
    C -->|"36 L2"| D["L4 revise<br/>sees own PNG"]
    D --> C
    C --> E["Reader quiz<br/>Kimi K3.1 Pro"]
    C --> F["3 blind judges<br/>Claude, Sol, Muse"]
    R["12 references"] --> E
    R --> F
```

### Worked example (B01, Muse Wonder Full at L2)

![Muse Wonder Full L2 chart for B01: Family cancellation rate in red (3.1% before April, 6.5% after), other plans in grey, April note missing dollar signs ("79→89"), September excluded in footnote.](figures/worked_example.png)

On the meal-kit brief at L2, Muse drew a tidy chart with 8 labels, one highlight colour and no legend. From the image alone, Kimi K3.1 Pro captured the message, the September caveat and both cancellation rates (3.1% and 6.5%), but returned `null` for the omitted subscriber counts, scoring 0.83.

Judges rated the chart 7.3 out of 10 overall, flagging the missing 19% subscriber drop and two overlapping labels. None of them noticed that matplotlib had silently stripped the dollar signs from `$79→$89` to print "79→89".

<details>
<summary>Models and settings</summary>

Every call ran in an empty folder with no tools; all makers used "You are a helpful assistant."

| Role | Model | Pinned version | Provider / CLI | Size | Settings | Why included |
|---|---|---|---|---|---|---|
| Maker | Claude Opus 5.5 | `claude-opus-5-5` | `claude -p` (2.1.296) | Unpublished | effort high | Anthropic top model |
| Maker | Muse Wonder Full | `muse-wonder-full-1.0` | `muse exec` (1.4.14) | Unpublished | reasoning high | Meta top model |
| Maker | DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-1017` (`-20261017`) | OpenRouter (1st-party) | 763B MoE, MIT | reasoning high | Top open-weight vision model (Nov 2026) |
| Reader | Kimi K3.1 Pro | `moonshotai/kimi-k3.1-pro` (`-20261023`) | OpenRouter (mxfp4) | 2.78T, custom | default | Neutral vision reader |
| Judge | Claude Opus 5.5 | `claude-opus-5-5` | `claude -p` | Unpublished | effort medium | Top model (self-bias checked) |
| Judge | GPT-6.1 Sol | `gpt-6.1-sol` | `codex exec` (0.160.1) | Unpublished | reasoning medium | Neutral top model |
| Judge | Muse Wonder Full | `muse-wonder-full-1.0` | `muse exec` | Unpublished | reasoning medium | Top model (self-bias checked) |

</details>

## Results and visuals

Summary across 36 charts per level (12 briefs by 3 models) and 12 reference charts:

| Level | Labels | Secondary (of 7) | Message | Caveat | Numbers | Critical score | Judges (1-10) |
|---|---|---|---|---|---|---|---|
| L0, bare request | 15.4 | 1.58 | 100% | 89% | 84% | 0.91 | 6.2 |
| L1, purpose | 12.1 | 1.23 | 97% | 94% | 77% | 0.90 | 7.0 |
| L2, design rules | 5.3 | 0.44 | 89% | 97% | 57% | 0.81 | 7.5 |
| L3, priorities | 7.4 | 0.14 | 100% | 97% | 96% | 0.98 | 8.1 |
| L4, look and revise | 5.6 | 0.50 | 94% | 97% | 60% | 0.84 | 8.0 |
| Reference charts | 4.1 | 0.08 | 100% | 100% | 100% | 1.00 | 8.7 |

Stating the decision alone did not reliably trim clutter, and DeepSeek actually added labels when given context. Adding design rules brought every model down to 5 or 6 labels with zero legends, while naming priorities added about 2 labels back for needed values.

![Critical score breakdown: message and caveat stay at 89% to 100%; correct critical numbers drop from 84% at L0 to 57% at L2 (32% missing), jump to 96% at L3, and stay at 60% at L4.](figures/critical_parts.png)

Critical numbers drive the gap between levels. Under general design rules, models treated sparse labelling as a cue to omit values, leaving 32% missing compared with 9% on bare requests. DeepSeek fell sharpest to 36%, Muse dropped to 61%, and Claude held near 72%. Naming priorities lifted accuracy to 96%, while visual revision stayed at 60%.

![Judge ratings by level and model: secondary notes fall near zero at L3, overload drops from 2.4 to 3.5 at L0 to 1.2 to 1.7 at L4, and overall scores rise to 7.7 to 8.5.](figures/judges.png)

Judges confirmed that L3's extra labels carried needed facts rather than clutter, with secondary notes dropping from 1.58 at L0 down to 0.14 at L3. All three judges agreed closely on clutter and ranked the chart makers identically with no self-favouritism: Claude first, DeepSeek second and Muse third.

The judges disagreed only between L3 and L4. Neutral GPT-6.1 Sol preferred L3's completeness (8.5 versus 7.8), Claude called them even, and Muse preferred L4's cleaner layouts.

## Where it went wrong

### Clean chart, missing numbers (B07, Claude Opus 5.5 L2 vs L3)

![Left: Claude Opus 5.5 L2 returns chart plotting derived "defect returns per 100 units" (0.9 to 8.8). Right: its L3 chart showing footwear return rate (19.2%) and defect share (46%).](figures/example_l2_vs_l3.png)

On product returns (B07), Claude's L2 chart followed every design rule and averaged 8.7 out of 10 from judges, yet plotted a derived metric ("defect returns per 100 units sold") instead of the raw rates. Because footwear's 19.2% return rate was gone, the reader misread those derived values in its place.

Told at L3 to show return rate and defect share, Claude drew two clean panels and the reader got every value right. Across L2, 32% of critical numbers vanished and another 11% were misread because charts plotted derived rates or indices.

### The most crowded chart (B09, Muse Wonder Full L0)

On the 108-row staff survey (B09), Muse's bare-request chart printed 118 labels and 225 words across two panels, earning 3.7 out of 10 overall from judges. Yet Kimi K3.1 Pro read every tiny label at full resolution and scored it 1.00.

### Reframing the decision (B08 and B11, Claude Opus 5.5 L2)

Some low quiz scores came from defensible charts that answered a different question than the brief chose. On winter power (B08), Claude checked whether a 40 MW reserve would cover 14 January with Unit 3 running and showed a 12 MW shortfall; judges rated it 8 to 9 out of 10, yet the quiz gave it the study's lowest score (0.17).

On loans (B11), Claude plotted cost per \$100 lent (\$2.50 broker versus \$4.10 branch) instead of brokers' share of loan value, scoring 0.58. Across the study, 2 of the 7 missed main-message summaries were reasonable reframings a person would accept.

### Silent matplotlib dollar-sign bug (B01, B04, B11)

Matplotlib treats text between two dollar signs as italic math and strips the signs with no error, turning `$79 to $89` into "79to89". That bug hit 40 of 180 charts (22%), mostly in the three money briefs (B01, B04 and B11).

Showing the model its own PNG at L4 fixed 5 of 8 garbled L2 charts, cut overlapping text sharply, and halved judge-listed errors.

## Takeaways and limitations

What the evidence supports:

- Pair decision context with design rules to cut clutter; purpose alone did little.
- Name the critical numbers and caveats in the prompt, or check the draft, because general rules dropped 32% of critical numbers.
- Inspect the rendered PNG, or run one visual revision pass, to catch silent formatting and overlap bugs.
- Do not rely on an AI vision reader to flag clutter; it scored 1.00 on a 118-label chart.

Limitations (full run history in [`data/PROTOCOL.md`](data/PROTOCOL.md)):

- A full-resolution AI reader flatters cluttered L0 and L1 charts compared with a ten-second human glance, though L2 versus L3 is less exposed because both are sparse.
- One chart per brief, model and level mixes prompt effects with run-to-run variation, and notebook uncertainty ranges reflect variation across the 12 briefs only.
- Synthetic briefs with pre-written notes are tidier than real work and penalised reasonable reframings (B08, B11).
- The L2 drop may depend on one rule's wording, and judges disagreed on whether L4's cleaner layout outweighs L3's extra numbers.
- Results are specific to matplotlib. Two scoring adjustments made after seeing the first results (parsing ten B12 ranges as midpoints, and counting free-text titles separately from labels) shifted critical scores by at most 0.01 and changed no ranking.

## Reproducing and further reading

Code, cached data (`data/briefs/`, `data/charts/`, `data/cache/calls.jsonl`, `data/results/`) and outputs are in [`44_chart_overload.ipynb`](44_chart_overload.ipynb). Replay offline with zero API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 44_chart_overload.ipynb
```

For fresh runs, set `NB44_LIVE=1` with signed-in `claude`, `codex` and `muse` CLIs plus `OPENROUTER_API_KEY`. The full run made 1,146 calls for \$22.82 reported spend across Claude subscription equivalent and OpenRouter, with Muse and GPT-6.1 Sol on unpriced subscriptions.

Future work: test reworded L2 number rules or model-generated priority lists, pass quiz misses into L4 revision, and measure ten-second human reading on recent unannotated tables across repeated runs.

### Further reading

Links checked on 5 November 2026.

- [MatPlotAgent: Method and Evaluation for LLM-Based Agentic Scientific Data Visualization](https://arxiv.org/abs/2402.11453) (Yang et al., 2024). An agent that revises its plotting code from a vision model's feedback on the rendered chart; level L4 here is one round of the same idea.
- [VisEval: A Benchmark for Data Visualization in the Era of Large Language Models](https://arxiv.org/abs/2407.00981) (Chen et al., 2024). A benchmark that checks charts generated by language models for validity, legality and readability, partly with a vision model, much as this study combines counts with judges.
- [ChartQA: A Benchmark for Question Answering about Charts with Visual and Logical Reasoning](https://arxiv.org/abs/2203.10244) (Masry et al., 2022). Questions answered from chart images alone; the reader quiz here applies the same idea to the study's own charts, with answers computed from the data.
