# Can a pretrained model forecast a new series without being fitted to it?

A forecast predicts a number before it happens, such as Ontario's electricity demand tomorrow at 5 p.m., next week's Wikipedia traffic, or next month's USD/CAD exchange rate. Planners rely on forecasts to schedule power plants, size servers, and manage currency risk. Guessing too high wastes capacity, guessing too low risks shortages, and an overly narrow range leaves too little in reserve.

Picture a town with a steady weekly rhythm that used 100 units of electricity last Tuesday at 6 p.m. Copying 100 for next Tuesday is called **seasonal naive**, meaning you repeat the last full cycle, and it is hard to beat when routines repeat. Now suppose last Tuesday fell during a heat wave at 130 units, while this week is mild at 100. Seasonal naive copies the old spike and misses by 30 units.

Two approaches try to do better. Traditional statistical methods fit an equation to the town's own history, needing per-series setup and seeing only one series. Newer **pretrained forecasting models** are trained once on large collections of other series, then given the town's recent numbers to predict **zero-shot**, with no fitting at all.

Most methods also return an **80% interval**, a range meant to hold the true value four times out of five; how often actual outcomes land inside it is its **coverage**. For a fair test, every target must occur after each model's weights were published, ruling out memory.

[![Interactive explainer: Forecasting next week's electricity use](https://k-sandhu.github.io/visual-explainer-skills/examples/16-time-series-zero-shot/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=16-time-series-zero-shot)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=16-time-series-zero-shot): A grid planner needs next week's power demand. Guess it yourself, then see whether models trained on other data beat simply copying last week.*

## The question and headline results

Given only recent numbers, do pretrained models beat seasonal naive and standard fitted methods an hour to a week ahead, or one to four weeks ahead for daily data, and do their 80% intervals cover about 80% of outcomes?

We tested seven pretrained models and five standard methods across six public series and 112 starting points. All 1,344 hosted forecasts and 1,120 local forecasts returned cleanly with zero unreadable replies, after 24 automatic retries for dropped connections. Error is measured with **relative MAE**, a method's average error divided by seasonal naive's error on the same forecasts, where 1.000 ties seasonal naive and lower is better.

- Four pretrained models tied for first at 512 past values: Chronos-2 at 0.860, Moirai 2 at 0.862, TiRex-2 at 0.869, and Toto 2 at 0.871. Separated by just 0.011, they cannot be ranked here.
- AutoETS led fitted methods at 0.961, trailing Chronos-2 by 0.101 on average. Across only six series, that lead is not established, since a 95% resampled range runs from 0.233 lower error to 0.015 higher.
- Gains split by series: the top four cut error by roughly a third on Ontario power demand while every fitted method lost, yet all four lost to seasonal naive on AI views and the USD/CAD rate. Older pretrained baselines, TTM R3 and Lag-Llama, lost overall.
- All four leaders drew narrow 80% intervals covering 65.5% to 70.1% of outcomes, and TimesFM 2.5's hosted intervals were unusable because its 10th percentile sat above its 20th at every step.

For a grid planner, handing three weeks of Ontario power history to any top-four model cut error by roughly a third with no fitting, though the planner would still need to widen the 80% interval, which missed 21% to 31% of Ontario hours. The main caveat is scope: six hand-picked series over two months with heavily overlapping windows cannot settle a universal ranking, and the host does not report exact weight revisions.

![Relative MAE with 512 past values for all twelve methods, sorted from Chronos-2 to Lag-Llama](figures/headline.png)

Blue bars show pretrained models and grey bars show traditional methods; bars left of 1.0 beat seasonal naive. Black whiskers mark a 95% range estimated by resampling the six series, overlapping widely across the top four models and AutoETS.

## How the test worked

Six public series were frozen on October 19, 2026: Ontario hourly electricity demand from IESO, Toronto hourly temperature and wind from Open-Meteo, daily English Wikipedia views for "Toronto" and "Artificial intelligence" from Wikimedia, and daily Bank of Canada USD/CAD rates. All 4,405 target points fall at least 49 days after the latest public weights, TiRex-2 on July 2, 2026.

Each method saw only 512 or 2,048 recent numbers, with TTM R3 and Lag-Llama limited to 512 by the host, and received no calendar dates, holidays, or weather inputs. Starting points were spaced one to nearly three days apart, so long forecasts of 168 hours or 28 daily steps overlap heavily; methods were scored at both short and long horizons.

```mermaid
flowchart TD
    A["6 frozen series (29,040 values)"] --> B["112 origins (Aug 20 to Oct 17, 2026)"]
    B --> C["224 histories (512 & 2,048 steps)"]
    C --> D["7 pretrained models on TSFM.ai<br/>1,344 forecasts (0 unreadable; 24 retries)"]
    C --> E["5 local baselines<br/>1,120 forecasts (0 unreadable)"]
    D --> F["Score short & long horizons<br/>relative MAE, 80% coverage, WQL"]
    E --> F
```

Scores are averaged equally across the six series. Alongside **relative MAE**, each method outputs nine percentiles from 10% to 90%: the outer two form the 80% interval checked for **coverage**, while **weighted quantile loss (WQL)** scores all nine together scaled by series size, so lower is better and overly wide bands are penalized.

Take one worked example, starting at midnight on August 20, 2026 at `ontario_demand_5544_512`. In the first hour, actual demand was 14,820 MW: Chronos-2 predicted 14,917 MW, while seasonal naive copied 15,873 MW from a hotter week. Over the full week, Chronos-2 cut average error from 1,561 MW down to 980 MW, a relative MAE of 0.628, and covered 140 of the 168 hours.

<details>
<summary>Models and settings</summary>

Seven pretrained models ran on [TSFM.ai](https://tsfm.ai/pricing)'s HTTP batch API (newest checkpoint listed per family on October 19, 2026; revisions cannot be pinned, so `ref.` records the public Hugging Face commit in [`data/model_provenance.json`](data/model_provenance.json)).

| Model | Version (`ref.`) | Size, licence | Context | Why included |
|---|---|---|---|---|
| Chronos-2 | `amazon/chronos-2` (`29ec376`) | Unrecorded; Apache 2.0 | 512, 2,048 | Newest Chronos |
| Moirai 2 | `Salesforce/moirai-2.0-R-small` (`30f43ff`) | Small; CC BY-NC 4.0 | 512, 2,048 | Only Moirai 2.0 |
| TiRex-2 | `NX-AI/TiRex-2` (`30788a3`) | Unrecorded; Apache 2.0 | 512, 2,048 | Newest weights (July 2, 2026) |
| Toto 2 | `Datadog/Toto-2.0-2.5B` (`51a2812`) | 2.5B; Apache 2.0 | 512, 2,048 | Largest Toto 2.0 |
| TimesFM 2.5 | `google/timesfm-2.5-200m-pytorch` (`1d95242`) | 200M; Apache 2.0 | 512, 2,048 | Newest TimesFM |
| TTM R3 | `ibm-research/ttm-r3` (`aca5d49`) | Unrecorded; CC BY-NC-SA 4.0 | 512 (limit) | Newest TTM |
| Lag-Llama | `time-series-foundation-models/Lag-Llama` (`72dcfc2`) | Unrecorded; Apache 2.0 | 512 (limit 1,024) | Oldest baseline (2024) |

Five local baselines ran on a Windows PC (Intel CPU, 22 logical cores): Seasonal naive (repeat last cycle: 168 h, 24 h, 7 d, or 5 business days; <0.001 s), AutoETS (`statsforecast` `"ZZA"`, 0.570 s), AutoARIMA (`statsforecast`, max 20 candidates, 0.419 s; hit cap 152 times with convergence warnings on all fits), Theta (`statsforecast` additive season, 0.049 s), and Lag boosting (`scikit-learn` trees, 100 rounds, seed 1601, 0.161 s, no intervals).

</details>

## Results and visuals

| Method | Kind | Rel. MAE (512) | Rel. MAE (2,048) | 80% cov. (512) | WQL (512) | Unreadable |
|---|---|---:|---:|---:|---:|---:|
| Chronos-2 | Pretrained | 0.860 | 0.844 | 67.4% | 0.120 | 0 |
| Moirai 2 | Pretrained | 0.862 | 0.815 | 65.5% | 0.122 | 0 |
| TiRex-2 | Pretrained | 0.869 | 0.835 | 68.3% | 0.123 | 0 |
| Toto 2 | Pretrained | 0.871 | 0.841 | 70.1% | 0.122 | 0 |
| TimesFM 2.5 | Pretrained | 0.911 | 0.869 | 21.0%* | 0.134* | 0 |
| AutoETS | Fitted | 0.961 | 0.900 | 71.1% | 0.137 | 0 |
| Seasonal naive | Reference | 1.000 | 1.000 | 81.6% | 0.151 | 0 |
| AutoARIMA | Fitted | 1.002 | 0.954 | 73.2% | 0.145 | 0 |
| Theta | Fitted | 1.086 | 0.932 | 83.4% | 0.190 | 0 |
| Lag boosting | Fitted | 1.150 | 1.304 | n/a | n/a | 0 |
| TTM R3 | Pretrained | 1.258 | not served | 54.7% | 0.176 | 0 |
| Lag-Llama | Pretrained | 1.334 | not served | 78.1% | 0.163 | 0 |

*TimesFM 2.5 had crossed quantiles at all 23,072 steps; Theta had 36 crossed steps.

Passing 2,048 past values helped every eligible pretrained model, lifting Moirai 2 to 0.815, and helped traditional statistical models just as much, trimming the best lead over AutoETS to 0.085; only Lag boosting worsened. Most hosted models replied in under a tenth of a second of server time, while Lag-Llama took nearly 22 seconds.

![Heat map of 512-step relative MAE by method and series, blue below 1 and red above 1](figures/by_series.png)

Blue cells beat seasonal naive and red cells lose. Pretrained leaders shone on Ontario's repeating hourly demand, cutting error by roughly a third while every fitted method lost, and posted smaller gains on weather and Toronto views. On irregular AI views and USD/CAD, all four leaders lost to seasonal naive, while TTM R3's surprise 0.887 on USD/CAD turned out to be a fluke.

![Bar charts of 80% interval coverage against an 80% target line and mean quantile loss](figures/intervals.png)

The top four pretrained models posted the best quantile loss, yet their 80% intervals covered only 65.5% to 70.1% of outcomes and tightened further on longer horizons. Seasonal naive, Lag-Llama, and Theta approached 80% coverage only with very wide bands: in the Ontario example, Theta averaged 15,428 MW wide against Chronos-2's 3,250 MW, hurting its quantile loss.

## Where it went wrong

On a typical cyclic week like `ontario_demand_6398_512`, Chronos-2 beat seasonal naive with 646 versus 834 MW average error and won 16 of 20 Ontario starting points, while AutoETS and AutoARIMA missed by over 2,400 MW. Four cases show where the models failed.

### Sudden drop in power demand

On `ontario_demand_6201_512`, Chronos-2's worst Ontario week with a relative MAE of 1.252, the model kept forecasting afternoon peaks above 19,000 MW while cooler weather pulled actual peaks down to 15,764 MW. More than half the week fell below its 10th percentile, leaving coverage at 44%.

### Sudden jump in page views

Chronos-2's worst 512-step forecast came on AI Wikipedia views at `wiki_ai_2816_512`, with a relative MAE of 1.66. After daily traffic climbed from 11,839 to 18,940 views, Chronos-2 expected it to cool back toward 14,160, but views stayed high and spiked to 31,799 while seasonal naive copied the higher recent week.

![Daily AI page views at origin wiki_ai_2816_512 showing actuals, Chronos-2, and seasonal naive](figures/error_example.png)

### Lucky drift on the exchange rate

TTM R3 beat seasonal naive at all 12 USD/CAD starting points, including `usd_cad_2411_512`, because its median drifted upward while Chronos-2 and TiRex-2 stayed flat and the real rate happened to climb. Because those starting points sat on consecutive business days, one rising spell was counted twelve times, and TTM R3's wide 0.178 CAD band hit 100% coverage without showing skill.

### Scrambled percentiles on TimesFM 2.5

At every forecasted step across the study, including `ontario_demand_5544_512`, TimesFM 2.5's hosted 10th percentile sat above its 20th. In the cached responses, its `mean` matched the 60th percentile instead of the 50th, pointing to a one-slot label shift on the server. Rescoring after the fact with `mean` improves TimesFM 2.5 from 0.911 to 0.886 at 512 steps, still behind the top four, and from 0.869 to 0.844 at 2,048 steps, tying Chronos-2.

![TimesFM 2.5 nine reported quantiles for hour one of Ontario demand, with 0.1 above 0.2](figures/quantile_anomaly.png)

## Takeaways and limitations

What the evidence supports doing:

- Use Chronos-2, Moirai 2, TiRex-2, or Toto 2 as a zero-shot baseline on hourly cyclic series, where they cut error by 19% to 36% versus seasonal naive with no fitting, and pass the longest history accepted.
- Widen or calibrate 80% intervals before sizing reserves, and check that hosted percentiles stay in ascending order before trusting an API.
- Avoid single-series pretrained models on news- or market-driven series, and skip TTM R3 and Lag-Llama as defaults.

Limitations are logged in full in [`data/PROTOCOL.md`](data/PROTOCOL.md):

- Six hand-picked series over two months are a case study, not a broad benchmark; both weather series share one city, and overlapping windows yield far fewer than 112 independent tests.
- TSFM.ai hides exact weight revisions, hardware, and quantile mapping, and training cutoffs are unpublished, so the fresh-data check assumes published weights were served.
- Methods saw only past numbers with no calendars, holidays, or weather, data frozen October 19, 2026 may contain revisions, and AutoARIMA hit its 20-model cap with convergence warnings on every fit.

## Reproducing and further reading

Full code, outputs, and caches live in [16_time_series_zero_shot.ipynb](16_time_series_zero_shot.ipynb) and [`data/PROTOCOL.md`](data/PROTOCOL.md). Replay offline from `data/` with no network calls or key using Python 3.13:

```bash
python -m pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace 16_time_series_zero_shot.ipynb
```

Live collection cost USD 0.34425 across 1,377 credits on [TSFM.ai](https://tsfm.ai/pricing), while local baselines ran at zero cost; live runs need `TS16_LIVE=1` and `TSFMAI_API_KEY`. Next steps: test 50 or more unrelated, non-overlapping series against AutoETS, calibrate intervals on held-out history tails, and run pinned local weights to isolate TimesFM 2.5's label shift.

Further reading (links checked on October 19, 2026):

- [Forecasting: principles and practice, the forecaster's toolbox](https://otexts.com/fpp3/toolbox.html) (Hyndman and Athanasopoulos, 2021). Introduces seasonal naive forecasts, scaled errors and interval evaluation, the measures used here.
- [Chronos-2: from univariate to universal forecasting](https://arxiv.org/abs/2510.15821) (Ansari et al., 2025). Describes Chronos-2's group attention and its use of richer inputs than the single-series requests sent here.
- [TiRex-2: generalizing TiRex to multivariate data and streaming](https://arxiv.org/abs/2607.01204) (Podest et al., 2026). Describes the newest model in the set, whose July 2026 weight release is the latest date the target window had to follow.
- [StatsForecast model reference](https://nixtlaverse.nixtla.io/statsforecast/src/core/models.html) (Nixtla, 2026). Documents the AutoETS, AutoARIMA and Theta implementations and their intervals.
