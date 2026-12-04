# Filing 200 research abstracts under 508 topics with a decision model

A research catalogue files each paper under one primary topic so readers can search by subject, editors can find reviewers, and funders can track trends. OpenAlex, a free scholarly catalogue, sorts literature into 4,516 topics ([OpenAlex help: Topics](https://help.openalex.org/data/topics/)). Misfiling a paper hides it from searches, yet manual filing cannot keep up with millions of works, so catalogues classify automatically and send uncertain items to staff. Support desks and online shops face the same problem.

To see what makes this hard, imagine a paper titled "Stock market prediction using LSTM" that forecasts Microsoft's share price with a neural network. Choosing among four topics takes seconds. With 508 topics, each carrying a paragraph-long description, you have to narrow the list before picking.

One approach walks down the catalogue tree: pick one of 24 broad subfields first, then choose a topic inside it. On our stock-forecasting paper, the neural network clues can pull step one into Artificial Intelligence, leaving you to pick "Neural Networks and Applications". Meanwhile, "Stock Market Forecasting Methods" lives on another shelf, under Management Science and Operations Research. Picking the wrong shelf locks in a mistake step two cannot undo.

A second approach avoids that shelf trap by comparing the paper's text against all 508 descriptions and keeping the 25 closest matches from anywhere in the catalogue. Now "Stock Market Forecasting Methods" rises near the top, though a paper using unusual wording can still miss the shortlist.

A **decision model** is a language model built to answer a fixed-choice question instead of writing prose. Give it an abstract and allowed options, and it returns a probability for each option with no text parsing needed. If those probabilities match real accuracy, a team can file confident answers automatically and send the rest to staff. Because sending all 508 descriptions in one call is costly and requests above 255 options were reportedly rejected, the narrowing design shapes both accuracy and spend.

## The question and headline results

When an abstract must be filed under one of 508 topics and a decision model cannot inspect all 508 at once, which narrowing method files the most of 200 abstracts correctly for the money: a 25-topic similarity shortlist, picking a subfield first, or running a two-round tournament? And are its probabilities reliable enough to auto-file confident answers?

- Shortlist then choose led the test, matching OpenAlex's topic on 179 of 200 abstracts (89.5%) for \$0.29 per 1,000 abstracts, in one call taking under a second per paper. Trusting the closest similarity match alone got only 127 right.
- Locking into one subfield first fell to 153 of 200 after losing 39 papers at step one. Pooling the top three subfields (171) and running a full description tournament (172) came close enough that the gap could be chance on 200 papers, yet cost five and eighteen times as much.
- Unreadable replies were rare and did not change the ranking: only 5 of 1,000 model runs ended in an HTTP 502 refusal and count as wrong. Among readable replies, shortlist then choose still led at 179 of 199.
- Auto-filing shortlist-then-choose answers at 0.9 or above handled 173 of 200 papers automatically with 162 right (93.6%), sending 27 to staff. Even so, high scores run overconfident: near-certain replies were almost always right, while scores in the low 0.90s missed nearly three times in ten.

In practice, a team using shortlist then choose could auto-file about 86 in 100 papers and review the rest, with roughly 1 in 16 automatic filings differing from OpenAlex's topic. The main caveat is that target labels come from OpenAlex's own automatic classifier on 2020 to 2024 papers published before the model existed, so these scores are an upper bound for brand-new papers.

## How the test worked

The label set covers all 508 OpenAlex topics across Computer Science, Business, Management and Accounting, and Decision Sciences (24 subfields in total), joining each topic's name, description, and top keywords. We sampled 200 English journal abstracts from 2020 to 2024 with at least 80 words and high-confidence OpenAlex labels. Because those labels come from OpenAlex's automatic system rather than human editors, the test measures agreement with an existing catalogue rather than audited ground truth.

```mermaid
flowchart LR
    in["200 abstracts + 508 topics<br/>(24 subfields, 3 fields)"]
    emb["Free embeddings<br/>708 vectors"]
    A["A. Similarity only<br/>top 1 (0 calls)"]
    D["D. Shortlist then choose<br/>top 25 -> 1 call"]
    B["B1/B2. Tournament<br/>2x254 -> 16 finalists (2 calls)"]
    C["C1/C2. Subfield first<br/>24 subfields -> top 1 or 3 (2 calls)"]
    sc["Score vs OpenAlex topic<br/>1,000 model runs: 995 answered, 5 refused"]
    in --> emb
    emb --> A --> sc
    emb --> D --> sc
    in --> B --> sc
    in --> C --> sc
```

Every final decision call shows full topic descriptions and asks for one primary subject. The two tournaments split all 508 topics into halves of 254 and advance 16 finalists, using either topic names or full descriptions in round one. The two subfield-first methods score all 24 subfields first, then keep either the top subfield or the top three.

Embeddings are free on this provider, and decision-model input tokens cost \$0.10 per million with no output charge. Alongside accuracy and cost, we measure calibration error: the average gap between how sure the model says it is and how often it is actually right, where 0 is perfect.

### Worked example: `W4383504851`

The 2020 paper "STOCK MARKET PREDICTION USING LSTM" is filed by OpenAlex under Stock Market Forecasting Methods in Management Science and Operations Research. Shortlist then choose ranked that topic first among all 508 descriptions and picked it in one call at probability 1.0, in under a second.

Subfield first fell into the shelf trap. Step one gave Artificial Intelligence 0.50 and Management Science and Operations Research 0.48, so committing to the top subfield forced step two into Artificial Intelligence and picked Neural Networks and Applications. Pooling the top three subfields avoided that error by including both branches and picking the right topic at 0.94.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and call | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| OpenAI Decisions | `openai/gpt-6-luna-decisions-20261006` (in all 1,791 answered cache rows; requested undated) | OpenAI via OpenRouter Decisions HTTP API | Not published | No sampling settings; evidence and choice questions | Decision model under test |
| Llama Nemotron Embed VL 1B v2 | `nvidia/llama-nemotron-embed-vl-1b-v2:free` (no dated revision) | NVIDIA via OpenRouter free embeddings API | ~1B parameters; precision unrecorded | 512-dim unit vectors | Free embeddings for shortlist and baseline |

</details>

## Results and visuals

![Left: horizontal bars of top-1 accuracy for the six methods with 95% bootstrap intervals, red circles for top-5 accuracy and green squares for subfield accuracy; shortlist then choose is highest at 0.895. Right: top-1 accuracy against cost per 1,000 abstracts on a log scale for the five model-based methods, placing shortlist then choose at the top left.](figures/accuracy_vs_cost.png)

The left panel compares top-1, top-5, and subfield accuracy across all six methods, while the right panel plots accuracy against cost per 1,000 abstracts on a log scale for the five decision-model designs. Shortlist then choose sits alone in the top-left corner: highest accuracy, lowest spend, and fastest response.

| Method | Top-1 (of 200) | 95% range | Top-5 | Subfield | Refused | Readable | Cost / 1k | Sec / doc |
|---|---:|---|---:|---:|---:|---|---:|---:|
| Similarity only | 63.5% (127) | 56% to 70% | 85.0% | 77.0% | 0 | 127/200 | \$0.00 | 0.00 |
| Subfield first, top 1 | 76.5% (153) | 70% to 82% | 79.5% | 80.0% | 1 | 153/199 | \$0.84 | 2.46 |
| Tournament with names | 83.5% (167) | 78% to 89% | 89.5% | 91.0% | 0 | 167/200 | \$0.98 | 2.20 |
| Subfield first, top 3 | 85.5% (171) | 81% to 91% | 92.0% | 89.5% | 1 | 171/199 | \$1.56 | 2.60 |
| Tournament with descriptions | 86.0% (172) | 81% to 91% | 98.0% | 91.0% | 2 | 172/198 | \$5.25 | 2.50 |
| Shortlist then choose | 89.5% (179) | 85% to 94% | 95.0% | 95.0% | 1 | 179/199 | \$0.29 | 0.87 |

Shortlist then choose clearly beats similarity only and picking one subfield first. Its small lead over the three heavier designs could be chance on 200 papers, since those methods agree on most abstracts, yet shortlist then choose sends only about 2,900 input tokens per paper instead of tens of thousands.

Embeddings rarely rank the exact topic first (127 of 200), but they place it in the top 25 for 191 papers, and the decision model picks right on 179 of those. By contrast, picking one subfield first lost 39 papers at step one, often pulling applied machine-learning papers into Artificial Intelligence. In the tournament, full round-1 descriptions rescued more finalists yet gained only 5 extra wins for over five times the spend.

### Confidence and auto-filing

| Method | Calibration error | Accepted at 0.9+ | Correct among accepted | Wrong let through |
|---|---:|---:|---|---:|
| Subfield first, top 1 | 0.127 | 141 | 126 (89.4%) | 15 |
| Tournament with names | 0.100 | 165 | 152 (92.1%) | 13 |
| Shortlist then choose | 0.071 | 173 | 162 (93.6%) | 11 |
| Tournament with descriptions | 0.064 | 159 | 153 (96.2%) | 6 |
| Subfield first, top 3 | 0.058 | 145 | 138 (95.2%) | 7 |

At the 0.9 cutoff, shortlist then choose files the most papers automatically, while the description tournament and top-3 subfields let fewer errors through by sending more items to staff.

Every method is overconfident near the top of the scale, so these probabilities work better for ranking a review queue than as literal odds. For shortlist then choose, answers scored 0.99 or 1.0 were right 140 of 142 times, whereas answers from 0.90 to 0.98 were right only 22 of 31 times (71%). Because that 0.99 split was spotted after seeing these results, it needs checking on fresh papers before use.

## Where it went wrong

Shortlist then choose missed 21 of the 200 abstracts: 1 refusal whose topic was outside the shortlist, 8 readable shortlist misses, and 12 errors where the right topic was listed. Five of those 8 shortlist misses still scored 0.9 or above, because probabilities must sum to 1 across the 25 shown options and the model cannot flag a missing topic.

On "The Jordan Canonical Form of a Product of Elementary S-unitary Matrices" (`W3098763576`), embeddings ranked Matrix Theory and Algorithms 31st, behind topics on charcoal. Shortlist then choose picked Advanced Algebra and Logic at 0.94, while every full-tree method filed it right. Across the test, another design solved 8 of the 9 shortlist misses.

Some confident misses look like defensible disagreements with OpenAlex. On a multi-stage logistics and inventory paper (`W3005017983`), OpenAlex chose Risk and Portfolio Optimization, while shortlist then choose and both tournaments picked Supply Chain and Inventory Management at probability 1.0. That was the sole miss among 123 probability-1 replies, and a human editor could easily side with the model.

Four borderline papers fooled all five decision-model designs, including a blockchain consensus paper (`W4404257738`) that every model filed under Distributed systems and fault tolerance over OpenAlex's label.

The 5 refused runs came from 4 HTTP 502 errors on two medical papers and two non-research adverts in OpenAlex, including a Cisco exam-dump page (`W4226081738`) that was shortlist then choose's lone refusal. On genuine close calls, however, the review queue worked well: on an online fashion retail paper (`W4403827652`), confidence split nearly evenly at 0.51 vs 0.48, routing the paper straight to staff.

## Takeaways and limitations

What the evidence supports:

- Start with an embedding shortlist and a single decision call for large label sets; it gave the top accuracy at a fraction of the cost and latency.
- Avoid irreversible single-step trees, which lost nearly a fifth of papers before topic selection began.
- Make sure the shortlist catches more right topics before adding heavier calls: almost half of shortlist then choose's misses never reached the top 25, and expanding to 50 candidates catches 98% of them.
- Use probabilities to prioritize human review rather than as literal odds, and route HTTP 502 refusals to staff.

Limitations to keep in mind:

- The 2020 to 2024 abstracts and OpenAlex labels were public before this model existed, so accuracy is an upper bound for brand-new papers.
- Target labels come from OpenAlex's automatic classifier with no human audit of the 200 items.
- A 200-paper sample leaves roughly a 5-point uncertainty margin, and only one decision model, provider, shortlist size, and free embedding model were tested.
- The analysis was not preregistered, and the 0.99 split was spotted after seeing the results; full run notes and an earlier `text-embedding-3-small` cache run (182 of 200) live in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Full code, outputs, and charts are in [`01_decisions_api_500_label_classification.ipynb`](01_decisions_api_500_label_classification.ipynb). All cached Decisions responses (\$1.76 total) and free embeddings are included, so the notebook replays offline without an API key:

```bash
pip install -r ../../requirements.txt
jupyter nbconvert --to notebook --execute --inplace 01_decisions_api_500_label_classification.ipynb
```

A live run from an empty cache requires `OPENROUTER_API_KEY` (1,595 calls, roughly \$1.70). OpenRouter's free embedding endpoint may log submitted text, so avoid using it for private documents.

### Future work

- Audit the 200 abstracts with two human annotators to separate genuine model errors from disagreements with OpenAlex's automatic labels.
- Re-run shortlist then choose with 50 and 100 candidates and stronger embeddings to reduce shortlist misses.
- Test on 2,000 papers published after model release across all 4,516 OpenAlex topics, fitting the auto-file threshold on half the set and evaluating on the rest.

### Further reading

Links checked on 28 October 2026.

- [Decisions](https://developers.openai.com/api/docs/guides/decisions) (OpenAI API guide). Fixed-choice questions answered with probabilities instead of prose.
- [Submit a Decisions request](https://openrouter.ai/docs/api/api-reference/alphadecisions/submit-a-decisions-request) (OpenRouter API reference). Request format and endpoint used here.
- [Topics](https://help.openalex.org/data/topics/) (OpenAlex help). How OpenAlex builds its 4,516-topic tree and assigns silver labels.
- [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) (Guo et al., 2017). Expected calibration error and temperature scaling for overconfident models.
- [Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500) (Geifman and El-Yaniv, 2017). Coverage-accuracy trade-offs behind auto-accept rules.
