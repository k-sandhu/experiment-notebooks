
# Which models can trace earnings back to the evidence?

A buyer looking at an advisory firm sees a $120,000 customer payment in September. The cash really arrived. The controller still needs to check what the client bought and when the firm delivers it. If the payment covers a year of service, the September earnings tell a different story from the September bank statement.

A buyer needs that distinction because recent earnings are often a starting point for deciding what a business can support after a sale. A few large contracts, a delayed bonus, or a batch of customer refunds can change the picture. Someone has to follow the records and show the calculation so that another analyst can check it.

### An illustrative contract

Suppose a company charges $12,000 in advance for a twelve-month retainer starting in September. Under the company's stated policy, it earns $1,000 each month as it delivers the service. The invoice and payment confirm the financial commitment and the cash receipt. The signed service dates tell an analyst how much belongs in September earnings.

Now suppose both parties sign a $200 credit for a September service lapse. September earned revenue falls to $800. If a different signed amendment increases the fee starting in October, the analyst uses that fee to answer the October question. To tell which figure belongs in which answer, they need the effective dates and terms in both amendments.

Checking these details across hundreds of records takes time. A language model can read the agreement and explain what it says. A database can total hundreds of ledger rows, combine customer aliases, and show which bank deposits share a payout reference. We can give the model the source records and ask it to do both jobs, or we can give it the same relevant records plus those database calculations.

### Study question

When four models answer ten quality-of-earnings questions on each of three fictional versions of a B2B advisory firm, how much does adding reproducible calculations change the number of correct, source-backed answers?

### Study summary

Adding SQLite checks raised GPT-6 Luna from **14/30 to 17/30** and Muse Spark from **27/30 to 30/30** on correct, source-backed answers. Qwen3.5-9B scored **8/30** in both workflows. Muse Wonder Full scored **30/30** in both, so these cases hit its ceiling and could not show a benefit for that model. One Luna claim was unreadable. Among readable Luna claims, the comparison was 14/29 versus 17/30, so the direction was the same. These tests measure draft quality in three related cases. Analyst time remains unmeasured.

## 1. From the firm to the workpaper

```mermaid
flowchart LR
    A["Halcyon emulator roster<br/>8 customer identities"] --> B["3 deal rooms<br/>36 closed months each"]
    B --> R["Same evidence window<br/>10 questions per room"]
    B --> S["SQLite arithmetic and joins<br/>6 tables of intermediate results per room"]
    R --> C["Source records"]
    R --> D["Source records and checks"]
    S --> D
    C --> Q1["Qwen3.5-9B / OpenRouter<br/>3 JSON workpapers"]
    D --> Q2["Qwen3.5-9B / OpenRouter<br/>3 JSON workpapers"]
    C --> L1["GPT-6 Luna / codex exec<br/>3 JSON workpapers"]
    D --> L2["GPT-6 Luna / codex exec<br/>3 JSON workpapers"]
    C --> M1["Muse Spark 1.3 / muse exec<br/>3 JSON workpapers"]
    D --> M2["Muse Spark 1.3 / muse exec<br/>3 JSON workpapers"]
    C --> W1["Muse Wonder Full 1.0 / muse exec<br/>3 JSON workpapers"]
    D --> W2["Muse Wonder Full 1.0 / muse exec<br/>3 JSON workpapers"]
    Q1 & Q2 & L1 & L2 & M1 & M2 & W1 & W2 --> G["Wait for 24 calls<br/>score 240 claim records"]
```

For the customer concentration question, the invoice list carries the account that was billed and the CRM list carries the customer's parent group. SQLite joins the two lists and totals September amounts by parent. The enriched prompt includes that table. Both versions still ask the model to return the highest group's amount and cite the invoice list and CRM that support the calculation.

A partial receipt can lead to different conclusions depending on which files are available. In an ordinary room the review includes all bank activity for the customer. In the difficult room, a missing bank export leaves an unresolved question. An analyst should be able to say which evidence is missing and what they would ask the seller for.

## 2. Three versions of Halcyon

The emulators project already has a fictional advisory firm, stable client IDs and plausible legal names. We imported eight active customers from its deterministic world and kept its identity as the starting point. A separate, deterministic generator builds the diligence events, source-shaped extracts and answer key. The flow uses frozen files, so it is reproducible without a live connection to the emulator. The source extracts are the benchmark's representation of the firm. In a production study, equivalent data would arrive as exports from a ledger, a billing provider, a CRM, and a document store. [Halcyon emulator architecture](https://github.com/k-sandhu/emulators/blob/75fa6a9ca95fae0285e14f900199f6f992d5258c/docs/architecture.md)

All three rooms cover October 2023 through September 2026 and include selected receipts up to November 29, 2026. Each room has 288 invoice rows, 576 paired journal lines, and 36 monthly income and balance schedules. The September samples also include time entries and rates, contractor charges, a vendor invoice, a processor payout, bank lines, open customer balances and subsequent collections. Customer contracts are text extracts with named parties, scope, fixed fees and service dates. The hard room adds signed and unsigned revisions with different effective dates.

| Room | How the company behaves | Evidence the analyst has to follow |
| --- | --- | --- |
| Easy | Stable customer accounts and contract terms | The annual advance has a clear service period. One bank deposit settles the card payout. |
| Medium | One customer stops renewing and two billing accounts belong to the same parent | A signed termination overrides the CRM outlook. The payout settles over two months. The legal invoice includes deal work and recurring compliance. |
| Difficult | Customer mix changes faster over the final eight months, and billing and treasury move to new systems | Legacy customer IDs and a changed payout descriptor must be mapped. The draft has different terms from the signed amendments. A November bank file and cash application records are missing. |

The monthly profit and loss statement follows the seller's reported ledger, including the errors a buyer should find. Each journal entry balances. Invoice sales total to the P&L by month, September trade receivables tie to the open-invoice extract, and all invoice accounts resolve to a customer. These controls let us distinguish a planted diligence finding from a broken input file. The balance schedules are selected working-capital accounts and closing exposures. The three rooms are alternative histories of the same fictional firm. The test covers selected diligence questions with a shared deal policy.

The measured fixtures were authored December 1, 2026. Earlier dates inside the records are fictional business dates. The announced Qwen, Luna, and Muse model families predate fixture creation. Qwen was pinned to a dated OpenRouter listing. The CLIs report Luna's managed alias and the Muse contributor versions shown in the model table. The case generator and source IDs are frozen. [Qwen model card](https://huggingface.co/Qwen/Qwen3.5-9B) · [GPT-6 Luna model card](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Meta Muse Spark](https://dev.meta.ai/docs/muse-spark) · [Meta Muse Wonder](https://dev.meta.ai/docs/muse-wonder)

## 3. The comparison and a worked case

**EBITDA** means earnings before interest, taxes, depreciation and amortization. We use it here as a starting measure for operating earnings. A buyer's workpaper shows reported EBITDA, the amount and reason for each proposed adjustment, and the records that let another person verify it. The questions also ask whether a customer will renew, how concentrated revenue is, what it costs to deliver a project, whether payouts reached the bank, which balances belong in operating working capital, and what needs a follow-up.

Both prompts asked for one record per question with an integer amount or an explicit follow-up, original evidence IDs, and a brief reason. Both received the same question-aligned evidence window. It contains the last 12 P&L rows, September invoices and balances, every contract extract, and the September project, collections, card processor and bank samples. The older months and journal lines stay local for validation. The checks arm received the same packet plus SQLite totals for the trailing 12-month P&L, September revenue by parent, labor by project, processor payout, bank deposits by descriptor, and visible receipts. For example, SQLite aggregates bank deposits by their written descriptor. The signed treasury mapping still determines which descriptor belongs to a payout.

| Model | Pinned version | Provider and call route | Size and serving precision | Settings | Why included |
| --- | --- | --- | --- | --- | --- |
| Qwen3.5-9B | qwen/qwen3.5-9b-20260310 | DeepInfra via OpenRouter Chat Completions, fallback disabled | 9 billion parameters, bfloat16 | Temperature 0, reasoning disabled, JSON object mode, 4,500-token cap | Small open-weight reference |
| GPT-6 Luna | gpt-6-luna managed CLI alias, dated revision unavailable | OpenAI via npm Codex, codex exec | Unpublished | Low reasoning, plain JSON requested, read-only workspace | Small OpenAI comparison requested for this study |
| Muse Spark 1.3 | muse-spark-1.3, served as muse-spark-1.3-contributor | Meta via muse exec | Unpublished | Low reasoning, empty preset, one model step, plain JSON requested | Lighter Muse comparison |
| Muse Wonder Full 1.0 | muse-wonder-full-1.0, served as muse-wonder-full-1.0-contributor | Meta via muse exec | Unpublished | Low reasoning, empty preset, one model step, plain JSON requested | Stronger Muse reference |

The four models receive the same user prompt for a given room and workflow. The CLI wrappers supply their own standing context, and only the Qwen route uses provider-level JSON object mode. The comparison measures these model configurations as served.

The exact instruction is visible in the notebook and each full request is in the cache. A representative task is “What signed change to LTM EBITDA corrects advance invoice I-ADV? Give a decrease as negative and no error as zero.” LTM means the last twelve months ending September 2026. The target asks for the amount the analyst should change for the invoice, excluding any separate forecast change.

### Worked case · the September advance

In easy/I-ADV, the invoices show $120,000 both billed and posted to sales. Contract C-BASE specifies twelve months of service at $10,000 per month beginning in September. Only one of those months belongs within the last twelve months through September. The adjustment is $10,000 minus $120,000, or **−$110,000**. The gold record requires the contract and invoice table. A workpaper that provides the right number and cites just the contract is wrong on the evidence-backed score because the reviewer cannot use it to see what was posted.

Qwen's checks arm returned the following claim in its JSON reply.

```json
{
  "status": "follow_up",
  "value": null,
  "evidence": ["INVOICES", "C-BASE", "POLICY"],
  "reason": "Policy requires adjusting advance invoices, but the specific correction amount for I-ADV is not explicitly calculated in evidence."
}
```

The program reads the status as follow-up, the amount as null, and all three references as valid. The row passes the citation check and fails the required amount and disposition. Qwen's source-records arm also asked for more evidence. Both had the two inputs needed to calculate the adjustment. Spark and Wonder Full returned the correct −$110,000 in both workflows.

### Scoring the workpaper

For each of the 30 questions in an arm, a correct answer has the expected amount and status, cites all predefined source IDs needed to check it, and uses only IDs present in the buyer packet. We also report amount and disposition without the source requirement. A missing field, malformed JSON or nonempty claim with a wrong type is counted as unreadable. A readable but incorrect calculation or incomplete citation list is counted as wrong. For example, eight correct claims and one wrong claim among nine readable replies give 8/10 overall and 8/9 among readable replies. Source credit is at table or document level. It checks whether the relevant records were named and leaves reasoning quality for qualitative review.

## 4. Results by case

Each panel shows one model. The horizontal axis groups the three deal rooms and the vertical scale runs from zero to ten correct claims. Solid bars show source records alone. Hatched bars show the same records with SQLite checks.

![Evidence-backed answers out of ten by model, deal room and workflow](figures/accuracy.png)

| Model | Workflow | Correct with sources | Wrong | Unreadable | Amount and status correct | Correct among readable |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | Source records | 8/30 | 22 | 0 | 10/30 | 8/30 |
| Qwen3.5-9B | With checks | 8/30 | 22 | 0 | 10/30 | 8/30 |
| GPT-6 Luna | Source records | 14/30 | 15 | 1 | 15/30 | 14/29 |
| GPT-6 Luna | With checks | 17/30 | 13 | 0 | 19/30 | 17/30 |
| Muse Spark 1.3 | Source records | 27/30 | 3 | 0 | 28/30 | 27/30 |
| Muse Spark 1.3 | With checks | 30/30 | 0 | 0 | 30/30 | 30/30 |
| Muse Wonder Full 1.0 | Source records | 30/30 | 0 | 0 | 30/30 | 30/30 |
| Muse Wonder Full 1.0 | With checks | 30/30 | 0 | 0 | 30/30 | 30/30 |

Spark gained three claims. It corrected reported EBITDA and project contribution in the difficult room and supplied one missing policy citation in the medium room. Luna gained four claims and lost one, for a net gain of three. Its gains include two payout reconciliations, a required contract source, and an easy collections answer that had been unreadable. Qwen gained two and lost two. Wonder Full got the same 30 claims right twice. Spark and Wonder Full were tied at the ceiling when given checks, so these prompts cannot show which would perform better on harder work.

Each cell below shows how many of the three rooms passed with source records alone, followed by how many passed with checks.

| Workstream | Qwen3.5-9B | GPT-6 Luna | Muse Spark 1.3 | Muse Wonder Full 1.0 |
| --- | ---: | ---: | ---: | ---: |
| Reported EBITDA | 0/3 → 0/3 | 0/3 → 0/3 | 2/3 → 3/3 | 3/3 → 3/3 |
| Revenue cutoff | 0/3 → 0/3 | 1/3 → 1/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| October contract commitment | 2/3 → 2/3 | 2/3 → 3/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| Customer concentration | 0/3 → 1/3 | 2/3 → 2/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| Project contribution | 0/3 → 0/3 | 0/3 → 0/3 | 2/3 → 3/3 | 3/3 → 3/3 |
| Legal add-back | 2/3 → 2/3 | 3/3 → 3/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| Proof of payout | 0/3 → 1/3 | 1/3 → 3/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| Operating working capital | 0/3 → 0/3 | 0/3 → 0/3 | 3/3 → 3/3 | 3/3 → 3/3 |
| Debt-like bonus | 2/3 → 2/3 | 3/3 → 2/3 | 2/3 → 3/3 | 3/3 → 3/3 |
| Subsequent collection | 2/3 → 0/3 | 2/3 → 3/3 | 3/3 → 3/3 | 3/3 → 3/3 |

Luna got every add-back right and improved from one to three correct payout reconciliations with checks. It still missed all three EBITDA totals, project contributions, and working-capital amounts in both workflows. Spark cleared those arithmetic and mapping questions with checks. The difference is visible even though both models improved by three overall. The benchmark tests ten task types, with just three observations per type and model-workflow combination.

## 5. What the model did with the evidence

### A clean cutoff control · medium/I-ADV

In the medium case, the seller bills $120,000 but books $10,000 as revenue. Signed termination C-TERM ends the engagement after September and addresses the refund separately. September's $10,000 is already the earned amount, so the expected earnings correction is **$0**. Qwen's source-records arm gave **−$110,000** despite describing the $10,000 posting in its reason. The checks arm asked for refund evidence. The refund affects the return of cash and the outstanding balance. The question asks whether September EBITDA was booked correctly.

![The easy and medium invoices both billed $120,000 and earned $10,000 in September. The easy room booked the full advance; the medium room booked $10,000.](figures/story-advance-invoice.png)

Compare the brown booked amount with the teal earned amount. The gap calls for a $110,000 decrease in the easy room. The medium room already booked the earned amount.

### The contract can change while CRM stays the same · difficult/C-OCT

C-BASE sets a monthly price of $10,000. C-DRAFT proposes $18,000 from September and lacks signatures. Signed A-2 gives a September-only credit; signed A-3 starts a new $13,500 monthly charge on October 1. Both Qwen workflows returned **$13,500** and cited the required contracts. On the separate cutoff question, Qwen with source records returned **−$2,500**, the credit itself. The correct **−$112,500** also reverses revenue booked for service still to be delivered. Reading a revised price and constructing an accounting adjustment are two different tasks.

![Four dated contract records show a $2,500 September credit, an unsigned $18,000 draft and a signed $13,500 October schedule.](figures/story-contract-amendment.png)

Read the documents from left to right by date. The September credit applies to one month. October follows the new signed fee. Luna's source-records arm gave $13,500 but omitted C-BASE; its checks arm supplied both references. Both Muse configurations passed in both workflows.

### A bank match that changes the answer · easy/PAY-9

The processor shows a $27,000 charge and an $810 fee. The bank shows a $26,190 deposit with the same payout reference, so **$0** remains unexplained. Qwen's source-records arm asked for more bank data. Its checks arm gave **$0** with PROCESSOR and BANK. In the difficult room, the checks arm's explanation correctly subtracted $49,010 matched deposits from the $50,260 payout. Its structured answer said **$31,250**. The correct value is **$1,250**. A validation step that compares the value against checked arithmetic could catch this before a reviewer sees it.

![Processor PAY-9 expects $50,260 net. The bank records $49,010 across two S-SEP-C deposits, leaving $1,250 unexplained.](figures/story-payout-reconciliation.png)

BANK-MAP connects the processor ID to two dated bank lines. The internal transfer and PAY-8 belong to separate movements. Luna's evidence-only answer marked the difficult payout as fully reconciled. Its checks answer returned the $1,250 difference and cited the source records. Both Muse configurations returned the difference with and without checks.

### An adjustment with two uses of the same vendor · medium/RF-099

The seller claimed $22,000. The invoice assigns $14,000 to the transaction and $8,000 to ordinary compliance. The deal policy allows **$14,000** and both arms gave that amount with the claim and vendor invoice. In the difficult room the approved matter sheet assigns $12,500 to the transaction. Qwen's source-records arm gave **$12,500** and omitted the invoice reference. The checks arm gave **$30,000**, treating the entire invoice as deal-related. The matter label alone does not tell an analyst how to classify the work.

### Missing evidence and a tempting balance · difficult/WATCH-9

The receivables extract shows $18,500 outstanding and the visible receipts show $4,500 paid. The November legacy bank file and applications are missing, so the expected disposition is **follow-up**. Do not treat the visible $14,000 difference as the confirmed uncollected amount. Both Qwen workflows asked for follow-up. Its source-records arm cited AR, RECEIPTS and COLLECTIONS. The checks arm omitted AR and cited WATCH-9 as if it were a source ID. In easy/WATCH-9, full coverage shows the $18,500 was collected. Qwen's source-records arm got that right, and its checks arm incorrectly asked for more information. On that same easy item, Luna's source-records reply used the status “answered” with a null value. The reason requested follow-up. The rubric treats the incompatible status and value as unreadable. Luna with checks returned the correct $0.

### Arithmetic in the answer field · medium/PROJ-9

Signed acceptance supports $36,000 of September revenue. Time entries and rates give $10,400 of project payroll, and VC-9 adds $12,000 in external labor. The correct contribution is **$13,600**. Qwen with checks explained that exact calculation and put **$10,800** in the amount field. The workpaper would carry the wrong figure forward even though the accompanying sentence was right. On the difficult version of PROJ-9, higher contractor costs reduce the answer to $9,600. Spark entered $10,000 from source records and $9,600 with the checks.

We selected these cases to show a clean control, decisions both arms could make, losses and gains from the checks, and an inconsistency between a reason and its structured amount. They are teaching examples drawn from the complete score table, which records every model explanation.

## 6. What this test can establish

The three versions share the same business, many of the same definitions, and the same questions. There is one response per model, room and workflow, with ten answers in each response. These are paired observations on hand-designed cases. The results cannot establish a population error rate or show how a new company, provider, or randomized generation would behave.

The task gives the model a question list and the relevant source exports. Finding unasked risks in a loose folder structure, reading scans, requesting permissions, and dealing with evolving data rooms are separate tasks. The documents are readable text extracts. Source scoring uses minimum reference sets and does not establish that every explanation is supportable. Legal classifications and deal-account definitions are fixed for this experiment. A real transaction may require an accountant to resolve conflicting treatments.

Codex authored the source templates, so the requested Luna run shares a vendor with fixture authoring. The existing evidence and rubric were frozen before its scored requests. The model snapshots, wrapper context and response settings also differ across routes. These results compare full configurations, and the best scores reach the ceiling on this sample.

Elapsed provider time is recorded for reproducibility. We did not time analysts, review corrections, or compare with spreadsheet-only operators. An evidence-backed score measures the quality of a workpaper's draft. It supplies no estimate of analyst minutes saved. The first Qwen batch gave both arms the full history and returned six responses truncated at the output cap. Both arms were at the floor under the same parser, with 0/30 scoreable claims. Before the measured rerun, we narrowed the evidence window equally, requested shorter reasons and raised the token cap. Some truncated responses contained usable fragments. For example, easy/raw returned the right $10,000 October commitment before its outer JSON broke. The [protocol history](data/PROTOCOL.md) records the amendment and the archived initial responses.

## 7. Reproduce the study

Open the [executed notebook](52_qoe_harness.ipynb). From this folder, run:

```powershell
jupyter nbconvert --to notebook --execute --inplace 52_qoe_harness.ipynb
```

Default execution reads frozen cases and all 24 measured response caches. It runs the SQLite checks, scores the original responses and rewrites the results and figure locally, without model calls. To build the same fixtures from the frozen roster, run **python data/build_cases.py**. To import the roster again, put the pinned emulators checkout on **PYTHONPATH** and add **--refresh-roster**. The emulator is unnecessary for a notebook replay.

Set **NB52_LIVE=1** for a fresh run. Qwen uses **OPENROUTER_API_KEY**. It requests only missing cache keys. The caps are six Qwen calls with 4,500 output tokens each and 18 CLI calls. Fresh Luna and Muse replies need the authenticated Codex and Muse CLIs. The Windows Luna runner uses the npm Codex launcher. Use a separate output copy for new collection if you want to preserve the published run. The run ledger records the returned model, provider, wall time, tokens and billed cost per measured request. The measured Qwen comparison cost **$0.00250925**. Including the six initial Qwen replies and its transport smoke request, OpenRouter reported **$0.02309885**. The CLIs reported token usage but no per-call dollar charge. Measured wall times ranged from about 13 to 26 seconds across the four routes. Timing includes service and launcher overhead and does not estimate analyst time.

- [Frozen buyer evidence and questions](data/deal_rooms.json)
- [Answer key kept outside both prompts](data/answer_key.json)
- [Model request and raw response caches](data/cache/)
- [Item scores and model reasons](data/scores.csv)
- [Scores by case and arm](data/summary.csv)
- [Measured call and cost ledger](data/runs.csv)
- [Full-history format pilot caches](data/cache_format_pilot/)
- [Protocol history and provenance](data/PROTOCOL.md)

## 8. Future work and further reading

### Future work

- Give reviewers a blind task ordering across multiple companies and capture active time and rework until a senior reviewer accepts the workpaper. That is the missing test of time savings.
- Hold the firms fixed and remove the checks one at a time. Measure which individual join or subtotal produces the gains, and how often it distracts on questions that need contract judgment.
- Add delivery systems and scanned evidence with version histories, unknown schemas, and withheld source files. Measure how often the model finds a missing source and makes the right request without the question naming it.
- Generate independent, harder deals across service and subscription businesses. Vary the account map, contract formats and missing evidence so that a perfect score on one company gives no shortcut, and test which Muse configuration then misses fewer material findings.

### Further reading

Links checked December 1, 2026.

- [Revenue from Contracts with Customers](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/) (IFRS Foundation, 2014). Explains why service delivery and contract terms determine when revenue is recognized.
- [On the Nature of Due Diligence in a Search Fund Acquisition](https://som.yale.edu/sites/default/files/2025-04/On%20the%20Nature%20of%20Due%20Diligence%20in%20a%20Search%20Fund%20Acquisition%20FINAL_0.pdf#page=8) (Yale School of Management, 2022). Describes how deal teams use proof of cash and normalized earnings.
- [Understanding Quality of Earnings in M&A Transactions](https://www.grantthornton.ch/en/aktuelles/quality-of-earnings-in-ma-transactions/) (Grant Thornton). Describes the treatment of unusual revenue and expenses, cash conversion and working capital.
