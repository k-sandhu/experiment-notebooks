# Replicating direct weight writing with small neural networks

A neural network decides by multiplying its inputs by fixed numbers called weights, adding small offsets called biases, and passing the results through simple layers. Normally, a computer learns those numbers through a training loop that runs for thousands of steps. Inspired by [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) (Takehi et al., 2026), this experiment skips training altogether and asks language models to type every weight by hand, with no code, no calculator, and no way to test their work.

Writing a standard training script only shows that a model remembers familiar recipes. Typing raw weights tests whether it can read a rule or labelled dataset, turn that pattern into working arithmetic in one shot, and keep track of thousands of ordered numbers without losing count.

Start with an illustrative rule. Suppose two numbers belong to class 1 when their signs differ and class 0 when their signs match. A person can state that rule in one sentence, yet turning it into a tiny neural network requires typing 17 exact numbers that separate both cases.

Now swap that rule for 2,048 labelled handwritten digits. Each digit is an 8-by-8 grid of ink shades running from 0 for blank paper to 16 for dark ink. A zero usually forms a dark loop around a blank centre, yet a six can also have a loop, so no single square settles the answer. The model must type all 6,570 numbers for a fixed three-layer network that reads unseen handwriting. A companion [SQL experiment](../42-tiny-sql-direct-weights/) tests direct weight writing on a tiny sequence generator.

[![Interactive explainer: Writing a digit reader as typed numbers](https://k-sandhu.github.io/visual-explainer-skills/examples/41-direct-weight-mlps/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=41-direct-weight-mlps)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=41-direct-weight-mlps): A program that reads handwritten digits is a list of 6,570 numbers. AI models typed every number without a calculator; guess how many test digits the best list reads right.*

## The question and headline results

Given 2,048 text-encoded handwritten digits and no tools, how many of 12 language models can type all 6,570 weights cleanly, and how accurately do those networks read 1,797 unseen test digits?

- Across 21 submissions from 12 models, 10 produced a readable network and 11 failed before scoring due to length cutoffs, miscounted lists, format rejections, timeouts, or refusals. Unusable replies are counted apart from wrong digit guesses.
- Four models built strong digit readers, led by Astra at 91.54% (1,645 of 1,797 test images) and Fable 5.1 at 90.60%. For scale, random guessing gets 10%, while matching each test digit to its closest neighbour among the given examples gets 97.38%.
- Asking for numbered entries rescued Opus 5.5 high, Sonnet 5.5, and Gemini from counting slips. Clean formatting alone did not ensure accuracy: the three top open-weight models on OpenRouter all returned valid lists upfront yet scored near chance, from 10.80% to 21.09%.
- Earlier warmup checks on simple known formulas hit the ceiling, with Astra scoring 100% on both the 17-weight sign rule and a 388-weight four-ring task (Nemotron reached 96.43%). Because those smaller checks sit at the ceiling, they confirm feasibility rather than ranking models.

Several frontier models can type thousands of raw numbers that act as a real digit reader without a training loop, mainly by encoding digit templates. Even so, the main caveat is that this study tests one run per setting on a public 1998 dataset with unmatched provider caps and retries, so every score is an upper bound rather than a clean ranking.

![Official test accuracy for every submission, grouped by how it was requested, with the reason for each failure](figures/test_accuracy.png)

## How the test worked

The data come from UCI's [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) (Alpaydin and Kaynak, 1998; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). It splits 5,620 handwritten digits into 3,823 training images from 30 writers and 1,797 test images from 13 other writers.

Every model received the same 2,048 training images (about 205 per digit) as a plain-text CSV file. The remaining 1,775 training images served as a secondary check, and no test image duplicates a visible training row.

![One actual visible image per digit, with stable official training-row IDs](figures/visible_digits.png)

Models never saw pictures, only 64 integers per row. The fixed three-layer network divides each ink count by 16 and runs three arithmetic layers, replacing any negative intermediate value with zero. It maps 64 inputs to 64 hidden units, then 32 hidden units, and finally 10 output scores, totalling 6,570 weights and biases. The highest score predicts the digit, with ties going to the lowest digit.

Every model ran in an empty folder with no tools or web access, and the grader never padded or trimmed miscounted lists. Most models first tried typing plain flat lists, while retries and OpenRouter runs asked for numbered entries to prevent counting slips. Accuracy is the share of the 1,797 test images labelled right, paired with a 95% uncertainty range over those test images.

```mermaid
flowchart LR
    U["UCI optical digits<br/>5,620 8x8 images"] --> S["Freeze split<br/>2,048 visible; 3,572 hidden"]
    S --> P["Frozen text packet<br/>CSV + inference code"]
    P --> M["13 first calls (12 models)<br/>+ numbered retries (6,570 weights)"]
    M --> V["Strict parser<br/>valid network or failure"]
    V --> E["Float64 forward pass<br/>1,797 test + 1,775 train check"]
    E --> R["Accuracy, confusion,<br/>examples and tokens"]
```

To see one image run through a typed network, take `test-0000`, a handwritten zero. The network divides all 64 ink counts by 16 so every square lies between 0 and 1, then passes them through Astra's unchanged weights. Zero scores highest at 86.5, comfortably ahead of runner-up nine at 78.7, matching the hidden label and earning Astra a point.

<details>
<summary>Models and settings (12 models across 5 providers)</summary>

CLIs (`codex exec`, `claude -p`, `muse exec`) do not expose dated checkpoints; OpenRouter pins canonical dated slugs.

| Model | Pinned ID | Provider / call | Size / precision | Settings | Role |
|---|---|---|---|---|---|
| GPT-6 Astra | `gpt-6-astra` (CLI) | OpenAI, `codex exec` | Undisclosed | xhigh; 17-val medium | Known-rule author |
| GPT-6.1 Sol | `gpt-6.1-sol` (CLI) | OpenAI, `codex exec` | Undisclosed | xhigh | Second OpenAI author |
| Claude Opus 5.5 | `claude-opus-5-5` (CLI) | Anthropic, `claude -p` | Undisclosed | xhigh 64k; high 128k | Independent vendor; cap test |
| Claude Fable 5.1 | `claude-fable-5-1` (CLI) | Anthropic, `claude -p` | Undisclosed | high; 128k cap | Claude family |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` (CLI) | Anthropic, `claude -p` | Undisclosed | high; 128k cap | Mid-size Claude |
| Claude Haiku 5.5 | `claude-haiku-5-5` (CLI) | Anthropic, `claude -p` | Undisclosed | high; 128k cap | Smallest Claude |
| DeepSeek V4.1 Flash 1017 | `deepseek/deepseek-v4.1-flash-20261017` | DeepSeek, OpenRouter | 763B (MIT) | medium; 131k; numbered | #1 open-weight (AA 324) |
| GLM-5.3 | `z-ai/glm-5.3-20260816` | Z.AI, OpenRouter | 753B, fp8 | medium; 131k; numbered | #2 open-weight (AA 323) |
| MiMo-V2.6-Pro | `xiaomi/mimo-v2.6-pro-20260921` | Xiaomi, OpenRouter | 1.02T, 8-bit/fp8 | reasoning on; 131k; numbered | #3 open-weight (AA 321) |
| Muse Wonder Full | `muse-wonder-full-1.0` (CLI) | Meta, `muse exec` | Undisclosed | xhigh; empty preset | Independent vendor |
| Nemotron 3.5 Super VL | `nvidia/nemotron-3.5-super-vl-20261015` | NVIDIA, OpenRouter free | 120B / 12B active | reasoning; off indexed; 131k | Free open-weight; 388 check |
| Gemini 4 Argon batch | `google/gemini-4-argon-20261013` | Vertex, OpenRouter Batch | Undisclosed | high, retry, low; 131k | Google async batch |

</details>

## Results and visuals

The ten scorable networks span nearly the full range from chance (10.80%) to 91.54%.

| Submission | Workflow | Test correct (of 1,797) | 95% range | Visible / Unused |
|---|---|---|---|---|
| Astra | First flat | 1,645 (91.54%), 152 wrong | 90.16 to 92.74% | 93.16% / 94.03% |
| Fable 5.1 | First flat, high | 1,628 (90.60%), 169 wrong | 89.16 to 91.86% | 90.82% / 91.83% |
| Opus 5.5 high | Numbered retry (1) | 1,580 (87.92%), 217 wrong | 86.34 to 89.35% | 88.57% / 88.68% |
| Sol | First flat | 1,422 (79.13%), 375 wrong | 77.19 to 80.95% | 82.91% / 83.61% |
| Sonnet 5.5 | Numbered retry (1) | 1,214 (67.56%), 583 wrong | 65.36 to 69.68% | 69.48% / 70.54% |
| Gemini batch | Numbered retry (2) | 1,091 (60.71%), 706 wrong | 58.43 to 62.95% | 61.82% / 63.83% |
| Muse Wonder | First flat | 606 (33.72%), 1,191 wrong | 31.57 to 35.94% | 37.74% / 37.86% |
| DeepSeek V4.1 Flash | Numbered upfront (1) | 379 (21.09%), 1,418 wrong | 19.27 to 23.04% | 19.73% / 21.35% |
| MiMo-V2.6-Pro | Numbered upfront (2) | 335 (18.64%), 1,462 wrong | 16.91 to 20.51% | 18.75% / 20.00% |
| GLM-5.3 | Numbered upfront (2) | 194 (10.80%), 1,603 wrong | 9.44 to 12.32% | 11.18% / 10.54% |

Eleven submissions failed before scoring: three hit output limits while thinking, three returned the wrong number of entries, two ended in refusals, one rejected a strict length rule, one timed out three times, and one devolved into repeating zeros. Every failure reason is labelled on the accuracy chart above.

Every scored network stays within about five percentage points across the given examples, held-back training rows, and unseen test writers, ruling out heavy memorization. Inside the saved weights, most of the 6,570 entries are zero (from 4,803 to 6,257 zeros per network). Rather than dense webs, the models built compact template matchers by hand.

Each strong model chose a slightly different design. Fable 5.1 paired ten average-digit templates with balancing offsets and 20 correction units for borderline shapes. Opus 5.5 used only 565 nonzero numbers across 13 templates (including two variants each for one, seven, and nine) and still beat Gemini by 27 percentage points. Astra and Sol shared identical second and third layers, differing only in how they weighted the ink squares in layer one.

![Output tokens per submission, split into reported reasoning and visible reply](figures/output_tokens.png)

Typing 6,570 numbers takes roughly 30,000 visible tokens (the text chunks models generate) before counting hidden reasoning, and scored runs used up to 181,399 tokens in total. Still, a larger cap alone did not prevent miscounts: Opus 5.5 high and Sonnet 5.5 both finished well inside a 128,000-token limit and still lost count until asked for numbered entries.

## Where it went wrong

Five test items were picked by fixed rules rather than hand-selected: `test-0000`, Astra's first error `test-0002`, Astra's closest call `test-0415`, and two neighbouring rows `test-0001` and `test-0003`.

![Five actual official test images with gold labels and predictions from available networks](figures/worked_examples.png)

Take `test-0002`, a narrow handwritten two that was Astra's very first mistake. Only Opus 5.5 read it right. Seven other networks guessed one because the slim stroke looked like a vertical bar, while Astra guessed eight and GLM-5.3 guessed zero.

On `test-0415`, a true nine that gave Astra its closest call, four networks succeeded while Astra and Muse Wonder chose three. As Astra's confusion matrix below shows, its mistakes cluster around look-alike shapes, most often calling a nine a five or a three. Mid-tier models are far less balanced: Sonnet 5.5 reads nearly every zero and six right, yet gets fewer than half of fours and fives.

Separating format failures from wrong answers mattered most for Claude. On their first plain-list replies, Opus 5.5 dropped three blank rows (6,378 values) and Sonnet 5.5 added 56 stray zeros while dropping two biases (6,624 values). Numbering each entry immediately rescued both networks to 87.92% and 67.56%. Haiku 5.5 failed differently, writing nothing but zeros after its 491st number and declining the numbered retry.

All three open-weight models on OpenRouter followed the numbered format cleanly, yet each collapsed onto one default digit because their class scales were out of balance. DeepSeek V4.1 Flash guessed one on 1,388 of the 1,797 test images, MiMo-V2.6-Pro guessed one on 1,546 after giving it a 40-point head start in the final biases, and GLM-5.3 guessed zero on 1,670 because its zero template carried far more total weight than the other digits.

![Confusion matrix for highest observed score](figures/confusion.png)

## Takeaways and limitations

What the evidence supports:

- Direct weight writing works at small scale without a training loop, reaching 91.54% test accuracy, though a closest-neighbour lookup still beats the best authored network by 105 images.
- Format failures must be tracked separately from wrong answers: numbering entries per layer fixed counting slips that hid working flat-list designs.
- Balancing competing class scales is the hardest step once formatting succeeds; skewed biases or heavy templates collapsed all three open-weight models to between 11% and 21%.

Main limitations:

- Because UCI optical digits dates to 1998, prior training exposure makes every score an upper bound on fresh handwriting, and results on tiny 8-by-8 grids do not transfer to full-resolution vision.
- Each model and setting produced one network, so the 95% ranges reflect test-image noise rather than run-to-run variation.
- Effort levels, caps, and prompts differed across providers, retries saw earlier replies, and no conventionally trained neural network baseline was run. Full protocol notes and earlier runs live in [`data/PROTOCOL.md`](data/PROTOCOL.md) and [`data/replication_ledger.json`](data/replication_ledger.json).

## Reproducing and further reading

All code, cached replies, and charts live in [`41_direct_weight_mlps.ipynb`](41_direct_weight_mlps.ipynb). Replay offline without API keys (Python with NumPy, SciPy, matplotlib, requests, nbformat, nbconvert):

```bash
jupyter nbconvert --to notebook --execute --inplace 41_direct_weight_mlps.ipynb
```

Cached live runs cost USD 32.62 across seven Claude calls (including USD 19.79 for Fable 5.1), USD 1.54 across five open-weight OpenRouter calls, and USD 1.73 across the Gemini Batch calls. Charges for `codex exec` and `muse exec` were not reported.

Next steps include rerunning every model with numbered entries upfront under matched caps across repeated trials, testing fresh handwriting alongside a conventionally trained baseline, and adding blind weight-reading and pretrained-network repair checks.

Further reading (links checked November 3, 2026):

- [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49) (Alpaydin and Kaynak, 1998). The source dataset and its official train/test files.
- [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) (Takehi et al., 2026). The motivating distinction between directly writing numerical networks and editing existing pretrained parameters.
- [Git Re-Basin: Merging Models modulo Permutation Symmetries](https://arxiv.org/abs/2209.04836) (Ainsworth et al., 2023). Shows why neuron coordinates and raw parameter patterns need functional interpretation.
- [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html) (Guo et al., 2017). Explains why classifier scores and margins should not be read as reliable confidence probabilities.
