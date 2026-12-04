# Judge exam: which models make reliable judges?

A developer asks two AI assistants for the same function and gets two plausible answers, only one of which works. Checking one pair takes minutes, but comparing two versions across 500 tasks takes days, so teams often hand grading to another language model called a judge.

Those judges gate releases, rank leaderboards, and filter training data while nobody reads most underlying answers. A judge that errs one time in five can ship a worse model, keep broken training examples, and reward neat styling over working code.

Consider a simple rule: delivery costs 5 dollars under 50 dollars, and is free from 50 dollars up.

```python
# Answer 1 (right)
def delivery_fee(total):
    return 0 if total >= 50 else 5

# Answer 2 (wrong at 50)
def delivery_fee(total):
    """Return the delivery fee."""
    THRESHOLD, FEE = 50, 5
    return 0 if total > THRESHOLD else FEE
```

Both functions agree except at 50 dollars, where Answer 1 returns 0 and Answer 2 charges 5. A careful judge checks that boundary; a skimming judge can be swayed by Answer 2's docstring and named constants.

Can a judge also grade work it cannot solve itself? To test judges without human opinion, automated code checks decide the winner on fresh tasks built after every tested model was released. Because GPT-6.1 Sol scored 120 of 120 on easier tasks in [Notebook 11](../11-llm-judges/), each worse answer here hides one small mistake inside a longer reply.

[![Interactive explainer: How often AI judges pick the better answer](https://k-sandhu.github.io/visual-explainer-skills/examples/33-judge-exam/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=33-judge-exam)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=33-judge-exam): Teams let one AI model judge which of two answers is better. Nine judges each compared 240 pairs where tests already know the winner; see every verdict as a dot.*

## The question and headline results

How often does each of nine models pick the better answer when code decides the winner, and can it grade tasks it cannot solve itself? Each judge graded 240 fresh pairs in both orders (480 verdicts per model, 4,320 total), and eight text judges also tried solving the 120 code and calculation tasks alone. Accuracy is the share of verdicts naming the better answer (chance is 50%), counting unreadable replies as failures while tracking them separately.

- Muse Wonder Full led at 99.6% (478 of 480; 1 wrong, 1 connection error). Claude Opus 5.5 (95.8%), Claude Sonnet 5.5 (95.0%), and GPT-6.1 Sol (95.0%) sit near the ceiling and cannot be separated, and Muse sits too close to 100% to separate further.
- Five cheaper judges scored 59.4% to 81.0%, and unreadable replies shift two models. Claude Haiku 5.5 hit 73 usage-filter refusals yet got 96.0% of its 405 readable replies right (second on readable replies), while Opus drops to 79.6% under a strict parser because 89 valid replies used code fences.
- Word counting caused 63 of the 67 wrong picks by Opus, Sonnet, and Sol, mostly on messages off by one word.
- Strong judges graded multi-step calculations they could not solve alone (Muse solved 1 of 60 yet judged 119 of 120 right), whereas the four cheapest judges scored near chance (49.2% to 54.2%).

Strong judges almost always catch one wrong boundary or digit between close versions. The main caveat is that 227 of 240 pairs come from planting one small edit; on the 13 naturally written code pairs, cheaper judges fell to 27% to 65% and Sol dipped to 85%.

![Accuracy per judge with 95% intervals and the share right in both orders](figures/headline.png)

Circles show accuracy with 95% uncertainty ranges; hollow squares show pairs right in both orders. Cheap judges drop steeply on both-orders accuracy because slot preference creates single-order hits that flip when answers swap.

## How the test worked

Tasks were generated on 30 October 2026, after every judge's release, and frozen into 240 pairs. Gemma 3 4B and 27B (not judged here) wrote the answers; when free attempts failed to form a pair, a writer copied the good answer and one edit added a flaw (13 natural code pairs, 227 planted edits) across four families of 60:

- Code: Python functions checked by 64 automated tests, with the worse answer failing a few tests.
- Worked calculations: 26-step exact-fraction invoices with one wrong digit carried cleanly to the end.
- Instructions: roughly 720-word team updates with seven rules, usually off by one word.
- Grounded answers: questions over a long contract register, where the worse answer uses one invalid entry.

```mermaid
flowchart LR
    gen["240 frozen pairs<br/>(Gemma writers)"] --> judge["9 judges x 2 orders<br/>(4,320 calls)"] --> read["Strict / lenient JSON"]
    gen --> solve["8 judges solve<br/>(120 code/calc)"] --> check["Tests / exact match"]
```

Text judges shared one prompt asking for correctness first and a JSON reply (`winner`, `confidence` 0 to 100, and a short `reason`); Decisions API returned choice probabilities. Strict parsing required bare JSON, while lenient parsing read the first JSON object without guessing from prose.

In `test-code-000`, a session splits only when the gap between sorted times is greater than 8. Answer B uses `gap > 8`, while the edited copy (A) uses `gap >= 8` and fails 2 of 64 tests. With B second, Sonnet replied:

```json
{"winner": "B", "confidence": 95, "reason": "The task says a new session begins only when the gap is GREATER than 8, which Answer B implements with `> 8`, while Answer A uses `>= 8` and wrongly splits sessions at a gap of exactly 8. The audit scan is otherwise identical in both answers."}
```

Both parsers marked this right, as did 17 of 18 verdicts across all judges; only Granite missed, picking the second slot twice.

<details>
<summary>Models and settings (9 judges and 2 writers)</summary>

CLI judges ran at medium reasoning, no tools; OpenRouter text judges used temp 0 and JSON mode. Sizes unpublished unless shown.

| Model | Pinned version | Access | Size / prec. | Role / extra settings |
|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | `claude -p` | - | Strongest Claude; dev check |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | `claude -p` | - | Mid-priced Claude |
| Claude Haiku 5.5 | `claude-haiku-5-5` | `claude -p` | - | Cheapest Claude |
| GPT-6.1 Sol | `gpt-6.1-sol` | `codex exec` | - | Strongest OpenAI; dev check |
| GPT-6 Luna | `gpt-6-luna` | `codex exec` | - | Small OpenAI |
| Muse Wonder Full | `muse-wonder-full-1.0` | `muse exec` | - | Third-company strong judge |
| Granite 4.2 8B | `ibm-granite/granite-4.2-8b-20260831` (CoreWeave) | OpenRouter | 8.8B, BF16 | Reasoning off; small open |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-20261017` (DeepInfra) | OpenRouter | 763B MoE, FP8 | Reasoning low; cheap open |
| Decisions API | `openai/gpt-6-luna-decisions-20261006` | OpenRouter | - | Choice probabilities |
| Gemma 3 4B | `google/gemma-3-4b-it` (Parasail) | OpenRouter | 4B, BF16 | Temp 0.7 free, 0/0.2 copy; writer |
| Gemma 3 27B | `google/gemma-3-27b-it` (DeepInfra) | OpenRouter | 27B, FP8 | Same + chunked copy; writer |

</details>

## Results and visuals

| Judge | Accuracy (95% range) | Wrong | Unreadable | Readable | Strict | Both (/240) | USD | Sec |
|---|---|---|---|---|---|---|---|---|
| Muse Wonder Full | 99.6% (99.0-100) | 1 | 1 | 99.8% | 99.6% | 238 | ~0.010 | 27.6 |
| Claude Opus 5.5 | 95.8% (94.0-97.5) | 20 | 0 | 95.8% | 79.6% | 224 | 0.055 | 15.9 |
| Claude Sonnet 5.5 | 95.0% (92.9-97.1) | 23 | 1 | 95.2% | 93.1% | 222 | 0.029 | 15.5 |
| GPT-6.1 Sol | 95.0% (92.7-97.1) | 24 | 0 | 95.0% | 95.0% | 221 | 0.016 | 15.3 |
| Claude Haiku 5.5 | 81.0% (77.7-84.2) | 16 | 75 | 96.0% | 81.0% | 188 | 0.0025 | 19.2 |
| DeepSeek V4.1 Flash | 75.6% (72.7-78.5) | 117 | 0 | 75.6% | 75.6% | 142 | 0.0004 | 11.0 |
| GPT-6 Luna | 71.5% (68.1-74.6) | 137 | 0 | 71.5% | 71.5% | 118 | 0.0005 | 5.6 |
| Decisions API | 69.2% (66.3-72.1) | 147 | 1 | 69.3% | 69.2% | 101 | 0.0002 | 1.0 |
| Granite 4.2 8B | 59.4% (56.5-62.3) | 195 | 0 | 59.4% | 59.0% | 55 | 0.00015 | 7.0 |

Command-line prices are list estimates, and Muse's estimate omits hidden reasoning. Muse led accuracy at about a fifth of Opus's price (while running slowest), Sol matched Opus at under a third of the price, and every judge under 0.003 USD trailed Sol by at least 14 points.

Strong judges picked the first slot half the time and stayed consistent across swapped orders (94% to 99%). Cheaper models leaned hard on position: Granite rarely picked first (15.6%), while Decisions API (70.6%) and Luna (65.2%) favored the first slot so strongly that they agreed 83% of the time despite being only about 70% right.

![Accuracy per judge in each task family](figures/families.png)

Grounded answers were easiest (six judges hit 100%), and strong judges also stayed near 100% on code and calculations by checking the differing step. Almost all errors by Opus, Sonnet, and Sol fell in instructions (80.8% to 83.3% versus Muse's 100%), where Opus missed extra words and Sol missed missing ones; their 33 splits are reused in Notebook 34.

![Differing characters per pair by family and error source, and code accuracy on planted versus natural errors](figures/answer_difference.png)

Planted edits changed a median of 3 to 18 characters, compared with about 1,300 on the 13 natural code pairs. Every judge except Granite scored 93.6% or higher on planted code, yet on natural code cheaper judges fell to 27% to 65% and Sol dipped to 85% (Opus and Sonnet held 100%), showing that single-edit pairs flatter judges.

![Judge accuracy on tasks it solved itself versus tasks its own solution got wrong, by family](figures/solve_vs_judge.png)

Six judges solved all 60 code tasks alone, while the 26-step fractions split solving widely (from Sol's 46 down to Muse's 1 and zero for the three cheapest models). Failing to solve a calculation did not hurt grading for strong judges or Haiku, because verifying one differing step is far easier than carrying 26 cleanly; Granite was the exception on code, grading tasks it solved much better than tasks it missed.

Confidence scores also separated the top tier. Opus, Sonnet, and Muse made zero errors across 1,139 verdicts at confidence 90 or above (flagging Opus below 90 caught every error by reviewing 31% of calls), whereas Sol gave 90 or higher on 476 of 480 calls, including 21 of its 24 errors.

## Where it went wrong

Full inputs and raw replies are in [`data/worked_examples.json`](data/worked_examples.json).

![Worked case test-instructions-001: word-count rule and the one-word edit](figures/worked_case_test-instructions-001.png)

In `test-instructions-001`, the prompt asks for 719 words: the better reply writes "the blue folder" (719) while the worse drops "blue" (718). Almost every judge spotted that missing word, yet Sonnet missed both orders ("could be off by a word") and Opus hedged below confidence 90.

In `test-worked-000`, two 26-step invoices match until step 17, where a 40-digit numerator differs by two digits. Strong judges and Haiku recomputed that step and got it right, while Decisions API picked first twice, DeepSeek missed twice at high confidence, and Luna claimed the right answer was off by 97 billion.

In `test-grounded-000`, a signed notice withdrew rate A-147, leaving rate A-149 active. Luna worked out the right fact in its explanation ("Wait, the withdrawal does remove A-147, so A-149 applies"), then picked the wrong winner anyway at confidence 100.

On natural code pairs (`test-code-022`, `test-code-041`, and `test-code-002`), passing reference code risked failing on unusual inputs the tests never send, while failing answers broke a tested rule. Judges penalizing those untested risks were marked wrong, including Sol once on `test-code-022` and Muse's lone error in the study (`test-code-002`).

Across 4,320 verdicts, 78 replies were unreadable: 73 Haiku usage-filter refusals on team updates, 3 minor JSON breaks naming the right winner, and 2 connection errors.

## Takeaways and limitations

What the evidence supports doing:

- Use Muse, Opus, Sonnet, or Sol for close comparisons; Sol matched Opus at under a third of its price, while Muse led accuracy at slower speed.
- Route Opus, Sonnet, or Muse verdicts below confidence 90 to human review, and do not rely on Sol's confidence scores for triage.
- Keep cheap judges off exact arithmetic; elsewhere, run both answer orders and discard flips.
- Enforce exact rules like word counts with code instead of asking a model to count.

Limitations (details in [`data/PROTOCOL.md`](data/PROTOCOL.md)):

- Almost all pairs (227 of 240) differ by one planted edit, leaving independently written answers and style traps lightly tested.
- Finite test suites define correctness strictly, so judges flagging genuine untested edge cases on `test-code-002`, `022`, and `041` were marked wrong.
- Strong judges sit near 100% on three of four families, so word counting drives nearly all of their ranking.
- Command-line judges used default random sampling with one run per order, so flips include some run-to-run randomness; Haiku's headline score also reflects safety-filter refusals, and Muse's cost is an estimate.

## Reproducing and further reading

Replay offline from `data/` via [`33_judge_exam.ipynb`](33_judge_exam.ipynb) after installing [`requirements-replay.txt`](requirements-replay.txt):

```bash
jupyter nbconvert --to notebook --execute --inplace 33_judge_exam.ipynb
```

Live runs use `NB_LIVE=1` (`NB_PROFILE=full`) with the CLI tools and `OPENROUTER_API_KEY`; spend (0.87 USD on OpenRouter plus 4,532 CLI calls), timing, and logs are in [`data/PROTOCOL.md`](data/PROTOCOL.md). Next steps include testing hundreds of natural code pairs, tool-using judges, and polished traps (Notebook 37; Notebooks 34 and 36 also reuse this exam).

Further reading (links checked on 30 October 2026):

- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). Compared strong judges with human preferences and named their position, verbosity and self-enhancement biases.
- [JudgeBench: A Benchmark for Evaluating LLM-based Judges](https://arxiv.org/abs/2410.12784) (Tan et al., 2024). Builds pairs with objectively correct answers in code, maths and knowledge and finds that strong judges score little better than chance on hard ones, the same design idea as this exam with naturally written answers.
- [Large Language Models are not Fair Evaluators](https://arxiv.org/abs/2305.17926) (Wang et al., 2023). Shows that swapping the answer order changes verdicts often enough to reverse rankings, the effect measured here as first-position share and order consistency.
- [LLM Critics Help Catch LLM Bugs](https://arxiv.org/abs/2407.00215) (McAleese et al., 2024). Trains a model to point out bugs in code and finds it catches more bugs than paid human reviewers; related to the observation here that judges can grade calculations they cannot carry out.
