# Collecting scored attempts to train a small model

One way to improve a language model is to let it practise. The model tries a task, a checking program grades the attempt, and a trainer later updates the model to repeat what worked. Done across many tasks, this is reinforcement learning, as used in [DeepSeekMath](https://arxiv.org/abs/2402.03300). Before training starts, a team pays for model calls to gather scored attempts without knowing how many will actually help. This experiment studies only that collection step and trains no model.

Imagine a simple 4 by 4 maze where the exit sits one square up and one square right. Moving to a new square costs 0.05 points, bumping into a wall costs 0.75 points and leaves the model in place, and exiting earns 10 points. A clean path earns 9.95 step points, while one wall bump drops it to 9.20.

Alongside those step points sits a simpler pass-or-fail outcome: did the model exit within ten moves? Both winning paths score 1, while a try that never exits scores 0, and that 1-or-0 outcome defines success here.

Many trainers learn by comparing several tries on the same task. If four tries score 0, 0, 1, and 0, the win stands above the 0.25 average and the losses sit below, showing what to reinforce. When all four fail or all four succeed, every try matches the average and teaches nothing. A group of four is a **mixed group** when it has at least one win and one loss.

Paying for four tries on every task wastes calls when a maze takes up to ten calls per try and a short question takes one. Two recent shortcuts aim to spend less: stopping early once three tries agree, or focusing a second round on cheaper tasks solved part of the time. After Hugging Face [highlighted such environments on its Hub](https://huggingface.co/blog/rl-environments) on 28 September 2026, we tested both shortcuts on fresh tasks.

## The question and headline results

Llama 3.2 3B Instruct and Gemma 3 4B Instruct each made four attempts at 8 fresh tasks: 4 mazes and 4 short questions. We asked how many groups of four turned out mixed, and whether early stopping or score-guided selection could find them with fewer calls.

Across 80 attempts and 336 model calls, all 330 returned replies were readable with 0 format failures. Six Llama attempts received no reply due to provider rate limits, leaving 3 of Llama's 8 first-round groups incomplete.

In round one, only **2 of 13 complete groups** were mixed, both from Llama, while the other 11 gave zero contrast. Mazes sat near the floor with just 1 exit in 29 scored tries, compared with 11 wins in 30 question tries.

Because Llama's 5 missing first-round tries could put its total anywhere from 4 to 9 wins out of 32, straddling Gemma's 8 of 32, the two models cannot be ranked overall. In 7 of 8 first-round groups, Gemma gave the exact same reply all four times.

Replayed on the 13 complete groups, early stopping cut calls from 261 to 193, saving 26.1% while keeping both mixed groups. The score-guided second round picked four short questions and produced 0 mixed groups across 3 complete groups.

Overall, 288 of 336 calls went to mazes for a single exit, while Gemma paid four times for identical replies. Main caveat: 8 tasks and 2 models cannot rank collection plans in general, and early stopping was replayed offline on already-paid calls.

![Complete first-round groups by type: Llama 3 failed, 2 mixed, 0 succeeded; Gemma 6 failed, 0 mixed, 2 succeeded](figures/group_signal.png)

Only the middle bars give comparison training a usable signal. Gemma's two perfect groups sit on the right with zero contrast, showing that higher accuracy alone does not create mixed groups.

## How the test worked

All 8 tasks were generated on 24 October 2026 with fixed seeds and saved in [`data/tasks.json`](data/tasks.json), making the exact instances newer than both models. Four are small grid mazes capped at 10 calls per try, and four are single-call Reasoning Gym puzzles covering subtraction, multi-step arithmetic, and reversing short or long word lists. Every answer was checked automatically in [OpenEnv 0.10.0](https://github.com/huggingface/OpenEnv/tree/v0.10.0).

Two quick setup checks, excluded from the results, shaped the harness. Because Llama answered a plain digit prompt in prose and ran out of tokens, maze replies were limited to JSON like `{"action": 3}` with a 48-token cap. Parasail also rate-limited Gemma right away, moving Gemma to DeepInfra, which omits token probabilities.

Our main metric is **mixed groups** among complete groups of four, since standard group comparison scoring gives uniform groups zero signal. We tested four pieces:

- Fixed plan baseline: four tries per task per model in round one.
- Early-stop replay ([SARA](https://arxiv.org/abs/2607.26253)): stop a group once mixed, or after three agreeing tries when the estimated chance of a mixed group drops below 30%.
- Score-guided round two ([RIDGE](https://arxiv.org/abs/2610.25330)): favour tasks near a target win rate (30% for Llama, 50% for Gemma), divide by average calls per try so cheaper tasks rank higher, and pick two tasks per model.
- Coverage bonus ([CovGPO](https://arxiv.org/abs/2607.22724v2)): on all-failed mazes, award a small comparison score when tries explore different shares of new squares.

```mermaid
flowchart TD
    T["8 fresh tasks (2026-10-24)<br/>4 mazes + 4 questions"] --> R1["Round 1: fixed plan in OpenEnv<br/>64 attempts, 320 OpenRouter calls"]
    R1 --> G["13 complete, 3 incomplete (5 HTTP 429)<br/>2 mixed, 11 zero-contrast"]
    G --> STOP["Early-stop replay: 193 of 261 calls<br/>2 of 2 mixed groups kept"]
    G --> COV["Coverage bonus: 5 all-failed mazes<br/>non-zero scores for 1"]
    G --> R2["Score-guided round 2: 4 questions<br/>16 attempts (1 HTTP 429), 0 mixed"]
```

### Worked example: Llama on `maze-01`

On the smallest maze, `maze-01`, the shortest exit route takes two moves: up and then right. On try three (`uniform-maze-01-meta-llama-2`), Llama first bumped into the right wall for -0.75 points, then moved up and right to exit in 3 calls with 9.20 step points and outcome 1.

The other three tries all failed, giving outcomes of 0, 0, 1, and 0 across 33 calls and forming one of our two mixed groups. Early stopping halted right after try three won, trimming the cost to 23 calls, though a win on try four would have been skipped and lost.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider | Size / precision | Settings | Why included |
|---|---|---|---|---|---|
| Llama 3.2 3B Instruct | Undated slug `meta-llama/llama-3.2-3b-instruct`; model-card rev `0cb88a4f` (checked 2026-10-24) | OpenRouter, Parasail (no fallback) | 3B, BF16 | Temp 0.9, top-p 1.0, 48 tokens/maze, 256/question, recorded seed | Small open-weight model trainable locally; returns token probabilities |
| Gemma 3 4B Instruct | Undated slug `google/gemma-3-4b-it`; model-card rev `093f9f38` (checked 2026-10-24) | OpenRouter, DeepInfra (no fallback) | 4B, BF16 | Same as Llama | Second small open-weight family so results do not rest on one maker |

Llama 3.2 (25 Sep 2024, Dec 2023 cutoff) carries the Llama 3.2 Community License; Gemma 3 (12 Mar 2025, catalogue 31 Aug 2024 cutoff) carries the Gemma Terms of Use.

</details>

## Results and visuals

![First-round exact success rates: Llama 1/13 mazes, 3/14 questions; Gemma 0/16 mazes, 8/16 questions](figures/success_rates.png)

Mazes were far harder than questions, with Gemma stuck at 0 of 16. Because each type has only four tasks, the uncertainty bars are wide, making the per-task counts below the clearest view.

| Task | Llama 3.2 3B (R1) | Gemma 3 4B (R1) | Round 2 |
|---|---|---|---|
| `maze-01` (2 moves) | 1/4 (`0,0,1,0`, mixed) | 0/4 | |
| `maze-02` (4 moves) | 0/2 (2 HTTP 429) | 0/4 | |
| `maze-03` (6 moves) | 0/3 (1 HTTP 429) | 0/4 | |
| `maze-04` (8 moves) | 0/4 | 0/4 | |
| `reason-01` (`2 - 40`) | 2/2 (2 HTTP 429) | 4/4 | |
| `reason-02` (arithmetic) | 0/4 | 0/4 | Llama 0/4 |
| `reason-03` (6 words) | 1/4 (`1,0,0,0`, mixed) | 4/4 | Llama 0/3 (1 HTTP 429); Gemma 4/4 |
| `reason-04` (20 words) | 0/4 | 0/4 | Gemma 0/4 |

Across all 80 attempts, 6 received no reply from rate limits, 0 failed to parse, 58 were readable wrong answers, and 16 succeeded. Ten wrong arithmetic replies wrote out working despite instructions, yet still ended with wrong numbers. Only `reason-02` drew varied replies from Gemma, while Llama varied on every maze.

![Calls on 13 complete round-one groups: fixed plan 85 Llama and 176 Gemma vs early-stop 61 and 132](figures/sara_cost.png)

Excluding Llama's 3 incomplete groups, early stopping saved 68 of 261 calls, or 26.1%, mostly by skipping the fourth maze try after three agreeing outcomes. Saved calls were not redirected to fresh tasks in this replay.

![Score-guided first-draw chances per task and model, with stars on chosen pairs and x on incomplete Llama tasks](figures/ridge_selection.png)

Dividing by call cost pushed every round-two pick onto one-call questions, favouring cheap questions over `maze-01` even though `maze-01` matched Llama's target win rate. Because Gemma had no mixed groups, its all-fail and all-win questions lay equally far from its 50% target, tying all four in a random draw. Round two produced 0 mixed groups across 3 complete groups, and without a random-draw control we cannot tell whether score-guided selection beats random choice.

## Where it went wrong

![Four Llama maze paths: maze-01 attempt 2 exiting, maze-01 attempt 0 stuck, maze-04 attempt 0 stuck, maze-04 attempt 1 moving away](figures/maze_cases.png)

Four concrete cases show why 11 of 13 complete first-round groups gave zero contrast.

### Repeated wall bumps

In `uniform-maze-01-meta-llama-0` (top right), Llama sent `{"action": 3}` ten times into the same wall for -7.50 step points and outcome 0. Across round one, over half of Llama's maze moves hit walls and 63% asked to move right, suggesting the prompt's `{"action": 3}` example may have pulled it rightward.

### Identical loops and misleading scores

Gemma made zero illegal moves across 160 maze steps, yet on `maze-01` (`uniform-maze-01-google-0` through `-3`) it paced between two squares away from the exit all four times, despite temperature 0.9 and distinct seeds. Because looping loses fewer points than hitting walls, Gemma averaged a better maze step score than Llama with zero exits.

The coverage bonus had a similar flaw on Llama's `maze-04`, shown in the bottom panels. It rewarded tries that wandered away along the bottom row (`uniform-maze-04-meta-llama-1` through `-3`) over the try that stayed put, and it only produced non-zero scores on 1 of 5 complete all-failed maze groups.

### When a weaker model helps training more

On the six-word reversal task `reason-03`, Gemma reversed `it, in, say, the, stress, copies` cleanly all eight times, giving zero contrast. Llama solved it once (`uniform-reason-03-meta-llama-0`), misordered two round-one tries, and missed all three answered round-two tries, yet that single win created one of our two mixed groups.

### Arithmetic slips and repeated near-misses

Every try at the multi-step arithmetic puzzle `reason-02` missed the true answer (`-41771363`): Llama guessed wildly in `uniform-reason-02-meta-llama-0`, while Gemma wrote out its steps in `uniform-reason-02-google-0` and slipped on a single multiplication. On the 20-word reversal task `reason-04`, Gemma repeated the exact same 19-word near-miss all eight times, dropping one word and swapping two others every time.

## Takeaways and limitations

What the evidence supports doing:

- Pilot per-task success rates first and drop tasks a model never solves before spending the call budget on them.
- Check distinct replies per group early to catch identical-reply collapse like Gemma's, which stopping or selection rules cannot fix.
- Skip try four after three agreeing tries for a modest saving, keeping in mind that our only mixed maze group survived by one try.
- Judge collection by task outcomes rather than maze step points or coverage bonuses, which rewarded moving away from the exit.

Key limitations:

- Eight tasks, two models, and one provider and temperature setting make every count illustrative rather than a general rate.
- Early stopping was replayed in fixed order on paid tries; reordering changes outcomes, and redirecting saved calls was not tested live.
- Unretried Parasail HTTP 429 rate limits cut 3 of Llama's 8 first-round groups short, mazes stopped at 10 moves, and `{"action": 3}` may have biased Llama.
- Hosted OpenRouter models do not confirm exact weights, tokenizers, or Gemma token probabilities, so real training needs fresh collection directly from the trained model.
- The 30% stopping cutoff had no separate preregistration file and only one run was executed; full history lives in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Full code, outputs, and audits live in [24_openenv_rewards.ipynb](24_openenv_rewards.ipynb). After installing `requirements.txt`, re-running replays offline from `data/cache/` with zero network calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 24_openenv_rewards.ipynb
```

A missing cache entry stops before any paid call. Fresh live collection needs `NB_LIVE=1`, `OPENROUTER_API_KEY`, and empty `data/cache/` and `data/pilot_cache/` folders, capped at 600 requests and USD 2. Total spend was under USD 0.018 across 336 measured calls, 2 setup calls, and an upper bound for 7 failed rate-limit requests.

Next experiments: scale to 100 or more graded tasks with live early stopping so skipped calls fund new tasks, test Gemma across temperatures and providers to diagnose identical repeats, and run a paired maze prompt removing `{"action": 3}` while limiting outputs to legal moves.

Further reading (links checked 2026-10-28):

- [DAPO: An Open-Source LLM Reinforcement Learning System at Scale](https://arxiv.org/abs/2503.14476) (Yu et al., 2025). Its dynamic sampling step drops prompts whose sampled answers are all right or all wrong.
- [CERO: Where and When to Allocate Rollouts for RL Post-Training](https://arxiv.org/abs/2610.09679) (Zong et al., 2026). Spreads a fixed attempt budget across a whole training run.
- [Reasoning Gym: Reasoning Environments for Reinforcement Learning with Verifiable Rewards](https://arxiv.org/abs/2505.24760) (Stojanovski et al., 2025). Describes the generated puzzles and exact checks behind the four questions.
- [GRPO Trainer](https://huggingface.co/docs/trl/grpo_trainer) (Hugging Face, 2026). Shows how group comparison scores are used in an actual training run.
