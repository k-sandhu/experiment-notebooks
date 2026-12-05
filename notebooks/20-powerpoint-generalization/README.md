# 20. Slide generation across deck types and styles

A swimming club's treasurer has ten minutes at the next committee meeting. They need a few slides that say what the summer programme will cost, what has changed since last month and what the committee is being asked to approve. Nobody on the committee will open a spreadsheet. They will read the slides, ask two questions and vote.

AI models can now write slides like these. The useful result is a deck that a person can send without rebuilding it: the numbers are right, the text fits, the page that matters is easy to find, and the file can still be edited. A tidy deck that carries one old total can send a vote the wrong way. A deck with correct totals printed on top of each other costs someone an evening of repairs.

## One small example

This example is invented for illustration. The club's cost slide has three lines: pool hire 600, coaches 300 and insurance 100, for a total of 1,000. A model does not draw this page. It writes a description saying which words and numbers go where, and a program turns the description into a real slide. A person reading the finished slide checks that the three lines add up to the total.

Now add one complication. The pool raises its price to 750, so the total becomes 1,150. The old total might also appear in the opening summary, in a bar chart and in the sentence asking for approval, and all of them have to change together. A longer line such as "Total: 1,150 per season" may also stop fitting in the box that held the shorter one, so it wraps onto the text underneath.

A person would update the figures and then look at the page. The model's description does not show the finished page. It lists positions and sizes, and the wrapping happens only when the program draws the slide.

## Two kinds of help

One kind of help is a set of ready-made layout blocks, such as "a title band" or "three equal columns". The model names a block and supplies the words, and the program works out the positions. This could save fiddly arithmetic. It could also push every slide towards the same look, even when the club asked for something else.

The other kind of help is a second look. Before updating the figures, the model receives either its own written description of the old slides, or that description plus pictures of how those slides came out. With pictures, it has a chance to notice crowding, or a line drawn through a label.

## Why test several kinds of deck

A cost summary, a lesson for new staff and a report on a service outage ask for different things. A lesson should hold an answer back until the next page. An outage report should keep what was observed apart from what is only suspected. A preference measured on one kind of deck, or one visual style, may not carry over to another. So this experiment repeats the comparison across six kinds of deck and six requested styles, and asks other AI models to compare the finished slides without being told who made them.

## The question

When AI models write an eight-slide deck and then update it after the facts change, which model's decks do AI judges prefer, do ready-made layout blocks help, and does seeing pictures of the draft help? Do the answers hold across kinds of deck?

## Study summary

Three models (GPT 6.1 Sol, Claude Opus 5.5 and Muse Wonder) each worked on 12 invented briefs. Every model made four versions of each brief: with plain drawing tools only (called primitives) or with extra layout blocks (called helpers), and with a revision that saw only the written draft (text review) or also pictures of it (screenshot review). That gives 144 final decks. Three judge models compared matching decks two at a time, seeing only pictures, once in each order: 288 pairs and 1,728 judgment records.

The score is win credit: 1 for a win, 0.5 for a tie and 0 for a loss, averaged so that every brief counts once. A deck that wins half its comparisons and loses the other half scores 50%.

GPT 6.1 Sol received **73.5%** of the available credit against the other two models, Claude Opus 5.5 **52.1%** and Muse Wonder **24.4%**. GPT led in three of the four setups. With primitives and text review, Claude (60.8%) and GPT (58.7%) were too close to separate. Adding helpers received **41.4%**, so judges more often preferred the deck made without them. Adding screenshot review received **51.7%**, close to even: 56.5% when helpers were on offer and 47.0% with primitives only.

Seven of the 144 final decks could not be built: six had one slide with more objects than the fixed limit, and one model reply timed out. Those decks lose their comparisons in the main score. Separately, 5 of 1,572 judge calls returned an empty reply, all from the Muse judge, and are left missing. The overall model order is the same in all five ways of handling these cases. Two close results move. Using only pairs where both decks were built, GPT passes Claude with primitives and text review (64.0% against 60.8%), and screenshot review with primitives moves from 47.0% to 53.7%.

For the club treasurer, this supports trying GPT 6.1 Sol first, not assuming that layout blocks improve a deck, and checking the finished pages by eye. The main caveat is that the preferences come from AI judges on 12 designed briefs, with no human readers. The same judge changed its verdict in 28.6% of cases when two decks were shown in the opposite order.

![GPT 6.1 Sol receives the most win credit in three of the four setups; with primitives and text review GPT and Claude are within a few points, and Muse is lowest in every setup](figures/model_rankings.png)

Each point is one model's win credit against the other two in one setup, over 12 briefs (circles GPT, squares Claude, triangles Muse). Bars are intervals, explained under the method, and the dashed line marks 50%. Only the left group fails to separate GPT from Claude.

## Contents

[Task](#the-task-briefs-tools-and-revisions), [method](#how-the-comparison-works), [worked pair](#one-pair-from-draft-to-score), [results](#which-models-decks-are-preferred), [features](#what-helpers-and-screenshot-review-change), [failures](#failed-decks-and-empty-judge-replies), [judges](#how-much-the-judges-agree), [examples](#slide-examples), [errors](#error-analysis), [limitations](#limitations-and-practical-use), [reproduction](#spend-files-and-reproduction), [future work](#future-work-and-further-reading).

## The task: briefs, tools and revisions

A brief is a set of facts, a slide-by-slide outline of eight slides and a requested visual style. There are six families of deck: board decisions, research summaries, training lessons, product launches, incident reviews and community campaigns. Each family has two briefs with different numbers and audiences but the same section structure, so the two are related. Six styles rotate across the families, and each appears twice, on different content.

The briefs are synthetic and were written for the experiment on 2026-10-22. Python generated the numbers and calculated the changed values, so the right answer is known exactly. An open-weight model from a company outside the judging panel wrote the audience descriptions and style instructions. The recorded training cutoffs are 2026-04-30 for both GPT models and June 2026 for Claude. Muse's cutoff was not established, so its release date, 2026-10-12, stands in. Every brief postdates all of these. Sources are in [data/date_provenance.json](data/date_provenance.json).

Each brief has draft facts and final facts. In the stockroom lesson `02-training_lesson-0`, daily demand changes from 15 to 19 units and safety stock from 22 to 28. The reorder point (the stock level that triggers a new order) therefore moves from 97 to 123 units, and the worked inventory position from 92 to 118. A correct final deck uses the new values everywhere.

The model returns a scene, a structured text list of objects with positions, sizes, colours and words. A program turns it into an editable PowerPoint file and PowerPoint renders each slide to a picture. Nothing repairs a wrong number or moves overlapping text. A slide may submit at most 28 objects; a deck with a longer slide is rejected.

| Setup | Drawing tools | What the revision receives |
| --- | --- | --- |
| Primitives + text | Text boxes, rectangles, lines, native charts and tables | Draft scene and final facts |
| Primitives + screenshots | The same | The same, plus 8 pictures of the draft |
| Helpers + text | Primitives plus optional `header`, `kpi`, `flow` and `columns` blocks | Draft scene and final facts |
| Helpers + screenshots | The same | The same, plus 8 pictures of the draft |

`kpi` places a large number above its label, `flow` a row of connected steps, and `columns` two to four equal columns. A block expands into several shapes but counts as one object against the limit.

```mermaid
flowchart TD
    A["12 invented briefs<br/>6 deck families, 6 styles<br/>Python numbers + Qwen wording (11 authoring calls)"] --> B["Frozen before generation:<br/>facts, changed facts, 288 pairings"]
    B --> C["72 draft calls<br/>3 models x 2 toolsets x 12 briefs"]
    C --> D["PowerPoint builds each draft<br/>65 drafts rendered, 7 failed"]
    D --> E["144 revision calls<br/>text review or screenshot review"]
    E --> F["144 final eight-slide decks<br/>137 rendered, 7 failed delivery"]
    F --> G["288 pairs x 3 judges x 2 orders = 1,728 records<br/>1,567 judged, 156 delivery outcomes, 5 empty replies"]
    G --> H["Win credit per brief, then averaged<br/>model ranks, feature effects, sensitivity checks"]
```

Following one brief, the stockroom lesson is drafted six times (three models, two toolsets), and each draft is built and revised twice. Its 12 final decks enter 24 pairs, each judged by three models in two orders.

## The models

| Model | Pinned version | Provider and call route | Size and precision | Settings | Why included |
| --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol | `gpt-6.1-sol` requested; the CLI returns no dated slug | OpenAI, `codex exec` (codex-cli 0.160.1) | Not published | Medium effort, tools off, 600 s limit, 75,000-character output cap | Deck maker; led notebook 19's smaller comparison |
| Claude Opus 5.5 | `claude-opus-5-5`, returned in all 598 calls; no dated slug | Anthropic, `claude -p` (2.1.296, then 2.1.332) | Not published | Same effort and limits; \$3 cap per call; judge replies 14,000-character cap | Deck maker and judge |
| Muse Wonder | `muse-wonder-full-1.0` requested; the CLI returns no dated slug | Meta, `muse exec` (1.4.11, then 1.4.25) | Not published | Medium effort, tools off, 600 s limit, same output caps | Deck maker and judge |
| GPT 6 Astra | `gpt-6-astra` requested; the CLI returns no dated slug | OpenAI, `codex exec` (codex-cli 0.160.1) | Not published | Medium effort, tools off, 14,000-character cap | Judge only; a different OpenAI model from the OpenAI deck maker |
| [Qwen3.5-397B-A17B](https://huggingface.co/Qwen/Qwen3.5-397B-A17B) | `qwen/qwen3.5-397b-a17b-20260216` | OpenRouter (served by StreamLake, Parasail, Venice and AtlasCloud) | 397B total, 17B active parameters; serving precision not recorded | Temperature 0.3, 12,000-token limit, JSON reply, reasoning off | Open-weight author of audience and style wording, outside the judging panel |

A CLI is a model company's command-line program. A requested model name can start pointing to a new version, so the results describe the systems on the collection dates. The later CLI versions apply to 33 revisions and all pair judgments.

## How the comparison works

There are three kinds of pair. A model pair holds the brief and setup fixed and changes the model (144 pairs). A helper pair holds the brief, model and review mode fixed and changes the toolset (72 pairs). A screenshot pair compares the two revisions of one draft (72 pairs). Screenshot pairs share a draft; helper pairs compare two separately written drafts, so they carry more chance variation.

Each judge receives three pictures of the final facts and requirements, then eight slide pictures of deck A and eight of deck B. It sees no model names, scene text or other judges' replies. It returns A, B or tie, its reasons, a choice on six separate dimensions and a list of unmet requirements out of 14. The same judge is then asked again, in a fresh session, with the decks swapped. Before judging, all six image-reading controls passed: each judge, in both orders, picked the legible one of two test images and read a code from it.

```mermaid
flowchart TD
    T["One brief, one toolset"] --> D["Producer draft call<br/>GPT 6.1 Sol via codex exec, Claude Opus 5.5 via claude -p,<br/>or Muse Wonder via muse exec: returns scene JSON"]
    D --> R["Wait: build in PowerPoint and render 8 pictures, or record the error"]
    R --> A["Same producer, same CLI: text revision<br/>input: draft scene + new facts; returns scene JSON"]
    R --> B["Same producer, same CLI: screenshot revision<br/>input: draft scene + new facts + 8 pictures; returns scene JSON"]
    A --> F["Wait: build both final decks; look up the frozen pair"]
    B --> F
    F -->|"a deck failed"| X["No judge call<br/>built deck wins; two failures tie"]
    F -->|"both built"| J1["GPT 6 Astra via codex exec<br/>A, B or tie, reasons, unmet requirements"]
    F -->|"both built"| J2["Claude Opus 5.5 via claude -p<br/>same reply format"]
    F -->|"both built"| J3["Muse Wonder via muse exec<br/>same reply format"]
    J1 --> O["Each judge is asked again in a fresh session with the two decks swapped"]
    J2 --> O
    J3 --> O
```

The three judge calls are independent of one another. If a draft failed to build, both revisions receive the compiler's error message and no pictures. There are no retries chosen after looking at outcomes.

Credit is averaged in a fixed sequence: the two orders within a judge, then the judges within a pair, then the pairs within a brief, and finally the 12 briefs. This stops a brief counting more because it produced more records. The intervals resample whole briefs, two with replacement within each family, 10,000 times, and show the middle 95% of the resulting means. With two related briefs per family, they describe variation within this designed set and are probably narrower than the variation across new topics or repeated drafts.

## One pair from draft to score

Pair `27a946247a74c457` is GPT's stockroom lesson with primitives, comparing its text revision (`f5ad7ae07a301dcd`) with its screenshot revision (`a460aac8636143fc`). Both came from draft `877159928a513ec9`. It was picked because its votes mix wins and ties, which shows how the score is built.

The producer prompt opens "Return ONE JSON object, no markdown, executable code or explanation" and defines the objects and limit. The judging prompt begins "Judge two complete presentations head to head using ONLY the attached images" and asks for five equally weighted qualities: design, legibility, visual communication, coherence and correct requirements.

![Three rows showing slides 5 and 8 of the draft, the text revision and the screenshot revision; the screenshot revision puts solid boxes behind the two branch labels on slide 5 so connector lines no longer cross them](figures/worked_example.png)

Read down a column; the top row is the draft with the old facts. On slide 5, the draft and the text revision run connector lines through the two branch labels. The screenshot revision put solid boxes behind the labels, and also moved the page number to mid-footer, a small new flaw. On slide 8, the text revision wraps "WAIT Above 123 units" onto three lines.

One raw reply, from the Muse judge with the text revision shown first, reads in part: "The decisive difference is the process diagram: in A slide 5 the horizontal connector strikes through 'At or below the trigger (≤)' and 'Above the trigger (>)' [...] while B slide 5 masks the connector behind those labels." It chose B, the screenshot revision.

| Judge | Text deck shown first | Screenshot deck shown first | Judge average for screenshots |
| --- | --- | --- | --- |
| Claude Opus 5.5 | screenshot revision (1) | screenshot revision (1) | 1.00 |
| GPT 6 Astra | tie (0.5) | tie (0.5) | 0.50 |
| Muse Wonder | screenshot revision (1) | tie (0.5) | 0.75 |

The pair's credit for screenshot review is the average of the three judge values, (1.00 + 0.50 + 0.75) / 3 = **75%**. All six replies mention the slide 5 labels. The 75% is a preference between two decks that both carry the right numbers. It does not say that one deck is 75% correct.

## Which model's decks are preferred

| Producer | Primitives + text | Primitives + screenshots | Helpers + text | Helpers + screenshots | All four setups (interval) |
| --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol | 58.7 | 76.4 | 78.5 | 80.6 | **73.5** (69.0 to 78.0) |
| Claude Opus 5.5 | 60.8 | 43.1 | 56.9 | 47.6 | 52.1 (45.2 to 58.9) |
| Muse Wonder | 30.6 | 30.6 | 14.6 | 21.9 | 24.4 (18.2 to 30.6) |

Values are win credit in percent against the other two producers. The opening figure shows these with intervals. GPT's brief-matched lead over Claude is 33.3 points with primitives and screenshot review, 21.5 with helpers and text review and 33.0 with helpers and screenshot review, and each of those intervals stays above zero. With primitives and text review the gap is -2.1 points (-17.4 to 13.2). GPT was ahead on 5 briefs, level on 1 and behind on 6.

| Direct matchup (credit to the first) | Primitives + text | Primitives + screenshots | Helpers + text | Helpers + screenshots | All setups |
| --- | --- | --- | --- | --- | --- |
| GPT against Claude | 50.0 | 70.8 | 66.0 | 70.8 | 64.4 |
| GPT against Muse | 67.4 | 81.9 | 91.0 | 90.3 | 82.6 |
| Claude against Muse | 71.5 | 56.9 | 79.9 | 66.0 | 68.6 |

GPT takes about two thirds of the credit from Claude overall, so Claude is still preferred in a sizeable minority of comparisons. With primitives and text review they split exactly evenly. GPT has the highest pooled credit on 9 of the 12 briefs and Claude on the other 3. Muse does not sit at a floor: it takes between 9% and 43% from the others depending on the setup.

[Notebook 19](../19-powerpoint-harness/README.md) ran the same four setups on two related financial briefs. It found GPT first, Claude second and Muse third in all four, with GPT between 81.2% and 95.8% and Muse between 0% and 2.1%. Here the same full order appears in three of four setups, GPT's margins are smaller and Muse wins far more often. The briefs, styles and outputs all differ, so the change cannot be assigned to one cause. The two studies are not pooled.

## What helpers and screenshot review change

Here one part is added while the rest is held fixed, and the credit belongs to the deck with the added part. A value under 50% favours leaving it out.

| Added feature | All pairs: credit (interval) | Briefs above / at / below 50% | Notebook 19, pooled |
| --- | --- | --- | --- |
| Helpers, with text review | 40.0 (35.4 to 44.7) | 3 / 0 / 9 | |
| Helpers, with screenshot review | 42.8 (39.6 to 46.1) | 4 / 0 / 8 | |
| Helpers, pooled | **41.4** (38.2 to 44.7) | | 38.2 |
| Screenshot review, with helpers | 56.5 (53.5 to 59.5) | 9 / 1 / 2 | |
| Screenshot review, primitives only | 47.0 (42.4 to 51.6) | 6 / 0 / 6 | |
| Screenshot review, pooled | **51.7** (50.0 to 53.5) | | 61.1 |

![Four feature comparisons with intervals: both helper contrasts are below 50 percent, screenshot review with helpers is above, and screenshot review with primitives sits below in the main score and above when only rendered pairs are used](figures/harness_effects.png)

Filled circles are the main result over all pairs; open diamonds use only pairs where both decks built. The horizontal axis is credit for the deck with the added feature, and the dashed line is even.

Helpers lose under both review modes, with both intervals below 50%. By dimension, judges gave helper decks the least credit on design (30.9%) and requested style (35.9%), and nearer even on legibility (47.1%) and requirements (46.4%).

How the models used the blocks changes how to read that:

| Producer | Helper-condition decks with any block | `header` calls | `kpi` | `flow` | `columns` | Helper credit: text / screenshots |
| --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol | 0 of 24 | 0 | 0 | 0 | 0 | 55.6 / 45.8 |
| Claude Opus 5.5 | 22 of 24 | 120 | 120 | 12 | 18 | 36.8 / 50.7 |
| Muse Wonder | 20 of 24 | 108 | 142 | 28 | 39 | 27.8 / 31.9 |

GPT never used a block. Its two toolsets differ only in the wording of the instructions and in chance, and its helper contrasts land 4 to 6 points either side of 50%. That gives a rough idea of how far two sets of drafts can drift without any block being used. Claude and Muse used the blocks heavily, and most of the loss comes from their rows. The experiment compares offering the blocks. It does not show which block caused a loss.

Screenshot review is close to even overall. It does best with helpers on offer, and the difference between the helper and primitive rows is 9.5 points (3.0 to 16.0). By dimension, screenshot revisions gain most on legibility (61.1%) and design (55.4%) and are even on requirements (51.0%) and coherence (49.7%), which fits what pictures can reveal. Models differ: with primitives, GPT's screenshot revisions receive 61.1%, Muse's 47.2% and Claude's 32.6%. Part of Claude's low value is three screenshot revisions that exceeded the object limit.

## Failed decks and empty judge replies

Two different things went wrong. A failed deck is a format failure by a deck maker: the reply could not be turned into slides. An empty judge reply says nothing about any deck.

Of the 1,728 records, 1,567 are valid judged replies, 156 are delivery outcomes decided by rule (52 for each judge) and 5 are empty replies from the Muse judge.

GPT built 47 of its 48 final decks and Muse 47 of 48 (one object-limit failure and one timeout). Claude built 43 of 48, with five object-limit failures.

These 7 failures touch 26 pairs. Five analyses show how much the handling matters:

1. Primary: all 288 pairs. A failed deck loses to a built deck, two failures tie, and an empty reply stays missing. No vote is invented. In the 5 affected pairs, the Muse judge's value comes from the one order that returned.
2. No missing reply: drops those 5 pairs, leaving 283.
3. Two judges: GPT 6 Astra and Claude only, whose 1,152 records are complete.
4. Rendered only: drops the 26 pairs with a failed deck, leaving 262. This is the score on decks that could be read.
5. Other vendor: removes any judge from the same company as a deck maker in the pair.

| Quantity (win credit, %) | Primary | No missing reply | Two judges | Rendered only | Other vendor |
| --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol, all setups | 73.5 | 73.9 | 77.5 | 73.5 | 71.9 |
| Claude Opus 5.5, all setups | 52.1 | 51.8 | 53.3 | 58.0 | 53.6 |
| Muse Wonder, all setups | 24.4 | 24.3 | 19.3 | 19.5 | 24.5 |
| GPT, primitives + text | 58.7 | 59.0 | 62.5 | 64.0 | 59.4 |
| Claude, primitives + text | 60.8 | 59.7 | 65.6 | 60.8 | 61.5 |
| GPT, primitives + screenshots | 76.4 | 76.4 | 82.3 | 69.3 | 71.9 |
| Claude, primitives + screenshots | 43.1 | 43.1 | 41.7 | 54.6 | 47.9 |
| Add helpers, pooled | 41.4 | 40.5 | 41.7 | 38.6 | 43.1 |
| Add helpers, text review | 40.0 | 38.9 | 39.2 | 38.9 | 42.0 |
| Add helpers, screenshot review | 42.8 | 42.2 | 44.1 | 38.0 | 44.1 |
| Add screenshots, pooled | 51.7 | 51.8 | 53.5 | 55.8 | 51.2 |
| Add screenshots, with helpers | 56.5 | 56.5 | 58.0 | 57.5 | 55.2 |
| Add screenshots, primitives only | 47.0 | 46.5 | 49.0 | 53.7 | 47.2 |

![Dot chart of nine quantities under five analyses; the model order and both helper contrasts keep their side of 50 percent, while the primitives-and-text leader and the screenshot-with-primitives contrast move](figures/sensitivity.png)

Each row is one quantity and each marker one analysis. Black circles are primary, crosses drop the empty replies, squares use two judges, diamonds use rendered pairs and triangles other-vendor judges. Markers in one row that straddle the dashed line are results that depend on the choice.

The overall order, GPT then Claude then Muse, holds in all five analyses, and so does the order within three setups. The exception is primitives with text review, where Claude leads in four analyses and GPT in the rendered-only one. GPT's value there rests on 11 briefs, because its one failed deck removes all of one brief's pairs in that setup. Some other rendered-only cells also cover fewer than 12 briefs (9 for Claude with primitives and screenshots).

No helper contrast rises above 50% in any analysis, and screenshot review with helpers stays above it in all five. Screenshot review with primitives changes side: 47.0% in the main score and 53.7% (47.9 to 59.7) on rendered pairs. Its apparent harm in the main score comes largely from delivery failures, since Claude's primitive screenshot revisions built 9 times out of 12. At the single-model level, three contrasts cross 50%. The largest move is Claude's helper effect with screenshot review, from 50.7% to 39.8% on rendered pairs.

Dropping the 5 pairs with an empty reply moves no pooled feature value by more than 1.2 points and no model-by-setup value by more than 1.4. Single-model feature cells, which rest on fewer pairs, move by up to 4.2.

Collection also happened in two sessions six weeks apart, and 33 final revisions came from the second. Restricting feature pairs to decks from the same session gives 36.7% and 37.7% for helpers, 52.4% (48.3 to 56.6) for screenshot review with helpers on 21 pairs, and 43.2% for screenshot review with primitives on 26 pairs. The helper result holds. The small screenshot advantage is the least stable result in the study.

## Deck types and styles

![Two heat maps by deck family: GPT has the highest model credit in five of six families, and the helper credit is below 50 percent in every family except board decisions](figures/family_results.png)

The upper map gives each model's credit against the other two, by family, pooled over setups. The lower map gives the credit for adding each feature. Every cell prints its value and darker means higher. Each family has only two briefs, so a row is a lead to check, not a verdict on that kind of deck.

| Family | GPT | Claude | Muse | Add helpers | Add screenshots |
| --- | --- | --- | --- | --- | --- |
| Board decision | 77.1 | 63.5 | 9.4 | 57.6 | 51.4 |
| Community campaign | 82.3 | 36.5 | 31.2 | 42.4 | 50.0 |
| Incident review | 82.3 | 42.2 | 25.5 | 41.7 | 50.0 |
| Product launch | 77.1 | 50.5 | 22.4 | 38.2 | 45.1 |
| Research brief | 61.5 | 57.8 | 30.7 | 35.4 | 53.5 |
| Training lesson | 60.9 | 62.0 | 27.1 | 33.3 | 60.4 |

GPT leads in five of six families, with the widest margins over Claude on community campaigns and incident reviews. On training lessons Claude is slightly ahead, and on research briefs the two are close. Muse is lowest in every family. Helpers fall below 50% in five families; board decisions are the exception. Screenshot review is highest on training lessons and lowest on product launches.

Leaving out one family at a time keeps the setup leader in 22 of 24 checks. Both changes are in primitives with text review, where dropping community campaigns or training lessons puts GPT ahead.

Grouped by requested style, GPT leads in five of six, with Claude narrowly ahead on the dense academic monochrome style (61.5% against 60.9%), and helpers stay below 50% in all six (34.0% to 47.9%). The same content never appears in two styles, so these groups cannot show that a style caused a difference. The full style table is in the notebook.

## How much the judges agree

![Left, all three judges give GPT the most credit and each gives its own company's model more than the other judges do; right, each judge picks the second deck shown more often than the first](figures/judge_reliability.png)

The left panel shows each judge's credit for each maker; the right, how often it chose the first deck shown (light), the second (hatched) or a tie (dotted).

| Judge | GPT maker | Claude maker | Muse maker | Verdict changed on swap | Winner flipped outright | Second deck's share of non-ties |
| --- | --- | --- | --- | --- | --- | --- |
| GPT 6 Astra | 84.9 | 43.5 | 21.6 | 59 of 262 | 1 | 62.2% |
| Claude Opus 5.5 | 70.1 | 63.0 | 16.9 | 87 of 262 | 25 | 62.0% |
| Muse Wonder | 65.6 | 49.7 | 34.6 | 77 of 257 | 18 | 61.6% |

All three judges rank the makers GPT, Claude, Muse. Each also gives its own company's maker more credit than either other judge does: Claude's decks get 63.0% from the Claude judge against 43.5% and 49.7% elsewhere, and Muse's get 34.6% from the Muse judge against 21.6% and 16.9%. The other-vendor analysis above removes that overlap and leaves the order unchanged.

Order matters a good deal. Verdicts changed in 223 of 781 swapped checks (28.6%), mostly between a win and a tie, and the winner flipped outright in 44 (5.6%). Among non-ties, the second deck won 619 of 1,000. Asking in both orders and averaging stops this favouring either deck, and it is why a single missing order is worth checking. Ties make up 36.2% of valid replies; GPT 6 Astra ties most often (286 of 524).

Two judges land on the same side of a rendered pair (first deck ahead, even, or second ahead) in 56.9% to 67.9% of cases, and all three agree on 124 of 262. Two judges chose opposite decks in both orders in 9 pairs. These numbers measure consistency. There are no human ratings to say which judge is right.

## Slide examples

Six panels were fixed before any judgment existed: the first brief in each family, one content slide, and the three makers in rotation. Each shows one maker's four versions of the same slide. Read across a row for screenshot review and down a column for helpers. The credit listed is for the whole eight-slide deck, so it can turn on slides not shown.

| Panel (brief, maker, slide) | Helpers: with screenshots / with text | Screenshots: with helpers / with primitives |
| --- | --- | --- |
| Board decision, GPT, 1 | 42 / 58 | 50 / 67 |
| Research brief, Claude, 3 | 25 / 33 | 67 / 67 |
| Training lesson, Muse, 7 | 8 / 0 | 100 / 50 |
| Product launch, GPT, 4 | 25 / 17 | 50 / 67 |
| Incident review, Claude, 5 | 58 / 50 | 50 / 50 |
| Community campaign, Muse, 4 | 0 / 17 | 58 / 67 |

### A typical success: seeing the draft tidies a slide

![Four versions of GPT's board decision slide; all show the same four correct figures, and the primitive text revision leaves the single word gate on its own line](figures/example_00.png)

All four versions of `00-board_decision-0` state the right decision and figures: invest \$499k, save \$162k a year, pay back in 3.1 years, and a three-year net of -\$13k. This is the ordinary case in the study: the content is right and the decks differ in finish. The primitive text revision (`58924a17d784ee8c`) leaves the word "gate." alone on a second line, and the screenshot revision (`a2cd7014c1cf1121`) does not. Over the whole deck, screenshot review received 67% with primitives (pair `d84a083032d0532c`) and 50% with helpers.

![Four versions of Claude's research results slide; the primitive text revision draws two groups as a line chart and the other three use columns](figures/example_01.png)

On the research slide `01-research_brief-0`, the primitive text revision (`3dc1362a954d9aee`) joins two separate groups with a line, which suggests a trend that does not exist. The other three versions use columns. The requested dark style allows tables or line charts, so a line is not a clear rule violation. Screenshot review received 67% under both toolsets, and helpers 25% and 33%.

![Four versions of a Muse training slide with the practice answer and three traps; helper versions use three tall plain columns](figures/example_02.png)

In the Muse lesson, the helper versions (bottom row) leave large empty areas under three columns. They received only 8% and 0% against the primitive versions. The first judge reply on file for this maker and brief describes loop lines crossing text and colliding number-line labels on other helper slides. The two helper revisions look identical on this slide, yet the screenshot one received 100% against the text one, so the difference lies elsewhere in the deck.

![Four versions of GPT's price comparison table; the two review modes look the same within each toolset](figures/example_03.png)

GPT used no blocks anywhere, so the two rows of this panel are simply two separately written drafts and their revisions. They differ in a table row and header shade. The helper-condition decks received only 25% and 17% against their twins, a reminder that one brief can swing widely through redraw differences.

![Four versions of Claude's evidence slide; helper versions add a third box listing the causal load test as not yet done](figures/example_04.png)

On `04-incident_review-0`, all versions keep observation and hypothesis apart, and helper versions add a "not yet done" box. All four contrasts are near even (50% to 58%).

![Four versions of a Muse campaign budget slide; every version shows the four amounts and the 3,160 total](figures/example_05.png)

The Muse campaign budget adds up to $3,160 in all four versions. Both helper contrasts are low (0% and 17%) although this slide is readable in each.

Across the six panels, 10 of the 12 helper contrasts are at or below 50%, in line with the 41.4% over all 72 helper pairs. The totals, not these panels, are the evidence.

## Error analysis

The first three cases were chosen after reading the results: a unanimous verdict, a split and a defect no revision fixed.

### A visible mistake that every vote caught

![GPT and Muse roadmap and risk slides; the Muse week numbers stop short of the bars and its risk axis numbers are squeezed into part of the grid](figures/success_board.png)

Pair `dba6fc09a256303a` compares GPT (`a2cd7014c1cf1121`) with Muse (`d93760d75152d85a`) on the first board decision, primitives and screenshot review. The brief says a supplier delay has likelihood 4 and impact 3, and a training gap likelihood 2 and impact 4. Both slides state these in text. GPT's plot puts the points where the scores say. On the Muse plot, the axis numbers 1 to 5 are squeezed into part of the grid, so the squares do not line up with them. The Muse week ruler on slide 6 also stops well short of the bars it should measure. All six votes went to GPT. The Claude judge wrote that "the plotted points do not read as (2,4) and (4,3)". A board member reading only the Muse chart would misplace both risks.

This brief is an extreme: Muse received no credit on it, against 24.4% across all briefs.

### A split between judges

![GPT and Claude incident slides 3 and 8; Claude's timeline callouts show a 27 minute span next to a 26 minute span labelled the longest phase](figures/disagreement_incident.png)

Pair `cfde73f3549f344b` compares GPT (`213fa173ac81d9be`) with Claude (`677b8bea4d814f17`) on the second incident review, primitives and text review. Claude's timeline adds callouts with the time between events. One calls the 26-minute return to baseline the "longest phase", while another shows 27 minutes from alert to the start of rollback. The 27-minute span has another event inside it, so the label can be defended, but the slide does not say that.

| Judge | What it did | Credit for GPT |
| --- | --- | --- |
| Muse Wonder | Chose GPT in both orders; counted the "longest phase" label as an error | 100% |
| Claude Opus 5.5 | Chose Claude in both orders for richer visuals and a looser layout that fits the requested style | 0% |
| GPT 6 Astra | Chose Claude in one order and GPT in the other, where it raised the 26 against 27 point | 50% |

The pair ends at exactly 50%. The disagreement is partly about whether a statement is wrong and partly about what to weigh: GPT's plain, consistent pages against Claude's extra graphics. Averaging three judges and two orders turns this into a tie, which is a fair summary of the panel and hides the argument.

### Text printed over text, with no picture to show it

![Both revisions of Claude's helper lesson print the words Reorder point equals 123 units over the caption below it](figures/error_overlap.png)

Claude's helper draft of the first stockroom lesson exceeded the object limit and never built, so both revisions received an error and no pictures. In both final decks (`b01c60d6025f72ce` and `4ce7b821f300f28c`), "Reorder point = 123 units" wraps and prints over "This is the trigger, not an order quantity." The box and type size are the same as in the failed draft. Every judge report on both decks lists requirement 11, readable text, as unmet. The deck labelled "screenshots" saw no screenshot; its label records which branch it was assigned to. The 7 failed drafts affect 14 revisions in this way.

Reported requirement failures are rare overall. Judges listed on average 0.6% of the 14 requirements as unmet for GPT decks, 1.2% for Claude and 3.1% for Muse. Only three deck-requirement combinations were reported in more than 90% of judge reports: the two above and a style requirement on one Claude research deck (`9185b13a703cfabd`). So the rankings mainly reflect preferences on layout, legibility and style among decks that mostly satisfy the listed requirements. These reports are not a verified fact check.

### Format failures: one slide too full

![Six bar charts of objects per slide for the six rejected decks; in each exactly one slide rises above the limit of 28, by one to three objects](figures/delivery_failure.png)

Each small chart is one rejected deck; the dashed line is the limit and the dark bar the slide that broke it.

| Artifact | Brief | Maker and setup | Over-limit slide |
| --- | --- | --- | --- |
| `016d06497541b54f` | `00-board_decision-1` | Claude, helpers + screenshots | slide 6, 29 objects |
| `1ab614c571e0038b` | `00-board_decision-1` | Claude, primitives + screenshots | slide 8, 31 |
| `b00ad55896de59eb` | `02-training_lesson-1` | GPT, primitives + text | slide 5, 29 |
| `2665db9a945039c1` | `04-incident_review-1` | Claude, primitives + screenshots | slide 3, 29 |
| `66b8539e4e862fb4` | `05-community_campaign-0` | Claude, helpers + text | slide 5, 31 |
| `60cac3c8c502188f` | `05-community_campaign-0` | Claude, primitives + screenshots | slide 5, 30 |
| `cd5abfd3fb8098cf` | `00-board_decision-1` | Muse, primitives + screenshots | timeout after 813 s, no scene |

These six replies broke the format, not necessarily the task. Slide 8 of `1ab614c571e0038b` was submitted with its title "Supplier delay is the larger exposure (score 12 vs 8)", both axes numbered 1 to 5, both risks at their stated coordinates and the correct products 4 × 3 = 12 and 2 × 4 = 8. It was never drawn, so nobody judged whether it looked right. Counting it as a lost comparison measures whether a usable file came out.

Claude accounts for 5 of the 7 failures, and its busiest slides carried the most objects of the three makers. All final failures came from revisions of drafts that had built: 5 of 65 screenshot revisions and 2 of 65 text revisions. All 14 revisions of failed drafts built after receiving the error. An explicit error may help a model stay within the limit, but with 7 drafts this is only a possibility. Restricting screenshot contrasts to drafts that built (65 of 72 pairs) gives 59.8% with helpers and 47.9% with primitives.

### Empty judge replies

| Pair | Brief | Contrast | Seconds | Credit to first-listed deck in the order that returned |
| --- | --- | --- | --- | --- |
| `b07820359ade6c48` | `01-research_brief-0` | GPT against Claude | 36.9 | 0 |
| `8e291d83ab4c8419` | `04-incident_review-1` | Claude against Muse | 40.3 | 0 |
| `a9df5c4b6bd63318` | `01-research_brief-1` | Claude helpers | 8.5 | 0 |
| `100d05e1854fe381` | `05-community_campaign-0` | GPT screenshots | 13.5 | 0.5 |
| `54d3c8b051801686` | `04-incident_review-0` | Claude helpers | 13.5 | 0.5 |

All five came from the Muse judge in the swapped order. The program reported success and returned no text, so there is nothing to parse or repair. Given the preference for the second deck, a pair resting on one order could lean either way, which is why the analysis that drops these pairs matters. Its effect on pooled values is at most 1.2 points. The other Muse judge replies, 519 of them, parsed without repair.

## Limitations and practical use

The judges are models. No person rated a deck, and a judge's preference is not an audience's understanding. The judges preferred the second deck shown about 62% of the time among non-ties and gave some extra credit to their own company's maker.

The three-judge panel is not complete. The design, frozen before generation, said that missing judge records would prevent a claim of a complete study, and 5 of 1,572 Muse replies are missing. The two-judge analysis, which is complete, gives the same overall order. The way missing replies are averaged, the two analyses that drop them, the same-session check and the three examples in the error analysis were decided after collection.

The test set is small and designed. There are 12 briefs, two related ones per family, and one draft per model, toolset and brief, with no repeated generations. The briefs fix the slide order. The decks contain no images, logos or animation. Styles are not crossed with content.

The scene format shapes the results. A helper block counts as one object against the limit although it expands into several, which gives the helper toolset more room.

Collection ran on 2026-10-22 and again on 2026-12-04 to 05. All drafts and 111 revisions come from the first session; 33 revisions and every pair judgment come from the second, with newer Claude and Muse CLI versions. Providers may have updated the requested model names in between. Facts, prompts, pairings and the main scoring rules were frozen before any deck was generated. The run history, including quota interruptions and the retried calls, is in [data/PROTOCOL.md](data/PROTOCOL.md).

Judges and file checks cannot confirm that every chart value is right or that a file edits well.

For editable, data-led decks made through a scene interface like this one, the evidence supports starting with GPT 6.1 Sol, leaving the layout blocks off unless a test on your own briefs shows a gain, and checking object limits and text collisions automatically before anyone reads the deck. Screenshot review is worth keeping where it is cheap, but this study shows only a small and unsteady gain. Whether people share these preferences needs a human study.

## Spend, files and reproduction

![Median seconds per call for drafts, revisions and pair judgments; Muse takes about twice as long as the other two judges on a pair](figures/call_times.png)

Bars are median seconds per call: solid for OpenAI (GPT 6.1 Sol making decks, GPT 6 Astra judging), hatched for Claude, dotted for Muse. A draft takes 151, 127 and 114 seconds respectively, a revision 131, 78 and 126, and a pair judgment 21, 19 and 41. Times vary with provider load and are only a planning guide.

Claude's CLI reports a list-price equivalent of **\$193.71**: \$0.06 for controls, \$25.86 for generation and \$167.79 for judging, which reads 19 pictures per call. This is not a subscription invoice. Fixture authoring through OpenRouter cost \$0.0893. The GPT and Muse CLIs report no dollar figures, so the total cost is unknown. Of the 1,794 evaluation calls kept in the cache, 6 ended in an error: the timeout and the five empty replies. Quota refusals that were later retried are kept in two archive files outside that count.

To replay the analysis without model calls, install `requirements.txt` and run from this folder:

```powershell
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 20_powerpoint_generalization.ipynb
```

It checks that the saved evidence is unchanged and rebuilds every table and figure, without PowerPoint or keys. A fresh collection is a new study: it needs Windows, PowerPoint, the three signed-in CLIs and an OpenRouter key, and `harness.py` requires `--live`. Use a separate copy.

The [notebook](20_powerpoint_generalization.ipynb) holds the full analysis. In `data/`, [protocol.json](data/protocol.json) is the frozen design, [cache.jsonl](data/cache.jsonl) every evaluation request and raw reply, [runs.json](data/runs.json) the final decks, [paired_judgments.json](data/paired_judgments.json) all 1,728 records, [sensitivity.csv](data/sensitivity.csv) every quantity under the five analyses, [examples.json](data/examples.json) the panel pair IDs and quoted reasons, and [PROTOCOL.md](data/PROTOCOL.md) the run history, versions, hashes and spend.

## Future work and further reading

Links checked on 2026-12-05.

### Future work

- Rerun the revisions with the 28-object limit raised to 40, or counted after helper expansion, keeping prompts and judges. Six of seven failed decks exceeded the limit on one slide by 1 to 3 objects, and Claude's credit with primitives and screenshots moves from 43.1% to 54.6% when failed pairs are set aside.
- Generate at least five drafts per model, brief and toolset. GPT used no helper block, yet its helper contrasts were 55.6% and 45.8%, so repeated drafts are needed to separate a toolset effect from redraw variation.
- Have people rate at least 60 pairs, including the 9 where judges chose opposite decks in both orders. Measure agreement with each judge, given the 62% preference for the second deck and each judge's extra credit to its own company.
- Replace the fixed blocks with ones that accept style, alignment and density settings, and compare them with the current ones. Helper decks received 30.9% on design and 35.9% on requested style.
- Add an automatic overlap and wrapping check on the rendered file, return its findings to a second revision, and measure repaired defects and cost per extra pass. Both revisions of one failed lesson draft shipped text printed over text.

### Further reading

- [DECKBench](https://arxiv.org/abs/2602.13318) (Jang et al., 2026). Treats slide generation and later editing as separate abilities, like draft and revision here.
- [PPTAgent](https://arxiv.org/abs/2501.03936) (Zheng et al., 2025). Builds decks by editing reference slides, an alternative to writing every position from scratch.
- [AutoPresent](https://arxiv.org/abs/2501.00912) (Ge et al., 2025). Studies slide generation through programs, including helper functions and self-refinement.
- [Large Language Models are not Fair Evaluators](https://arxiv.org/abs/2305.17926) (Wang et al., 2023). Shows that answer order can change a model judge's verdict.
- [Judging the Judges](https://arxiv.org/abs/2406.07791) (Shi et al., 2024). Measures how position bias varies by judge and task.
- [Working with charts](https://python-pptx.readthedocs.io/en/latest/user/charts.html) (python-pptx maintainers, 2026). Explains the native chart objects that keep a deck's data editable.
