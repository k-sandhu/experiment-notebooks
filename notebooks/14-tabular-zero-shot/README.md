# Predicting from a small table: a pretrained model against fitted ones

A small repair desk logs each finished job as a spreadsheet row. Staff record intake facts such as device age, fault type, and faults reported, then fill in two outcomes once the repair is done: whether a specialist was needed (yes or no) and how many hours the job took.

After a few months, the desk has about 40 finished jobs and wants both predictions up front. Booking an unneeded specialist wastes an expensive hour, missing one stalls the job, and underestimating hours wrecks the afternoon schedule. Predicting yes or no is classification; predicting a number is regression.

A made-up four-job table shows why small tables are hard:

| Job | Device age | Fault type | Faults reported | Specialist needed | Hours |
|---|---|---|---:|---|---:|
| A | 1 year | mechanical | 1 | yes | 1.0 |
| B | 6 years | mechanical | 2 | no | 2.0 |
| C | 2 years | electrical | 3 | no | 3.5 |
| D | 7 years | electrical | 4 | yes | 4.0 |

Repair hours follow a simple rule of about one hour per fault. Usually a program learns that rule by fitting a model from scratch, tuning a formula until it matches past rows.

The specialist column is trickier. Old electrical devices and new mechanical devices need a specialist, while the other two pairs do not. Neither column helps alone, so adding separate points for age and fault type fails. Decision trees can capture combinations by chaining questions, yet with a few dozen noisy rows and extra irrelevant columns, a tree fitted from scratch easily chases coincidences.

A pretrained table model takes another path. Trained beforehand on many generated tables, it reads your past rows and new rows together and predicts directly without refitting its weights. This is known as zero-shot prediction, even though the model still uses your labelled rows as examples. That head start might beat fitted models on small tables, or stumble on inputs beyond past records, like a device with nine faults when past jobs stop at four.

## The question and headline results

With 32 or 128 labelled rows, does a pretrained table model beat standard fitted models on unseen rows, and where does it fall short? We compared Prior Labs' TabPFN-3.5 against Linear, Random forest, Gradient boosting, and a constant guess across 24 freshly generated numeric tables from four known rules, with 128 test rows each.

- At 128 rows, TabPFN averaged **82.9%** yes-or-no balanced accuracy, near the 84.2% true-rule ceiling and well ahead of the fitted baselines at 71.3% to 71.7%. On numbers, it cut error to **0.198** times a constant guess against 0.479 to 0.517 for fitted models. Most of its yes-or-no lead came from the combination rule.
- At 32 rows, TabPFN lost its yes-or-no edge, scoring **65.7%** against Linear's **68.5%** and beating all baselines on just 1 of 12 tables. Every method sat near the 50% guessing floor on the 32-row combination rule and cannot be ranked there, though TabPFN still averaged the lowest number error at **0.441** against Linear's **0.534**.
- Outside the labelled range, Linear beat TabPFN more than threefold on numbers (0.054 against 0.187). On out-of-range yes-or-no tables, both tied at the 97.2% ceiling and cannot be ranked on accuracy, yet TabPFN's probabilities were less sharp (log loss 0.294 against 0.146, lower is better).
- All 48 TabPFN calls passed format checks with 0 unreadable replies, so every miss is a wrong prediction.

For the repair desk, 40 jobs resemble the 32-row test, where TabPFN gave no yes-or-no edge over a straight line. Near 130 jobs, TabPFN pulls ahead, especially for column combinations, though hour estimates for unusually large jobs still run low.

The main caveat is that all 24 tables are clean numeric tables from four simple rules, with three random seeds each. Earlier TabPFN versions trained on generated tables, so clean rules may favour it over messy spreadsheets with text and missing values.

![Mean balanced accuracy over 12 yes/no tables at 32 and 128 labelled rows on the left, and per-rule 128-row balanced accuracy on the right](figures/classification.png)

## How the test worked

All 24 tables were generated after TabPFN-3.5's release, ruling out memorised rows. Each table has 256 rows and eight numeric columns (`x0` to `x7`) drawn between `-1` and `1`, where three columns drive the outcome and five are noise. Models receive 128 labelled rows, or 32 in the smaller test, and predict the remaining 128 rows.

Four rules define each row's score across three seeds for both task types:

- Straight-line (`linear`): a weighted sum of `x0`, `x1`, and `x2`.
- Curved (`smooth`): a sine wave in `x0`, a squared term in `x1`, and a linear term in `x2`.
- Combination (`threshold`): jumps up when `x0` and `x1` share a sign, plus a boost when `x2` is positive.
- Out-of-range (`range_shift`): the straight-line rule, with test `x0` shifted outside `-1` to `1` into `[-3, -1.5]` or `[1.5, 3]`.

Number outcomes add bell-curve noise, while yes-or-no outcomes convert the score into odds and flip a weighted coin. That noise caps even the exact true rule at 0.842 balanced accuracy and 0.140 relative error, separating modelling mistakes from luck.

```mermaid
flowchart LR
    A["24 generated tables<br/>4 rules x 2 types x 3 seeds"] --> B["Split: 128 or 32 labelled,<br/>128 test rows"]
    B --> C["TabPFN-3.5 API<br/>48 calls, 0 unreadable"]
    B --> D["4 scikit-learn baselines<br/>192 local CPU runs"]
    C --> E["240 runs (30,720 predictions)<br/>scored vs true-rule ceiling"]
    D --> E
```

Three metrics judge the predictions:

- Balanced accuracy averages recall on yes and no rows, where higher is better and guessing one class scores 0.50.
- Log loss and Brier score judge predicted probabilities directly and penalise confident misses, where lower is better and flat 0.50 guesses score 0.693 log loss.
- Relative MAE divides a model's mean absolute error by the constant guess's error, where lower is better and 0.250 cuts error by 75%.

### End-to-end worked example

On `threshold_101_classification`, a 128-row combination yes-or-no table, the notebook sends labelled and test rows to Prior Labs' API. In 8.33 seconds, the API returns `[no, yes]` probabilities for each test row, such as `[0.038, 0.962]`.

On row `threshold-101-classification-131`, `x0` and `x1` are both negative and `x2` is positive, giving a 0.940 true chance of yes. TabPFN predicted 0.962 and got it right, while Linear missed the sign match and guessed no at 0.429. Across the whole table, TabPFN scored 0.875 balanced accuracy, near the true rule at 0.891, while Linear fell to 0.474.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider / call | Size & precision | Fixed untuned settings | Why included |
|---|---|---|---|---|---|
| TabPFN-3.5 | `v3.5_default`; checkpoint `tabpfn-v3.5-20260909.safetensors`, server 9.0.0 (no hash exposed) | Prior Labs REST API; released 2026-09-15 ([release page](https://priorlabs.ai/technical-reports)) | Unpublished; CUDA GPU, "auto" | 8 passes (`n_estimators`), standard preprocessing, Thinking & fine-tuning off; probabilities (yes/no), median (numbers); seeds 101/202/303 sent, 0 reported | Model under test; Prior Labs reports 1st on TabArena and BeyondArena |
| Linear | scikit-learn 1.9.0 | Local CPU (Win 11, Py 3.13.5, 1 thread) | N/A | Standardised columns; logistic (C=1) / ridge (alpha=1) | Ideal shape for straight-line and out-of-range rules |
| Random forest | scikit-learn 1.9.0 | Local CPU (1 thread) | N/A | 200 trees, min 2/leaf, all columns per split | Bagged tree baseline ([Grinsztajn et al., 2022](https://arxiv.org/abs/2207.08815)) |
| Gradient boosting | scikit-learn 1.9.0 (HistGradientBoosting) | Local CPU (1 thread) | N/A | 100 rounds, max 15 leaves, min 5/leaf, L2=1, lr=0.1 | Boosted tree baseline |
| Constant guess (Dummy) | scikit-learn 1.9.0 | Local CPU (1 thread) | N/A | Labelled yes share or mean | Floor every method must beat |

</details>

## Results and visuals

The table lists per-rule averages at 128 rows plus 12-table averages at 128 and 32 rows. The constant guess scores 0.500 on yes-or-no accuracy and 1.000 on relative number error.

| Metric and rule | True rule | TabPFN | Linear | Random forest | Gradient boosting |
|---|---:|---:|---:|---:|---:|
| Yes/no (128): Straight-line | 0.736 | 0.722 | 0.700 | 0.672 | 0.670 |
| Yes/no (128): Curved | 0.760 | 0.748 | 0.700 | 0.693 | 0.683 |
| Yes/no (128): Combination | 0.901 | 0.874 | 0.479 | 0.626 | 0.656 |
| Yes/no (128): Out-of-range | 0.972 | 0.972 | 0.972 | 0.878 | 0.841 |
| **Yes/no avg (128 rows)** | **0.842** | **0.829** | **0.713** | **0.717** | **0.713** |
| Yes/no log loss (128, lower better) | | 0.458 | 0.525 | 0.559 | 0.663 |
| **Yes/no avg (32 rows)** | **0.842** | **0.657** | **0.685** | **0.669** | **0.650** |
| Numbers (128): Straight-line | 0.194 | 0.204 | 0.205 | 0.295 | 0.284 |
| Numbers (128): Curved | 0.202 | 0.226 | 0.699 | 0.328 | 0.297 |
| Numbers (128): Combination | 0.112 | 0.175 | 0.981 | 0.781 | 0.686 |
| Numbers (128): Out-of-range | 0.051 | 0.187 | 0.054 | 0.664 | 0.648 |
| **Numbers rel. MAE (128 rows)** | **0.140** | **0.198** | **0.485** | **0.517** | **0.479** |
| **Numbers rel. MAE (32 rows)** | | **0.441** | **0.534** | **0.652** | **0.608** |

At 128 rows on yes-or-no tables, TabPFN beat Random forest by 11.2 points, with a 95% range of 7.2 to 16.8 points across the 12 tables, winning 8 outright and tying Linear out of range. At 32 rows, Linear led overall while Gradient boosting's overconfident errors scored worse log loss than guessing the base rate.

![Mean relative MAE over 12 number tables at 32 and 128 labelled rows on the left, and per-rule 128-row relative MAE on the right](figures/regression.png)

On 128-row number tables, TabPFN won 8 of 12 tables and matched Linear on straight-line rules. Out of range was the exception: Linear stayed near the noise limit, TabPFN had over triple that error, and trees stalled near 0.65 because they cannot predict beyond their training values. At 32 rows, TabPFN's average lead rested largely on one strong win on `threshold_101_regression`.

![Horizontal log-scale bar chart of median wall time per table: TabPFN 8.112 s, Random forest 0.199 s, Gradient boosting 0.063 s, Linear 0.019 s, constant guess 0.017 s](figures/latency.png)

Each TabPFN API call took a median of 8.11 seconds, mostly network round trips, against under 0.2 seconds locally. That is fine for occasional desk estimates, but slow inside automated loops.

## Where it went wrong

Most of TabPFN's yes-or-no misses at 128 rows were unavoidable noise: 200 of its 264 misses agreed with the true rule, leaving 64 real errors. On row `threshold-101-classification-224`, both the true odds (0.940) and TabPFN (0.980) favoured yes, yet the random coin flip landed on no.

All 12 genuine mistakes on the 128-row combination rule sat within 0.1 of zero on `x0` or `x1`, right where the sign flips. On row `threshold-101-classification-193`, `x1` was barely positive (`0.003`) while `x0` was negative, giving a 0.060 true chance of yes, yet TabPFN read it as same-sign and predicted 0.755.

At 32 rows on straight-line yes-or-no tables, TabPFN hugged the base rate. On `linear_101_classification`, its predictions stayed near 0.50, calling row `linear-101-classification-130` no at 0.483 while Linear correctly predicted yes at 0.602.

Outside the labelled range, TabPFN pulled 351 of 384 number predictions inward toward familiar values. In the chart below, row `range_shift-101-regression-148` had an actual value of 7.406: Linear reached 7.259, TabPFN stopped at 5.259, and Gradient boosting stalled at 2.414.

The same caution pulled all 384 out-of-range yes-or-no probabilities closer to 0.50 than truth, doubling TabPFN's log loss against Linear despite their 97.2% accuracy tie.

![Two panels for range_shift_101_regression at 128 rows showing TabPFN predictions falling short of the linear trend outside the shaded -1 to 1 labelled band](figures/error_example.png)

## Takeaways and limitations

What the evidence supports:

- Try TabPFN first on small numeric tables with roughly 100 or more labelled rows, especially when column combinations may matter.
- Around 30 labelled rows, check TabPFN against a linear model before trusting its yes-or-no predictions.
- Flag out-of-range inputs and cross-check TabPFN's number predictions against a linear trend.
- Judge yes-or-no models on probability quality (log loss or Brier score), not accuracy alone.

Limitations:

- Four clean numeric rules and three seeds each do not capture messy spreadsheets with text, categories, or missing values, and synthetic pretraining may favour TabPFN on clean rules.
- Baselines used untuned defaults while TabPFN averaged eight passes; tuned trees could narrow the gap.
- Only TabPFN-3.5 was tested, pinned by checkpoint filename rather than hash, with the API reporting seed 0. Settings were fixed beforehand, while error examples and true-rule breakdowns were added after scoring; see [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Full code and outputs live in [14_tabular_zero_shot.ipynb](14_tabular_zero_shot.ipynb). With Python 3.13 and `python -m pip install -r data/requirements-lock.txt`, replay offline from `data/` with no network or API key:

```bash
jupyter nbconvert --to notebook --execute --inplace 14_tabular_zero_shot.ipynb
```

Live collection ran 48 Prior Labs calls with zero failures or retries, no reported dollar charge, and zero local cost. Live re-runs need `NB_LIVE=1` and `PRIORLABS_API_KEY`, as documented in the [REST guide](https://docs.priorlabs.ai/api/rest-quickstart) and [API terms](https://priorlabs.ai/pricing).

Next steps: run 30 seeds across 32, 64, 128, and 512 rows to locate where the yes-or-no lead starts, test real post-release tables alongside open models like TabICLv2, and test predicting leftover errors on top of a linear trend out of range.

Further reading (first four checked 2026-10-19; TabPFN paper checked 2026-10-28):

- [Why do tree-based models still outperform deep learning on tabular data?](https://arxiv.org/abs/2207.08815) (Grinsztajn et al., 2022). Why tree methods handle noise columns and irregular patterns well.
- [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) (Guo et al., 2017). Why probabilities need checking beyond accuracy.
- [Cross-validation failure: small sample sizes lead to large error bars](https://arxiv.org/abs/1706.07581) (Varoquaux, 2018). Why small-sample intervals remain rough.
- [TabICLv2: A better, faster, scalable, and open tabular foundation model](https://arxiv.org/abs/2602.11139) (Qu et al., 2026). Open pretrained table model for the same rows.
- [TabPFN: A Transformer That Solves Small Tabular Classification Problems in a Second](https://arxiv.org/abs/2207.01848) (Hollmann et al., 2022). First TabPFN paper on synthetic-table pretraining.
