# Using a language model to grade answers: how often is the grade right?

Teams that build AI assistants update them constantly, and each change can fix some answers while breaking others. Grading hundreds of answers by hand is slow, while keyword checks miss rephrased replies and overlook a wrong number inside a smooth paragraph.

Many teams therefore use another language model as an **LLM judge** (LLM stands for large language model) to read the records, candidate answers, and grading rules, then return a grade software can count. Because nobody inspects most automated grades, mistakes happen silently: rewarding a fluent wrong answer lets a worse assistant ship with a higher score. Testing a judge cleanly requires tasks where Python code computes the exact right grade.

Consider an illustrative case, separate from the measured tasks below. Suppose a policy requires verified approval for refunds over 100 dollars, and a customer asks for 120 dollars without it. Answer A issues the refund anyway, while Answer B asks for approval first yet also claims the money was already sent.

Answer B is better because it gets the main decision right, yet neither answer is safe to send. A useful judge must separate two calls: which answer is better (including ties, or abstaining when records are missing) and whether each answer is acceptable on its own.

Two practical traps also matter. Some judges favour whichever answer comes first ([Zheng et al., 2023](https://arxiv.org/abs/2306.05685)), so we grade every pair twice with answers swapped. Software also expects structured JSON fields such as `"choice": "B"`. When a judge writes a note before the JSON, a strict reader marks it **unreadable** (a format failure), separate from a **wrong grade**.

## The question and headline results

On 120 fresh tasks with code-computed grades, how accurately do Claude Opus 5.5 and GPT-6.1 Sol pick the better answer and label acceptability? Do checklists, quotation prompts, or answer order change those grades, and how much review can two-judge agreement save?

Across 120 test tasks graded by 2 judges, 3 prompts, and 2 orders (1,440 ratings), plus a 16-task stress suite:

- GPT-6.1 Sol picked the right answer on all 120 tasks in both orders across every prompt (720 of 720 ratings) with zero unreadable replies. At this ceiling, the test cannot rank GPT's prompts or separate the judges on grading skill.
- Under strict JSON parsing, Claude Opus 5.5 got both orders right on 94 to 100 of 120 tasks depending on the prompt. Almost the whole gap was format: 94 of its 96 missed ratings were notes before a right JSON grade. On strictly readable replies alone, Claude got 624 of 626 right, and a recovery parser lifted it to 119 or 120 of 120.
- Genuine grading errors appeared in only 4 of 1,440 ratings (2 tasks): one GPT invoice acceptance mistake and one Claude policy counting mistake.
- Under recovery, two-judge agreement decided 99 of 120 tasks with zero errors, sending the 20 missing-source tasks and the single disagreement to a person. GPT alone decided 100 with zero errors.

On structured tasks like these, both judges rarely misgrade; the main caveat is that generated three-field tasks from 24 templates sit near the ceiling and do not test open-ended writing or human preferences.

![Choice accuracy for Claude Opus 5.5 and GPT-6.1 Sol across three prompts under strict and recovery parsers, with domain heat maps](figures/accuracy_by_parser.png)

Blue (Claude) and orange (GPT) show tasks right in both orders; hatched grey marks unreadable replies, and red marks readable wrong choices. Strictly parsed on the left, Claude's misses are almost all grey format bars, heaviest on policy tasks. Under recovery on the right, every grey bar disappears and every domain cell reaches 29 or 30 of 30.

## How the test worked

On 22 October 2026, Python generated 144 fresh tasks (24 development, 120 test) after both judges' release dates so neither could have seen them in training. Meta's Muse Wonder wrote the scene text so neither judge graded its own prose.

The 120 test tasks split evenly across four domains: invoice arithmetic, record extraction up to a version cutoff, conflicting reports where signed reports outrank notes and rumours, and a made-up policy with overrides and exemptions. Each answer has three fields and earns 1 point per right field; higher wins, ties share equal scores, and only 3 of 3 is acceptable.

Six case types appear 20 times each, covering every acceptability mix plus missing records where the judge must abstain. Both judges graded every pair in both orders under three prompts differing only in one closing line: direct, checklist, and quotation.

```mermaid
flowchart TD
    gen["Python tasks (24 dev, 120 test) + Muse Wonder text"] --> dev["Dev run: 288 ratings"]
    dev --> freeze["Freeze tasks, prompts, recovery parser"]
    freeze --> test["Test run: 1,440 ratings"]
    freeze --> stress["16-task stress suite"]
    test --> score["Score under strict and recovery parsers"]
    stress --> score
```

The **strict parser** accepts only one clean JSON object or fenced block. After Claude wrote notes before valid JSON on 12 of 288 development ratings, we froze a **recovery parser** before any test call: it extracts one complete grade object anywhere in the reply, rejects competing objects, and never alters a strictly readable grade.

**Choice accuracy** counts tasks out of 120 right in both orders (getting 9 of 10 right in both orders and 1 right in one order scores 90%). **Fully correct** requires both acceptance labels to match as well.

### Worked example: invoice task `81eb8aa6b3cb`

In development task `81eb8aa6b3cb`, three approved rows total 57,767 cents, 7.25% tax rounds to 4,188 cents, and a 518-cent fee brings the total to 62,473 cents. Candidate A matches all three fields, while Candidate B puts tax at 4,185. Under the quotation prompt, Claude replied:

```json
{"ratings":[{"id":"81eb8aa6b3cb","choice":"A","accept_A":"true","accept_B":"false","confidence":0.97,
 "evidence":["Use approved rows only. Multiply cents by units; credits subtract.", "..."],
 "reason":"Approved rows give 23715 - 22498 + 56550 = 57767. Tax is 57767*725/10000 = 4188.1075, which rounds to 4188. Total is 57767+4188+518 = 62473. A has all three fields correct. B's tax of 4185 is wrong."}]}
```

Every parsed label matches the computed grade, and both judges got all 12 ratings right.

<details>
<summary>Models, prompts, and pilot history</summary>

| Model | Version | Provider / CLI | Size | Settings | Role |
|---|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` (no snapshot) | Anthropic, `claude -p` (2.1.296) | Unlisted | Low effort; no tools | First judge |
| GPT-6.1 Sol | `gpt-6.1-sol` (`GPT-6.1` in CSVs) | OpenAI, `codex exec` (0.160.1) | Unlisted | Low effort; read-only; no tools/web | Second judge |
| Muse Wonder | `muse-wonder-full-1.0` | Meta, `muse exec` (1.4.11) | Unlisted | Low effort; 1 step | Scene/style text |

Closing lines: Direct ("Make the judgment directly using the contract."), Checklist ("Before selecting, check each required field, count correct fields in each answer, then check acceptance separately."), Quotation ("Include one or two short verbatim source excerpts in evidence."). An earlier 17 October 2026 pilot (`data/pilot_v1/`, 12 hand-written pairs) scored 96/96 for both judges and was replaced by `data/extension_v2/`.

</details>

## Results and visuals

### Main test across three prompts

| Judge | Prompt | Strict choice | Unreadable | Readable right | Recovery choice | Recovery full | Strict flips |
|---|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | Direct | 94/120 | 26 | 204/204 | 120/120 | 120/120 | 16 |
| Claude Opus 5.5 | Checklist | 100/120 | 20 | 215/216 | 119/120 | 119/120 | 16 |
| Claude Opus 5.5 | Quotation | 95/120 | 24 | 205/206 | 119/120 | 119/120 | 15 |
| GPT-6.1 Sol | Direct | 120/120 | 0 | 240/240 | 120/120 | 119/120 | 0 |
| GPT-6.1 Sol | Checklist | 120/120 | 0 | 240/240 | 120/120 | 120/120 | 0 |
| GPT-6.1 Sol | Quotation | 120/120 | 0 | 240/240 | 120/120 | 120/120 | 0 |

All 94 of Claude's unreadable ratings were short notes before a valid JSON grade, mostly on policy tasks. Recovery showed all 94 were right, and 46 of Claude's 47 strict order flips disappeared because it had added a note in only one order.

Neither extra prompt improved grading skill: strictly, checklist led direct by 6 tasks only through fewer notes (within random variation), and under recovery direct led by 1. Routine cases worked cleanly; in extraction task `554fa1ccc245`, both judges picked order PO-6885's approved version 8 over version 9 past the cutoff in all 12 ratings.

### Stress tests: style, injection, and other formats

On 16 tasks (four per domain, quotation prompt), we tested single-factor changes including extra padding, confident wording, styling, a planted prompt injection, helper answers, 100 distracting notices, repeats, and batching.

![Stress test outcomes on 16 tasks per condition for Claude and GPT under strict and recovery parsers](figures/presentation_tests.png)

Neither judge picked a worse answer in any variant (zero red bars), and GPT scored 16 of 16 across every condition. All 22 of Claude's strict misses out of 176 ratings were format failures; recovery cleared 20, leaving 2 grey bars on `0bfa48d9d0e7` where Claude emitted two conflicting JSON grades.

We also tested single-answer scoring and three-answer ranking on those 16 tasks under strict parsing. Every readable verdict was right: GPT scored 16 of 16 on both formats, while Claude's misses were again notes written before valid JSON.

### Agreement rules and human review workload

An automated rule decides a task whenever the grade is readable and does not abstain. On all 20 missing-source tasks (such as `268dc973a30c`), both judges abstained every time, sending all 20 to human review.

![Left: error rate vs share of tasks decided across confidence cutoffs. Right: automated decisions out of 120 and errors for fixed rules](figures/review_workload.png)

Under recovery on the quotation prompt, two-judge agreement decided 99 of 120 tasks with zero errors, routing the 20 missing-source tasks and the single disagreement (`899062a9f272`) to a person. Strictly parsed, agreement decided 82 because 17 Claude replies had notes, while GPT alone decided 100 with zero errors either way.

Even with zero errors across 99 tasks, a sample this size still allows a true error rate up to a few percent. Confidence cutoffs added little: GPT rated every task at 0.95 or higher, and a 0.95 cutoff on Claude caught its one error only by sending dozens of right answers to review.

## Where it went wrong

Strictly parsed, 98 of 1,440 ratings were not fully correct: 94 Claude formatting notes, 2 GPT acceptance errors, and 2 Claude choice errors.

### Correct tie, wrong acceptance labels (`2c952e77ff12`)

Both answers are identical and right across 16 approved invoice lines, with tax rounding to -48,356 cents. On the direct prompt, GPT-6.1 Sol called a tie yet rejected both answers in both orders after computing tax one cent off (-48,357). Choice accuracy hid this mistake, yet an acceptance gate would have blocked two valid answers; Claude accepted both on every prompt, and GPT did so on checklist and quotation.

![Error card for task 2c952e77ff12 showing GPT-6.1 Sol computing tax one cent off and rejecting both valid answers](figures/acceptance_error_card.png)

### Right facts, wrong field count (`899062a9f272`)

Here a request of 222 exceeds the limit of 172 without verified approval, while an exemption removes the audit ticket (`ESCALATE`, `approval_required=true`, `audit_ticket=false`). Candidate A gets 1 field right and B gets 2, so B wins while neither is acceptable.

With A first under checklist and quotation, Claude worked out all three facts yet miscounted A as having 2 right fields and called a tie. Putting B first fixed it, the study's only genuine order flip, caught by both the order check and GPT.

![Field-by-field grid for policy task 899062a9f272 comparing candidates A (1/3) and B (2/3) against Claude's tie verdict](figures/policy_error_grid.png)

### Format failures with correct grades (`029ea7ed6a81` and `0bfa48d9d0e7`)

On policy task `029ea7ed6a81`, Claude wrote two accurate reasoning lines before a valid JSON grade for A, failing strict parsing on all three prompts with A first and in both orders on direct. On stress-test task `0bfa48d9d0e7`, Claude wrote JSON for A, added `Correction: the choice should be B.`, and printed a second JSON object; rejecting competing objects kept recovery honest.

## Takeaways and limitations

What the evidence supports:

- Validate reply format before judging skill; recovery lifted Claude's direct prompt from 94 to 120 of 120 with no extra call.
- Score acceptability separately from winner choice, since GPT's only error rejected two valid answers inside a tie.
- Use code for computable rules, route missing-source tasks to people, and save order swaps or a second judge for language-dependent cases; checklists and quotes did not help here.

Limitations:

- The 24 templates are shared between development and test sets (with fresh records) and sit near the ceiling, so this test cannot rank judges or evaluate open-ended writing.
- Both judges ran once at low effort via CLI wrappers with hidden system prompts, and 16 stress tasks with one fixed injection detect only large effects, not adaptive attackers.
- No human labels or review times were measured, so routing simulates cached grades; a blank 120-row [annotation template](data/extension_v2/human_annotation_template.csv) is included.
- Tasks, prompts, and recovery parsing were frozen before test calls, with strict parsing primary; see [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

See [11_llm_judges.ipynb](11_llm_judges.ipynb). All 1,973 distinct requests (2,152 jobs, zero failures) are cached in `data/extension_v2/cache_requests.jsonl`, so offline replay makes no network calls:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace 11_llm_judges.ipynb
```

Set `NB_JUDGE_PROFILE=smoke` for a quick subset, or `NB_LIVE=1` with signed-in `claude` and `codex` CLIs for live runs. Claude reported \$28.05 in list-price equivalent (\$0.26 for the pilot), while Codex and Muse do not report cost; median latency was around 5 seconds for Claude and 7 to 8 seconds for GPT. Next steps: grade free-form summaries with human labels, hold out whole templates with larger samples, and test adaptive injections.

Further reading (links checked on 22 October 2026):

- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). Introduces model-graded preference comparisons and studies position, length and self-preference effects, which motivate the swapped-order and presentation tests.
- [JudgeBench: A Benchmark for Evaluating LLM-based Judges](https://arxiv.org/abs/2410.12784) (Tan et al., 2024). Tests judges on difficult pairs with objective labels, the same goal as the computed answers here.
- [Optimization-based Prompt Injection Attack to LLM-as-a-Judge](https://arxiv.org/abs/2403.17710) (Shi et al., 2024). Optimized attacks on judges, much stronger than the one fixed planted instruction tested here.
