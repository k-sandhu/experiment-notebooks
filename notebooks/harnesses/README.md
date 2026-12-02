# Harness experiments

A model revising a slide deck can work from the instructions and its own draft, or it can also see
a picture of the slides as they actually look. The picture gives it a chance to catch a title that
overlaps a chart. Showing the picture adds another step and gives the model more material to read.

The **harness** is the software around the model that provides those inputs and tools. It can also
run a check on a draft, decide when to ask for a revision, or pass messages between agents. These
experiments ask which choices help on a particular task, what extra work they add, and what errors
still get through.

| Experiment | What the harness changes | What happened |
|---|---|---|
| [07. Subagent handoffs](../07-subagent-handoff-harness/) | A trip planner can wait for each helper in turn or keep working while the helpers search. | On one trip, all seven recorded runs gave the correct answer for their assigned task. Waiting in turn took 120 seconds, working alongside three helpers took 57 seconds, and one agent alone took 82 seconds. |
| [12. Tax workpaper review](12-tax-research-harnesses/) | A model can draft once, review its own draft, get feedback from a checker, or choose when to use the checker through an agent framework. | On 12 fictional companies, Qwen already got all 12 workpapers right in one call. Gemma's profit was wrong in all 96 of its workpapers, and the checker did not recompute profit. The test gave the review steps little room to improve either model. |
| [19. PowerPoint layout and review](19-powerpoint-harness/) | A model can use ready-made layout blocks or basic drawing tools, and can revise from text alone or with screenshots. | Across 24 decks for two briefs, judges gave screenshot review 61% win credit and layout helpers 38%, with half credit for ties. Neither change met the study's adoption rule. |

The studies show why it matters what the extra step can see or check. A screenshot can reveal a
layout problem, while a checker that only checks whether the owners' shares add up to the reported
profit can pass a workpaper whose profit was calculated incorrectly. Giving work to helpers introduces
a different trade-off: it can save time when the planner keeps working, even as it adds model calls.
