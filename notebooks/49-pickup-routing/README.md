# Can an LLM plan a day's pickups?

A local freight driver starts each shift with an empty van. At every shop, the driver checks in, waits if cargo is still being packed, and adds weight and volume. By the last stop, the van still needs space for the final load and time to return before shift end.

Small timing mistakes cascade quickly. Arriving five minutes after a dock closes means the crew has gone home and the pickup fails. Arriving early wastes paid time, while sending the wrong truck breaks refrigeration or liftgate rules.

Suppose a dispatcher runs one dry van and one refrigerated van. Two shops have dry cartons ready all morning, while a grocery dock has chilled cases ready at 11:00 and closes at noon. Loading takes 15 minutes, so the refrigerated van must start by 11:45. Going straight there puts it on site at 11:30, whereas stopping at a nearby shop first pushes the finish to 12:05, five minutes late.

Mid-morning surprises make that puzzle harder. If the grocer calls to close ten minutes early while drivers are already on the road, dispatch has to adjust around trucks in motion and cargo already on board.

A route optimizer treats those limits as strict rules and searches over stop swaps and departure times. A large language model (LLM) instead reads the pickup list, optionally views a street map, and drafts stop lists directly or hands a starting plan to the optimizer. A plan counts as **dispatchable** only when every pending pickup is served once and every timing, capacity, and equipment rule holds.

[![Interactive explainer: Can an AI model plan a van's pickup order?](https://k-sandhu.github.io/visual-explainer-skills/examples/49-pickup-routing/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=49-pickup-routing)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=49-pickup-routing): A chilled van must collect from five shops whose loading docks close at different times. Replay the stop orders AI models chose, minute by minute, against those closing times.*

## Question and headline results

Across 24 simulated Toronto dispatch days (24 vehicles and 240 pickups at real addresses), can GPT-6 Luna, GPT-6.1 Terra, or GPT-6.2 Sol build a dispatchable morning plan and handle an 11 a.m. disruption? We also tested whether adding a street map helps, and whether seeding OR-Tools with an LLM draft beats running OR-Tools alone under the same deadline.

- Morning fleet planning sat at a floor of zero: across **144 attempts**, models produced **0 dispatchable plans**. Only 45 replies even contained a readable route list, all invalid, so morning pass rates cannot rank the models.
- At the 11 a.m. replan, models passed **5 of 144 attempts**, all from Terra (2 from text and 3 with a map). Luna passed none and Sol timed out on all **96** of its fleet runs; adding a map did not reliably produce working schedules.
- Conventional solvers won clearly. Unseeded OR-Tools passed **15 of 24** mornings and **11 of 24** replans, while insertion plus OR-Tools passed **15 of 24** in both stages. Only **5** LLM drafts seeded OR-Tools, and just **1 of 96** comparable hybrid runs beat unseeded OR-Tools on cost.
- Narrowing the problem flipped the result. On 4 to 5 pre-assigned stops for one truck with exact road times, models hit the lowest-cost order on **59 of 72** attempts (**66 of 72** valid). Shifting the three disrupted stops earlier on their existing trucks fixed all **24** replan days.

For fleet dispatch, these models cannot replace a route optimizer or seed one from a raw manifest, though they sequence small pre-assigned lists well given exact leg times. The main caveat is that loads, dock windows, and disruptions are simulated around a known feasible schedule under one time-limited solver setup and a bounded road lookup.

![Dispatchable days by method, shown separately for 24 mornings and 24 replans](figures/dispatchable_days.png)

## How the test worked

Every day uses 241 real Toronto addresses centered on the Ontario Food Terminal depot, mixing food businesses and warehouses with simulated loads and dock hours generated after every model's training cutoff. The fleet has 12 dry vans, 6 refrigerated vans, and 6 liftgate box trucks. OpenStreetMap driving times differ by vehicle type on many corridors; Danforth Ave to Queen St W takes 25 minutes by van versus 34 minutes by box truck.

The 24 days split evenly across ordinary, tight-window, and scarce specialist-capacity cases. At 11 a.m., every planner starts from the same mid-shift state with 96 to 98 pickups left, after one dock closes early and two stops shift earlier so keeping the morning plan misses all three.

```mermaid
flowchart LR
    D["24 Toronto days<br/>240 stops, 24 trucks"] --> M["Morning (150 s)"]
    D --> P["11 a.m. replan (120 s)"]
    M --> L["3 models (text/map)<br/>+ 72-leg lookup"]
    P --> L
    L --> C["Route checker"]
    C -->|"Valid"| S["Seeded OR-Tools"]
    C -->|"Invalid/timeout"| F["Cold fallback"]
    D --> B["24 truck blocks<br/>4-5 stops, full table"] --> X["Exact check"]
```

Models receive the manifest, vehicle states, depot legs, up to five nearby road legs per stop, and one optional 72-leg lookup; the map arm adds a six-panel Toronto street map.

![Six labeled sectors of Toronto showing morning pickup points and the Ontario Food Terminal depot](figures/input_map.png)

An independent checker tracks three outcomes. **Dispatchable days** require every pending stop to be served once with zero violations, keeping timeouts and unreadable replies separate from invalid routes. **Partial pickup coverage** measures the share of individual stops placed cleanly: 200 of 240 clean stops is 83.3% coverage even when the day scores 0 dispatchable. **Operating cost** compares simulated CAD totals on mutually valid days.

### Worked example from pilot P01

Two smaller 24-stop, 4-vehicle pilot days verified the pipeline first (Terra passed all 8 runs, Luna 3, and Sol 2 with 6 timeouts). On morning **P01**, Terra with a map returned a JSON schedule listing each truck's departure minute and stop order:

```json
{"routes":{"V01":[510,13,21,7,3,6,22],"V02":[540,2,10,1,12,11,16,14],"V03":[530,23,17,24,15,8,19],"V04":[534,9,20,18,5,4]}}
```

Refrigerated van **V03** leaves the depot at 08:50, drives 26 minutes to stop **23**, and finishes loading at 09:27 inside the dock's window. After five more chilled stops, it returns at 13:44, ahead of the 16:30 shift cutoff and within its cargo limits. All 24 stops passed.

<details>
<summary>Models and settings</summary>

| Model | Version | Access | Size | Settings | Why included |
| --- | --- | --- | --- | --- | --- |
| GPT-6 Luna | `gpt-6-luna` | OpenAI via Codex CLI | Unpublished | Medium reasoning, 1 optional 72-leg lookup | Owner-requested text + image model |
| GPT-6.1 Terra | `gpt-6.1-terra` | OpenAI via Codex CLI | Unpublished | Medium reasoning, 1 optional 72-leg lookup | Owner-requested text + image model |
| GPT-6.2 Sol | `gpt-6.2-sol` | OpenAI via desktop Codex CLI | Unpublished | Medium reasoning, 1 optional 72-leg lookup | Added later on same cases |

Text and map arms use identical settings per model. Sol ran on the desktop Codex CLI supporting its ID.

</details>

## Results and visuals

### Whole-fleet dispatch and 11 a.m. replanning

Separating unreadable replies from invalid routes exposes opposite habits. Luna returned readable JSON on most runs yet placed only 5% to 7% of morning stops and about 36% of replan stops cleanly. Terra declined 43 of 48 mornings rather than guessing, then reached about 96% stop coverage on readable 11 a.m. replies and passed 5 days. Sol timed out on every fleet session.

| Method | Morning pass | Invalid / unreadable | Coverage (all / readable) | 11 a.m. pass | 11 a.m. invalid / unreadable | 11 a.m. coverage (all / readable) |
| --- | --- | --- | --- | --- | --- | --- |
| Greedy insertion | 3/24 | 21 / 0 | 98.0% / 98.0% | 12/24 | 12 / 0 | 99.1% / 99.1% |
| OR-Tools (unseeded) | 15/24 | 0 / 9 | 62.5% / 100% | 11/24 | 0 / 13 | 45.7% / 100% |
| Insertion + OR-Tools | 15/24 | 0 / 9 | 62.5% / 100% | 15/24 | 0 / 9 | 62.4% / 100% |
| Luna text | 0/24 | 23 / 1 | 4.8% / 5.0% | 0/24 | 20 / 4 | 30.4% / 36.6% |
| Luna map | 0/24 | 21 / 3 | 5.8% / 6.6% | 0/24 | 18 / 6 | 26.5% / 35.4% |
| Terra text | 0/24 | 1 / 23 | 3.8% / 90.4% | 2/24 | 15 / 7 | 68.4% / 96.5% |
| Terra map | 0/24 | 0 / 24 | 0.0% / n/a | 3/24 | 16 / 5 | 75.9% / 95.9% |
| Sol text / map (each) | 0/24 | 0 / 24 | 0.0% / n/a | 0/24 | 0 / 24 | 0.0% / n/a |

![Individual pickup coverage among readable drafts, with text and map conditions side by side](figures/pickup_coverage.png)

Harder days caused almost every baseline miss: OR-Tools solved all 8 ordinary mornings and insertion plus OR-Tools solved all 8 ordinary replans, while Terra never passed a tight-window day. Paired text-versus-map checks showed no reliable map lift, with a median 0-stop gap for Luna and at most a one-stop edge for Terra at 11 a.m.

### Seeding the route solver, cost, and driver stability

Unseeded OR-Tools found its first valid route in under 0.2 seconds. Because only 5 LLM drafts were valid enough to seed it, 169 hybrid sessions fell back to cold OR-Tools with less time left and beat the unseeded solver on cost once in 96 comparable pairs. Insertion alone ran 11% to 34% costlier, whereas insertion plus OR-Tools matched the unseeded median cost and passed four extra replans.

A follow-up check showed OR-Tools missed hard days mainly because its default opening route got stuck, not because those days were unsolvable. At 11 a.m., rebuilding from scratch changed nearly every driver's stop list, whereas shifting only the three disrupted stops earlier on their existing trucks fixed all 24 days while touching just 3 lists and adding 14.5 paid minutes.

### Sequencing one truck at a time

To isolate stop ordering from fleet assignment, we tested 24 fixed single-truck blocks (12 morning, 12 afternoon) of 4 to 5 stops with full road times. Because 5 stops have at most 120 orders, we checked every permutation for the exact lowest-cost valid route.

| Model | Feasible (morning / afternoon) | Exact minimum (morning / afternoon) | Unreadable | Median seconds (morning / afternoon) |
| --- | --- | --- | --- | --- |
| Luna | 19/24 (9 / 10) | 12/24 (5 / 7) | 0 | 23.6 / 23.8 |
| Terra | 23/24 (11 / 12) | 23/24 (11 / 12) | 0 | 15.3 / 10.5 |
| Sol | 24/24 (12 / 12) | 24/24 (12 / 12) | 0 | 35.5 / 14.9 |

![Feasible and minimum-cost orders for one truck at a time, by model and time block](figures/single_truck_blocks.png)

With assignments fixed and every leg visible, Sol hit the exact minimum on all 24 blocks and Terra hit 23 of 24. All 66 valid routes plugged cleanly back into the full schedule.

Even Luna solved tight blocks here. On afternoon block **D02, V01**, only 4 of 24 stop orders met the truck's weight and shift limits, yet Luna found the exact cheapest route (`51 -> 196 -> 1 -> 97`) for CAD 64.67.

## Where it went wrong

Across 288 fleet sessions, 169 gave no scorable plan: **114 timeouts**, **45 declined replies**, **8 format errors**, and **2 empty replies**. In the 119 invalid drafts, early mistakes cascaded down each shift into thousands of missed stops, late arrivals, duplicates, wrong trucks, and overloads.

1. Cascading late arrival on morning **D01**: Luna with a map placed only 71 of 240 stops cleanly. On van `V05`, small delays compounded across eleven stops until the driver reached stop **110** two minutes after its 14:16 closing time, finishing twelve minutes late.
2. Explicit refusal on morning **D01**: On the same morning list, Terra with a map returned `{"error":"I cannot verify a feasible plan covering all 240 pickups with the provided travel data and constraints."}` Counting refusals separately distinguishes declining from guessing, though dispatch still gets no schedule.
3. Conflicting duplicates on replan **D23**: Luna's widest map-versus-text split happened here, with 66 clean stops from the map versus 0 from text. For chilled stop **3**, text omitted the pickup while the map sent three trucks there: `V19` on time, `V21` with an incompatible truck, and `V23` both late and overloaded.
4. Early dock closing on replan **D01**: At 11 a.m., stop **81** moved its cutoff from 14:16 up to 12:51. Keeping van `V03`'s morning order finished six minutes late, whereas reordering its remaining stops finished five minutes ahead of closing.

![Timeline of a pickup moved ahead of the dock's new closing time](figures/replan_closing_time.png)

## Takeaways and limitations

What the evidence supports doing:

- Use a route optimizer seeded with fast insertion for fleet dispatch and replanning rather than direct LLM routing.
- Handle minor midday disruptions by reordering affected drivers' existing lists instead of rebuilding the whole fleet.
- Reserve LLMs for small pre-assigned stop lists with exact road times, or for translating dispatch notes into solver constraints.

Limitations to keep in mind:

- All 24 days reuse one Toronto address set with simulated loads around a known feasible plan; static OpenStreetMap times omit live traffic, depot queues, and a truck restriction missed in a spot check ([geography sources](data/geography_sources.md)).
- Models saw five nearby legs per stop plus one 72-leg lookup while OR-Tools had the full table; tool-calling and solver-code workflows were not tested.
- Solver runs were time-limited and sensitive to how OR-Tools built its opening route, and local repair hit 24 of 24 partly because simulated incidents omitted vehicle breakdowns. Sol and the single-truck blocks were added later using the desktop Codex CLI ([`data/PROTOCOL.md`](data/PROTOCOL.md)).

## Reproducing and further reading

[`49_pickup_routing.ipynb`](49_pickup_routing.ipynb) replays cached responses offline, checks routes, and redraws figures with no API calls:

```bash
python -m pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace 49_pickup_routing.ipynb
```

Fresh runs need the pinned Codex CLI and model access, and timed solver reruns can vary slightly. Across 479 CLI turns, pilot and held-out runs cost an estimated **USD 98.43** at planning rates of USD 10/M input and USD 35/M output tokens.

Follow-ups include upstream zone-and-capacity assignment before local sequencing, harsher disruptions such as breakdowns with stability penalties, and an LLM step that turns dispatch notes into solver constraints.

Further reading (links checked November 18, 2026):

- [Algorithms for the Vehicle Routing and Scheduling Problems with Time Window Constraints](https://pubsonline.informs.org/doi/10.1287/opre.35.2.254) (Solomon, 1987). Introduces benchmark instances and insertion strategies for routes with customer time windows.
- [A Review of Dynamic Vehicle Routing Problems](https://www.cirrelt.ca/documentstravail/cirrelt-2011-62.pdf) (Pillac et al., 2011). The authors' working-paper version describes ways to revise routes as new information becomes available.
- [PyVRP: A High-Performance VRP Solver Package](https://arxiv.org/abs/2403.13795) (Wouda et al., 2024). A documented alternative search framework for studying time windows and routing quality.
- [2021 Amazon Last Mile Routing Research Challenge: Data Set](https://pubsonline.informs.org/doi/10.1287/trsc.2022.1173) (Merchán et al., 2022). Observed delivery routes provide a different setting for studying what schedules and road costs miss about real driver behavior.
