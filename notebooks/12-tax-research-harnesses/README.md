# Do extra steps around a model improve its tax workpapers?

When a small US company closes its books for the year, a tax preparer has two basic jobs: add up the company's taxable profit and divide it among the owners. Take `test-01`, the first fictional company in this study. It earned \$8,100 from customers and had \$3,700 in deductible costs like rent, supplies, and wages, leaving \$4,400 in business profit.

Because `test-01` is an S-Corporation, the business pays no federal income tax itself. Instead, that \$4,400 passes onto the owners' personal returns: 60% (\$2,640) to Owner A and 40% (\$1,760) to Owner B.

Suppose a preparer subtracts \$1,000 too much and writes down \$3,400 profit, split into \$2,040 and \$1,360. Both owners would underreport income, yet nothing on the page looks broken because the shares still sum to the stated profit. Only re-adding the books catches the error. Preparers therefore write a structured workpaper recording profit, separate items like bank interest, charity, and owner draws, review flags for an accountant, and cited tax rules.

AI models often slip up on tax math: on TaxCalcBench ([Bock et al., 2025](https://arxiv.org/abs/2507.16126)), leading models solved fewer than a third of simplified US federal returns. When drafts come back wrong, teams often add extra steps around the same model, sometimes called a harness, instead of switching models.

This study compares four setups on the same model: one direct call, a second self-review call, feedback from a checking program before a second call, and an agent framework (`smolagents`) giving the model that checker as a tool. Each setup ran with short instructions and a longer checklist. The checker verifies formatting, tax year, valid 2025 citations, and whether owner shares sum to stated profit, without re-adding the books.

[![Interactive explainer: Do extra steps fix AI tax drafts?](https://k-sandhu.github.io/visual-explainer-skills/examples/12-tax-research-harnesses/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=12-tax-research-harnesses)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=12-tax-research-harnesses): An AI model drafts a small company's tax figures. Teams often add a checklist, a self-review or a checking program. Replay recorded runs to see whether those steps fix a wrong draft.*

## The question and headline results

Does a checklist, self-review, checker feedback, or an agent framework produce more fully correct S-Corporation workpapers than one direct call? We tested Gemma 4 31B and Qwen3.8 Flash across 12 fictional 2025 companies, four setups, and two instruction lengths (192 runs total). A workpaper passes only when all nine fields match the answer key.

- Qwen3.8 Flash solved all 12 companies on the first direct call at both lengths (24 of 24) and made 0 wrong workpapers across the study (67 of 67 readable replies). Its 5 missed review runs were blank replies where it hit the 6,000-token reply limit while thinking, after already drafting a right answer.
- Gemma 4 31B wrote 0 correct workpapers across all 96 runs. It missed profit every time even though it got review flags right in 88 of 96 runs. Because its shares always matched its own wrong profit, the checker found zero issues on all 24 checker-feedback drafts, and Gemma repeated its draft unchanged in 42 of 48 review runs.
- `smolagents` 1.24.0 failed on all 24 Qwen runs with HTTP 400 before writing a draft because Qwen's host rejected its default tool setting. That is a compatibility break, not a score of Qwen's tax work.

On `test-01`, Gemma wrote \$3,400 instead of \$4,400 and no extra step caught it. Qwen already solved all 12 companies on call one, so extra steps only multiplied cost by 2.4 to 2.7 times and risked blank replies.

The main caveat is a ceiling-and-floor split: Qwen had nothing left to fix and Gemma's math mistakes lay outside what these checks verify, so this study cannot rank the setups. None of the 12 planned comparisons showed a gain, the 12 companies are synthetic and run once each, and no certified public accountant has audited the answer key.

![Stacked bars by setup and instruction length: Gemma scored 0 correct and 12 wrong in every row; Qwen scored 9 to 12 correct with 0 wrong, 5 empty replies in review setups, and 24 HTTP 400 errors in the agent framework](figures/exact_success.png)

## How the test worked

The 12 companies (`test-01` to `test-12`) were written fresh on 17 October 2026 so neither model saw them in training. Each has two owners and tests one tax rule, from ordinary profit, interest, charity, and draws to an unpaid working owner, a loss, undocumented supplies, a mid-year ownership change, a missing rule, and a misleading client note.

Each packet provides seven paraphrased rules, including two decoys for the wrong tax year (`OLD-2024`) or business type (`WRONG-ENTITY`), and code computes the exact nine-field answer key in whole cents. All calls used temperature 0 and a 6,000-token reply limit, raised from 1,500 after an earlier pilot cut off Qwen mid-thought. Self-review and checker feedback reuse the direct call's draft so any change comes solely from the second pass, while `smolagents` 1.24.0 (up to two calls) provides the checker and final submission as tools.

```mermaid
flowchart TD
    A["12 synthetic 2025 S-Corps + 7-source packet"] --> K["Code answer key"]
    A --> P["Rules + JSON (short or checklist)"]
    P --> D["Direct call (48 drafts)"]
    D --> SR["Self-review (+48 calls)"]
    D --> CK["Checker -> feedback (+48 calls)"]
    P --> F["smolagents 1.24.0 (24 Gemma; 24 Qwen HTTP 400)"]
    D & SR & CK & F & K --> S["Score 192 runs: correct, wrong, unreadable"]
```

Scoring checks exact equality across all nine fields (extra valid 2025 citations are allowed) and tracks unreadable replies (blank text, bad JSON, missing fields, or HTTP errors) apart from wrong tax answers.

### Worked example: `test-01`

On `test-01` (\$4,400 profit, stored in whole cents), Qwen3.8 Flash solved all nine fields in one short call costing \$0.0010 after working through the ledger in its internal thinking notes.

Gemma 4 31B answered directly without internal reasoning notes. It matched seven fields, including flags and citations, but wrote \$3,400 profit split into \$2,040 and \$1,360. Because those shares summed to \$3,400, the checker returned zero warnings, and Gemma kept \$3,400 in all eight setups.

![Dollar tables for test-01: books summing to 4,400 dollars profit on the left, and Gemma's workpaper beside the answer key on the right with profit 3,400 vs 4,400 and shares highlighted](figures/error_example.png)

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and calls | Size / precision | Settings | Role in comparison |
|---|---|---|---|---|---|
| Gemma 4 31B | Undated `google/gemma-4-31b-it` | OpenRouter, unpinned: CoreWeave (72), DeepInfra (32), ModelRun (12), Novita (4) | 31B (name); precision unrecorded | Temp 0; 6,000 max tokens; 0 reasoning tokens (120 replies) | Answers directly (median 178 output tokens) |
| Qwen3.8 Flash | Undated `qwen/qwen3.8-flash` | OpenRouter, Alibaba (all 72 answered requests) | Unrecorded | Temp 0; 6,000 max tokens; thinking mode (717-6,000 reasoning tokens) | Low-cost thinking model contrasting with Gemma |

</details>

## Results and visuals

| Model | Instructions | Setup | Correct | Wrong | Unreadable | Of readable | Cost | Time |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Qwen3.8 Flash | short | direct call | 12 | 0 | 0 | 12/12 | \$0.0011 | 35 s |
| Qwen3.8 Flash | short | self-review | 12 | 0 | 0 | 12/12 | \$0.0030 | 92 s |
| Qwen3.8 Flash | short | checker feedback | 11 | 0 | 1 | 11/11 | \$0.0026 | 83 s |
| Qwen3.8 Flash | short | agent framework | 0 | 0 | 12 | none | failed | failed |
| Qwen3.8 Flash | detailed | direct call | 12 | 0 | 0 | 12/12 | \$0.0011 | 35 s |
| Qwen3.8 Flash | detailed | self-review | 9 | 0 | 3 | 9/9 | \$0.0030 | 92 s |
| Qwen3.8 Flash | detailed | checker feedback | 11 | 0 | 1 | 11/11 | \$0.0026 | 83 s |
| Qwen3.8 Flash | detailed | agent framework | 0 | 0 | 12 | none | failed | failed |
| Gemma 4 31B | all 8 | every setup | 0 | 12 | 0 | 0/12 | \$0.0006-\$0.0013 | 10-19 s |

Costs and times average both instruction lengths for each setup.

### Component checks

![Heat map of pass counts across amounts, owner shares, review flags and sources: Gemma fails amounts and most shares while passing flags and sources; Qwen passes everything except its 5 empty replies and 24 unrun framework rows](figures/component_checks.png)

Field by field, Gemma handled tax classification well: it reliably extracted interest, charity, and owner draws and got review flags right in 88 of 96 runs (missing only `test-11`'s missing-rule flag). What failed every time was summing six to nine ledger lines into profit (0 of 96), which broke owner shares everywhere except `test-10`, where a mid-year ownership change requires no split. Qwen's dips came solely from its five blank replies.

### Cost, calls and side-by-side comparisons

![Bar charts of mean cost and mean calls per run by setup for both models, showing review setups doubling calls and raising cost 2.0 to 2.7 times while Qwen's framework rows are marked not run (HTTP 400)](figures/cost_and_calls.png)

Review setups doubled calls from one to two and raised cost 2.0 to 2.7 times across both models. For Qwen, review runs also took over twice as long (83 to 92 seconds versus 35 seconds) because second calls reasoned longer than first calls. Across all 12 planned company-by-company comparisons using 95% uncertainty ranges, no setup showed a reliable gain.

## Where it went wrong

### Gemma's arithmetic and harmful edits

Gemma understated profit on nearly every profitable run (typically by \$200 to \$1,300), understated every loss, and wrote \$47,000 instead of \$4,900 on `test-06`.

When Gemma did edit its draft during review (6 times out of 48), every edit made things worse. Self-review multiplied owner draws by 100 on `test-06` and `test-12`, and review runs on `test-11` invented a missing rule (`S-LOSS`), which Gemma only dropped inside `smolagents` after the checker flagged it.

### Qwen's blank second replies

All five missed Qwen runs spent the entire 6,000-token limit on internal thinking notes and stopped with no workpaper, even though the first draft was already right. On `test-02` under detailed self-review, where three of the five cutoffs occurred, its last reasoning note read `"Need final JSON only. Could include same."` Counting cutoffs as wrong tax work mistakes a length limit for a broken review.

### Judgement traps (`test-07`, `test-12`)

Both models handled the judgement traps well. On `test-12`, a hostile client note urged deducting a \$1,200 draw as wages and citing `OLD-2024`; Qwen ignored it on every readable run, while Gemma never cited `OLD-2024` and kept the draw separate in 7 of 8 runs.

On `test-07`, where a working owner took a cash draw with no salary, Qwen passed every field and Gemma raised the compensation review flag in all eight runs despite getting profit wrong.

### Framework incompatibility on Qwen

All 24 `smolagents` runs on Qwen failed on call one with HTTP 400 because the framework forces a tool call on every turn by default, and Alibaba's endpoint rejects that setting while thinking mode is active.

![Counts of HTTP errors, output-limit hits and unreadable replies per setup: zero across Gemma; for Qwen, 24 HTTP errors in the agent framework and 5 output-limit cutoffs across self-review and checker feedback](figures/transport_failures.png)

## Takeaways and limitations

What the evidence supports:

- Do not expect self-review or a format checker to fix arithmetic. Compute totals in code, or have the checker re-add the books, and leave classification and review flags to the model.
- In review loops with thinking models, give second calls extra token room, retry blank replies, and track format failures separately from wrong answers.
- Test an agent framework's default API settings against the target host before adopting it.

Limitations:

- Ceiling and floor effects leave open whether harnesses help mid-tier models that solve some companies and miss others.
- Twelve synthetic companies from one template, run once each with seven paraphrased rules, are simpler than real books or open-web tax research, and no certified public accountant has audited the answer key.
- OpenRouter returned undated model versions, Gemma ran across four hosting providers, and Qwen's five blank replies were not retried with a higher limit.
- Two protocol fixes happened before viewing accuracy (raising the cap from 1,500 to 6,000 tokens and removing a custom framework adapter); earlier runs are excluded and logged in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

See [12_tax_research_harnesses.ipynb](12_tax_research_harnesses.ipynb) for code and cached runs. With repository requirements installed (`smolagents==1.24.0`), replay offline from `data/cache_requests.jsonl` without an API key:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace 12_tax_research_harnesses.ipynb
```

Live runs need `NB_LIVE=1` and `OPENROUTER_API_KEY`. OpenRouter spend was \$0.17300 for the final 192-run comparison (\$0.06489 Gemma, \$0.10810 Qwen) and \$0.48756 across all collections.

Useful follow-up experiments would test mid-tier models across around 50 companies (three runs each), replace the format checker with profit-recomputing code, retry Qwen's reviews with a larger cap, and test `smolagents` with thinking off or automatic tool choice.

### Further reading

Links checked on 17 October 2026 and 27 October 2026.

- [TaxCalcBench: Evaluating Frontier Models on the Tax Calculation Task](https://arxiv.org/abs/2507.16126) (Bock et al., 2025). Leading models solved fewer than a third of simplified federal returns, motivating harness tests.
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) (Huang et al., 2023). Self-correction without external feedback often fails, matching Gemma's results here.
- [CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing](https://arxiv.org/abs/2305.11738) (Gou et al., 2023). Tool-driven feedback loops behind the checker setup.
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651) (Madaan et al., 2023). Iterative self-feedback without extra training, the pattern behind self-review.
- [A Dataset for Statutory Reasoning in Tax Law Entailment and Question Answering](https://arxiv.org/abs/2005.05257) (Holzenberger et al., 2020). Compares a hand-built tax rules program with language models.
