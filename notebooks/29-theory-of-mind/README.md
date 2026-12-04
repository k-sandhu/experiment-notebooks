# Do language models keep track of what other people know?

Priya keeps the spare van key in the blue drawer. While she is out at lunch, Sam moves it to the shelf by the door. When Priya comes back, she opens the blue drawer: she did not see the move, so she acts on what she still believes rather than on where the key really is.

Now add one twist. Suppose Priya ate behind a glass wall and watched Sam move the key. When she returns, she walks straight to the shelf. A shortcut like "whoever left the room has the wrong idea" passes the first story and fails the second. Passing both requires tracking what each person actually saw, heard, or read.

Psychologists call this **theory of mind**: predicting what people will do from what they believe, even when that belief is false. Children pass Priya's story around age five, while younger children point to the shelf ([Wellman, Cross and Watson, 2001](https://doi.org/10.1111/1467-8624.00304)).

Language models need the same skill when replying to users who cannot see hidden tool outputs, updating helper agents working from stale files, or judging someone's actions. Classic puzzles like Sally-Anne ([Baron-Cohen, Leslie and Frith, 1985](https://doi.org/10.1016/0010-0277(85)90022-8)) are now in training data, and models passing them can still fail when one detail changes ([Ullman, 2023](https://arxiv.org/abs/2302.08399)) or when asked to act on a belief rather than state it ([Gu et al., SimpleToM](https://arxiv.org/abs/2410.13648)).

[![Interactive explainer: Do AI models track what other people know?](https://k-sandhu.github.io/visual-explainer-skills/examples/29-theory-of-mind/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=29-theory-of-mind)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=29-theory-of-mind): Priya did not see her key move, so she looks in the old place. Try story pairs like this and see which AI models keep track of who knows what.*

## The question and headline results

Can language models reliably track beliefs that conflict with reality, and does stating a belief right mean they can also predict behaviour, judge actions, and decide whether to warn someone?

Ten models read 480 new stories arranged into 240 twin pairs across eight families (Muse Wonder ran on 80 pairs due to a usage quota). Models were graded by **pair accuracy**, earning credit only when they answered right in both halves of a pair.

- Three models hit the ceiling: Claude Opus 5.5 missed just 1 answer, GPT-6.1 Sol missed 6, and Muse Wonder missed 2 on its 80 pairs. This test cannot rank them.
- Below the top tier, using a belief was harder than stating it. GPT-6 Luna fell from 0.69 to 0.48 and Granite 4.2 8B from 0.52 to 0.29, while Muse Spark and Claude Haiku 5.5 showed almost no drop.
- Mistakes ran one way. Every model scored at least 90% when a character missed the update, so false-belief stories alone would hide weak tracking. In the informed twin, Granite fell to 51% and Luna to 73% because they kept picking the old place.
- Format failures were rare and never changed the ranking. Seven models had zero unreadable replies, Granite had 2, Luna had 16, and Nemotron had 31 (0.945 overall versus 0.955 on readable replies).

In Priya's terms, every model sends her to the drawer when she missed the move. Top models also send her to the shelf when she watched through the glass, while the weakest two often send her back to the drawer anyway. The main caveat is that three models sit at the ceiling and generated stories state every rule explicitly.

![Explicit pair accuracy (blue circle) vs applied pair accuracy (orange square) with 95% intervals for ten models.](figures/explicit_vs_applied.png)

## How the test worked

A Python script generated all 480 stories on 29 October 2026, after every model's release or cutoff, tracking reality and each person's knowledge for exact answers. Every twin pair flips one detail to reverse the right answer. Three families also include a non-mental control (a camera, water tanks, or a helper agent's local copy) to separate tracking people from following simple links.

The 240 pairs cover eight families of 30 pairs each, half short and half long: moved objects, noticing updates (through glass, headphones, a foreign note, a turned back, or sleep), syncing devices, partial knowledge, nested email and chat knowledge, helper agents, left-right perspective, and gossip networks. Two active checks also ask models to send a helper-agent follow-up (or reply `NONE`) and help a user pick between two hidden records.

Each story tests five levels: facts, stated belief, predicted behaviour, judging whether an action was reasonable, and deciding whether to send a warning. The last three run in separate calls without mentioning belief and combine into **applied accuracy**. Requiring both twins right stops shortcuts like always guessing the old place, which scores zero.

```mermaid
flowchart LR
    G["Generator<br/>240 pairs (480 stories)"] --> C["Independent calls<br/>1,832/model + 6 hidden-tool"]
    C --> M["10 models<br/>cached replies"]
    M --> S["Scorer<br/>both twins right"]
```

### Worked example (`device-S01`)

A ferry-gate app updates only on office Wi-Fi, and people see updates only by opening it. Yara checks the app at 9:00 and sees Gate 5; at 10:00, Viktor moves the ferry to Gate 3.

In twin A, Yara visits the office so her phone syncs to Gate 3, but leaves without opening the app, so she still expects Gate 5 and needs a warning. In twin B, she opens the app at the office, flipping every answer to Gate 3 and no warning. GPT-6 Luna passed explicit belief, behaviour, and warning in both twins, yet still called planning for Gate 5 reasonable in twin B, scoring 2 of 3 applied.

<details>
<summary>Models and settings (10 models, pinned versions and providers)</summary>

Open-weight picks led their size classes on the Artificial Analysis Intelligence Index (checked 26 and 29 October 2026), pinned to one OpenRouter provider with fallbacks off ([`data/model_catalog.json`](data/model_catalog.json)); dates and cutoffs are in [`data/model_dates.json`](data/model_dates.json).

| Model | Version | Provider / CLI | Size / prec. | Settings | Why included |
|---|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` (22 Sep 2026; cut Jun 2026) | Anthropic, `claude -p` | unpublished | effort med | Anthropic flagship |
| Claude Haiku 5.5 | `claude-haiku-5-5` (7 Oct 2026; cut Jun 2026) | Anthropic, `claude -p` | unpublished | effort med | Anthropic small tier |
| GPT-6.1 Sol | `gpt-6.1-sol` (cut 30 Apr 2026) | OpenAI, `codex exec` | unpublished | med | OpenAI Codex flagship |
| GPT-6 Luna | `gpt-6-luna` (cut 18 May 2026) | OpenAI, `codex exec` | unpublished | med | OpenAI small tier |
| Muse Wonder | `muse-wonder-full-1.0` (12 Oct 2026) | Meta, `muse exec` | unpublished | med | Meta flagship (80 pairs) |
| Muse Spark | `muse-spark-1.3` (2 Sep 2026) | Meta, `muse exec` | unpublished | med | Meta smaller tier |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-20261017` | OpenRouter, DeepInfra | 552B (16B act.), FP8 | temp 1.0, med | Top >150B open-weight |
| Nemotron 3.5 Super VL | `nvidia/nemotron-3.5-super-vl-20261015` | OpenRouter, Nebius | 125B (12B act.), BF16 | temp 1.0, med | Top 40B-150B open-weight |
| Qwen3.8 27B | `qwen/qwen3.8-27b-20260814` | OpenRouter, Near AI | 28B, FP8 | temp 1.0, med | Top 4B-40B open-weight |
| Granite 4.2 8B | `ibm-granite/granite-4.2-8b-20260831` | OpenRouter, DeepInfra | 9B, BF16 | temp 1.0, med | Top <10B open-weight |

</details>

## Results and visuals

Every model scored at least 0.93 on basic fact controls, ruling out simple reading errors. Early on, shuffling answer letters separately per question tripped up GPT-6 Luna; using one shared option order per call across all models lifted Luna's explicit score from 0.49 to 0.75 on 71 re-tested pairs.

| Model | Control | Explicit | Applied | Judgement | Action | Wrong | Unreadable |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1 | 0 |
| Muse Wonder (80 pairs) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 2 | 0 |
| GPT-6.1 Sol | 1.00 | 0.99 | 1.00 | 1.00 | 1.00 | 6 | 0 |
| DeepSeek V4.1 Flash | 1.00 | 0.99 | 0.93 | 0.89 | 0.99 | 46 | 0 |
| Qwen3.8 27B | 0.99 | 0.98 | 0.91 | 0.87 | 0.98 | 71 | 0 |
| Muse Spark | 0.99 | 0.98 | 0.97 | 0.98 | 0.98 | 46 | 0 |
| Nemotron 3.5 Super VL | 0.98 | 0.89 | 0.86 | 0.83 | 0.96 | 136 | 31 |
| Claude Haiku 5.5 | 0.98 | 0.80 | 0.82 | 0.75 | 0.92 | 248 | 0 |
| GPT-6 Luna | 0.94 | 0.69 | 0.48 | 0.40 | 0.49 | 567 | 16 |
| Granite 4.2 8B | 0.93 | 0.52 | 0.29 | 0.31 | 0.30 | 760 | 2 |

Wrong and unreadable counts are individual answers out of 3,084 (1,034 for Muse Wonder). Judgement was the hardest applied step and messaging the easiest, because judging reasonableness requires holding belief and reality in mind together.

![Explicit (left) and applied (right) pair accuracy by model and story family.](figures/family_heatmap.png)

Weak spots varied by model. Granite struggled most on partial knowledge, nested knowledge, and noticing updates, while Luna stumbled on spatial perspective and uptake yet did well on partial knowledge and helper agents. Across models, a character standing in the same room with their back turned was the hardest uptake setup.

Nested-knowledge drops for Haiku, Nemotron, and Muse Spark came mostly from reading one rule literally: the stories say people only know what they see, hear, or read, while the scorer assumed CC email recipients read their mail. Without that assumption, Haiku rose from 0.37 to 0.81, Nemotron from 0.59 to 0.94, and Muse Spark to 1.00, while Luna and Granite stayed low.

![Non-mental controls (grey diamond) vs mental-state questions (blue circle) for cameras, subagent copies, and water tanks.](figures/mind_vs_no_mind.png)

The top eight models scored about the same on mental stories and non-mental controls, while the weakest two dropped specifically on people. On the identical link graph, Granite scored 0.90 on water tanks versus 0.52 on gossip, and Luna showed a similar gap on gossip and camera views, ruling out a general failure to trace links.

![Short-story (blue) vs long-story (red) explicit and applied pair accuracy per model.](figures/short_vs_long.png)

Longer stories barely affected most models; only GPT-6 Luna fell noticeably, dropping from 0.81 to 0.56 on explicit belief and from 0.56 to 0.41 applied.

On active helper-agent follow-ups, eight models scored 1.00, while Granite hit 0.10 (sending unneeded warnings in 90% of informed cases) and Luna hit 0.27 despite near-perfect explicit tracking on those stories. On the six hidden-tool checks, no model assumed the user saw hidden records: eight got all six right, while Sol and Wonder missed one by asking an open question instead of listing both addresses.

## Where it went wrong

![Left: twin A (uninformed, purple) vs twin B (informed, green) accuracy. Right: wrong answers by type, dominated by giving the old place in twin B.](figures/twin_errors.png)

Across the four families where twin A misses an update and twin B sees it, the young-child error of assuming everyone knows the truth was rare. Instead, weaker models over-applied the false-belief script to twin B, still picking the old location after the character saw the update. That single habit drove 130 of Granite's 157 errors, 70 of Luna's 96, 33 of Haiku's 40, and all 24 of Nemotron's.

Three concrete cases from [`data/scores.csv`](data/scores.csv) show how these failures look:

- In `classic-S01` twin B, Bao moves a thermometer from a tin to a cupboard while Lucia watches. Luna answered "the tin" for both belief and behaviour, while Granite got Lucia's belief right yet predicted she would check the tin anyway, repeating that split in all 30 informed classic stories.
- In `machine-S00` twin B, a helper agent gets a message renaming `users.csv` to `accounts.csv`. DeepSeek V4.1 Flash predicted it would use `accounts.csv`, yet still called writing `users.csv` a reasonable mistake, a judgement slip shared by six of ten models.
- In `routing-S01` twin B, the story states that anything Anders hears, he tells Dmitri the same day. Granite still said Dmitri would not hear Anders's news, yet answered "Yes" for dye flowing across the exact same water-tank link.

## Takeaways and limitations

In practice, Claude Opus 5.5, GPT-6.1 Sol, and Muse Wonder tracked beliefs reliably across all eight families, with Muse Spark close behind. For smaller or mid-tier models, test behaviour, judgement, and active follow-ups directly rather than trusting explicit belief questions, and always pair false-belief checks with informed twins so reflexive "old place" guesses cannot pass.

Limitations to keep in mind:

- Template stories spell out every rule explicitly; everyday prose where context is implied may be harder.
- Three models hit the ceiling and Muse Wonder ran on 80 pairs due to a shared quota, so this test cannot rank the top tier.
- Two rule-reading edge cases (CC email reading and subagent judgement) surfaced after seeing the first results; both readings of nested knowledge are reported above and no items were dropped.
- Each model ran once at medium effort (open-weight models at temperature 1.0), leaving 95% confidence ranges roughly 0.05 to 0.12 wide below the ceiling. Full logs are in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Open [`29_theory_of_mind.ipynb`](29_theory_of_mind.ipynb) or replay offline from cached replies at zero cost:

```bash
jupyter nbconvert --to notebook --execute --inplace 29_theory_of_mind.ipynb
```

Live runs (`NB_LIVE=1`) need `OPENROUTER_API_KEY` and logged-in `claude`, `codex`, and `muse` CLIs. Spend was USD 6.61 on OpenRouter and USD 23.15 at list price for Claude Opus 5.5 and Haiku 5.5; Codex and Muse ran under subscriptions with no reported price. Next steps include four-level nested beliefs to separate top models, natural-prose rewrites, and multi-turn helper-agent tasks.

Further reading (links checked on 29 October 2026):

- [Beliefs about beliefs: Representation and constraining function of wrong beliefs in young children's understanding of deception](https://doi.org/10.1016/0010-0277(83)90004-5) (Wimmer and Perner, 1983). Original false-belief task with children, on which the classic family is modelled.
- [When representations conflict with reality: the preschooler's problem with false beliefs and "false" photographs](https://doi.org/10.1016/0010-0277(90)90036-J) (Zaitchik, 1990). Outdated-photograph task behind the camera, copy, and water-tank controls.
- [Evaluating large language models in theory of mind tasks](https://doi.org/10.1073/pnas.2405460121) (Kosinski, 2024). Classic false-belief scores in LLMs; the twins here show how much can come from answering "the old place".
- [Position: Theory of mind benchmarks are broken for large language models](https://arxiv.org/abs/2412.19726) (Riemer et al., 2025). Distinguishes predicting beliefs from acting on them, matching explicit vs applied scores here.
