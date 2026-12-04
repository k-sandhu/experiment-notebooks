# When to stop repeating a task while collecting training attempts

A language model connected to tools can handle office jobs like reading calendars and moving meetings step by step. To improve, it practises: a program checks the final calendar and awards 1 if the job was done right, or 0 if not. Training then rewards actions that led to a 1.

Many training methods compare a **group** of attempts on the same task ([Ahmadian et al., 2024](https://arxiv.org/abs/2402.14740)). When four tries include both passes and failures, the trainer sees what worked and what failed. If all four pass or all four fail, every try looks identical and teaches nothing. Only a **mixed group**, with at least one pass and one fail, gives a learning signal.

Gathering those tries is expensive because each step resends the full conversation history. One twelve-meeting schedule took 17 model calls and over half a million tokens. Worse, strong models ace easy tasks every time: in [notebook 25](../25-knowledge-work-rollouts/), GPT-6.1 Sol produced only 1 mixed group across 12 office tasks.

Compare two collection rules. The **uniform collector** always makes four tries per task. The **adaptive collector**, a collection-only version of SARA ([Nomand et al., 2026](https://arxiv.org/abs/2607.26253)), makes two tries first: if they disagree, it finishes all four, and if they agree, it moves on to save budget for other tasks.

The catch is that a task solved half the time can still start with two matching tries by chance, so stopping early throws away a mixed group that was about to happen. This study tests both rules on GPT-6.1 Sol and GPT-6 Luna across generated scheduling, ledger, and purchasing tasks, without training a model.

[![Interactive explainer: How many practice tries should an AI get?](https://k-sandhu.github.io/visual-explainer-skills/examples/27-adaptive-knowledge-rollouts/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=27-adaptive-knowledge-rollouts)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=27-adaptive-knowledge-rollouts): An AI model learns from practice tries only when some pass and some fail. Compare always making four tries with stopping after two that agree, then see real results.*

## The question and headline results

On freshly generated office and scheduling tasks with exact answers, does stopping after two agreeing attempts yield more complete mixed groups of four than always making four attempts under the same call or token budget?

- Under an equal budget of 24 million tokens per collector across 16 twelve-review tasks in four blocks, both rules tied. Sol produced 4 mixed groups under each rule and Luna produced 0, and adaptive's single winning block happened without stopping any group early.
- Across all five comparisons, uniform collected 11 mixed groups and adaptive collected 10. Most tests hit a ceiling or floor that cannot rank collectors: Sol solved every attempt on the first three sets, while Luna failed all 55 attempts on the hardest twelve-review tasks.
- Stopping early visited more tasks without raising yield. At equal tokens, adaptive reached 14 of 16 tasks for Sol instead of 10, yet Sol failed all six tries on those extra tasks and finished 4 complete groups instead of 6.
- Format and tool failures did not change the ranking. Sol had only 1 unreadable reply across the whole study and 0 unusable ones, while Luna had 35 wrong answers and 1 unusable reply at equal tokens. Dropping unusable replies shifts only one count in the entire study, moving Luna adaptive on office tasks from 3 to 2.

Task difficulty mattered far more than the stopping rule: Sol spent 848 calls on the first three sets without producing a single mixed group. Main caveat: four blocks cannot rule out a small effect either way, because random variation shifted one block by a full group.

![Two panels of bars at a 24M token budget: Sol 4 and 4 mixed groups, Luna 0 and 0, with four marker shapes for the four blocks](figures/token6_yield.png)

Bars show complete mixed groups at 24 million tokens, with purple for uniform and green for adaptive, and marker shapes plotting the four blocks.

## How the test worked

All tasks are fictional and generated in seeded Python in late October 2026, after both models' training cutoffs. Because Sol aced the opening office tasks covering calendars, ledgers, and purchasing, the study climbed a difficulty ladder ending at 12 reviews plus handoff charges.

In that main task, the agent fits 12 meetings across four calendars into one room while avoiding overlaps, protected times, and six ordering rules. Moving meetings adds penalty points, and missing a handoff window adds a fixed charge. Two exact solvers certified the minimum score, and the agent uses four calendar tools (`list_events`, `get_event`, `patch_event`, `finish`) in [OpenEnv](https://huggingface.co/docs/openenv/index) 0.10.0 with no solver exposed.

Each step is a fresh `codex exec` call seeing the task and history and returning one JSON action. A **complete mixed group** is four finished tries on one task holding both 1 and 0. On tasks solved half the time, uniform yields more mixed groups per 100 tries than adaptive (21.9 vs 16.7), so adaptive only wins when easy or impossible tasks are mixed with middle-difficulty ones.

Four tests gave each rule an equal number of model calls, either 64 or 180 per collector. Because Luna sent nearly double Sol's input tokens per call, the deciding test instead held tokens equal at 6 million per block across four blocks, or 24 million per collector. Any call crossing the limit was charged, skipped, and marked unknown rather than 0.

```mermaid
flowchart LR
    task["Task + history"] --> model["Sol or Luna (codex exec)<br/>one JSON action"]
    model --> budget{"Budget left?"}
    budget -->|"no"| unknown["Charged; unknown"]
    budget -->|"yes"| env["OpenEnv Calendar"]
    env -->|"continue"| task
    env -->|"finish / limit"| check["Exact check (1 or 0)"]
    check --> collector["Uniform (4) or<br/>Adaptive (2, stop if equal)"]
    collector -->|"fresh calendar"| task
```

### Worked example: one attempt from request to group

On `token6r-01` in block 1, Sol uniform attempt `1e6489161658bc5799916166` read all four calendars, moved the 12 meetings step by step, and finished on call 17. Every rule held at the exact minimum of 5,490 points (2,490 for movement plus 3,000 for handoffs), earning reward 1 after 572,435 tokens.

In that task's group (`6a3060584ba4910762f8-0`), the first try built a valid schedule costing 5,745 points (4.64% over optimal) for reward 0. The next three tries all scored 1, completing one mixed group.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider, CLI | Size | Settings | Why included |
|---|---|---|---|---|---|
| GPT-6.1 Sol | `gpt-6.1-sol` (no dated slug) | OpenAI, `codex exec` (0.160.1) | Unpub. | Medium reasoning; no seed/cap; fresh process/call; host tools/search/plugins off; deadline 180/600/1,200 s | Strong model (1/12 mixed in notebook 25); target case |
| GPT-6 Luna | `gpt-6-luna` (no dated slug) | OpenAI, `codex exec` (0.160.1) | Unpub. | Same as Sol | Lower-accuracy second model (42/58 office tasks) |
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` | Unpub. | Defaults | Task wording only (4 calls); different vendor |

</details>

## Results and visuals

### Finding tasks Sol sometimes fails

![Grid of Sol's ladder attempts at 8, 9, 12 and 12-with-charges reviews, labelled 1, 0, ? or -; only the last two columns contain zeros](figures/frontier5_calibration.png)

Adding more meetings alone kept Sol at the ceiling: it passed every completed try at eight, nine, and twelve reviews because tighter rules shrank the search space. Only adding handoff charges (`fees12`, rightmost columns) dropped Sol to 2 of 8 passes while pushing Luna to 0 of 55 across both twelve-review tests.

### All five comparisons

| Comparison (budget/arm) | Model | Uniform mixed/done | Adaptive mixed/done/stop | Pass/known (U; A) | Unknown (U; A) |
|---|---|---|---|---|---|
| Office, 12 tasks (180 calls) | Sol | 0 / 8 | 0 / 0 / 18 | 34/34; 36/36 | 1; 2 |
| Office, 12 tasks (180 calls) | Luna | 4 / 6 | 3 / 3 / 8 | 21/28; 21/30 | 1; 2 |
| 5-review, 2 tasks (64 calls) | Sol | 0 / 1 | 0 / 0 / 3 | 6/6; 6/6 | 1; 1 |
| 5-review, 2 tasks (64 calls) | Luna | 1 / 1 | 0 / 0 / 2 | 4/5; 0/5 | 1; 1 |
| 6-review, 4 tasks (180 calls) | Sol | 0 / 2 | 0 / 0 / 7 | 14/14; 15/15 | 2; 1 |
| 6-review, 4 tasks (180 calls) | Luna | 0 / 2 | 1 / 1 / 3 | 1/11; 1/11 | 2; 2 |
| 12-rev + charges, 4 tasks (180 calls) | Sol | 2 / 2 | 2 / 2 / 0 | 6/8; 3/9 | 2; 2 |
| 12-rev + charges, 4 tasks (180 calls) | Luna | 0 / 2 | 0 / 0 / 5 | 0/8; 0/11 | 2; 2 |
| 12-rev + charges, 16 tasks (24M tok) | Sol | 4 / 6 | 4 / 4 / 6 | 11/30; 5/30 | 4; 4 |
| 12-rev + charges, 16 tasks (24M tok) | Luna | 0 / 4 | 0 / 0 / 8 | 0/18; 0/18 | 4; 4 |
| Total | Both | 11 | 10 | | |

Across the four equal-call tests, uniform led 7 to 6. Four of uniform's seven mixed groups began with two agreeing tries that adaptive stops early, and adaptive's 46 early stops yielded no extra contrast.

### Why early stopping stalled at equal tokens

![Grids of successes / known attempts for every task, model and collector in the four blocks, with cutoff-only and unvisited cells in grey](figures/token6_coverage.png)

At 24 million tokens per collector, adaptive reached 12 tasks with finished Sol attempts compared to 8 for uniform. Yet in the last two blocks every adaptive pair failed twice and stopped, and Sol failed all six tries on the four extra tasks it visited. Progress stayed flat across intermediate checkpoints, ending tied at 4 mixed groups each.

On the eight tasks both collectors tried with Sol, adaptive passed fewer attempts than uniform (5 of 24 vs 11 of 30), though the small sample and different run times without locked weights prevent separating chance from drift. Token usage also split the models: Sol averaged 35,578 tokens per call across over 17 hours of combined runtime per collector, while Luna averaged 68,688 tokens per call from larger CLI context in about 1.6 hours per collector.

## Where it went wrong

![Left: bar chart of Sol's 60 known equal-token attempts, 16 valid optima, 41 valid but costlier, 3 broken rules. Right: each valid agenda's extra cost above the minimum, by collector](figures/token6_quality.png)

Most of Sol's failures were near misses rather than broken schedules. Out of 44 equal-token failures, 41 obeyed every rule and cost a median 4.73% above optimal, while only 3 broke a rule.

Some misses were tiny: on `token6r-07`, both collectors returned a valid schedule just 0.49% above the minimum and still scored 0. Failing tries also took more steps, hitting the 24-action cap in nearly half of failures (21 of 44) compared to none of the 16 successes.

![Two timelines of one twelve-review agenda: Sol's observed agenda at 7,260 points beside a certified optimum at 6,975, with protected times hatched](figures/token6_failure.png)

The timeline above shows a near miss on `token6r-09`, where Sol adaptive attempt `015f333def696026a8ccb13a` matched 10 of 12 optimal slots at 7,260 points against the 6,975 optimum (4.09% over). Because its first try returned the identical schedule, adaptive stopped at two zeros while uniform kept going and found a passing schedule.

Three other failure patterns stood out:

- Luna failed mostly by breaking hard rules. On `token6r-03` (`010ddb8d43cddf109a8b781a`), it double-booked two reviews and placed another inside Carol's protected time. Across 36 equal-token failures, 34 broke hard rules, 1 was valid, and 1 was unusable, alongside 23 unreadable JSON replies in 706 calls.
- Early stopping and budget cutoffs both cost Sol mixed groups. On `token6r-16` in block 4, adaptive stopped after two failures while uniform stayed and scored 0, 1, 0, 0. On `token6r-10`, an adaptive attempt crossed the 6 million token cap on its final call, leaving its reward unknown.
- On the earlier office tasks, where Luna uniform led 4 to 3, failures came from database query bugs. On ledger task `fin-05` (`0019a95f7b702ee133528dbc`), Luna submitted 1,422,536 cents instead of 1,405,572 because its SQL read discount deadlines from empty payment-terms rows instead of invoice rows.

## Takeaways and limitations

What the evidence supports:

- Do not expect stopping after two agreeing tries to raise mixed-group yield on tasks like these.
- Calibrate task difficulty first: a quick ladder targeting 2 to 6 passes in 8 tries found Sol's boundary and avoids burning calls on easy tasks.
- Budget in tokens when models differ in context length, and inspect failures before training so you know whether zeros are near misses or broken rules.

Limitations ([data/PROTOCOL.md](data/PROTOCOL.md); extended tables in [data/ANALYSES.md](data/ANALYSES.md)):

- Four equal-token blocks detect only large gaps, because random variation moved one block by a full group.
- Ceilings and floors left only Luna on easier sets and Sol on twelve-review tasks able to compare collectors.
- The deciding test uses one fictional task family with strict exact-minimum grading; partial-credit rewards would turn many all-zero Sol groups into mixed ones.
- The CLI offers no random seed or locked weights, and outages forced full reruns (interrupted runs sit outside the comparisons).
- No model was trained here, and early stopping biases training groups unless reweighted as in PAIR ([Nomand et al., 2026](https://arxiv.org/abs/2608.11368)).

## Reproducing and further reading

Full code and outputs are in [27_adaptive_knowledge_rollouts.ipynb](27_adaptive_knowledge_rollouts.ipynb). Replay offline from `data/` with no live calls (`NB27_LIVE` and `NB27_V6_LIVE` unset):

```powershell
python -m pip install -r requirements-replay.txt
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 27_adaptive_knowledge_rollouts.ipynb
```

All stages saved 6,465 `codex exec` calls, including 96.7 million comparison tokens in the equal-token test with no CLI spend reported, plus 4 Claude Opus 5.5 wording calls costing USD 0.1417238. Next steps include scaling equal-token tests to 50 or more tasks across 10 or more blocks, re-scoring saved attempts with partial-credit rewards, and logging continuation probabilities for unbiased training groups.

Further reading (checked 26 October 2026):

- [Early Verdicts, Better Budgets: Sequential Adaptive Rollout Allocation for Compute-Efficient RLVR](https://arxiv.org/abs/2607.26253) (Nomand et al., 2026). Proposes SARA, the source of the stopping rule tested here.
- [Learning as Reasoning Unfolds: Progressive Rollout Allocation for Efficient Reinforcement Learning](https://arxiv.org/abs/2607.22002) (Jiang et al., 2026). Proposes VIGOR, which shifts attempts towards tasks whose rewards still vary.
- [PAIR: Pairwise-Aware Inclusion Reweighting for Adaptive Rollout Allocation in RLVR](https://arxiv.org/abs/2608.11368) (Nomand et al., 2026). Explains how stopping some groups early changes which comparisons a trainer sees.
- [ToolSandbox: A Stateful, Conversational, Interactive Evaluation Benchmark for LLM Tool Use Capabilities](https://arxiv.org/abs/2408.04682) (Lu et al., 2024). Scores tool-using models by the final state of their tools, as the check here reads the final calendar.
