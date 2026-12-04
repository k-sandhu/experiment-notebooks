# The cost of checking an assistant's work

Paying a supplier bill starts with a simple question: how much do we owe? Suppose a company orders five notebooks at USD 10 each. The bill is USD 50 if all five arrive, USD 30 if only three arrive, and USD 20 if one of those three is returned. An AI assistant that suggests USD 50 approves USD 30 too much, and the work required to catch that mistake belongs in the true cost of using it.

Teams often pair a cheap AI model, costing a fraction of a cent per bill, with a stronger, expensive one. The cheap model answers first, and questionable bills go to the expensive model, a step called **escalation**. That setup only saves money on bills that pass a check and skip the expensive call.

This experiment compares two checks. A **repeat check** asks the cheap model a second time in a fresh call and accepts only an exact cent match. It is nearly free, though a model can still repeat a mistake. A **model review** asks a stronger model from another provider to inspect the bill and accept or reject the draft.

Either check can fail in two ways. A **missed mistake** approves a wrong payment, while a **wasted escalation** rejects a right answer and pays for an unnecessary fallback call.

Suppose 100 bills cost USD 0.10 each on the expensive model, while the cheap model plus a check costs USD 0.02 per bill. If 30 right answers skip the expensive model, you save USD 3 against USD 2 spent checking.

Dividing that USD 0.02 fee by the 30% skip rate gives a **break-even price** of about USD 0.067 per expensive call. Below that price, checking loses money, and missed mistakes push the threshold higher. Recent work on reselling AI answers as "verifiable solutions" reports margins up to 40% on coding benchmarks without pricing verification ([Olmedo, Schölkopf and Hardt, 2026](https://arxiv.org/abs/2603.22404)).

[![Interactive explainer: When checking a cheap AI's answers pays off](https://k-sandhu.github.io/visual-explainer-skills/examples/21-verification-costs/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=21-verification-costs)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=21-verification-costs): A finance team pays invoices with AI help. Follow one invoice through a cheap model and a check, then move the price slider to see when checking saves money.*

## The question and headline results

If a cheap model's invoice answers are checked by a repeat call or a stronger reviewer, with rejected bills sent to an expensive model, does that beat calling the expensive model on every bill? Across 72 synthetic invoices with exact answer keys, how expensive must the fallback model be before each check pays for itself?

- Qwen3.8 Flash, with reasoning off and no calculator, got 14 of 72 bills right and missed all 58 payable bills. All 14 right answers were USD 0 holds (a 0% floor on payment math), though it chose `PAY` or `HOLD` right every time with zero unreadable replies.
- GPT-6.1 Sol and both escalation routes scored 72 of 72 exact, hitting the ceiling so accuracy cannot rank them. Both checks accepted all 14 holds and caught all 58 wrong payments, with zero missed mistakes and zero wasted escalations.
- Because only 14 holds skipped GPT (19.4% of bills), the nearly free repeat check breaks even above USD 0.0011 per GPT call, while Claude Opus 5.5's review only breaks even above USD 0.1332.
- At USD 0.05 per GPT call, the repeat check cuts average cost to USD 0.0405, Claude raises it to USD 0.0662, and a USD 1 human reviewer costs USD 0.8315. A plain rules program solved all 72 bills to the cent in about 2.4 microseconds each.

In practice, Qwen spotted holds reliably but could not compute payment amounts, so every payable bill went to GPT anyway. The main caveat is that neither check faced a subtle mistake: Qwen's wrong payments were far off and never repeated across calls, so a stronger cheap model could still produce near misses that fool a check.

![Outcomes on 72 test invoices across five routes: Qwen direct 14 exact and 58 wrong; GPT direct, repeat + GPT, and Claude + GPT 72 exact; Claude + review 14 exact and 58 referred](figures/workflow_outcomes.png)

## How the test worked

The notebook generated 84 fresh synthetic invoices on 22 October 2026, after all three models were released: 12 trial bills and 72 test bills. Two independent rules programs agreed on every authorised total, and all prompts and scoring rules were locked beforehand.

Each bill combines three to five line items with shipping, credits, early-payment discounts, prior payments, disputes, and USD 100 approval limits with exceptions. That mix gave 58 payable bills and 14 holds in the test set.

Five routes were replayed on the same saved replies, as traced below. An answer counts as **exact** only when both decision and cents match. Unreadable replies are tracked separately and retried once, with both calls charged.

Because GPT ran on a Codex subscription without per-call billing, the analysis sweeps assumed GPT prices around USD 0.05. Qwen uses actual OpenRouter spend, Claude uses list pricing, human review is priced at USD 1, and payment errors carry an illustrative penalty of 1% on overpayments and 0.1% on underpayments.

```mermaid
flowchart LR
    I["72 test bills + policy"] --> Q["Qwen3.8 Flash x2<br/>OpenRouter, fresh calls"]
    I --> G["GPT-6.1 Sol<br/>codex exec"]
    Q -->|"first answer"| V["Claude Opus 5.5<br/>claude -p, accept/reject"]
    I --> V
    Q --> R["Exact cent match?"]
    R -->|"yes"| P["Pay Qwen"]
    R -->|"no"| G
    V -->|"accept"| P
    V -->|"reject"| E["GPT or USD 1 person"]
```

### Worked example: `test-002`

On `test-002`, four line items plus shipping, tax, and an active credit total USD 1,216.80. Subtracting a 2% early discount and prior payments leaves **PAY USD 1,171.39**.

Qwen guessed `PAY` USD 145.67 and USD 59.13 across two calls, with no numbers in its explanation. Because those figures disagreed, the repeat check sent the bill to GPT, which returned USD 1,171.39. Claude also rejected Qwen after calculating the exact total itself. At USD 0.05 per GPT call, the exact routes cost USD 0.0500 to USD 0.0782, compared with about USD 1.03 for human review or Qwen alone.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider / CLI | Size / precision | Settings | Why included |
|---|---|---|---|---|---|
| Qwen3.8 Flash | Requested `qwen/qwen3.8-flash-20260826`; replies report `qwen/qwen3.8-flash` | OpenRouter (Alibaba, 168 calls) | Open weights `Qwen/Qwen3.8-Flash-Next`; precision unrecorded | Reasoning off, temp 0.3, JSON, max 1,200 out tokens, no tools | Cheap model tested (USD 0.15 / 1M in, USD 0.47 / 1M out) |
| GPT-6.1 Sol | `gpt-6.1-sol` (no dated version returned) | OpenAI, `codex exec`, read-only, tools off | Not published | Reasoning effort low | Expensive fallback and baseline to beat |
| Claude Opus 5.5 | `claude-opus-5-5` (no dated version returned) | Anthropic, `claude -p`, tools off | Not published | Effort low | Stronger third-party reviewer |

</details>

## Results and visuals

The table compares all five routes on the 72 test invoices at USD 0.05 per GPT call, with 95% uncertainty ranges estimated by resampling the 72 bills.

| Route | Exact / 72 | Wrong | Unreadable | Person | GPT calls | Cost / bill | Diff vs. GPT (95% range) | Time |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| Qwen alone | 14 | 58 | 0 | 0 | 0 | USD 0.9964 | +USD 0.9464 (+0.7586 to +1.1455) | 2.1 s |
| GPT alone | 72 | 0 | 0 | 0 | 72 | USD 0.0500 | 0 | 7.8 s |
| Repeat check + GPT | 72 | 0 | 0 | 0 | 58 | USD 0.0405 | -USD 0.0095 (-0.0144 to -0.0053) | 8.9 s |
| Claude check + GPT | 72 | 0 | 0 | 0 | 58 | USD 0.0662 | +USD 0.0162 (+0.0109 to +0.0209) | 15.2 s |
| Claude check + person | 14 | 0 | 0 | 58 | 0 | USD 0.8315 | +USD 0.7815 (+0.6838 to +0.8654) | 8.4 s |

Formatting did not affect the results: all 336 final replies were readable, and only 3 of Claude's 87 calls needed a retry.

![Mean dollars overpaid and underpaid per invoice by route: only Qwen direct has non-zero bars at USD 7.36 overpaid and USD 922.66 underpaid](figures/payment_exposure.png)

Across all 72 bills, Qwen alone underpaid by USD 922.66 per bill on average and overpaid by USD 7.36, while every other route paid zero wrong dollars automatically.

On the 58 payable bills, Qwen underpaid 56, overpaid 2, and landed within 10% of the right total only twice. On the 46 complex payable bills, its median guess fell to USD 136.95 against USD 1,494.71 authorised.

![Decision grids for repeat and Claude checks: both show 14 right releases, 58 right rejections, 0 missed mistakes, and 0 wasted escalations](figures/verification_errors.png)

Both checks made identical decisions across all 72 bills, though 58 wrong bills is still a small enough sample that a low error rate on unseen invoices cannot be ruled out. Qwen never repeated a wrong total across calls, so disagreement caught every miss. Claude recalculated the exact authorised amount in all 58 rejection reasons, even though this workflow could not pay Claude's figure directly.

![Log-log frontier of cheapest route by GPT price and overpayment loss: GPT wins left of USD 0.0011, repeat + GPT above the diagonal, Qwen below; Claude never wins](figures/economic_frontier.png)

The frontier chart maps the cheapest route across GPT prices (horizontal axis) and overpayment penalties (vertical axis). Below USD 0.0011 per GPT call, GPT alone wins because even the repeat check's tiny fee is not worth paying. Above that line, the repeat check plus GPT wins across most of the map, while Qwen alone wins only where payment mistakes cost almost nothing.

Claude's review never wins. At USD 0.0259 per check, it beats GPT alone above USD 0.1332 per call, yet it always costs more per bill than the repeat check and runs nearly twice as slowly.

## Where it went wrong

![Grouped bars on test-001, test-012, test-003, test-004, and test-006 comparing authorised, Qwen, and GPT amounts](figures/case_examples.png)

### Placeholder guesses instead of calculation

With reasoning off and no calculator, Qwen often gave plausible guesses instead of adding up line items. On `test-004`, where USD 1,249.80 was due, it answered USD 138.95 and USD 127.53. It reused USD 138.95 on four separate bills worth over USD 1,000, and 54 of its 58 explanations contained no numbers at all.

### Overpayments and misread lines

Qwen came closest on simple bills like `test-001`, answering USD 678.95 against USD 743.31 due. Yet both overpayments also happened on simple bills, including `test-043` at USD 1,269.58 instead of USD 865.72.

On harder bills, it could drop nearly the whole invoice. On `test-031`, it misread previously billed units and tried to pay only the USD 6.28 shipping fee instead of USD 706.75.

### Why exact cent matching mattered

Exact cent matching kept the repeat check safe. In a follow-up check on the saved replies, accepting two answers within USD 1 would have approved 8 wrong bills, each short by at least USD 941. Widening that window to USD 5 would have approved 16 wrong bills, including `test-043`.

### Easy holds and minor format retries

Qwen handled holds cleanly because they depended on policy rules rather than arithmetic. On `test-012`, for instance, it caught that an exception signed on day 31 missed the day 30 deadline and held the bill at USD 0.

Format slips were rare. On three bills (`test-013`, `test-025`, and `test-061`), Claude wrote scratch math before the structured answer and needed one retry, even though its first verdicts were already right.

## Takeaways and limitations

What the evidence supports:

- Use code whenever payment rules are explicit; a plain rules program solved all 72 bills in microseconds at zero API cost.
- Require exact cent matching on a repeat check; even a USD 1 tolerance approved 8 large underpayments.
- Skip a paid model reviewer unless the cheap model gets most payable bills right or the reviewer's own answer is paid directly.
- Score payable bills separately from holds so 0% calculation accuracy is not hidden behind easy holds.

Key limits, with full run history and follow-up checks in [`data/PROTOCOL.md`](data/PROTOCOL.md):

- Bills were synthetic, structured, and governed by complete rules, leaving messy documents and ambiguous policies untested.
- Qwen ran with reasoning off, GPT and Claude ran at low effort, and none had a calculator, testing these setups rather than peak skill.
- Both checks hit 72 of 72 against large errors, leaving subtle near-miss detection untested.
- GPT's price is assumed, Claude uses list pricing, error losses are illustrative, and human review is assumed perfect at USD 1.
- GPT and Claude ran once per bill while Qwen ran twice with slight randomness enabled, and the error patterns and looser matching checks were explored after seeing the results.

## Reproducing and further reading

Code and cached replies live in [`21_verification_costs.ipynb`](21_verification_costs.ipynb) and `data/`. Across all 84 bills (12 trial and 72 test), 339 calls ran with zero API errors: USD 0.0184 on OpenRouter for Qwen, USD 2.19 at list price for Claude (including 3 retries), and 84 GPT calls on Codex.

Offline replay (needs Jupyter, pandas, NumPy, matplotlib; no API calls):

```powershell
Remove-Item Env:NB_LIVE -ErrorAction SilentlyContinue
$env:NB_PHASE = 'all'
python -m jupyter nbconvert --to notebook --execute --inplace 21_verification_costs.ipynb
```

Live runs need `NB_LIVE=1`, `OPENROUTER_API_KEY`, and signed-in `codex` and `claude` tools. Good next steps are enabling reasoning or a calculator on Qwen3.8 Flash, testing checks on realistic near misses, and testing a route that pays Claude's own recalculated amount directly.

Further reading (links checked 28 October 2026):

- [Computational Arbitrage in AI Model Markets](https://arxiv.org/abs/2603.22404) (Olmedo, Schölkopf and Hardt, 2026). A middleman resells model answers as verifiable solutions; this notebook prices the verification step.
- [FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance](https://arxiv.org/abs/2305.05176) (Chen, Zaharia and Zou, 2023). Cascades that try cheaper models first and escalate, as the routes here do.
- [RouteLLM: Learning to Route LLMs with Preference Data](https://arxiv.org/abs/2406.18665) (Ong et al., 2024; revised 2025). A learned router that picks a strong or weak model before answering, instead of checking afterwards.
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). The biases of models that grade other models, Claude's role here, where an exact answer key scores the grader.
