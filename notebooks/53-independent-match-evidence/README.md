# When a second record can resolve a fuzzy match

A distributor receives an address reading “82 North Wharf Road” with no unit number. The delivery master has records for units 12 and 14. Comparing more street spellings will keep returning the same building. A receiving note recording that the delivery went to unit 12 would change what the dispatcher can conclude.

Other records have the same problem. A customer name can identify several branches of a business. A product description can identify the family without identifying the sellable pack. A second source is useful when it supplies the field that separates the candidates. It saves the manual work of asking somebody to verify the order, and it can prevent a wrong charge or shipment.

## Illustrative example

Suppose the receiving note was written yesterday and says unit 12. A separate support record is four months old and says unit 14. The dispatcher can compare the dates and look for any other evidence of a move. If the newer note is credible, the missing unit can be matched to a master row with a unique address.

Now suppose both records repeat only the street. The unit is still unknown. A workflow that searches every available system can use more time while leaving the original question unresolved. Also, a newer note can contain a copied or incorrect unit. Evidence dates are useful clues, but a low age is no guarantee that the record came from the right customer or order.

Notebook 51 gave reviewers another way to search the same reference master. That found additional candidates, but models did not beat the deterministic workflow on the reviewed rows. This experiment changes what a lookup can return. It supplies an operational field omitted from the incoming record, gives some rows a plausible stale value, and gives others an empty or redundant answer.

The study asks two questions. How much does one independently generated verification record improve the automatic workflow, and does selecting one with a model help more than asking the same model to look at the original evidence again?

## Study summary

A fresh 720-row synthetic test across Salesforce and QuickBooks compared the frozen harness with two policies for reading an independent operational record. Choosing the most recent source raised correct decisions from **452 to 675**, adding **228 correct links and 18 false links**. A fixed receiving lookup had 566 correct decisions and the same total of 22 false links as the most recent-source policy.

On the 36 paired review rows, Terra rose from 15 correct decisions on the same-evidence pass to **32** with its requested lookup. Luna rose from 15 to **27**. The date-based rule got all 36 right on this small sample. New information helped the models, but date-based routing made better use of these structured sources. Recent stale records remained a source of errors in the full population.

## Contents

- [1. Setup and configuration](#1-setup-and-configuration)
- [2. Fresh records and verification sources](#2-fresh-records-and-verification-sources)
- [3. Routing and comparison](#3-routing-and-comparison)
- [4. Results](#4-results)
- [5. Worked cases](#5-worked-cases)
- [6. Limitations](#6-limitations)
- [7. Reproduction](#7-reproduction)
- [8. Future work and further reading](#8-future-work-and-further-reading)

```mermaid
flowchart LR
    A["Fresh generator seed<br/>720 incoming records"] --> B["Salesforce Accounts and Products"]
    M["1,472 reference entities"] --> Q["QuickBooks Customers and Items"]
    V["1,026 operational confirmations<br/>receiving and support"] --> S["Salesforce Cases"]
    B --> R["Frozen matching rules<br/>accept or review"]
    Q --> R
    R -->|"only rows held for review"| D["Fixed or latest source"]
    R -->|"36 paired review rows"| L["Model selects one source"]
    S --> D
    S --> L
    D --> G["Score against known identities"]
    L --> G
    R --> G
```

For one incoming order, the harness recovers the business fields from Salesforce and compares them with QuickBooks reference records. If the original workflow leaves the row open, a case from receiving or support may supply missing evidence. The evaluator retains the known fixture identity and scores the disposition once the rule or model decides whether to attach a master record.

## 1. Setup and configuration

The notebook starts new, isolated Salesforce and QuickBooks stores using the same pinned emulator revision as Notebook 51. The systems communicate through their standard HTTP routes using an in-process client. Seed writes load synthetic accounts, products and verification cases. Runtime lookup calls use delegated credentials and read operations. The score is computed from the known fixture lineage.

| Model | Requested version | Provider and route | Size and precision | Output setting | Role |
|---|---|---|---|---|---|
| GPT-6.1 Terra | gpt-6.1-terra, dated backend unavailable | OpenAI · codex exec | Unpublished | Low effort, constrained JSON | Compare focused lookup with the same-evidence pass |
| GPT-6 Luna | gpt-6-luna, dated backend unavailable | OpenAI · codex exec | Unpublished | Low effort, constrained JSON | Lower-tier comparison on the identical paired queue |

Two kinds of comparisons use the same field projections. The deterministic policies run on all 720 incoming rows. The model comparison uses a 36-row subset selected from the original workflow’s review queue. The seeds fix both the generator and the review sample, so another run can reconstruct the exact rows before replaying the cached decisions.

## 2. Fresh records and verification sources

The underlying fictional distributor is Harborline Provisions. The enterprise data engine generated a new instance with seed 524017 at a scale of 1.4. The notebook applies the same general sources of corruption as the earlier study. Some strings have abbreviations or changed punctuation. Other records have an omitted phone, suite, pack or supplier code, or a plausible value copied from another record. The new generator seed provides fresh rows. It still represents the same type of distributor and the same family of synthetic errors.

| Domain | Incoming rows | Master records | Verification fields that can distinguish neighboring identities |
|---|---:|---:|---|
| Customer | 240 | 612 | Callback phone and billing email |
| Address | 240 | 617 | Delivery unit and postal code |
| SKU | 240 | 243 | Pack and supplier code |
| Total | 720 | 1,472 | Native QuickBooks IDs are assigned after seeding |

Each domain has 80 ordinary links with medium or heavy corruption, 60 links whose distinguishing fields are hidden in the incoming row, 40 entities absent from the master and 60 records that remain ambiguous after lookup. In the second group, two master variants share the visible fields and a current operational record can supply a discriminator. In the final group, both sources together convey no useful discriminator. The two groups can look alike before the lookup.

The incoming records and verification records are stored separately in Salesforce. Incoming entries use Account or Product2. Verification entries are Salesforce Cases owned by the delegated reader. The case subject contains a source and date. Its description holds the operational fields, without a master ID or expected decision. QuickBooks stores the corresponding master customers, delivery locations and inventory items. Setup checks that the original raw and master fields survive the projections.

The generator creates 1,026 present confirmation records. A present record may be current, stale or redundant. A current record contains the true operational fields. A stale record contains fields from a similar reference record. Most stale records have old dates and some look recent, a deliberate test of the freshness rule. A redundant confirmation repeats the primary name, street or description without supplying a discriminator. An unavailable record has no Salesforce Case for that route. The model sees which dated records exist but receives their field values only through its selected lookup. The true current and stale labels are kept for evaluation.

The ordinary and absent groups contain mixtures of availability patterns. The resolvable group is balanced across four receiving/support combinations. In some cases the current confirmation is in receiving and support is missing or stale. In others receiving is missing or stale and support has the current record. The indeterminate group permits one redundant record with the other source unavailable. These proportions are a feature of this stress test rather than estimates from live operations.

## 3. Routing and comparison

The starting matcher is the frozen Notebook 51 policy. It cleans routine text variants, combines primary text similarity with exact comparisons of supporting fields, and requires a minimum score and a margin over the next candidate. It holds a possible match when the observed fields cannot distinguish records with identical visible values. Those settings are reused without fitting them to the new dataset.

All links accepted by the starting matcher remain accepted in the deterministic experiments. Only unresolved rows can acquire a new link. This avoids the regression observed in Notebook 51, where a model could discard a correct automatic link merely by reconsidering it. It also means that this experiment cannot repair an incorrect link that cleared the original threshold.

The fixed policy attempts a receiving lookup for each row left at review. The date-based policy chooses the most recent existing case from receiving or support. Both accept a link only when three conditions are met. The case must be no more than 45 days old, the supplied fields must match exactly one reference entity after normalization, and the primary text must have similarity of at least 0.65. A confirmation that repeats only the primary field does not qualify. Missing information keeps the row at review. Choosing the newest date is a general policy with no access to the generator’s current or stale labels.

The model path starts from the same review population and uses a fixed sample of 12 rows per domain. Each group includes three ordinary records held by the matcher, four potentially resolvable records, two absent records and three irreducible cases. The sampling rule uses the scenario only to balance this evaluation. Scenario and correct identity stay outside the model request. A prompt contains the incoming fields, up to three candidates, source dates and the automated suggestion. The model submits a provisional decision with one optional lookup intent.

Two new sessions then receive that same provisional decision and prompt context. The same-evidence session sees no verification value. The lookup session receives the requested Salesforce Case’s payload and up to three matching QuickBooks details. The instruction and response schema are the same in these two branches. The model in either branch can return a displayed candidate or review. When an initial candidate is indistinguishable from another on the original observed fields, the output gate permits the link only with a fresh, unique verification match for that candidate.

```mermaid
flowchart LR
    A["12 review rows in one domain"] --> B["Same model · CLI<br/>provisional decision and optional source"]
    B --> C["Same model · CLI<br/>second pass with same evidence"]
    B --> D["Read one selected Salesforce Case<br/>then scoped QuickBooks details"]
    D --> E["Same model · CLI<br/>second pass with new evidence"]
    C --> F["Validate schema and displayed candidate IDs"]
    E --> F
    F --> G["Grade paired gains and losses"]
```

The initial answer controls the context of both second calls. For a row that skips a lookup, the two payloads for that row are identical. Sessions do not share working state. The model receives no actual API credentials, unrestricted queries, write operations, filesystem or shell. A constrained response schema requires a source ID, a decision and a typed lookup value for each row. The notebook separately validates duplicate and unknown IDs, out-of-shortlist decisions and the source scope. The Python controller performs the HTTP requests.

Accuracy counts correct links and correct decisions to hold an absent or irreducible row. A resolvable row left at review remains a missed link even in the starting arm, since the desired decision is achievable once the relevant verification is presented. In a four-row example with two true links, one absent entity and one irreducible case, finding one link and correctly withholding both no-link cases gives three correct decisions, one recovered link and no false links. Fabricating a positive link for either no-link case counts as a false link. Provider failures and unusable replies are reported separately. Paired gains and losses compare decisions on the same rows.

## 4. Results

The left panel counts the 720 complete-set dispositions for the frozen matcher and the two source-selection policies. The right panel repeats those methods on the 36 baseline-review cases and adds the three phases per model. The denominators differ. Use the following tables to separate correct positive links from correctly withheld rows and false links.

![Two panels comparing rules on all 720 rows and the rules and models on a paired 36-row review sample. Latest-source rules have 675 and 36 correct decisions, respectively.](figures/verification_results.png)

### Full queue

| Method | Correct decisions / 720 | Correct links / 420 | False links | Precision among proposed links |
| --- | --- | --- | --- | --- |
| Frozen matcher | 452 | 152 | 4 | 97.4% |
| Fixed receiving source | 566 | 271 | 22 | 92.5% |
| Most recent source | 675 | 380 | 22 | 94.5% |

The frozen matcher gets 452 of 720 dispositions right (62.8%). Receiving-only verification increases that to 566 (78.6%), and choosing the latest source increases it to 675 (93.8%). The latest-source policy adds 228 correct links to the original 152. It also adds 18 false links, taking the total from 4 to 22. Of those 18 new false links, five concern entities absent from the master. The other 13 point to another existing identity. Every one of these new false links follows a stale confirmation with a recent date.

| Scenario | Frozen matcher correct | Receiving only correct | Most recent source correct |
| --- | --- | --- | --- |
| Ordinary linked rows | 152/240 | 181/240 | 209/240 |
| Resolvable only with verification | 0/180 | 90/180 | 171/180 |
| Absent entities held | 120/120 | 115/120 | 115/120 |
| Irreducible cases held | 180/180 | 180/180 | 180/180 |

The largest useful difference is in the deliberately resolvable group. The original evidence identifies none of those 180 links, receiving alone recovers 90, and the most recent source recovers 171. With the newest case, eight still link to the wrong identity and one remains in review. The extra reads cannot solve an irreducible row. Every deterministic arm withholds the link on all 180 such rows, which places that part of the comparison at its ceiling.

The date-based policy chooses 284 receiving records and 280 support records from the 564 reviews. It encounters 330 current, 54 stale and 180 redundant records. It assigns 228 correct links after reading current records and attaches 18 wrong links after reading stale ones. The fixed policy attempts 564 lookups and reads 386 present records. Its 119 correct new links and 18 false new ones correspond to 137 total assignments. The two source-selection strategies have the same budget of one attempted lookup per review. Their actual number of Salesforce reads differs because some fixed-source records are absent.

Compared with the fixed policy, the latest-source policy gains 115 correct dispositions and loses six on individual rows. Its net gain is 109, or 15.1 percentage points. The 95% percentile interval from 1,500 bootstrap draws clustered across 389 primary identities is 12.3 to 17.9 points. Each draw resamples identity groups within each domain, keeping rows for that identity together. The interval describes variability within the synthetic trial. It does not establish the reliability of production source dates.

The increase in coverage comes with higher risk per proposed link. The starting matcher has 97.4% link precision (152 of 156) and the most recent-source workflow has 94.5% (380 of 402). The newest-source workflow offers more correct links at the same false-link count as the fixed verification policy. Compared with making no verification, it would require monitoring source quality before using an additional link for billing or shipping.

### Paired model review

| Method | Correct decisions / 36 | Correct links / 21 | False links | Unreadable |
| --- | --- | --- | --- | --- |
| Frozen matcher | 15 | 0 | 0 | 0 |
| Fixed receiving source | 27 | 12 | 0 | 0 |
| Most recent source | 36 | 21 | 0 | 0 |
| Terra initial | 15 | 0 | 0 | 0 |
| Terra same evidence | 15 | 0 | 0 | 0 |
| Terra selected lookup | 32 | 17 | 0 | 0 |
| Luna initial | 16 | 1 | 0 | 0 |
| Luna same evidence | 15 | 0 | 1 | 0 |
| Luna selected lookup | 27 | 12 | 1 | 0 |

On the same 36 review rows, the no-lookup harness correctly withholds the 15 absent or irreducible decisions and misses 21 linkable cases. The date-based deterministic rule gets all 36 right on this particular sample and has reached the ceiling here. Its full-set result, which includes recent stale traps, is more informative about reliability.

Terra gets 15 of 36 right in its initial and same-evidence phases, then 32 with its selected lookup. It improves 17 cases and loses none versus its same-evidence answer. Luna starts at 16, falls to 15 on reconsideration alone, then rises to 27 with its selected lookup. The paired control-to-lookup comparison has 12 gains and no losses. Luna’s false link occurs in both second passes on a row for which it skips the lookup. The availability of a second call by itself does not explain either model’s improvement.

Terra requests 36 case reads and Luna requests 28. The broker issues 39 QuickBooks detail reads across their selected lookups. Source dates and related candidate fields are enough to support many correct links, but the model still needs to interpret and act on them. The deterministic policy makes the most of these structured fields in the sampled cases. The sample is too small for a model ranking outside this trial.

All 18 completed model replies fit the constrained schema and contained readable decisions. There were no recorded unsupported source choices, out-of-scope IDs or CLI tool calls. Terra’s address verification took two provider-rate-limit retries before its usable response. The raw failures are cached separately under their attempt keys. Keeping those transport failures distinct from wrong links avoids overstating the model’s knowledge or understating its ability to follow the output contract.

## 5. Worked cases

### A support record identifies the missing suite

Address **Q101259** reads “5478 Hawthorn Ter,” Detroit, postal code 48220, without a unit. Its expected master is M109627, unit 359. The starting policy holds the row because it has no observation separating units. The receiving case was recorded May 26, 2026 and names unit 101. On the October 16 matching date that case is older than 45 days, so the fixed policy leaves the row open.

The most recent source is the support case dated September 27. It contains unit 359 and postal code 48220. The broker finds exactly one candidate with both fields and plausible street text, QuickBooks ID **1282**. It returns that ID. The grader maps it to M109627, so the latest-source arm gains one correct link and one correct disposition. Twenty-seven address cases exhibit this same pattern of a support choice recovering a resolvable link that the fixed policy leaves pending.

### A current-looking confirmation leads to the wrong pack

SKU **Q101118** contains “Basmati Rice” in category dry goods, with neither pack nor code. The expected product is an 80-count pack with item code ALT-20050 (master M455355). The latest receiving case instead says 25 LB BAG and SKU-51163. The case date, September 28, passes the freshness rule. It identifies exactly one real neighbor in the catalog, QuickBooks ID **61**, so both automatic lookup policies attach the wrong SKU.

The issue is the origin of the evidence. The generator copied the neighboring variant into the case. The workflow can verify that the values match an existing item, but the fields it reads are wrong for this shipment. This is one of eight wrong links made by the newest-record policy in the 180-row resolvable group.

### Reading another case confirms the street but never supplies the unit

Address **Q100629** contains “1312 Beacon Ct,” San Diego, postal code 92174 and a blank unit. The hidden origin is unit 104, but the visible record fits multiple units. Receiving has no record. A current support case repeats the street and nothing else. The correct action remains review. Terra reads the support case and correctly holds the row. Luna skips the lookup and also holds the row. The two methods consume different amounts of information and produce the same operational decision.

### A verified callback number repairs a copied customer field

Customer **Q100753** says “Cedr Point grl Baltimore,” Houston, and phone (713) 555-0133. Its correct master is Cedar Point Grill Baltimore, QuickBooks ID **287**, with phone (713) 555-0157. A support record dated October 12 supplies that phone and a matching billing email. Both models initially hold the case. Both keep it in review when asked to reconsider the same evidence. After the lookup, they choose 287. The match gains one correct link for each model. The receiving-only rule also resolves this row because its own September 24 case carries the same independent values.

The case differs from simply changing a spelling. The shortened name and city alone did not settle which contact details to trust. The comparison gained an exact email and phone from the additional record. Those fields supplied fresh business evidence that the baseline could not use.

### An incorrect lookup can hide an absent customer

Customer **Q101308** says “Vantgae bstr,” Indianapolis, and has a Vantage Bistro billing address in its email. Its master entry is deliberately absent. The receiving case, dated September 27, instead identifies an Apex Bistro email and phone. The automatic verification policies find a unique plausible reference and falsely attach QuickBooks ID **401**. The original rule had held the row. Five of 120 absent customers, locations and products are falsely attached by the latest-source policy. A current-looking verification record can introduce a link where review was the safer choice.

### The model can reconsider a correct choice without new evidence

SKU **Q100610** comes in as “Baby Carots” with a 4 x 5 lbs pack, a missing category and supplier code SKU-26180. The correct item is QuickBooks **134**, the 4/5 LB pack of Baby Carrots with code SKU-92038. A current support case contains that actual code. The deterministic latest-source policy chooses 134. Luna’s initial response also names 134, but it skips the lookup and changes to ID **125** in both second-pass branches. Terra requests the support case and sees item 134 but leaves the conflict at review. The case shows how the model can leave useful evidence unused, or decline a link that the structured rule can recover.

These examples were selected from the saved transitions to show correct resolution, recent stale evidence, an irreducible case, an absent identity and a model regression. The per-group tables quantify the frequency of each type rather than treating any one example as typical.

## 6. Limitations

The fresh seed varies records and errors within the same synthetic data engine. It does not estimate what will happen in a distributor’s live customer or product systems. The linkable cases with independent verification were constructed so a current record can often provide the missing value. Their occurrence rate in an operational queue is unknown.

Receiving and support records are generated from known truth or a plausible neighbor. This gives a controlled comparison of signal quality. Production sources can share the same error, and separate systems can copy one another’s values. The examples of recent stale records are stress tests, not a prevalence estimate. The frozen deterministic workflow also keeps its existing mistakes whenever it already made a link.

The model sample has 36 deliberately balanced review rows. Totals describe this sample. They cannot rank models reliably or show how a different review population would respond. The two final passes increment the session separately, so a row can change decisions by chance even when the extra lookup returns nothing. The comparison estimates the effect of offering a requested lookup under this small, fixed protocol.

The cluster bootstrap groups records by domain and normalized primary identity. It describes variability across groups in this generated dataset. It does not account for uncertainty in the data design, source freshness or the usefulness of a real verification feed.

## 7. Reproduction

Install the emulator at the pinned revision and the notebook dependencies. Start in this directory. The standard execution regenerates the trial from its source extract, recreates both local systems, reads their records and replays the frozen model replies. It requires no model network calls and no other notebook checkout.

```shell
python -m pip install "emulators @ git+https://github.com/k-sandhu/emulators.git@75fa6a9ca95fae0285e14f900199f6f992d5258c"
python -m pip install jupyter numpy rapidfuzz matplotlib requests
python -m nbconvert --to notebook --execute --inplace 53_independent_match_evidence.ipynb
```

For a deliberate new CLI collection, set **NB53_COLLECT=1** and use an authenticated runner. **NB53_CODEX_BIN** can point to the native Codex executable. New replies change the model-selected lookups and their cache keys, so use an independent working folder. The protocol records the generator settings and any recoveries.

The final cache contains 18 usable calls and two transient rate-limit responses. The usable prompts contain 7,995 to 14,210 characters and cover only 12 rows each. Terra used 156,308 reported input tokens and Luna used 150,177, including cached tokens and CLI context. There were no separately billed API requests. All emulator operations ran in-process. The read counts exclude setup token minting. [Read counts](data/api_counts.json) · [Usage](data/usage.json) · [Paired bootstrap estimates](data/bootstrap.json)

[Notebook](53_independent_match_evidence.ipynb) · [Source extract](data/source_extract.json) · [Trial cases](data/cases.json) · [Verification fixtures](data/verification_fixture.json) · [Per-row decisions](data/decisions.csv) · [Scores](data/scores.csv) · [Paired changes](data/paired.csv) · [Verification audit](data/verification_audit.json) · [Model cache](data/cache/) · [Protocol](data/PROTOCOL.md)

## 8. Future work and further reading

Links checked December 1, 2026.

### Future work

- Add a second, genuinely independent operational feed and corroborate values across sources where possible. Measure whether agreement detects recent stale values without discarding too many of the 171 correctly resolved rows.
- Vary the proportion of recent stale cases and the date cutoff. Plot extra correct links and false links for different source-failure rates to estimate when a one-lookup policy is worth running.
- Let the controller stop early or request both records when the first conflicts with a strong incoming identifier. Measure the change in false links per additional API call.
- Run the paired study on another generator and on much larger review samples. Oversample plausible recent stale conflicts so the model comparison measures incorrect decisions as well as recovered links.

### Further reading

- [Data Set Generator Program generate.py](https://users.cecs.anu.edu.au/~Peter.Christen/Febrl/febrl-0.3/febrldoc-0.3/node70.html) (Christen et al., 2005). Describes seeded synthetic errors and known identity pairs for comparative linkage experiments.
- [Deep Entity Matching with Pre-Trained Language Models](https://arxiv.org/abs/2004.00584) (Li et al., 2020). A learned text matcher would supply an alternative initial shortlist for the same verification trial.
- [Using ChatGPT for Entity Matching](https://arxiv.org/abs/2305.03423) (Peeters and Bizer, 2023). Studies the effect of matching context and instructions when a language model decides whether entities are the same.
- [Salesforce emulator guide](https://github.com/k-sandhu/emulators/blob/75fa6a9ca95fae0285e14f900199f6f992d5258c/docs/providers/salesforce.md) (Sandhu, 2026). Documents the Case and record access used for the operational confirmations.
