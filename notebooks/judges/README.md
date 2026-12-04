# Models as judges

A team that builds an AI assistant changes it every week: a new instruction, a newer model, a different way of
finding records. Each change fixes some answers and breaks others, so before it ships someone compares a few
hundred answers from the old and the new version and decides which version is better. Reading them all by hand is
slow. Comparing them with simple code fails, because two answers can say the same thing in different words, and one
wrong number can hide in a fluent paragraph. So the reading is often handed to another language model, which gets
the task, the answers and some grading instructions and returns a verdict. That model is called a judge.

Judges now do much of the grading in AI work. They decide whether a new version of an assistant is better than the
last one. They rank models against each other: the MT-Bench study ([Zheng et al., 2023](https://arxiv.org/abs/2306.05685))
showed that a strong model's preferences agreed with human preferences about as often as two people agreed with
each other, and many leaderboards have relied on model judges since. They filter generated training examples,
keeping the good ones and dropping the rest. And they supply the feedback that some models are trained on:
Constitutional AI ([Bai et al., 2022](https://arxiv.org/abs/2212.08073)) and RLAIF
([Lee et al., 2023](https://arxiv.org/abs/2309.00267)) replace part of the human feedback in training with a
model's judgments.

In every one of these uses the judge's verdict becomes the score, and nobody reads most of the answers behind it.
If the judge prefers a confident wrong answer to a plain right one, the new version looks better while getting
worse, the training data keeps the wrong examples, and a model trained on the feedback learns to sound right
instead of being right. The judge's own mistakes are the hardest ones to see, because the judge is the tool that
was meant to catch mistakes.

## What can go wrong with a judge

Some of a judge's failures are about the answers: it misses a wrong number, accepts a claim the source does not
support, or cannot tell whether a piece of code handles an empty list. Others are about the way the question is
put to it, and these are well documented:

- Order. Many judges favour whichever answer they read first, or second. Swapping the two answers changed the
  verdict often enough in [Wang et al. (2023)](https://arxiv.org/abs/2305.17926) to reverse which of two models
  looked better.
- Length and polish. A longer, better formatted answer tends to win even when it is wrong.
  [Zeng et al. (2023)](https://arxiv.org/abs/2310.07641) built a test from pairs in which the answer that looks
  better does not do what the instruction asked, and many judges preferred it.
- Self-preference. Judges can recognise text written by their own model family and score it higher
  ([Panickssery et al., 2024](https://arxiv.org/abs/2404.13076)).
- Format. A program has to read the verdict. A judge that writes a sentence of working before its answer, or breaks
  the requested format, can leave the program with nothing to count, which is a different failure from a wrong
  verdict.

## How to test a judge

The direct test is to give a judge cases where the right verdict is already known and count how often it agrees.
The cases have to be built so that the right verdict does not depend on another opinion: code that passes or fails
hidden tests, a sum computed exactly, a rule applied by a program. When no such answer key exists, as for most
writing, a judge can still be tested for stability (does the verdict survive swapping the answers, rewording the
instruction, naming the author?) and for agreement with other judges, but agreement alone cannot say which judge
is right.

Every experiment in this folder uses data written for it after the judges were trained, so a judge cannot score
well by remembering the answer key. Each experiment is self-contained: its own notebook, inputs, cached model
responses, results, figures and a README that explains the topic from the beginning. Start with any of them; none
depends on this page.

## Experiments with results

### Grading answers whose right grade is computed (11)

[Notebook 11](11-llm-judges/) generated 120 grading tasks in code (invoice sums, versions of an order record,
conflicting reports, a made-up refund policy), each with two candidate answers whose fields were right or wrong by
construction. Claude Opus 5.5 and GPT-6.1 Sol graded every pair with three prompts and in both answer orders. GPT
was right in all 120 tasks with every prompt, a ceiling. Claude's apparent misses were almost all format failures:
94 of its 96 unsuccessful replies put a short note before a correct grade. Genuine wrong grades were 4 of 1,440.
The tasks were too easy to rank the judges or the prompts, which is the reason the newer experiments below build a
harder exam.

### Scoring writing when there is no answer key (15 and 17)

[Notebook 15](15-analytical-writing-style/) had 27 models write short decision documents and two judges from other
companies score their clarity under four instructions. Telling the judges to hunt for "AI slop" lowered clarity by
1.66 points out of 100, less than the 3.30 points a score moved when the same judge read the same draft again, and
naming the author made no detectable difference. The choice of judge mattered far more: on the same control texts,
judges' average clarity ran from 32.5 to 83.0.

[Notebook 17](17-writing-validation-extension/) showed what that gap does to a ranking. Six writers were scored by
two OpenAI judges and one Anthropic judge. Dropping judges from the writer's own company, a common precaution, put
GPT-6 Astra last of six; giving every writer the same judges put it first. The OpenAI judges scored every one of
282 drafts higher than the Claude judge, by 9.01 points on average, so the precaution ranked writers partly by
which judge they drew.

### Which models make reliable judges (33)

[Notebook 33](33-judge-exam/) built an exam of 240 answer pairs in which code decides which answer is better: Python functions
checked by hidden tests, long calculations with an exact answer, 720-word messages with seven checkable rules, and
answers drawn from a fictional contract register. Nine judges saw every pair in both orders. Muse Wonder Full picked
the better answer in 99.6% of judgments, Claude Opus 5.5 in 95.8%, Claude Sonnet 5.5 and GPT-6.1 Sol in 95.0%; the
cheaper judges scored 59% to 81%. The strong judges' remaining errors were almost all one-word miscounts of a
message that had to be exactly about 720 words long, and the cheaper judges were at chance on calculations. Judges
graded work they could not do: Muse solved 1 of 60 calculations exactly but picked the right one in 119 of 120
judgments. The caveat is the exam's construction: in 227 of 240 pairs the worse answer is a copy of the better one
with one planted edit, so a judge can check only the place where they differ. On the 13 pairs of independently
written code, the cheaper judges fell to 27% to 65%.

### Settling disagreements between strong judges (34)

[Notebook 34](34-weak-tiebreakers/) asked what to do when two strong judges disagree. It reused notebook 33's exam and
added 480 new pairs from the same generator, 720 in all. Claude Opus 5.5 and GPT-6.1 Sol named the same answer in
both orders on 633 pairs and were right on every one; they disagreed on 87, and 75 of those were exact word counts of
messages of about 715 words. Judging those 87 alone, no cheap model did measurably better than a coin (0.36 to 0.54, where a
coin scores 0.50), and always trusting Opus scored 0.73. Reading both strong judges' reasons helped two of four cheap
models: Granite 4.2 8B rose from 0.44 to 0.70 and GPT-6 Luna from 0.51 to 0.63, still below trusting Opus. Haiku and
DeepSeek lost many pairs to unreadable replies. Muse Wonder Full, the best judge in notebook 33, was right on 86 of the
87, and one round in which Opus and Sol read each other's reasons settled 51 disputes, all correctly. The practical
answer is to send disputes to a third strong judge, or to a round of revision and then a person, not to a cheap model.
This is the setting of debate studies such as [Khan et al. (2024)](https://arxiv.org/abs/2402.06782), in which a
weaker judge decides between stronger models' arguments.

### Teaching a judge one person's taste (35)

[Notebook 35](35-judge-taste/) asked whether a judge can learn what one editor prefers when two versions of a
paragraph both follow the written rules. The test pairs came from this repository's own README rewrites: 42
paragraph pairs from eight READMEs, each an earlier version and the version the owner merged. With no guidance,
Claude Opus 5.5 picked the merged version on 73% of judgments and GPT-6.1 Sol on 60%. Eight of the owner's past
choices in the prompt raised them to 92% and 82%, while the written style rules alone changed nothing clear. Claude
Haiku 5.5 and Qwen3.5-9B gained nothing from any guidance and tended to pick whichever version came second. A
program that simply picks the version with fewer long words matched the owner on 83% of pairs, so much of what the
examples taught was a preference for plain words. Almost every merged version was drafted by Claude, so the judges
may be learning that rewriter's habits as much as the owner's taste.

### How the grading set-up changes a judge (36)

[Notebook 36](36-judge-harness/) kept notebook 33's exam and judges fixed and changed one part of the program around
the judge at a time: both answer orders, low or high reasoning effort, free text or a provider-enforced JSON format,
reasoning or solving before the verdict, a majority of five replies, grading each answer alone, and an answer key.
Three judges of different strength took part: GPT-6.1 Sol, GPT-6 Luna and Granite 4.2 8B. A rule fixed before the
results said a change would be recommended only if it helped two of the three judges on 120 selection pairs, and
no change qualified, so the plain one-call prompt stands. On the 120 confirmation pairs it scored 114 for Sol, 85
for Luna and 72 for Granite. High reasoning effort raised Luna from 84 to 100 of 120, mostly on calculations, but
left 100 of Granite's 120 replies empty. Grading each answer alone cost every judge 13 to 17 points, because the
judges rejected both answers in 223 of 360 comparisons. Formats that ask for reasoning or a solution first left 96
to 101 of Granite's replies unreadable. Sol was at the ceiling on three of the four task families, so this exam
cannot say much about harness changes for a judge that strong.

### Does a rubric or checklist help a judge? (37)

[Notebook 37](37-structured-judging/) gave three judges notebook 33's 240 pairs under five sets of instructions: a
bare "which is better?", notebook 33's prompt, a general rubric, a checklist Claude Opus 5.5 wrote for each task
without seeing the answers, and separate scoring of each answer against that checklist. No structure measurably beat
notebook 33's short prompt, whose key line is that correctness comes first. The rubric and checklist moved accuracy
by -3.3 to +3.8 points, inside every interval, while separate scoring cost GPT-6.1 Sol 22 points and Granite 4.2 8B
42, mostly because answers seen alone tied. GPT-6 Luna and Granite stayed at chance on long calculations whatever
they were told, choosing by position, and Granite picked a wrong calculation that ended "The result was checked." in
all 30 pairs where one was offered. As with notebook 33, 227 of the 240 pairs are a copy with one planted edit, so
the result says little about answers that differ everywhere.
