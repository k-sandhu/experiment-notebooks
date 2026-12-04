# Which model, and which tools, make a better slide deck?

Imagine a project team comparing three network upgrades called Lean, Balanced, and Resilient. Before leadership votes, the team needs an eight-slide deck covering its recommendation, financial trade-offs, timeline, risks, and funding ask. Every number must stay consistent across slides, text must fit inside its boxes, and each risk must sit in the right square on the chart.

Suppose the first draft recommends Balanced: \$350k invested, \$130k saved a year, a 2.7-year payback, and \$40k net gain over three years. Then leadership switches to Resilient, raising the investment to \$440k and yearly savings to \$155k while adding a new risk called R5. Updating the deck means carrying those new figures across every recommendation slide without altering the three-option table. A single old number left on slide 8 or a risk dot drawn one square off can quietly mislead a vote.

When a language model builds slides, it does not draw on a screen. It writes a structured text description of positions, fonts, tables, and charts that a program turns into PowerPoint, so the model never sees how lines wrap until rendering.

This study tests two additions to that setup. Ready-made layout helpers offer pre-built blocks for titles, key numbers, step rows, and columns, compared against basic tools like plain boxes, tables, and charts. Screenshot review shows the model images of its rendered draft before editing, compared against text-only review. Three other language models act as blind judges, grading final slide images against the task facts and 24 yes-or-no checks.

## The question and headline results

When an AI model drafts an eight-slide decision deck and updates it after a plan change, which of three models makes slides judges prefer, and do layout helpers or screenshot review help?

Three deck makers built 24 decks across four tool setups and two tasks. Three judges rated every deck alone and compared 48 matched pairs in both viewing orders, yielding 72 individual scores and 288 paired votes. Paired results use win credit, where a win scores 1, a tie scores 0.5, and a loss scores 0, so 50% is even.

- GPT-6.1 Sol led all four setups, earning 81.2% to 95.8% win credit. It beat Muse in every vote and beat Claude 34 to 10 (with 4 ties), mostly because Claude left the yearly saving off slide 8 on Cedar.
- Muse Wonder Full hit a floor with 0 wins and 2 ties in 96 votes, so this test cannot rank how far behind it fell. Most of its risk charts swapped axes and misaligned labels.
- Screenshot review beat text review overall at 61.1% across 12 pairs, helping most with basic tools, while layout helpers lost at 38.2% and clashed with screenshots. Individual scores barely shifted (+1.6 and −1.1 points out of 100), and neither feature cleared the adoption bar.
- Format failures did not distort the ranking: all 24 decks rendered cleanly, zero paired votes failed to parse, and only 1 of 72 individual scores needed a minor repair.

In practice, start with GPT-6.1 Sol using basic tools and screenshot review, then check slide 8 and any coordinate chart by eye. The main caveat is that this test covers only two tasks sharing one outline, with one deck per setup, and two judge checks were absent from the deck makers' briefs.

![Four heat maps, one per setup, of head-to-head win credit for each row model against each column model; GPT's row is blue in every panel and Muse's row is red](figures/full_models.png)

## How the test worked

The two tasks are fresh synthetic briefs created on 2026-10-21, after all four models were trained: Aster (`pilot-00`, shipments) and Cedar (`pilot-01`, sensor readings). Both follow the same eight-slide outline with similar budgets. Each model drafts a deck for Balanced, then applies five linked changes switching to Resilient, updating the financials and schedule, and adding risk R5.

An earlier four-slide pilot hit a fact ceiling, passing all 864 checks, and exposed a title-helper text collision that was fixed before expanding to eight slides.

Every deck ran in an empty folder with model tools turned off via [harness.py](harness.py), and PowerPoint rendered every slide. After passing six image-reading checks, the three judges scored five 0-to-5 aspects (design, legibility, visual communication, coherence, and requirements, scaled to 100), marked 24 checks, and compared 48 pairs in both orders. Because Claude and Muse judged their own decks, an other-vendor check repeats comparisons using only votes from uninvolved companies.

```mermaid
flowchart LR
    A["2 briefs (Aster, Cedar)"] --> B["12 drafts (3 models x 2 tools)"]
    B --> R["96 draft images"]
    B --> T["12 text revisions"]
    R --> V["12 screenshot revisions"]
    T --> F["24 final decks"]
    V --> F
    F --> S["72 scores, 1,728 checks"]
    F --> H["288 head-to-head votes"]
```

### Worked example: from brief to score

On Aster with basic tools, GPT-6.1 Sol wrote draft `9fb3815fe53d4f18`, then revised it with screenshots into `3ac382cc672b488c` in 98 seconds under the title "Choose Resilient: uptime now outranks price." Its text-only twin (`180b0686bfd85db8`) let "more saving." spill past slide 3's right box, whereas screenshot review kept both boxes clean. Judges scored `3ac382cc672b488c` at 88.0 out of 100 with all 24 checks met; head to head, it swept its text twin, GPT's helper version, and Muse across all six votes each, and earned 75% win credit against Claude's matching deck (`e481d71c6ece0a7d`).

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and CLI | Size / precision | Settings | Role and why included |
|---|---|---|---|---|---|
| GPT-6.1 Sol | Requested `gpt-6.1-sol`; none returned | OpenAI, `codex exec` (0.160.1) | Not published | Medium effort; tools off; empty folder; 75k-char cap; 600 s timeout | Deck maker; cutoff 2026-04-30 |
| Claude Opus 5.5 | `claude-opus-5-5` (178 calls; no date) | Anthropic, `claude -p` (2.1.296) | Not published | As above; \$3 cap/call | Deck maker and judge; cutoff June 2026 |
| Muse Wonder Full | Requested `muse-wonder-full-1.0`; none returned | Meta, `muse exec` (1.4.11-R6667.1) | Not published | As above | Deck maker and judge; released 2026-10-12 |
| GPT-6 Astra | Requested `gpt-6-astra`; none returned | OpenAI, `codex exec` (0.160.1) | Not published | As above | Judge only (data do not record why a different OpenAI model judged) |

</details>

## Results and visuals

### Model comparison

Each setup column gives head-to-head win credit across both tasks, with mean individual score out of 100 in parentheses.

| Deck maker | Basic + text | Basic + screenshots | Helpers + text | Helpers + screenshots | Mean score | Avg time |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol | 83.3% (86.7) | 89.6% (88.0) | 95.8% (88.7) | 81.2% (86.7) | 87.5 | 232 s |
| Claude Opus 5.5 | 66.7% (86.0) | 60.4% (86.7) | 52.1% (84.0) | 66.7% (86.0) | 85.7 | 305 s |
| Muse Wonder Full | 0.0% (74.7) | 0.0% (79.3) | 2.1% (73.3) | 2.1% (76.0) | 75.8 | 162 s |

GPT-6.1 Sol finished first in every setup, and restricting to votes from uninvolved companies kept the same order (82.8% for GPT, 65.6% for Claude, and 1.6% for Muse). Muse trailed mainly on visual communication, averaging 3.1 out of 5 compared with 4.0 or higher for the other two models.

Between GPT and Claude, the two tasks split sharply. On Aster, the two were close in both scores and votes (56.3% for GPT); on Cedar, GPT dominated at 93.8% overall and 100% under the other-vendor check. Against Claude by criterion, GPT led design and legibility at 80% and 84%, while Claude led visual communication at 82%.

### Tool effects and judge consistency

Each row holds model and task fixed across six pairs and changes one tool.

| Change | Held fixed | Win credit | Pairs (W/T/L) | Other-vendor | Score delta |
|---|---|---:|---:|---:|---:|
| Add screenshot review | Basic tools | 69.4% | 4 / 1 / 1 | 68.8% | +2.2 |
| Add screenshot review | Layout helpers | 52.8% | 3 / 1 / 2 | 50.0% | +0.9 |
| Add layout helpers | Text review | 48.6% | 2 / 1 / 3 | 54.2% | −0.4 |
| Add layout helpers | Screenshot review | 27.8% | 1 / 0 / 5 | 27.1% | −1.8 |

![Four panels of dots, one per tool comparison; each dot is one model on one task, placed at the win credit for the added tool, with a dashed line at 50%](figures/full_factors.png)

Each dot shows one model on one task against the 50% line, with teal for Aster and orange for Cedar. Screenshot review helped most with basic tools, winning four of six pairs, while combining helpers with screenshots backfired in five of six pairs.

Claude and Muse leaned heavily on helper blocks, averaging 19.5 per deck compared with 8.25 for GPT. Neither addition cleared the adoption bar, and screenshot review drew slightly more unmet requirement marks than text review (28 vs. 24 out of 864 checks).

![Heat map of win credit for the added tool on each of the five judged aspects, one row per tool comparison](figures/full_dimensions.png)

Legibility drove the tool split. Screenshot review lifted legibility win credit to 73.6% with basic tools and 65.3% with helpers, while adding helpers pulled legibility down to 27.8% alongside screenshots. Coherence stayed near 50% throughout.

Individual scores and direct votes agreed on 37 of 40 non-tied pairs, and self-preference did not explain the leaderboard: Muse scored itself higher alone yet never picked itself head to head, and Claude rated GPT above Claude. Even so, judges showed noise, flipping picks on 32 of 144 order swaps and calling 51 ties.

## Where it went wrong

![Bar chart of requirement checks marked unmet, by requirement number: 12 marks on requirement 3, 27 on requirement 20 and 13 on requirement 21, none elsewhere](figures/harder_requirements.png)

Only 52 of 1,728 checks failed, and every recalculated financial slide passed. Every failure fell on just three checklist items: repeating the investment and yearly saving on slides 1 and 8, drawing the risk chart axes and risks R1 to R4 accurately, and placing added risk R5 with its mitigation.

### Missing yearly saving on slide 8

On Cedar, all four Claude decks (such as `5781b5b3676fea1c`) showed the \$440k ask on slide 8 without repeating the \$155k yearly saving, while GPT's decks (`47680068f2692550`) showed both. That single gap caused all 12 requirement-3 marks and came up in 23 of 24 Cedar votes against Claude, since screenshot review could not add a figure the brief never requested there.

### Swapped axes and bunched labels on the risk chart

Muse's lowest-scoring deck (`2cc2fcb8f8547e7d`, 70.7 out of 100 on Aster) shows why it trailed visually. Below, its table lists every risk accurately, yet the grid places likelihood on the vertical axis and bunches labels 1 through 5 into the upper half. All eight Muse decks failed requirement 20 and seven failed requirement 21; two GPT Cedar helper decks (`be985f7f5749eb4a`, `71d7446101a259d8`) also lost marks on axis orientation alone.

![Slide 7 of Muse's Aster deck with layout helpers and text review: a 5 by 5 risk grid with likelihood on the vertical axis, axis numbers 1 to 5 bunched in the upper half beside the grid, and a table of the five risks with correct values](figures/harder_error.png)

### When screenshot review added an overflow

Visual review did not prevent every text slip. On Aster with helpers, GPT's text-only revision (`499a039c76dbef27`) tied Claude's `e481d71c6ece0a7d` for the top score at 89.3 out of 100, whereas its screenshot twin (`beba013335974f93`) added a note about Lean that pushed "week 10 gate." outside the right box. That slip dropped GPT's Aster screenshot win credit from 100% with basic tools to 16.7% with helpers.

## Takeaways and limitations

What the evidence supports:

- Start with GPT-6.1 Sol using basic tools and screenshot review; its basic-tools decks passed all 288 checks, and screenshot review won four of six pairs with basic tools.
- Consider Claude Opus 5.5 when prompts list every required figure explicitly, as it nearly matched GPT on Aster and led on visual communication.
- Leave this layout-helper bundle off by default, pass the exact review checklist to the model, and check slide 8 and coordinate charts by eye.

Limitations:

- Only two tasks sharing one outline and one deck per setup were tested, so the protocol excluded confidence intervals and significance tests.
- Two items on the judges' card (slide-8 yearly saving and horizontal likelihood axis) were missing from deck makers' briefs yet caused all 52 unmet marks.
- Individual scoring and the adoption rule were fixed beforehand, while the 48 paired comparisons were added afterward without regenerating any deck ([data/PROTOCOL.md](data/PROTOCOL.md)).
- All judges were language models (two also made decks, with 32 order flips in 144 checks and GPT-assisted templates), features were tested as fixed JSON bundles, and model CLIs did not record dated snapshots.

## Reproducing and further reading

See [19_powerpoint_harness.ipynb](19_powerpoint_harness.ipynb) for the full analysis and hash checks. Replay offline from `data/` without API calls or PowerPoint:

```bash
python -m pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace 19_powerpoint_harness.ipynb
```

Live runs need Windows, PowerPoint, and signed-in `codex`, `claude`, and `muse` CLIs via [harness.py](harness.py). Across 535 call attempts, including one full-disk retry, recorded Claude list-price spend totalled \$48.65, while the 357 GPT and Muse calls report no cost.

Future work should pass all 24 requirements upfront, expand to at least 12 varied deck types with repeats, isolate individual helpers, and compare review steps at equal cost.

Further reading (links checked 2026-10-28):

- [DECKBench: Benchmarking Multi-Agent Frameworks for Academic Slide Generation and Editing](https://arxiv.org/abs/2602.13318) (Jang et al., 2026). Tests slide generation followed by multi-turn edits, the create-then-change design used here.
- [PPTAgent: Generating and Evaluating Presentations Beyond Text-to-Slides](https://arxiv.org/abs/2501.03936) (Zheng et al., 2025). Scores content, design and coherence separately, as the five judged aspects here do.
- [PresentBench: A Fine-Grained Rubric-Based Benchmark for Slide Generation](https://presentbench.github.io/) (Chen et al., 2026). Checks each deck against a written list of yes-or-no requirements, like the 24 checks here.
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). Documents position and self-preference in model judges, the reasons for both orders and the other-vendor check.
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651) (Madaan et al., 2023). The draft, review and revise pattern that screenshot review is one instance of.
