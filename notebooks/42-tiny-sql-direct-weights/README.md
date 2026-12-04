# Replicating direct weight writing in a tiny SQL generator

A request to list the names in a table called `users` has a short SQL answer: `select "name" from "users";`. A useful query generator must keep the exact table and column names it is given while placing keywords, quotes, and punctuation in the right spots. If the input switches to `products`, a query that still mentions `users` is wrong even when a SQL parser accepts its grammar.

Neural language models write text one token at a time, where a token is a word, character, or control marker. At each step, the network scores every candidate token and picks one until it hits a stop marker or length limit. Those scores come from the network's weights, numerical settings normally shaped by training on many examples.

This notebook tests the language-generation side of our replication of [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) (Takehi et al., 2026). Instead of training a tiny SQL generator, we give a larger teacher model the network blueprint and fixed word dictionary, then ask it to write all 2,208 editable weights directly as a plain list. The teacher cannot run code, read files, or search the web; our harness saves its numbers unchanged and tests the output.

Suppose a prompt names table `users` and columns `name,date`, where the right answer is `select "name","date" from "users";` followed by a stop marker. Switch the columns to `price`, and memorizing one query breaks: the model must copy names from its prompt and track its place in the query.

## The question and headline results

Can a tool-free teacher write 2,208 weights for a tiny transformer that generates `SELECT` queries matching the requested names? When raw weights fail, do ordinary decoding controls or explicit numerical guidelines on the weights produce working SQL?

- Sol initial matched 1 of 8 schemas only because it emitted one fixed query on every input and one exposed case matched it, leaving the other 7 readable but wrong. Sol revision, unbounded Astra, bounded Astra, and Nemotron 3.5 Super VL free all scored zero matches.
- Across 11 decoding settings on 123 synthetic schemas (1,845 outputs total), unbounded Astra scored 0 of 123 everywhere. Raw greedy decoding produced 95 readable-but-wrong `SELECT` queries and 28 unreadable outputs, while sampling and four-beam search produced zero readable queries.
- Unbounded Astra left 57.11% of its weights (1,261 of 2,208) at exact zero and spread the rest across roughly 51 orders of magnitude, collapsing its next-token probabilities into a flat 1-in-1,110 tie.
- Adding numerical guidelines cut Astra's exact zeros to 5.43% (120 weights), capped its largest value at 1.0, and passed every numerical check, yet bounded Astra still scored 0 of 16 with zero readable `SELECT` queries.

Every score separates unreadable or non-`SELECT` outputs from readable-but-wrong `SELECT` queries, because format tweaks can raise parseability without fixing name selection. Since every non-constant submission sits at a 0% floor, this test cannot rank the teachers as general models.

In practice, writing weights directly from scratch at this transformer size did not yield a usable SQL generator. The main caveat is scope: these exploratory, iterative runs used a tiny eight-wide, single-block transformer with no pretrained language core, so they do not test editing a model that already knows how to generate text.

![Readable wrong SELECT outputs versus unreadable outputs across eleven decoder conditions](figures/decoding_outcomes.png)

Every bar sits at zero exact matches: stricter decoders break repetition loops only by shrinking the readable-wrong slice, never creating a right answer.

## How the test worked

An untrained 10,000-weight baseline spent over 80% of its weights on word lookup tables and stayed near random guessing. To shrink the teacher's job to 2,208 editable numbers, we froze 55,500 precomputed 50-number GloVe word vectors across 1,110 tokens covering words, SQL keywords, punctuation, characters, and control markers. Those vectors capture word co-occurrence rather than how to generate sentences.

A shared adapter maps those frozen vectors into the single-block transformer's eight-wide internal state and back out again, paired with 64 position slots, layer normalizations, two-head attention, and a small feedforward block. Prompts look like `<BOS><TABLE>users<COLUMNS>name,date<SQL>` with a 32-token output cap on synthetic diagnostic schemas (8 to 16 in raw runs; 123 in the decoding sweep), with earlier examples shared in teacher feedback rather than held out.

```mermaid
flowchart LR
    I["Architecture + 1,110 tokens<br/>55,500 frozen values"] --> P["Tool-free teacher<br/>2,208 numbers"]
    P --> C["Save unchanged<br/>audit shape/finiteness"]
    C --> G["Synthetic schemas<br/>max 32 tokens"]
    G --> S["SQLGlot parse-only<br/>unreadable/wrong/match"]
    S --> D["Decoder sweep<br/>123 schemas; 1,845 runs"]
    S --> F["Feedback + priors<br/>bounded Astra"]
    F --> B["Raw greedy test<br/>16 schemas"]
```

Scoring uses SQLGlot 30.11.0 (SQLite parse-only, no live database) across three gates: 2,208 finite weights, a single readable `SELECT` query, and an exact match on the requested table and ordered columns with no extra clauses. Accuracy counts full schema matches (2 of 10 is 20%), keeping unreadable replies separate from readable-but-wrong ones.

Take measured case `example-2`, which asks for table `users` and columns `name,date`, with target `select "name","date" from "users";`. Sol initial emitted `select"name"from"data";`, which parses cleanly on the wrong table and scores readable but wrong. Unbounded Astra emitted `  select """-"login"     from loginloginlogin...` until hitting the 32-token limit, failing parsing as unreadable.

<details>
<summary>Models and settings</summary>

Teachers ran without tools, code execution, web search, skills or file access. An interrupted Astra `max` run and an overlong incomplete Nemotron 3 Ultra free reply are retained as non-scored failures.

| Teacher | Pinned version or ID | Provider and call | Published size/precision | Settings | Why included |
|---|---|---|---|---|---|
| GPT-6.1 Sol | `gpt-6.1-sol` (dated revision not exposed) | OpenAI, `codex exec` | Not disclosed | `xhigh`; tool-free; initial + revision | Initial editor and verbal-feedback test |
| GPT-6 Astra | `gpt-6-astra` (dated revision not exposed) | OpenAI, `codex exec` | Not disclosed | `xhigh` completed; `max` interrupted | Replacement editor and bounded-prior test |
| Nemotron 3 Ultra free | `nvidia/nemotron-3-ultra-550b-a55b:free` | NVIDIA, OpenRouter free | Not separately attested | Reasoning on; zero-price route | Free route; overlong incomplete reply retained |
| Nemotron 3.5 Super VL free | `nvidia/nemotron-3.5-super-vl-20261015` | NVIDIA, OpenRouter free | 120B total, 12B active; precision unknown | Reasoning on; zero-price route | Free route; valid but degenerate weights |
| Pythia-14m reference | `EleutherAI/pythia-14m` @ `cf967c0a9a04383db6f7b1108d86b2962634b4ac` | Local inspection only | 14,067,712 params; FP16 | No generation or training | Descriptive trained-weight reference |

</details>

## Results and visuals

None of the five completed submissions adjusted its output to match the supplied schema. Earlier runs used different case sets and feedback histories, so only the two Astra rows share the exact same 16 cases.

| Submission | Cases | Schema matches | Readable wrong | Unreadable/non-SELECT | Emitted EOS |
|---|---:|---:|---:|---:|---:|
| Sol initial | 8 | 1 | 7 | 0 | 8 |
| Sol revision | 12 | 0 | 0 | 12 | 12 |
| Astra unbounded | 16 | 0 | 11 | 5 | 0 |
| Astra bounded | 16 | 0 | 0 | 16 | 0 |
| Nemotron Super free | 16 | 0 | 0 | 16 | 0 |

![Weight magnitude distributions and exact zero rates comparing the unbounded SQL transformer, a successful 388-parameter MLP and Pythia-14m](figures/diagnostics/weight_profiles.png)

Unbounded Astra's nonzero weights spanned from roughly 2.20 × 10⁻²⁹ to 10²², with vanishingly tiny values in its shared word adapter. Raw next-token scores differed by almost nothing, so standard probability math rounded every token to a flat 1-in-1,110 tie. Greedy decoding could still compare tiny raw numbers directly, while sampling and four-beam search broke down completely.

Rescaling those tiny scores back to normal size let four-beam search parse 38 readable-but-wrong `SELECT` queries out of 123, yet it still matched zero schemas. Checking 123 canonical queries step by step explained why: the model ranked spaces and punctuation first more than half the time (776 of 1,350 spots), but ranked the requested table or column name first in just 3 of 368 spots and never once picked the stop marker first.

An independent NumPy replay matched all 32 Astra outputs exactly, ruling out a runner bug. Comparing the chart above against EleutherAI's trained Pythia-14m model, which has almost no exact zeros, and the working 388-weight ring classifier in [notebook 41](../41-direct-weight-mlps/), where 21.9% of weights are zero, shows that sparsity alone is not fatal. The real gap is functional: the weights never wired up name copying.

![Exact zero rates and maximum parameter magnitudes across five archived SQL submissions](figures/numerical_priors.png)

Next, we gave Astra four observed input-output pairs plus numerical guidelines for modest weight ranges, centered matrices, active layers, and balanced scaling. Astra rewrote 2,112 weights and cleared all 39 earlier violations, yet still produced zero readable `SELECT` queries on 16 schemas. In [notebook 41](../41-direct-weight-mlps/), by contrast, Astra hand-wrote a 6,570-weight digit recognizer that got 1,645 of 1,797 test images right.

## Where it went wrong

Archived completions in each submission's `raw_outputs.json` show four failure modes across stable case IDs:

1. On both `example-1` (`data`, column `name`) and `example-2` (`users`, columns `name,date`), Sol initial emitted the exact same string: `select"name"from"data";`. That matched `example-1` only by coincidence, while failing every other schema because the weights ignored the prompt.
2. After verbal feedback, Sol revision lost SQL structure completely. On `example-1`, it emitted `nudenudenudenudeeditionnude"""""asc"""asc"nudeislandnude"they"`, while Nemotron 3.5 Super VL free simply repeated `<BOS>` 32 times.
3. Unbounded Astra got trapped in repetition loops that decoders could not cure. On `example-2`, greedy decoding emitted `  select """-"login"     from loginloginloginloginlogin...`. A repetition penalty shifted the loop to `passworddownloadlistingsloginlogin...`, and blocking repeated three-token phrases yielded `  select """-"login"   asc from loginloginloginpasswordloginloginlistings...`, cutting parseability without recovering `users`, `name`, or `date`.
4. Passing every numerical guideline did not restore SQL. Bounded Astra emitted `university` followed by `miles` 31 times on `example-2`, `data(name)`, and `products(name,price)`, and emitted `lake` followed by `miles` 31 times on `subscribe(calendar)`.

## Takeaways and limitations

What the evidence supports doing:

- Report numerical checks, SQL parseability, and exact schema matches separately, since valid grammar hides total failure on requested names.
- Do not expect decoding tweaks or rescaled output scores to rescue weights whose internal token rankings miss prompt names.
- Treat weight-scale guidelines as numerical sanity checks rather than a substitute for task evaluation.
- Test simpler copying tasks or edits to an already trained model before asking a teacher to write a language transformer from scratch.

Limitations:

- These trials were exploratory and iterative, with earlier outputs shaping later feedback, decoders, and guidelines. Cancelled calls, malformed free runs, and full protocol history live in [`data/PROTOCOL.md`](data/PROTOCOL.md) and the [programme ledger](../41-direct-weight-mlps/data/replication_ledger.json).
- Submissions used different case sets and feedback histories, and bounded Astra replaced 2,112 values at once, preventing causal isolation or a fair teacher ranking.
- This tiny single-block transformer lacked a pretrained language core; unlike editing Qwen in Takehi et al. (2026), frozen GloVe vectors encode only word co-occurrence.
- Pythia-14m is a single descriptive reference checkpoint, and SQLGlot checks syntax and names without running queries on a database.

## Reproducing and further reading

All code, frozen embeddings, submitted weights, and cached outputs live in [42_tiny_sql_direct_weights.ipynb](42_tiny_sql_direct_weights.ipynb), `data/history/`, and `data/diagnostics/`. Install NumPy, matplotlib, SQLGlot 30.11.0, nbformat, nbconvert, and an IPython kernel, then replay offline with zero API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 42_tiny_sql_direct_weights.ipynb
```

Offline replay verifies all 32 Astra outputs in NumPy and rebuilds all figures locally. Historical teacher runs took 5 to 24 minutes each; `codex exec` CLI charges were not exposed, and OpenRouter Nemotron runs cost USD 0. The full GloVe and Pythia-14m downloads are omitted because the exact frozen subset and summary statistics are cached locally.

### Future work

- Compare direct weight edits on a small pretrained language model against writing a transformer from scratch on the same schema task.
- Test minimal copying or simple sequence tasks on hidden inputs before combining copying, column ordering, punctuation, and stopping.
- Increase internal width and separate the output layer while keeping the teacher prompt fixed, to test whether the shared eight-wide adapter blocks identifier ranking.

### Further reading

Links below were checked on November 3, 2026.

- [GloVe: Global Vectors for Word Representation](https://aclanthology.org/D14-1162/) (Pennington et al., 2014). Explains the fixed word representations used here and the difference between co-occurrence vectors and sequence modelling.
- [Using the Output Embedding to Improve Language Models](https://arxiv.org/abs/1608.05859) (Press and Wolf, 2017). Discusses tying input and output embeddings, the parameter-sharing choice in this tiny model.
- [Understanding the difficulty of training deep feedforward neural networks](https://proceedings.mlr.press/v9/glorot10a.html) (Glorot and Bengio, 2010). Motivates fan-in/fan-out scale priors while leaving functional correctness to evaluation.
- [PICARD: Parsing Incrementally for Constrained Auto-Regressive Decoding](https://arxiv.org/abs/2109.05093) (Scholak et al., 2021). Describes a grammar-aware decoding intervention that is distinct from the ordinary controls tested here.
- [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html) (Guo et al., 2017). Helps distinguish probability calibration from the diagnostic logit amplification used in the numerical study.
