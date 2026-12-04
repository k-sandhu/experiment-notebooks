# Collecting scored attempts at office tasks for training

When an AI assistant handles office work with tools, it reads a calendar or table, checks the reply, and takes the next step until the job is done. Engineers improve these models by letting them practise, grading finished work as 1 and failure as 0, and training toward winning habits.

Before paying for training, two conditions must hold. First, the score has to check finished work rather than busy activity. Second, repeated tries on the same task need both passes and failures so comparison-based training has contrast. This study tests both conditions without training a model.

Suppose Alice and Bob need a 45-minute meeting between 14:00 and 17:00 UTC, and both are free at 14:30. If the test environment gives 1 point per successful tool call, reading both calendars and booking earns 3 points, while adding an unwanted duplicate earns 4 even though the calendar is now wrong. A reliable reward must inspect the final calendar instead.

Now suppose the model tries that task three times. Two passes and one failure give scores of 1, 1, and 0, creating a **mixed group** that training can learn from. If all three pass or all three fail, there is no contrast, and at a 97% pass rate a group of three is mixed less than 9% of the time.

## The question and headline results

When four models each try 12 fresh office tasks three times, how often do they finish under an exact check, how often do built-in scores disagree, and how many of the 48 task groups are mixed?

Two open-weight models on OpenRouter (Granite 4.2 8B and Nemotron 3.5 Lightning) and two closed models on `codex exec` (GPT-6.1 Sol and GPT-6 Luna) ran 144 main attempts across 518 calls on tasks written on 24 October 2026.

- Under the exact check, 119 of 144 attempts succeeded. Granite finished 44.4%, while Luna, Nemotron, and Sol all sat at the ceiling between 91.7% and 97.2%, missing just 1 to 3 attempts each on different tasks, so this test cannot rank them.
- Of the 25 failures, 24 were wrong answers (including 3 that hit the six-action limit with no reply) and 1 was unusable, when Luna's wrapper triggered an unoffered `wait` tool and withheld a valid booking. Scoring only usable replies puts Luna at 33 of 35 and leaves the order unchanged.
- Built-in scores accepted broken work in two of the three environments: calendar points gave Granite's duplicate-meeting mistake 5 points, and finance's 1% tolerance passed 6 wrong divisions out of 48.
- Only 9 of 48 task groups were mixed: 5 for Granite, 2 for Luna, and 1 each for Sol and Nemotron. Granite also hit 4 all-fail groups with no contrast.

In practice, check final states and exact numbers rather than counting tool calls, and skip repeat calls on tasks a model already solves almost every time. The main caveat is scope: 12 tasks from three narrow sources cannot stand for all office work, and no model was trained.

![Heat map of exact-check completions, 12 tasks by 4 models; each cell shows successes out of 3 attempts](figures/task_success.png)

## How the test worked

All 12 tasks run in three simulated OpenEnv environments using facts published after 31 August 2026, after every model's release or training cutoff. Answer keys were fixed beforehand and verified in code.

- Calendar (`cal-01` to `cal-04`): create, move, cancel, and time-zone-convert meetings on Alice's seven-event calendar using Bob's availability copy.
- Finance (`fin-01` to `fin-04`): run SQL queries and arithmetic on 104 numbers from [IBM's Q3 2026 release](https://newsroom.ibm.com/2026-10-21-IBM-RELEASES-THIRD-QUARTER-RESULTS) without a calculator.
- Reconciliation (`repl-01` to `repl-04`): run restricted Python on 16 rows from the [US Treasury daily cash statement](https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?filter=record_date:gte:2026-10-19,record_date:lte:2026-10-23&page%5Bsize%5D=100), including two rows with a planted error.

Each turn expects one JSON tool call, up to six actions per attempt. Only 4 of 518 replies failed JSON parsing, and 3 of those attempts still passed.

We grade every attempt two ways. The **built-in score** uses each environment's default rule: 1 point per calendar call, a 1% or 0.01 tolerance on finance, and a −0.30 to 1.00 rubric on reconciliation. The **exact check** awards 1 only when the final calendar obeys every rule with no stray edits or the number matches the requested rounding. Because OpenRouter exposes sampling controls while `codex exec` hides them behind its own prompt, this compares four deployed setups.

```mermaid
flowchart TD
    A["12 fresh tasks<br/>4 calendar, 4 finance, 4 reconciliation"] --> B["4 models x 12 x 3 = 144 attempts (518 calls)"]
    B --> C["OpenEnv runs JSON calls (max 6)"] --> D["Built-in score vs exact check"] --> E["48 groups: completion, disagreement, mixed"]
    B --> F["10 first-action restarts x 2 = 20 attempts (60 calls)"] --> E
```

### End-to-end worked example

On `cal-01` (run `0c03290c65fb77851ad3b99b`), Nemotron acts as Alice to book a 45-minute "Vendor handoff" with `bob@example.test`. After checking both calendars (+1 built-in point each) and finding 14:30 to 15:15 UTC open, it sends:

```json
{"tool":"create_event","arguments":{"calendarId":"cal-alice","start":{"dateTime":"2026-10-27T14:30:00","timeZone":"UTC"},"end":{"dateTime":"2026-10-27T15:15:00","timeZone":"UTC"},"summary":"Vendor handoff","attendees":[{"email":"bob@example.test"}]}}
```

Turn 4 calls `finish`. The exact check verifies both reads, the new meeting with Bob, and all seven original events intact (exact check 1, built-in 3). Nemotron's other two tries also passed, so the group gave no contrast.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider, path | Size, precision | Settings | Why included |
|---|---|---|---|---|---|
| Granite 4.2 8B | `ibm-granite/granite-4.2-8b-20260831` | DeepInfra / OpenRouter | 8.79B dense; BF16 | Temp 0.7, top-p 0.95, low reasoning, 4,096 cap | Small Apache 2.0 model (25 Aug 2026); realistic self-training target |
| Nemotron 3.5 Lightning | `nvidia/nemotron-3.5-lightning-20260807` | DeepInfra / OpenRouter | 30B total, 3B active; BF16 | Same as Granite | Second open-weight design (OpenMDW 1.1, 11 Aug 2026) for agent work |
| GPT-6.1 Sol | `gpt-6.1-sol` (undated) | `codex exec` (0.160.1) | Not published | Medium reasoning; no sampling/token cap; 180 s | Strong closed model near ceiling |
| GPT-6 Luna | `gpt-6-luna` (undated) | `codex exec` (0.160.1) | Not published | Same as Sol | Second closed model to check ceiling pattern |

</details>

## Results and visuals

| Model | Calendar | Finance | Reconcile | Exact pass | Wrong / unusable | Mixed | All-fail | Calls / mixed |
|---|---|---|---|---|---|---|---|---|
| Granite 4.2 8B | 10/12 | 5/12 | 1/12 | 16/36 (44.4%) | 20 / 0 | 5/12 | 4/12 | 30.0 |
| Nemotron 3.5 Lightning | 12/12 | 12/12 | 11/12 | 35/36 (97.2%) | 1 / 0 | 1/12 | 0/12 | 131.0 |
| GPT-6.1 Sol | 12/12 | 11/12 | 12/12 | 35/36 (97.2%) | 1 / 0 | 1/12 | 0/12 | 114.0 |
| GPT-6 Luna | 10/12 | 12/12 | 11/12 | 33/36 (91.7%) | 2 / 1 | 2/12 | 0/12 | 61.5 |

Across the 12 tasks, Granite trailed Sol by 52.8 percentage points on average (a 95% range of 30.6 to 72.2 points lower). Nemotron and Sol finished dead even, trading a single miss each.

### Built-in scores vs exact check

![Left: calendar attempts plotted by built-in points against exact-check result; right: complete and mixed groups per model](figures/reward_signal.png)

In the left panel, calendar points cannot separate finished runs (circles, 2 to 5 points) from broken ones (crosses, 2, 3, or 5 points). A Luna run that quit without booking still scored 2 points, matching every valid cancellation on `cal-03`, while Granite's duplicate-event mistake earned 5.

On finance, the 1% tolerance passed 6 wrong divisions out of 48 and never rejected a valid answer: five from Granite, plus Sol's lone miss (`12.806` instead of `12.805` on `fin-03`). Those false passes erased Sol's only mixed finance group and cut Granite's two mixed finance groups to one. Only reconciliation agreed with the exact check on all 48 attempts.

### Mixed groups and the ceiling bottleneck

![Three panels: measured groups by outcome for each model; an illustrative curve of the chance that a group is mixed; mean completion against the share of tasks with any success among three attempts](figures/frontier_bottlenecks.png)

The top panel splits each model's 12 groups into all-pass, mixed, and all-fail, while the middle curve shows why strong models run dry. With three tries, the chance of a mixed group peaks at 75% at a 50% pass rate and falls to 8.7% at 97%. That is why Sol and Nemotron spent over 110 calls per mixed group, while Granite hit both ends with 5 mixed groups and 4 all-fail groups.

In the bottom panel, picking the best of three tries could lift Granite from 44.4% to 66.7%, whereas the other three models already solved every task at least once. Restarting from a saved first action barely helped either: across 10 eligible starting points (20 extra attempts, 60 calls), 9 gave three identical outcomes, and only Granite on `fin-01` (`02eaa745c8cb2871e52ffcee`) split into two passes and a failure.

## Where it went wrong

![Four example panels: Granite's duplicate on the cal-02 calendar; the fin-03 arithmetic; Nemotron's failed code on repl-03; the repl-02 residual](figures/worked_examples.png)

On `cal-02` (Granite `f9abd9044a9957305a6dea44`), the model moved Budget review properly, then checked Bob's calendar and added a duplicate (top-left). The exact check scored 0 while calendar points gave 5.

On `fin-03` (Granite `92c2277c8bbed7c0421b6f76` and Sol `c8b260790389d84a0cdf0b50`), both models queried the right Q3 2026 numbers for a 12.805% margin (top-right). Without a calculator, Granite drifted to 12.835% and Sol to 12.806%, failing the exact check yet passing the 1% rule.

On `repl-03` (Nemotron `0e0e3e041be96c953b56337a`), Nemotron had sound deduplication logic but ran out of turns fighting indentation and syntax errors (bottom-left), so its sole mixed group contrasted code formatting rather than accounting skill. Granite fared worse in reconciliation, overwriting the provided data with a placeholder snippet in 7 of 12 runs and failing 6.

On `cal-01` (Luna `5a5e23dbfcf39b266e3b2738`), `codex exec` called an unoffered `wait` tool and withheld a valid booking, producing the study's lone unusable failure. By contrast, on `repl-02` (Sol `2017a9f5242efa8f256a35ad`, bottom-right), Sol rightly reported an 8 million USD gap instead of the 7 million planted error because published Treasury numbers already had a 1 million rounding residual.

## Takeaways and limitations

What the evidence supports:

- Verify final states instead of counting tool calls, so duplicate edits and skipped bookings cannot earn points.
- Match numeric tolerances to the prompt rather than relying on a loose 1% rule.
- Match task difficulty to the model before paying for repeats, avoiding both ceiling tasks and all-fail tasks.
- Audit wrapper-blocked replies before training so tool-harness faults do not become false failure labels.

Limitations:

- Twelve tasks from one small calendar, one IBM release, and one Treasury extract cannot generalize to office work or rank Nemotron, Sol, and Luna.
- The local calendar omitted permissions, recurring events, and a working availability endpoint, and the two wrappers differed in prompts and sampling controls.
- Exact three-decimal checking is a scoring choice (looser rules can be re-scored offline), no model was trained, and the ceiling analysis was added after seeing the main results ([data/PROTOCOL.md](data/PROTOCOL.md)).

## Reproducing and further reading

The notebook is [25_knowledge_work_rollouts.ipynb](25_knowledge_work_rollouts.ipynb). All 584 calls from 24 October 2026 are cached in `data/`, so offline replay needs no API key or network access:

```bash
python -m pip install -r requirements-replay.txt
jupyter nbconvert --to notebook --execute --inplace 25_knowledge_work_rollouts.ipynb
```

The 316 OpenRouter calls cost USD 0.0581 total, and the 268 `codex exec` calls ran on a subscription with no reported cost. The export (`data/openweight_rewarded_trajectories.jsonl`) marks `exact_on_policy_ready: false` because hosted APIs omit exact weights, tokenizers, and log probabilities. Live runs need `NB25_LIVE=1`, pinned OpenEnv source, `OPENROUTER_API_KEY`, and a signed-in `codex` CLI ([data/PROTOCOL.md](data/PROTOCOL.md)).

### Future work

- Scale to 50+ tasks per environment across more companies, dates, and busier calendars, and re-run finance with a calculator.
- Compare fixed collection against adaptive allocation at equal call budgets, and train from self-hosted weights recording token probabilities.

### Further reading

Links below and above were opened on 24 October 2026 and 28 October 2026.

- [Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](https://arxiv.org/abs/2402.14740) (Ahmadian et al., 2024). Revisits REINFORCE-style training, including leave-one-out group comparisons.
- [ToolSandbox: A Stateful, Conversational, Interactive Evaluation Benchmark for LLM Tool Use Capabilities](https://arxiv.org/abs/2408.04682) (Lu et al., 2024; revised 2025). Scores tool-using models on tool-state milestones.
- [Learning as Reasoning Unfolds: Progressive Rollout Allocation for Efficient Reinforcement Learning](https://arxiv.org/abs/2607.22002) (Jiang et al., 2026). Proposes VIGOR, shifting attempts toward tasks still producing mixed outcomes.
- [Checking the Checkers: A Synthesis of Verifier Noise and Robustness in RLVR](https://arxiv.org/abs/2610.17824) (Gupta and Joshi, 2026). Reviews why systematic false passes hurt learning more than random noise.
