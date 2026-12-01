# Matching records across a CRM and an accounting system

An order arrives at a distributor. A sales employee finds the customer in the sales system, but the account that should receive the invoice lives in the accounting system. “North Wharf Kitchen” in one system might appear as “North Whraf Ktchn” in the other. If the link is wrong, the invoice can go to the wrong account. If the software leaves the row unresolved, someone needs to inspect it before billing.

Customers are only one example. An address needs the right unit at the right street, and a sellable product can have several pack sizes under the same description. Each system assigns its own identifiers. Copying an identifier from the sales system into the accounting system does not establish a link between them.

## Illustrative example

Suppose the sales system lists “82 North Wharf Rd, Suite 12,” and the accounting system lists “82 North Wharf Road, 12.” A matching program can normalize the abbreviations, keep the number 12, and find that both systems describe the same delivery point. That is enough to attach the accounting address when the building and unit agree.

Now suppose the sales system omits the unit. The first search returns one record at the right street. Another search finds a second unit, so the address that looked like a clear match becomes a review item. In another case, searching by postal code might uncover a candidate that the street-name search missed. The value of looking again depends on whether it finds new evidence and whether that evidence distinguishes the candidates.

A spreadsheet-style matcher can make decisions once it has both lists. A harness does the work around the matcher. It reads each system, converts records into a common representation, ranks candidates and checks that an accepted link has enough evidence. It can also show a model a small shortlist, let the model choose a follow-up search and fetch the resulting records. Both approaches can use the same stored facts, so comparing them can show where the workflow changes the decision.

This study asks how well a two-system harness matches sales records to accounting master records, and whether a model that can request one targeted lookup makes better choices than the deterministic harness or its own initial decision.

## Study summary

The deterministic harness read 1,920 synthetic records from Salesforce and compared them with 2,021 master records read from QuickBooks. It used the local emulators and the same evaluation rows as Notebook 50. The harness got **1,617 of 1,920 dispositions right (84.2%)**, compared with 1,578 (82.2%) for the frozen Terra rules and 1,416 (73.8%) for fuzzy matching. It proposed 960 correct links and seven false ones, compared with 923 and 11 for the frozen rules.

On the same 48 sampled rows, the deterministic harness got **42 right**, versus 40 for Terra after its optional lookups and 41 for Muse Spark. Luna got 14 right under the strict format contract and 41 when two recoverable output-format errors were corrected. The reviews did not improve on the deterministic workflow in this sample. The biggest automatic gain was in SKU recovery. The result concerns a new matching policy on reused synthetic data and two local emulators.

## Contents

- [1. Setup and configuration](#1-setup-and-configuration)
- [2. Data and system mapping](#2-data-and-system-mapping)
- [3. Matching and interactive lookup](#3-matching-and-interactive-lookup)
- [4. Results](#4-results)
- [5. Worked cases](#5-worked-cases)
- [6. Limitations](#6-limitations)
- [7. Reproduction](#7-reproduction)
- [8. Future work and further reading](#8-future-work-and-further-reading)

```mermaid
flowchart LR
    S["Seeded incoming fixture<br/>1,920 rows"] --> A["Salesforce emulator<br/>Account and Product2"]
    G["Seeded reference fixture<br/>2,021 rows"] --> B["QuickBooks emulator<br/>Customer and Item"]
    A -->|"21 SOQL reads"| H["Normalize, rank, and check matches"]
    B -->|"10 paginated reads"| H
    H -->|"1,920 dispositions"| E["Grade from retained crosswalk"]
    H -->|"48 rows, 3 candidates each"| R["Model chooses an optional lookup"]
    R --> D["QuickBooks detail reads"]
    D --> T["Model revises within displayed candidates"]
    T --> E
    F["Frozen fuzzy and Terra-rule predictions"] --> E
```

For a single order, the Salesforce read produces the dirty source record with its native Salesforce ID. The harness compares its available fields to the QuickBooks master records, which have separate IDs. The model may ask for more candidate details and return an ID already displayed during the interaction. Only the grader uses the retained crosswalk to check that the QuickBooks ID represents the intended synthetic account, location or item.

## 1. Setup and configuration

The benchmark runs Salesforce and QuickBooks from the local [emulators project](https://github.com/k-sandhu/emulators). The notebook pins its source commit and starts fresh stores inside the Python process. The HTTP client sends requests to their normal-looking vendor URLs through an in-process router. Those requests therefore exercise the emulator’s API, credential checks, parsing and stored records. No vendor account or public server is required.

| Model | Requested version | Provider and route | Size and precision | Output setting | Why it is included |
|---|---|---|---|---|---|
| GPT-6.1 Terra | gpt-6.1-terra, dated backend unavailable | OpenAI · codex exec | Unpublished | Low reasoning effort | Same model family as the strongest frozen rule writer |
| GPT-6 Luna | gpt-6-luna, dated backend unavailable | OpenAI · codex exec | Unpublished | Low reasoning effort | Smaller comparison for candidate review |
| Muse Spark 1.3 | muse-spark-1.3, dated backend unavailable | Meta · muse exec | Unpublished | Low reasoning effort | Independent route on the same bounded task |

All reviewers receive the same initial contract, fields, candidate limit and one-lookup allowance. They can take different paths because each chooses its own lookup. The notebook’s seed fixes the reviewed rows. The setup, system mapping, matcher and grading are deterministic given the cached model replies.

## 2. Data and system mapping

The records come from Notebook 50’s held-out fixtures for the fictional distributor Harborline Provisions. That notebook built customers and products with a seeded enterprise data generator and derived address variants around shared buildings. This notebook reuses the records and retained identities so that comparing the methods does not depend on drawing a new test set. Its fixture contains the dirty source rows, the clean reference rows, the role of each row, and the cached original predictions. Only the harness operators and grader can see this full fixture.

| Domain | Salesforce records | QuickBooks references | Important differences |
|---|---:|---:|---|
| Customer | 640 Accounts | 847 Customers | Business name, city, postal code, phone and email |
| Address | 640 Accounts | 866 Customers | Street, unit, city and postal code |
| SKU | 640 Products | 308 Items | Description, pack, category and supplier code |
| Total | 1,920 | 2,021 | Separate identifiers on each side |

The source rows contain abbreviations, simple transpositions, deleted letters, missing values, formatting differences and fields copied from nearby records. Each domain has 160 light, 160 medium and 160 heavy cases, with 20 new entities among each block of 160. It also has 160 constructed ambiguities. In those ambiguous rows the generator removes the field that separates otherwise indistinguishable master candidates. For instance, two suite records can have the same street, city and postal code, and the incoming record has no suite. A correct operational disposition for either source row is to hold it for review.

The harness looks up all 1,920 rows. The interactive comparison uses a smaller, fixed batch of 48. Each domain contributes four rows per difficulty. The light, medium and heavy groups each include three rows with a target and one absent entity. The ambiguous group contributes four ambiguous rows. This gives the interaction sample 27 target-present rows, nine absent entities and 12 ambiguous rows. A separate comparison table shows how all three automatic methods perform on these same 48 rows. This keeps the model comparison paired even though the automatic methods run on every record.

### Where the fields live

The setup writes batches using Salesforce’s sObject Collections endpoint and QuickBooks’ batch endpoint. Salesforce accounts store the customer name and phone in their standard fields and store city and postal code in billing fields. For this fixture the billing email is stored in the account description because the projected Account schema has no standard primary email field. Delivery rows use billing street lines and billing locality fields. Product records use Name, ProductCode and QuantityUnitOfMeasure. The fixture uses the product description slot for the category label.

QuickBooks customers use CompanyName, billing address, primary phone and primary email. Address rows use the billing address object, with the unit retained on its second line. Items use Sku and a controlled naming convention that permits product variants, with the pack and category retained on separate lines in Description. The projection removes the fixture-specific names used to select seeded rows. It passes only the business fields to the matcher. In production, an integration would use the organization’s actual configured fields and join any required contact or shipping objects.

After seeding, the notebook uses a delegated reader and verifies that every returned business value equals the original fixture. It verifies source and master counts, row identities and the structure of each response. It then keeps the provider-assigned IDs on both sides. This separates a dropped field or failed write from a matching error. Create responses and the later reads establish that the data was persisted and retrieved through the two emulators. [Salesforce emulator](https://github.com/k-sandhu/emulators/blob/75fa6a9ca95fae0285e14f900199f6f992d5258c/docs/providers/salesforce.md) · [QuickBooks emulator](https://github.com/k-sandhu/emulators/blob/75fa6a9ca95fae0285e14f900199f6f992d5258c/docs/providers/quickbooks.md)

## 3. Matching and interactive lookup

The **fuzzy baseline** and **Terra frozen rules** are the two relevant Notebook 50 arms. The fuzzy baseline weights the first field twice as heavily and averages character similarity across available fields. It uses a minimum score and score gap. The Terra arm additionally applies reusable regex transforms and field-scoring rules written by Terra, including exact checks and some hard vetoes. Both sets of predictions are copied from the original run for the same incoming IDs. Their evidence came from files with the same business values now stored in the two systems.

The **emulator harness** reads those values through the APIs and applies a separately authored matching policy. The normalizer standardizes case, punctuation and known abbreviations. It removes familiar labels from unit numbers, handles common phone and postal formatting, and normalizes product and pack notation. This allows one policy to handle values such as “APT #103” and “103,” while keeping the unit number itself. The matcher computes character similarity for the primary text field and uses exact standardized comparisons for available supporting fields.

| Domain | Field weights in comparison order | Minimum score | Lead over runner-up |
|---|---|---:|---:|
| Customer | Name 4, city 1, postal 2, phone 3, email 5 | 0.79 | 0.075 |
| Address | Street 5, unit 4, city 2, postal 3 | 0.83 | 0.095 |
| SKU | Description 6, pack 3, category 1, code 3 | 0.81 | 0.095 |

A missing supporting field leaves the denominator. A known conflicting field lowers the score. The leading candidate also needs primary text similarity of at least 0.65. The score thresholds favor comparisons where strong overall evidence sets one candidate apart from its neighbor. In addition, the harness checks whether any reference record ties the recommended record on the normalized fields actually observed in the incoming row. If the visible fields cannot distinguish the two records, it sends the row to review. This safeguard applies to both the automatic policy and the interactive recommendations.

The reference snapshot stays inside the harness. It is obtained through ten paginated QuickBooks reads, and the harness computes fuzzy scores over it. The provider does not perform the fuzzy search. This is a viable approach when an authoritative table is small enough to cache and its refresh policy meets business needs. A larger deployment could replace the in-memory ranker with an indexed candidate service, while keeping the same comparison and scope checks.

The **initial model pass** receives one domain batch of 16 incoming rows. Each row carries its Salesforce ID, the deterministic recommendation and the three highest combined candidates. The model returns a provisional decision and can request one of three typed searches. The request states the task and response contract. It includes no known answers, benchmark role, ground-truth IDs or full master listing.

| Lookup | What the harness ranks first | Example |
|---|---|---|
| Identity | Exact known phone/email, unit/postal, or item code | Find candidates with the stated contact or item identifier |
| Text | Primary character-similarity score | Find the closest street or item description |
| Secondary | Exact city/postal or pack/category | Find candidates in the same locality or same pack |
| Skip | The interaction stops searching for that row | Preserve the initial evidence |

For a selected search, the broker reranks candidates using only the approved strategy. It resolves up to four IDs through QuickBooks record reads and passes those returned fields to the next model call. The **interactive pass** gets the same initial evidence plus the chosen search results and provisional choice. It can keep the choice, change it to a displayed ID, or hold for review. The tool contract does not expose arbitrary queries, record edits, connector credentials or system files. The program bounds the number of reads and logs the search intent, returned IDs, response sizes, and any scope failures. The model CLI itself uses an empty workspace with shell and web disabled.

```mermaid
flowchart LR
    A["16 Salesforce rows<br/>3 candidate QuickBooks rows each"] --> B["Terra, Luna or Spark · CLI<br/>provisional ID and lookup intent"]
    B --> C["Broker validates one allowed intent per row"]
    C -->|"identity, text, secondary"| D["QuickBooks GET<br/>up to 4 candidate details"]
    C -->|"skip"| E["No extra records for this row"]
    D --> F["Same model · CLI<br/>revised ID or review"]
    E --> F
    F --> G["Validate displayed IDs and hold indistinguishable links"]
    B --> I["Grade provisional decisions"]
    G --> J["Grade revised decisions"]
```

Each domain’s second call waits for that model’s first reply and all requested QuickBooks reads. The other models can proceed independently. Native IDs in the request are data, rather than code or permission to perform a lookup. The same input and initial shortlist support the comparison between the two phases. A second call could also reconsider an answer with no new evidence, so the model-phase difference includes both reconsideration and the lookup. The per-row ledger shows which changed decisions had new candidate records.

### How a decision is scored

A correct disposition is a correct positive link, or review when the entity is absent or deliberately indistinguishable. For example, if three of five source rows have a resolvable target, and a method links two correctly, accepts one wrong candidate, and holds the two other rows appropriately, it gets four of five dispositions right. It recovers two of three eligible links. Its link precision is two of three proposed links. These measures matter together because a matcher can improve its precision by declining more cases.

The grader counts a failed provider call or a missing or unusable row response as unreadable. A readable decision that chooses a different identity or holds a record with a known eligible target is a wrong decision. The main accuracy denominator includes both. The readable-only score is shown separately whenever provider access affects a comparison.

## 4. Results

The left panel shows correct dispositions over the complete set. The right repeats the three automatic methods on the same 48 rows shown to the models and adds their original and interactive decisions. Read the panels separately because their denominators differ. The bars count correct dispositions. The tables distinguish positive links from decisions to hold a case.

![Correct dispositions for the deterministic harness and frozen controls on 1,920 rows, and for all methods on a 48-row model sample. The deterministic harness scored 1,617 and 42 respectively.](figures/harness_results.png)

### Automatic matching across all records

| Method | Correct dispositions | Correct links / 1,260 | False links | Link precision | Unresolved positives |
| --- | --- | --- | --- | --- | --- |
| Fuzzy baseline | 1416/1,920 | 765 | 13 | 98.3% | 491 |
| Terra frozen rules | 1578/1,920 | 923 | 11 | 98.8% | 331 |
| Emulator harness | 1617/1,920 | 960 | 7 | 99.3% | 296 |

The emulator harness gets 1,617 of 1,920 dispositions right, or 84.2%, compared with 1,578 (82.2%) for the frozen Terra rules and 1,416 (73.8%) for the fuzzy baseline. Its 960 correct links recover 76.2% of the 1,260 eligible positives. The frozen rules recover 923 (73.3%) and the fuzzy baseline recovers 765 (60.7%). The harness also makes seven false links, against 11 and 13, giving it 99.3% precision among the 967 links it proposes.

On the same rows, the harness fixes 251 dispositions and loses 50 compared with the fuzzy baseline. Against the frozen Terra rules it fixes 68 and loses 29. The net gain of 39 consists of 37 additional true links and two additional absent rows held. The three methods hold all 480 constructed ambiguities for review, which puts that disposition check at its ceiling.

| Domain | Fuzzy baseline | Terra frozen rules | Emulator harness |
| --- | --- | --- | --- |
| Customer | 379 links, 4 false | 370 links, 4 false | 358 links, 0 false |
| Address | 84 links, 2 false | 267 links, 1 false | 265 links, 1 false |
| Sku | 302 links, 7 false | 286 links, 6 false | 337 links, 6 false |

The net link gain over Terra’s rules comes mainly from SKUs. Recovery rises from 286 to 337, with six false links for each method. The harness recovers 12 fewer customers and two fewer addresses. It also eliminates the four false links in the customer domain under the original rules. The tradeoff is a larger number of legitimate customers to review in exchange for fewer incorrect links. Whether that tradeoff is worth it depends on the relative expense of an incorrect account link and a manual check.

The harness gets all 480 light-case dispositions right. It recovers 370 of 420 linked medium cases, compared with 351 for the frozen rules, and 170 of 420 heavily corrupted cases, compared with 174 for the frozen rules and 194 for the fuzzy baseline. Normalization helps with routine format problems. Missing and copied discriminators still weaken or distort the evidence. The general fuzzy baseline accepts more heavy-case positives and also accepts more false links across the whole run. Each domain and severity therefore needs its own check before deploying a policy.

### Interactive review on the same 48 records

| Method | Correct dispositions / 48 | Correct links / 27 | False links | Unreadable | Readable accuracy |
| --- | --- | --- | --- | --- | --- |
| Fuzzy baseline | 36 | 15 | 0 | 0 | 75.0% |
| Terra frozen rules | 41 | 20 | 0 | 0 | 85.4% |
| Emulator harness | 42 | 21 | 0 | 0 | 87.5% |
| Terra initial | 40 | 19 | 0 | 0 | 83.3% |
| Terra interactive | 40 | 19 | 0 | 0 | 83.3% |
| Luna initial | 40 | 19 | 0 | 0 | 83.3% |
| Luna interactive, strict | 14 | 7 | 0 | 32 | 87.5% |
| Muse Spark initial | 40 | 19 | 0 | 0 | 83.3% |
| Muse Spark interactive | 41 | 20 | 0 | 0 | 85.4% |
| Luna interactive, repaired | 41 | 20 | 0 | 0 | 85.4% |

The deterministic harness gets 42 of 48 dispositions right, including 21 of 27 true links. Every initial model pass gets 40 of 48 right. After one optional lookup, Terra stays at 40 and Muse Spark rises to 41. After syntax-only repair Luna also reaches 41. For the nine absent and 12 deliberately ambiguous sample rows, every readable reply withholds the link. No readable decision makes a false link. The small sample is at the ceiling for false-link precision. Its differences come from eligible links left at review and, under the strict contract, unreadable outputs.

Terra’s unchanged score includes one gain and one loss. Muse gains one from its initial answers and finds one target that the deterministic policy leaves at review. It also leaves two correct automatic links at review. The syntax-repaired Luna decisions add one correct link over the initial pass and leave one correct automatic link at review. All reviewers see the deterministic recommendation. These results measure the incremental behavior of a reviewer given that recommendation.

The strict Luna score of 14/48 includes 32 unreadable row responses. The readable-only figure is 14/16, or 87.5%, on the one valid batch. The other replies have a quote and closing brace after an otherwise complete decision object. The sensitivity analysis removes only that pair of trailing characters when the remaining entire JSON document parses. It reapplies the same scope and ambiguity checks. The revised reading is 41/48, one below the deterministic harness. No choices were regenerated. The strict drop came from response format.

### What the extra lookups contributed

| Model | Identity | Text | Secondary | Detail reads | Rows with new candidates | Target in candidates, before → after |
| --- | --- | --- | --- | --- | --- | --- |
| Terra | 17 | 8 | 4 | 80 | 18 | 25/27 → 26/27 |
| Luna | 22 | 7 | 0 | 53 | 11 | 25/27 → 26/27 |
| Muse Spark | 16 | 8 | 5 | 76 | 17 | 25/27 → 26/27 |

Each model chose 29 lookups and skipped 19. New candidates appeared for some rows, and the initial top three already contained the eligible target for 25 of the 27 positives. Each reviewer’s chosen searches increased that coverage to 26, including rows where the final model held the case. The new alternatives can help a model interpret a target that was already present.

The interaction made 209 QuickBooks detail reads across three reviewers. The largest gains in this experiment came from deterministic normalization and scoring over all 1,920 rows. Model review brought small changes on its 48 rows. Selective escalation is a possible next test because a reviewer may recover a difficult match and may also undo a correct automatic choice.

The three reviewers made no observed CLI tool calls. The broker performed the reads from their typed suggestions. All post-seed requests were GETs. Readable replies in the cache chose IDs from their own displayed lists. A scope test in the notebook confirms that unsupported intents and IDs are rejected. The journal records the method, endpoint, phase, response size and status.

## 5. Worked cases

### A search adds alternatives for a shortened product description

Held-out SKU **Q100345** comes from Salesforce Product2 ID **01t5g0000000117AAA**. It says “Pork,” pack “25 lbs BAG,” with no category or supplier code. The saved source history identifies the original as Pork Loin in a 25 LB BAG, fixture ID M755504. QuickBooks created that record as Item **43**.

The harness standardizes the package string and ranks Item 43 first. The score is 0.7436 and the lead over the second candidate is 0.2198. The score falls below 0.81, which is required for automatic linking. The first Muse reply contains this exact decision entry for the Salesforce record.

```json
{"01t5g0000000117AAA":{"decision":"REVIEW","lookup":"text"}}
```

The broker reranks by description and issues four QuickBooks detail reads. One is /v3/company/9341569385067351/item/43. The returned item details distinguish different packs of Pork Loin.

| QuickBooks ID | Description | Pack |
|---|---|---|
| 43 | Pork Loin | 25 LB BAG |
| 115 | Pork Loin | 12/1 LB |
| 158 | Pork Loin | 6/10 LB |
| 208 | Pork Loin | CASE |

The lookup adds three alternatives that share the description and differ in pack. Item 43 was already visible. Muse revises its decision to the string “43.” The grader resolves it through its private crosswalk and awards one correct disposition for the row. This case illustrates how another search can add useful context even when it repeats the best candidate. Across the 48 rows Muse gains one positive over its initial decisions and still has one fewer correct disposition than the deterministic harness.

### Suite normalization repairs a routine address

Address **Q100070** reads “6225 Garnet vAe,” unit “Suite 104,” no city and postal code 89100. The reference is “6225 Garnet Ave,” unit 104, Las Vegas, postal code 89100, QuickBooks customer **1135**. After removing the suite label, the harness can use the matching unit and postal code while tolerating the street transposition. It returns 1135 with score 0.9369 and a lead of 0.3078. The fuzzy baseline leaves the row at review. Terra’s frozen rules and the emulator harness recover the same correct address. The API integration preserves the suite data, and the rules do the matching work.

### A copied code points to the wrong SKU

Heavy SKU **Q100526** reads “unslt Btuter,” category DAIRY, code SKU-81440, with no pack. The true product is Unsalted Butter in a 4/5 LB pack with code SKU-04333. The supplied code belongs to a 25 LB BAG variant sharing the same product description and category. All three automatic methods choose the wrong variant. The emulator harness gives it a score of 0.96.

An exact product code is often strong evidence. In this case the code is copied and the field that could contradict it is absent. That causes the harness to select the wrong sellable case despite a high confidence score. The full harness makes four wrong links to existing entities, all in SKUs. A good aggregate score leaves this risk visible in the failure breakdown.

### A new location should stay unlinked

Address **Q100379** says “8336 Garnet dR,” unit 103, Las Vegas, postal code 89117. That unit is absent from the master. QuickBooks **1518** shares the unit, city and a similar street name. It represents “6225 Garnet Ave,” postal code 89100, so it is a different site. Another candidate is at the right building with unit 101. The harness sends the row to review with a top score of 0.6531 and a lead of 0.0145. The older Terra policy links the different street. On all 180 absent cases, the harness incorrectly links three. Monitoring these errors separately shows when a system may hide genuinely new entities behind plausible records.

### Perfect visible agreement can still leave a tie

Ambiguous address **Q100259** contains “7133 Pinecrest Pkwy,” Houston, postal code 77013, and no unit. QuickBooks candidates for units 103 and 104 agree on every visible field. The stored hidden identity points to unit 377, which also shares the same visible fields. The harness’s top similarity is 1.0 and its lead is zero. The correct operational result is review. Every automatic method holds all 480 rows of this design. A stronger search can find more units, but it cannot supply the missing unit number.

### A second pass can lose a good answer

Customer **Q101991** says “ridgewater pizz,” Indianapolis, postal 46252-7195, phone (317) 555-0187. Its master is Bridgewater Pizzeria, QuickBooks customer **87**. The deterministic suggestion and Terra’s initial decision both choose 87. Terra skips the lookup for this row. The revised reply switches to review with no new candidate evidence. It gains a different link on Q100198, so the net score stays constant. A workflow that reconsiders every row can undo a correct assignment even with a sound initial candidate.

These cases were selected from logged transitions to illustrate successful extra evidence, routine cleanup, a copied identifier, a legitimately new row, a constructed tie and a revision that regresses. The total counts and the subgroup tables show the frequency of each outcome. The cases show why the particular decisions made sense or failed.

## 6. Limitations

The deterministic results use old held-out rows from Notebook 50. The new policy was written before looking at its outcomes on this run, but the known findings from the first notebook shaped the choice of normalizations and fields, especially suites and pack sizes. This is a paired comparison on reused data and needs an independent feed or another generator to estimate out-of-sample performance.

The emulator run validates API integration under the pinned local implementation. It does not estimate real SaaS latency, authentication failures, rate limits or the behavior of organizations’ custom schemas. The fixture uses particular standard fields as containers and contains no sensitive production data. Round-trip equality shows that values were preserved. Live source records can have different encodings, sparse objects and visibility rules.

The full harness gains or losses combine a new normalization and scoring policy with an API integration. Both paths have the same business fields. Any move in coverage comes from the matching and review behavior, since the connector checks verified the same input values. The services add operational work and a way to fetch live details. They do not create a second independent source for the correct answer.

The 48 model-reviewed rows are balanced for coverage and have more absent or ambiguous rows than the full evaluation. The results are descriptive for these rows and the observed availability. A few changed dispositions can move the rank. The interaction design gives one lookup per row. It leaves open whether another search or a human verification would help.

The resolver processes a frozen snapshot. There is no concurrent writer updating the accounting records during this run. The follow-up details are live reads inside the emulator, but most add another candidate or confirm stored fields that were already available to the harness. A service with fresh transactions or independently maintained account identifiers could offer much more useful evidence, as well as more inconsistency.

## 7. Reproduction

Install the local emulator package from its pinned source revision and the notebook’s Python dependencies. Start in this experiment folder. The default run recreates the two transient service stores, executes the local API reads, scores the comparisons and replays the saved CLI responses. It uses the included fixture and needs no other experiment checkout.

```shell
python -m pip install "emulators @ git+https://github.com/k-sandhu/emulators.git@75fa6a9ca95fae0285e14f900199f6f992d5258c"
python -m pip install jupyter matplotlib numpy rapidfuzz requests
python -m nbconvert --to notebook --execute --inplace 51_emulator_fuzzy_matching_harness.ipynb
```

An intentional new model run uses an authenticated CLI and **NB51_COLLECT=1**. **NB51_CODEX_BIN** and **NB51_MUSE_BIN** can point to the corresponding executables. The default mode performs no fresh model calls. Use a separate folder for new attempts to preserve the original sample and transcripts.

Setup uses 97 write requests and one QuickBooks account query. Scoring and model lookups use 240 read requests after seed, with 31 for the base data and 209 for interactive details. Local token minting is setup outside these API journal counts. The 18 usable CLI requests have prompts of 9,734 to 17,415 characters, including up to 16 rows and their bounded candidate evidence. Their combined provider-reported input was 354,839 tokens, including cached input and CLI context. The raw cache also retains eight provider rate-limit responses. No separately billed API calls were made. [API counts](data/api_counts.csv) · [Usage](data/usage.json) · [Format sensitivity](data/format_repair.json)

[Notebook](51_emulator_fuzzy_matching_harness.ipynb) · [Fixture](data/fixtures.json) · [Sample](data/review_sample.json) · [Per-row decisions](data/decisions.csv) · [Scores and stratification](data/scores.csv) · [Paired transitions](data/paired.csv) · [Lookup audit](data/model_lookups.json) · [API journal](data/api_journal.json) · [Model cache](data/cache/) · [Protocol](data/PROTOCOL.md)

## 8. Future work and further reading

Links checked December 1, 2026.

### Future work

- Run the same two-system integration on a different generator and a second business domain. Measure whether the SKU gain and the heavy-case shortfall persist on customers and products that the original handbook and rules did not inform.
- Route only unresolved cases to a reviewer and use a selective promotion rule when a new source field is found. Compare correct links and review cost with the current all-row revision, which occasionally discards a valid automatic link.
- Add more genuinely independent verification sources, such as a warehouse pack record or a confirmed unit from a shipping location. Measure how often a new fact resolves one of the ties that today’s candidate lookup cannot break.
- Run a same-evidence second-call control with a validated output schema. Compare it with the optional search to measure the contribution of the lookup separately from mere reconsideration and response formatting.

### Further reading

- [sObject Collections](https://developer.salesforce.com/docs/platform/api-rest/guide/resources-composite-sobjects-collections.html) (Salesforce, checked 2026). Explains the collection API used to seed incoming records in fewer calls.
- [QuickBooks provider guide](https://github.com/k-sandhu/emulators/blob/75fa6a9ca95fae0285e14f900199f6f992d5258c/docs/providers/quickbooks.md) (Sandhu, 2026). Documents the emulator’s delegated tokens, query syntax and batching at the version used here.
- [Deep Entity Matching with Pre-Trained Language Models](https://arxiv.org/abs/2004.00584) (Li et al., 2020). Describes a learned pair matcher that could replace the hand-authored candidate scoring module.
- [Using ChatGPT for Entity Matching](https://arxiv.org/abs/2305.03423) (Peeters and Bizer, 2023). Examines how model prompts, examples and matching guidance affect the underlying pair decisions.
