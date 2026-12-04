# When an agent hands work to helpers, who waits for whom?

Two travellers want to fly from Toronto to Lisbon, Rome and Prague, spend two nights in each city, and return home. Planning the trip means finding the cheapest flights on four legs, choosing a hotel in each city, checking May weather and totalling the cost. The hotel rule is simple: pick the cheapest hotel rated 4.0 or higher, unless a central hotel costs at most €10 a night more.

One person working alone runs ten searches in a row. A travel office with three assistants can give each assistant one city while the lead books flights, which saves time only if the lead keeps working instead of waiting at each desk.

An AI agent is a language model wired to tools, acting step by step: read what happened, pick an action, wait for the tool, and repeat. Multi-agent setups split a job across a planner and helper agents (subagents) that run alongside it and trade messages. The program launching them, routing mail and deciding who waits is a harness. Because frameworks hide those waits, this experiment builds a small harness from scratch to time every handoff and pause directly.

In a simplified case with round numbers, suppose each model step takes 5 seconds and each search takes 4 seconds, so one city takes a helper about 23 seconds. Handing out cities one by one and waiting on the line leaves the planner **blocked** (idle) for about 70 seconds before searching a single flight. Starting all three helpers at once and searching flights meanwhile costs zero waiting if they finish first.

Now add a twist. Rome has two 4.0-rated hotels: Via Appia Lodge on the outskirts (€98) and Termini Inn in the centre (€104). A helper not told the €10 rule must pause and ask. If the planner is already waiting for that helper's final answer, both freeze in a **deadlock** unless the harness wakes the planner up.

Messages can also arrive too late if a helper is already writing its final reply. Because helpers multiply model calls (Anthropic notes roughly 15 times the tokens of a normal chat in its multi-agent research system), clumsy coordination means paying more for a slower or flawed plan.

[![Interactive explainer: Should an AI planner wait for its helpers?](https://k-sandhu.github.io/visual-explainer-skills/examples/07-subagent-handoff-harness/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=07-subagent-handoff-harness)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=07-subagent-handoff-harness): An AI planner hands parts of a trip-planning job to helper models. Replay recorded runs to see who waits for whom and whether every message arrives in time.*

## The question and headline results

When a planner splits a three-city trip across helpers, how does each coordination pattern compare with one agent alone in total time, model calls and planner waiting? And do messages arrive in time?

One harness grew across seven levels, one recorded run each, with Claude Sonnet 5.5 as planner and Claude Haiku 5.5 as every helper (144 model calls and 71 tool searches):

- Correctness sat at its ceiling: all seven runs found the right total (€3,316 on the six full-trip levels; €2,654 on flights-only level 5) and 0 of 144 replies failed to parse, so speed, calls and waiting separate the designs.
- Waiting on each helper in turn (level 1) was slower than working alone: 120 seconds versus 82 seconds, with the planner idle for 55% of the run.
- Launching all three helpers at once while searching flights (level 2) cut the run to 57 seconds with zero planner waiting and 18 calls.
- Once helpers ran in parallel, each planner turn cost about 5 seconds, so adding steering (level 3) or helper questions (level 4) took 69 seconds, and one level 3 instruction went unread.
- A second helper layer (level 6, 10 agents) pushed calls to 35, ran slower than level 2 at 65 seconds, and let unsourced weather figures into the final plan.

The main caveat is that each level ran once with a fresh `claude -p` process per step (median 4.5 seconds), so timings show structural shape rather than exact gaps of a few seconds.

![Three bar charts over levels 0, 1, 2, 3, 4 and 6: wall-clock seconds, LLM calls, and the share of time the planner is blocked](figures/comparison.png)

## How the test worked

Every full-trip run uses the same simulated travel database with fixed tables and 2 to 5 second tool delays. The right total is €3,316 (€2,654 for flights and €662 for two nights each at Baixa Rooms, Termini Inn and Old Town Loft). Only Rome triggers the €10 central-hotel rule, and weather tables list only high temperatures and rainy days.

Each agent runs on its own thread with an inbox and no hidden memory. Each step launches a fresh `claude -p` call with the agent's task, recent history and new mail, returning one JSON action. Across seven levels, the harness adds one coordination feature at a time, moving from solo work to parallel helpers, two-way messaging, provider racing and nested coordinators.

```mermaid
flowchart TD
    start["Agent starts"] --> drain["Read inbox"]
    drain --> llm["claude -p -> JSON action"]
    llm --> act{"Action"}
    act --> tool["Tool (fixed delay)"] --> drain
    act --> coord["Non-blocking: spawn, send, report, cancel"] --> drain
    act --> block["Blocking: handoff, wait*, ask_parent<br/>wakes on reply, timeout, question or urgent report"] --> drain
    act --> fin["finish -> reply to parent"]
```

Runs are scored on wall-clock time, model and tool calls, unreadable replies, correctness (automated check for €3,316 and the three hotels, plus manual review) and **planner blocked share**, the share of total time the planner sits idle waiting on helpers.

### Worked example: a helper asks a question (level 4)

In `L4_child_asks_parent`, the planner launches the three helpers without the €10 rule and starts searching flights. Rome's helper `city_researcher#3` spots Via Appia Lodge (€98) and Termini Inn (€104), then pauses at 32 seconds to ask which to pick.

Between flight searches, the planner replies *"Termini Inn"*, waking the helper after an 11-second wait. Because the planner kept working on flights throughout, all three city reports are ready when flights finish, delivering €3,316 in 69 seconds with zero planner waiting.

![Timeline of level 4: Rome helper city_researcher#3 blocked 32 to 43 s between orange question arrow and violet reply arrow; planner row unblocked](figures/L4.png)

In every timeline, rows are agents over seconds: blue is model calls, orange is tool searches, grey hatched is waiting, and arrows show messages (grey start, green final answer, blue progress, yellow urgent, orange question, violet reply, red cancel).

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and how called | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` as requested (served snapshot not logged) | Anthropic, `claude -p`, fresh process per step, tools off, no saved session | Not published | Effort low; CLI default sampling | Planner coordinating helpers and writing the final plan |
| Claude Haiku 5.5 | `claude-haiku-5-5` as requested (served snapshot not logged) | Anthropic, `claude -p`, same flags | Not published | Effort low; CLI default sampling | Every helper (cheaper model for narrow worker tasks) |

</details>

## Results and visuals

| Level | Arrangement | Wall-clock | Model calls | Tool calls | Planner blocked | Unreadable | Correct |
|---|---|---:|---:|---:|---:|---:|---|
| 0 | One agent | 82 s | 11 | 10 | 0 s (0%) | 0 | yes |
| 1 | Hand off and wait for each helper | 120 s | 17 | 10 | 66 s (55%) | 0 | yes |
| 2 | Start helpers and keep working | 57 s | 18 | 10 | 0 s (0%) | 0 | yes |
| 3 | Progress reports and instructions | 69 s | 25 | 12 | 0 s (0%) | 0 | yes |
| 4 | A helper asks the planner | 69 s | 21 | 10 | 0 s (0%) | 0 | yes |
| 6 | Helpers with their own helpers | 65 s | 35 | 10 | 3 s (5%) | 0 | yes |
| 5 | Race and cancel (flights only) | 49 s | 17 | 9 | 16 s (32%) | 0 | yes |

Level 5 sits at the bottom because it plans flights only, so its runtime is not comparable with the full-trip levels.

Levels 1 and 2 show the core tradeoff. In level 1, three hatched wait bars stall the planner while helpers run sequentially, delaying flight searches until 83 seconds and making delegation slower and costlier than working alone.

![Timeline of level 1: three long hatched blocked bars on the planner row, then four flight searches from 88 to 112 s](figures/L1.png)

In level 2, the planner spends 15 seconds launching all three helpers, then searches flights while they finish in the background. Every city report is already in its inbox when it checks, so it never blocks and finishes in 57 seconds.

![Timeline of level 2: solid planner row with no waits; three helper rows overlap between 5 and 35 s during flight searches](figures/L2.png)

Across full-trip runs, wall-clock time is set by the planner's own calls, searches and waits; helper work drops off the clock unless the planner blocks on it. Levels 3 and 4 took 12 seconds longer than level 2 because each added two planner turns at roughly 5 seconds apiece. Combined model compute across all agents still climbs sharply, rising from 52 seconds for one agent alone to 173 seconds with two helper layers.

In flights-only level 5, the fastest provider won at 34 seconds after a 16-second planner wait; cancelling the slower helpers avoided a 56-second crawl, finishing in 49 seconds after wrap-up. In level 6, middle coordinators doubled calls to 35 and sat idle a quarter to two-fifths of their run, finishing slower than level 2.

## Where it went wrong

All seven answers were right and 0 replies failed parsing, yet the traces revealed four problems in coordination, compliance and sourcing.

### A late instruction vanished unread

In level 3, Prague's hotel search hit a simulated HTTP 503 outage. Helper `city_researcher#4` switched to the backup service on its own, sent an urgent report at 40 seconds, and checked weather. The planner replied *"Proceed with the backup data, no need to retry search_hotels"* at 50 seconds, three seconds into the helper's final call; the helper exited without seeing it, and only matching advice prevented a mistake.

![Timeline of level 3: yellow urgent arrow from Prague at 40 s and violet instruction arrow at 50 s landing inside Prague's final blue model-call bar](figures/L3.png)

### Helpers skipped instructions and burned extra turns

In level 3, helpers sent only 3 progress reports across 8 searches, and Rome's `city_researcher#3` ran its hotel search twice. Across the parallel runs, planners also spent extra turns collecting replies that were already sitting in their inbox.

In level 6, Rome's coordinator `city_planner#3` waited for `hotel_scout#7` before starting `weather_scout#10`, unlike the Lisbon and Prague coordinators that ran both scouts at once. That single sequential choice caused the planner's only 3-second wait.

### Unsourced weather numbers lost their disclaimers

In level 6, coordinators asked for average low temperatures missing from the tables. Prague's `weather_scout#9` refused to guess, while Lisbon's `weather_scout#5` and Rome's `weather_scout#10` added labelled climate norms (*"low around 13 to 14°C"*, *"average low about 13°C"*). Coordinators kept the labels, but the planner printed the numbers plainly with one vague closing note; none of the six single-layer helpers in levels 1 to 3 guessed.

### Coarse metrics hid friction

Planner blocked share misses waits inside helpers, such as Rome's 11-second pause in level 4 and coordinator waits in level 6. The automated check also skips flights and unsourced weather notes, and `figures/L5.png` prints "answer WRONG" because it runs the full-trip hotel check on a flights-only run.

## Takeaways and limitations

What the evidence supports doing:

- Start helpers in parallel and keep the planner working, blocking only when results are needed.
- Keep planner turns sparse once helpers run in parallel, since every spawn, collect or cancel turn sits on the critical path.
- Return message delivery status and alert senders when an agent exits with unread mail.
- Preserve source labels through the final summary, and skip extra helper layers on small tasks.

Limitations:

- Each level ran once with no pre-registered plan, so another run can diverge and small gaps may not repeat (see [`data/PROTOCOL.md`](data/PROTOCOL.md)).
- Every step launched a fresh `claude -p` process (median 4.5 seconds across 144 calls), mixing start-up and model latency.
- Simulated tools used fixed delays and clean tables; live APIs have variable latency and partial failures.
- Only Claude Sonnet 5.5 and Haiku 5.5 at low effort (served snapshots unrecorded) were tested, with each level forcing one pattern.
- The automated check verifies only €3,316 and the three hotel names, though all seven runs were also read by hand.

## Reproducing and further reading

See [07_subagent_handoff_harness.ipynb](07_subagent_handoff_harness.ipynb) for the full harness, logs and charts. Replay offline from `data/runs/` without API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 07_subagent_handoff_harness.ipynb
```

The seven recorded runs made 144 `claude -p` calls (67 planner calls and 77 helper calls; dollar spend was not logged). Set `NB_LIVE=1` to rerun live (about 150 calls over 10 to 15 minutes), delete one run JSON to rerun a single level, or set `BACKEND` to switch to `codex exec` or `muse exec`.

Future work: repeat each level ten times for timing spread and compliance; add delivery receipts and batched spawn or collect actions; and rerun with persistent sessions to separate CLI start-up from model latency.

Further reading (links checked 17 October 2026; Anthropic research-system post re-checked 28 October 2026):

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (Anthropic, 2024). Argues for simple, composable patterns before multi-agent designs, consistent with level 1 being slower than one agent.
- [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (Anthropic, 2025). A production planner with parallel subagents, and the coordination problems it met.
- [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) (Cemri et al., 2025). A failure taxonomy built from multi-agent traces, including ignored instructions and lost information, as in levels 3 and 6.
- [Create custom subagents](https://code.claude.com/docs/en/sub-agents) (Claude Code documentation). How one production harness defines subagents with their own context window, tools and system prompt.
