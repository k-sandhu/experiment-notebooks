# Can a language model write a random forest and an LSTM by hand?

When a lender screens loans or a shop plans staffing, predictions usually come from a trained model. A random forest handles tables using decision trees that ask yes-or-no questions (such as "is column 3 above 5.0?") and vote on the outcome. An LSTM, short for long short-term memory network, forecasts sequences like daily sales by reading one day at a time, updating a small bank of memory numbers, and combining them through a formula set by a few hundred weights.

Either way, the finished model is just a file of numbers: split thresholds and leaf votes for a forest, or weight arrays for a neural network. Normally a training program fits those numbers from labelled examples. Here, a language model with no tools, calculator, or code execution reads a small sample and writes the entire parameter file directly by hand, to be run unchanged on hidden data.

To see why that might work, consider a made-up example. Imagine points on a 10 by 10 grid: points inside a circle around the center are labelled "inside," points outside are "outside," and one label in ten is flipped at random by noise. Because a decision tree can only cut horizontally or vertically, it builds a staircase of rectangles around the circle.

Standard training often carves boxes around stray noisy points, whereas a writer who spots the circle places clean cuts and ignores the noise. In the same way, a handwritten LSTM can wire memory cells to hold last week's sales and add a promotion lift, instead of tuning weights on noisy history by trial and error.

## The question and headline results

Can a language model with no tools write a working random forest and LSTM directly as parameter files from a small labelled sample, and how do they compare with trained models and simple baselines?

Eight models each wrote three forests for four classification tasks and three LSTMs for two sales tasks, for 144 calls in total. Every returned file ran unchanged on 5,000 hidden rows for accuracy or 140 hidden days for RMSE (root mean squared error in sales units, where lower is better).

- On rule-based tables, GPT-6.1 Sol scored 92.0% to 92.4% on all nine runs against a 92.6% noise ceiling, beating both a same-size trained forest at 54.2% and gradient boosting at 75.4% on 200 rows. Opus, Muse, and Fable cleared 90% on several runs, while Sonnet, Kimi, and DeepSeek stayed under 60%.
- On a smooth table with no simple rule, writing lost its edge: Sol's median accuracy of 71.1% roughly matched the trained forest at 69.4% and trailed gradient boosting at 74.1%.
- On weekly sales, 16 of 21 readable weekly LSTMs beat a trained LSTM at 3.87 RMSE, with Opus, Fable, and Sol reaching 2.60 to 3.02. Still, none of the 42 readable LSTMs beat simple linear regression (2.47 weekly, 3.17 two-cycle) or caught the 30-day payday cycle.
- Format failures were counted apart from wrong answers: six models returned valid files on all 18 calls, DeepSeek succeeded on 16 of 18, and GLM 5.3 succeeded on only 2 of 18, hitting its token cap 15 times and mis-sizing a matrix once.

Because visible and hidden scores correlated at 0.97 for forests and 0.98 for LSTMs, generating three candidates and picking the best on visible rows delivered near-ceiling forests from four models. On smooth tables or additive sales series, standard training and linear regression remain stronger and cheaper. Every task here is synthetic and built around clean rules, and three repeats show spread rather than exact reliability.

![Written forest accuracy across the four classification tasks compared with trained baselines and the 92.6% ceiling.](figures/forest_accuracy.png)

## How the test worked

All six datasets were generated fresh on 9 November 2026 with fixed random seeds, so nothing appeared in training and true ceilings and floors are known. Each classification task has eight input columns, four classes, and 5,000 hidden rows, with every forest capped at 20 trees and 8 splits per path.

Three classification tasks share the same layered rules across 200, 600, and 1,500 visible rows: a circle on two columns overrides a category-and-threshold rule, which overrides an "exactly one above 5" rule on two other columns, with two columns left as pure noise. Flipping 10% of labels at random sets a 92.6% accuracy ceiling. A fourth 600-row task replaces the rules with smooth sine waves so no short formula exists.

The two forecasting tasks are 700-day daily sales series (560 visible, 140 hidden) combining an upward trend, a weekly cycle, occasional promotions (+15 on the day, -6 the next day), and carry-over noise. The second series adds a 30-day payday wave at month-start and month-end.

For each series, models write 393 weights for an 8-unit LSTM reading four to five weeks of history and promotion flags. Error is measured by RMSE in sales units, which penalizes large misses more heavily than small ones, with a true-formula floor of 1.97 weekly and 1.90 two-cycle.

```mermaid
flowchart LR
    gen["Fixed-seed data"] --> prompt["Single-turn prompt<br/>data + inference code"]
    prompt --> calls["8 models x 6 tasks x 3<br/>144 calls, no tools"]
    calls --> parse["Parser<br/>loadable or 5 errors"]
    parse --> run["Run unchanged<br/>5k rows / 140 days"]
    run --> score["Accuracy / RMSE"]
    gen --> refs["Trained baselines"] --> score
```

Every call was single-turn with tools off. As a worked example, here is Claude Fable 5.1's first 600-row forest (3 trees, 175 nodes) scoring hidden row 0, which sits inside the circle:

```text
tree 0: x0 > 2.15 -> x0 <= 7.85 -> x0 <= 5 -> x0 > 3.5 -> x0 <= 4 -> x1 > 2.44 -> x1 <= 7.56 -> leaf [0, 0, 0, 3]
tree 1: x1 > 2.15 -> x1 <= 7.85 -> x1 <= 5 -> x1 > 3.5 -> x1 <= 4 -> x0 > 2.44 -> x0 <= 7.56 -> leaf [0, 0, 0, 3]
tree 2: x7 <= 1.5 -> x3 > 5 -> x4 > 5 -> leaf [1, 0, 0, 0]
average vote [0.333, 0.0, 0.0, 2.0] -> class 3 (circle); label 3, rule 3
```

Fable gave the circle trees a vote of 3 against tree 2's vote of 1 so the circle overrides the fallback rule, reaching 91.5% accuracy overall and 98.7% rule agreement. On weekly sales, Fable's first LSTM predicted 131.29 on promotion day 569 against true sales of 128.55, while copying last week's weekday missed at 109.95.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider / CLI | Size / prec. | Settings | Why included |
|---|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` 2.1.296 | Unpub. | High, 128k/msg | Frontier model (91% pilot) |
| Claude Fable 5.1 | `claude-fable-5-1` | Anthropic, `claude -p` | Unpub. | High, 64k/msg | Largest Anthropic model |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, `claude -p` | Unpub. | High, 128k/msg | Cheaper Claude baseline |
| GPT-6.1 Sol | `gpt-6.1-sol` | OpenAI, `codex exec` 0.160.1 | Unpub. | High, tools off | Strongest OpenAI CLI |
| Muse Wonder Full | `muse-wonder-full-1.0` | Meta, `muse exec` 1.4.14 | Unpub. | High, `empty` | Strongest Meta Muse |
| Kimi K3.1 Pro | `moonshotai/kimi-k3.1-pro-20261023` | OpenRouter (Moonshot) | 2.8T/104B mxfp4 | High, 128k cap | #1 open-weight (9 Nov) |
| GLM 5.3 | `z-ai/glm-5.3-20260816` | OpenRouter (Z.AI) | 753B/40B fp8 | High, 128k cap | #3 open-weight model |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-20261017` | OpenRouter (DeepSeek) | 552B/16B unpub. | High, 128k cap | #2 open-weight, low cost |

</details>

## Results and visuals

The table shows median scores across three runs, with the min-to-max range in parentheses and readable counts whenever under 3/3. Higher is better for hidden forest accuracy (%); lower is better for hidden LSTM RMSE.

| Model or reference | Rules 200 | Rules 600 | Rules 1,500 | Smooth 600 | Weekly RMSE | Two-cycle RMSE |
|---|---|---|---|---|---|---|
| GPT-6.1 Sol | 92.3 (92.0-92.4) | 92.4 (92.4-92.4) | 92.4 (92.0-92.4) | 71.1 (69.5-71.8) | 2.83 (2.79-2.95) | 4.65 (4.02-5.71) |
| Claude Opus 5.5 | 91.0 (62.9-91.6) | 81.8 (63.7-91.4) | 91.8 (62.1-91.9) | 63.1 (62.9-68.5) | 2.84 (2.60-3.02) | 4.06 (4.02-6.92) |
| Claude Fable 5.1 | 90.8 (78.9-91.7) | 81.6 (62.2-91.5) | 62.2 (61.8-81.9) | 67.6 (64.9-67.8) | 2.70 (2.63-2.97) | 4.68 (4.07-5.32) |
| Muse Wonder Full | 91.9 (91.3-91.9) | 89.8 (28.9-91.5) | 33.5 (26.3-80.2) | 53.8 (44.4-59.6) | 3.31 (3.14-4.02) | 4.65 (4.08-4.66) |
| Kimi K3.1 Pro | 47.5 (45.1-51.6) | 58.5 (41.8-59.1) | 45.8 (41.6-52.5) | 60.5 (60.4-60.8) | 3.34 (3.30-3.56) | 4.96 (4.85-5.58) |
| DeepSeek V4.1 Flash | 48.7 (40.2-55.1) | 40.1 (33.1-42.8) | 37.0 (34.8-39.3), 2/3 | 55.0 (53.6-56.3), 2/3 | 4.89 (4.36-5.92) | 7.12 (6.70-7.18) |
| Claude Sonnet 5.5 | 45.3 (42.9-45.9) | 39.1 (37.5-45.7) | 39.5 (38.8-45.5) | 62.4 (61.8-63.3) | 3.61 (3.40-6.26) | 6.75 (5.48-7.97) |
| GLM 5.3 | 37.6, 1/3 | 0/3 | 30.5, 1/3 | 0/3 | 0/3 | 0/3 |
| *Trained forest (20 trees)* | 54.2 | 65.0 | 77.9 | 69.4 | - | - |
| *Trained forest (200 trees)* | 59.9 | 70.9 | 82.4 | 72.3 | - | - |
| *Gradient boosting* | 75.4 | 84.7 | 88.5 | 74.1 | - | - |
| *Same weekday last week* | - | - | - | - | 8.35 | 8.37 |
| *Trained LSTM (8 units)* | - | - | - | - | 3.87 | 5.13 |
| *Linear model* | - | - | - | - | 2.47 | 3.17 |
| *Ceiling / true formula* | 92.6 | 92.6 | 92.6 | 92.6 | 1.97 | 1.90 |

Trained trees gained steadily from 200 to 1,500 rows, while Sol stayed at the ceiling from 200 rows onward and Muse and Fable dipped on the longest prompt. Almost every writer solved the category rule; the circle separated the top four writers from the rest, and the "exactly one above 5" rule caused most remaining drops.

![Decision maps on x0/x1 and x3/x4 for four written forests and two trained models on the 600-row task.](figures/forest_maps.png)

Top written forests trace a clean staircase around the circle on `x0` and `x1`, cut neatly near 5 on `x3` and `x4`, and ignore the noise columns completely. Trained forests carve jagged boxes around noisy points, and gradient boosting tightens them without recognizing the circle.

![Written-LSTM RMSE by model across both sales series compared with trained and linear baselines.](figures/lstm_rmse.png)

Every readable LSTM beat repeating yesterday at 11.23 RMSE and copying last week's weekday at 8.35. Training the same 393-weight LSTM on 500 days proved fragile across 36 random starts, with error swinging from 2.57 to 10.1 and overshooting sharply on hidden days 588 and 608 where handwritten LSTMs stayed close.

![Lag sensitivity heatmaps and promotion effects for each readable LSTM and baseline on both sales series.](figures/lstm_lag_profiles.png)

Strong written LSTMs averaged sales from 7, 14, and 21 days earlier and wired in the promotion jump and next-day dip; Fable's first weekly file even built repeating oscillators inside its memory cells. None used yesterday's carry-over noise or spotted the 30-day payday surge, leaving large misses at month-start.

More reasoning tokens did not buy better files. Sol wrote all nine ceiling forests using a median of 14,395 tokens, or roughly USD 0.29 in API-equivalent cost per call. Opus and Fable spent far more tokens and cost on failed runs than winning ones, and DeepSeek burned over 55,000 tokens per call while scoring below 60%.

## Where it went wrong

![Readable vs unreadable reply breakdown across all 18 requests per model.](figures/format_failures.png)

- Runaway reasoning and schema slips (GLM 5.3, DeepSeek): GLM 5.3 hit its 128,000-token cap checking weight math in 15 of 18 calls and once wrote a 33-row matrix instead of 32. DeepSeek had one cutoff and one 21-tree file against the 20-tree limit; a looser JSON parser rescued zero replies.
- Misplaced rule (Claude Opus 5.5, 600-row run 1, 63.7%): Opus drew a clean circle on the first two columns but placed zero splits on the "exactly one" columns, painting the corners of the circle plane as class 1 instead. That mistake appeared in all three Opus runs below 64% and most Kimi runs.
- Noise splits and shallow fallback (Fable and Muse, 600-row runs): Fable's 62.2% forest spent 64 splits on the unused noise columns `x5` and `x6`. Muse's 28.9% forest fell back to 20 tiny depth-2 trees across every column, below always guessing the commonest class at 31.1%.
- Missed paydays and dips (LSTMs): Every written LSTM missed month-start paydays on the two-cycle series, posting payday errors of 7.0 to 12.6 RMSE versus 4.86 for linear regression. Muse, Kimi, Sonnet, and DeepSeek also often skipped the -6 dip after promotions.

Three minor scoring quirks do not change the top rankings: seven forests reused a child node across parents (stricter checks drop Sol's smooth runs, leaving Fable at 67.6%), two Claude replies exceeded the 128,000-token open-weight cap, and 13 duplicate open-weight calls scored the second reply. Full sensitivity checks live in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Takeaways and limitations

- On small, noisy tables with a short rule, a frontier model can write a readable forest that beats trained trees. Generating three candidates and keeping the best on visible data picked the strongest hidden file in 37 of 44 comparisons; only Sol was reliable without retries, and also among the cheapest.
- On smooth tables or additive sales series, standard tree training and linear regression remain better and far cheaper.
- All six tasks are synthetic and built around neat rules, and three repeats cannot pin down exact reliability (Sol's 9 of 9 still permits a true rate down to 72%).
- Only one prompt, one 8-unit LSTM size, and untuned default baselines were tested; unequal token caps, two relaxed parser rules, and 13 duplicate calls are logged in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Inspect code, prompts, and cached outputs in [`45_handwritten_forest_lstm.ipynb`](45_handwritten_forest_lstm.ipynb). Offline replay from `data/responses/` needs no API keys (Python 3.11+ with `numpy`, `pandas`, `matplotlib`, `scipy`, `scikit-learn`, and `requests`):

```bash
jupyter nbconvert --to notebook --execute --inplace 45_handwritten_forest_lstm.ipynb
```

For fresh calls, set `NB45_FRESH=1`, delete target files in `data/responses/`, sign into `claude`, `codex`, and `muse`, and set `OPENROUTER_API_KEY`. The 144 scored calls and four GLM retries cost USD 117.52 across priced models, with Fable accounting for 57% of that total; duplicate runs added USD 5.64, pilots cost about USD 18, and Muse ran on a subscription. See [`data/PROTOCOL.md`](data/PROTOCOL.md) for the run ledger.

Future work: test real post-cutoff tabular datasets, try a two-step prompt that states the rule before writing JSON, and test a larger LSTM or an arm with code tools enabled.

Further reading (checked 9 November 2026):

- [Random Forests](https://doi.org/10.1023/A:1010933404324) (Breiman, 2001). Defines the trained forest reference.
- [Long Short-Term Memory](https://doi.org/10.1162/neco.1997.9.8.1735) (Hochreiter and Schmidhuber, 1997). Original paper on the LSTM gates written by hand here.
- [Why do tree-based models still outperform deep learning on typical tabular data?](https://arxiv.org/abs/2207.08815) (Grinsztajn et al., 2022). Explains why trees fit irregular tabular surfaces well, matching the smooth task.
- [Tracr: Compiled Transformers as a Laboratory for Interpretability](https://arxiv.org/abs/2301.05062) (Lindner et al., 2023). Compiles programs into neural weights, the step attempted here by reasoning alone.
- [Forecasting: Principles and Practice, simple methods](https://otexts.com/fpp3/simple-methods.html) (Hyndman and Athanasopoulos, 3rd edition). Defines the "same weekday last week" baseline.
