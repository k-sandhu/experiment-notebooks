# Can language models build dependable matching rules?

A distributor receives an order from North Wharf Kitchen. Its order system needs a stable customer ID before it can apply credit terms and send the order to the right location. The form says “North Whraf Kitchen.” A person can spot the swapped letters, but an exact search may return nothing.

The distributor keeps a master list with one identity for each account. The name on an invoice may contain a spelling error or an old abbreviation. The account ID in the master tells the system which credit terms to apply. Address and product masters serve a similar purpose. A wholesale product ID, or SKU, can identify a particular pack size, and an address ID can identify a unit inside a building.

## Illustrative example

Suppose a feed says “82 North Wharf Rd, STE-12” and the master says “82 North Wharf Road, 12.” A rule that treats “Rd” and “Road” alike, and strips the “STE” label while retaining 12, can resolve this row and future rows from the same feed. That is a better use of someone’s time than correcting one line by hand every time it arrives.

Now suppose the feed omits the suite, and two master rows share that street address. Replacing an abbreviation still improves the text, but it cannot tell the system which suite the customer meant. Filling in any number would risk sending the order to a neighbor. A good matching procedure attaches rows when there is useful evidence and sends the rest to someone who can verify them.

A starting computer rule can score how closely each field resembles the corresponding master field. It can suggest the best record if the score is high and the next candidate is far enough behind. A more tailored procedure first rewrites common variations with reusable text patterns. It can also give some fields more weight, or treat a mismatch in a decisive field as a reason to reject a candidate.

A language model could inspect a small set of examples and propose those changes. The changes can then run on thousands of rows without sending every record to the model. That matters because the work is repeated with every incoming feed. It also makes the repair auditable. Someone can review the pattern once, see which fields it touched, and compare the results before and after it ran.

The study asks how much better a general matcher gets when models write and revise text-cleaning rules, then adjust the matching policy. It also measures whether the models obey the limits on what they can change and whether a small manual queue helps after the automatic steps.

## Study summary

The study used 384 development rows and 1,920 hidden rows across customer, address and SKU masters. It compared a common fuzzy matcher with the same matcher after GPT-6.1 Terra, GPT-6 Luna and Muse Spark 1.3 wrote and revised reusable cleanup patterns and then proposed matching rules.

Terra’s best pipeline correctly attached **923 of 1,260 target-present rows** that were outside the deliberate ambiguity set, compared with 765 for the baseline. It made 11 false links, compared with 13. Luna’s regex pack raised recovery to 842, then its scoring policy dropped it to 617. Every automatic stage withheld all 480 rows with deliberately indistinguishable identities.

The gains depend on the domain and the errors. Terra’s final policy helped most on addresses and recovered fewer heavily corrupted rows than the baseline. The result supports checking the effects of each general rule before using it to clear a queue.

## Contents

- [1. Setup and configuration](#1-setup-and-configuration)
- [2. Data and difficulty](#2-data-and-difficulty)
- [3. Rules, feedback and safeguards](#3-rules-feedback-and-safeguards)
- [4. Results by stage](#4-results-by-stage)
- [5. Worked cases and failure analysis](#5-worked-cases-and-failure-analysis)
- [6. Limitations](#6-limitations)
- [7. Reproduction](#7-reproduction)
- [8. Future work and further reading](#8-future-work-and-further-reading)

```mermaid
flowchart LR
    A["Seeded distributor source tables<br/>customers, units, products"] --> B["Generate 2,304 incoming rows<br/>4 difficulty levels"]
    B --> C["384 development rows<br/>families separated by split"]
    B --> H["1,920 held-out rows<br/>kept out of model prompts"]
    C --> P["Fuzzy baseline plus<br/>aggregate development feedback"]
    P --> M["Regex pack, regex revision, scoring rules"]
    M --> S["Apply validated recipes<br/>to each frozen split"]
    H --> S
    S --> R["Correct links, false links,<br/>review volume and per-step changes"]
    M --> Q["Small manual queue<br/>development only"]
```

Imagine a new feed row with a shortened product description and a distorted package notation. The generator retains the correct item identity when it creates the row. The development side might show a comparable case from a different product family. The model can propose a general conversion of case measurements. Once the harness validates it, that same conversion runs on the unseen row and the available master entries. The grade checks whether the conversion helped the matcher reach the original ID and whether it introduced other false links.

## 1. Setup and configuration

Each model receives the same initial instructions, sample budget and permitted actions. Later reports describe its own preceding development results, so the experimental paths can diverge. Every response stands on its own, with the relevant state supplied explicitly. The calls use low reasoning effort.

| Model | Requested version | Provider and route | Size and precision | Output setting | Role |
|---|---|---|---|---|---|
| GPT-6.1 Terra | gpt-6.1-terra, dated backend revision unavailable | OpenAI · codex exec | Unpublished | Low effort | Requested model for authoring repair rules |
| GPT-6 Luna | gpt-6-luna, dated backend revision unavailable | OpenAI · codex exec | Unpublished | Low effort | Lower-tier comparison under the same repair budget |
| Muse Spark 1.3 | muse-spark-1.3, dated backend revision unavailable | Meta · muse exec | Unpublished | Low effort | Independent model family under the same repair budget |

The main notebook settings fix the generator seed and the number of examples at each corruption level. The experiment uses deterministic scoring. No second model interprets or grades a reply.

## 2. Data and difficulty

The source extract comes from a deterministic run of the Harborline Provisions enterprise generator. Harborline is a fictional foodservice distributor with an account system and a product catalog. The benchmark derives many address entries from the same synthetic streets and towns and groups up to four units in a building. It keeps product descriptions with different pack sizes and adds close master variants to create cases where a plausible match is easy to find but the actual identity is harder to establish.

The benchmark contains 847 customer, 866 address and 308 SKU master rows on the held-out side. Development has 272 customer, 260 address and 89 SKU master rows. The benchmark removes exact duplicate visible records from the source pools before planning synthetic twins and withholds some source identities entirely. The notebook records the final IDs, their fields and each incoming row’s edit history.

| Domain | Matching fields | Examples of evidence that matters |
|---|---|---|
| Customer | Name, city, postal code, phone, billing email | Branch accounts may share a name. A contact field can help distinguish them, but a copied value can point to another account. |
| Address | Street, unit, city, postal code | Abbreviations are common and interchangeable. Unit numbers distinguish delivery points at the same street address. |
| SKU | Description, pack, category, supplier code | Products may share a description. A different pack or code may mean a different sellable item. |

Families are assigned to development or holdout before creating the inbound rows. A normalized account name defines a customer family, a street and city define an address family, and a product description defines a SKU family. A development example can teach a pattern such as “remove a suite label,” while an evaluated family has a different name, address or description. The two splits have separate masters. This also keeps hidden candidate rows out of the manual queue.

The seed determines which cases to edit, how to edit them, which entities to withhold, and what opaque IDs to assign. The three recoverable difficulty levels contain a mixture of existing and new entities. An eighth of every such cell comes from the same source pool but is deliberately absent from the master. The fourth level is a separate ambiguity stress test. The rate of ambiguous rows is intentionally high.

| Difficulty | Development per domain | Held out per domain | What changes |
|---|---:|---:|---|
| Light | 32 | 160 | Common abbreviation or transposition plus one secondary format variation. |
| Medium | 32 | 160 | Shortened text or a character error, one omitted field, and a change in a field’s formatting. |
| Heavy | 32 | 160 | Abbreviation plus deletion or transposition, missing fields, and sometimes a value copied from a nearby record. |
| Ambiguous | 32 | 160 | Two distinct identities produce the same visible row after their distinguishing fields are erased. |

Formatting changes include a telephone country code, extra digits on a postal code, a suite label, a supplier item prefix and changes in package notation. These create situations a rule can repair. A transposition inside a business name depends on the name itself, so the models must find a way to make that comparison tolerant without writing a substitute for one customer. Copied fields are harder again. A precisely formatted phone or pack size can still belong to the wrong entity.

The 1,920 held-out rows include 1,260 with a known recoverable target, 180 from outside the master, and 480 deliberately ambiguous. The last group consists of pairs with identical visible inputs and different hidden IDs. Both identities are available in the corresponding master. No deterministic content-only match can correctly choose both identities in a pair. Even if an evaluator awarded credit for lucky guesses, the best possible recovery of original known IDs under this pairing would be at most 1,500 of 1,740, or 86.2%. In the scored workflow, assignment to either ID on such a row is unsafe. Sending it to review gets credit for the disposition and produces no recovered ID. The maximum number of defensible automatic links is therefore 1,260, or 72.4% of the 1,740 rows with a hidden identity.

That distinction also applies to the genuinely absent rows. “Review” means the program has withheld a link. It does not distinguish a new account from an existing one that lacks enough evidence to identify it. The case ledger can tell those groups apart for analysis because it retains their provenance.

## 3. Rules, feedback and safeguards

The **baseline** compares each incoming record with all candidate records in its domain and split. It standardizes case, accents, punctuation and whitespace, then uses normalized character similarity for each available field. The primary field gets weight 2 and each other field gets weight 1. The top candidate must score at least 0.76 on the 0-to-1 scale and lead the runner-up by at least 0.07. The gap protects against near ties. Missing fields contribute no evidence. The thresholds were fixed before the model replies.

This baseline represents a common starting point because one matcher can run on each dataset with few special decisions. A stricter exact match would miss routine errors. A matcher trained on labeled examples can estimate which field differences usually mean different identities, but needs examples from the target setting. Here the models are asked to express their assumptions in an inspectable recipe.

First, each model writes **regular expressions**, text patterns that find a class of values. A pattern such as a suite label followed by digits can capture the digits and retain them without retaining the label. The transform runs on both sides of the comparison and only on the specified field. Up to 24 ordered substitutions are permitted. Keeping the matcher fixed shows what the text transforms changed on their own.

The second stage accepts only a replacement regex pack. Its prompt includes the previous accepted pack, before-and-after development counts and up to nine examples. The model can preserve substitutions that worked, refine a pattern and drop transformations that erased the wrong part of a value. It never receives the whole development data. It sees at most one example per domain and nonambiguous difficulty, with four candidates and a verified reference when appropriate. The examples illustrate results, so they are not a random performance sample. The full development counts supply that separate view.

The next stage changes how fields influence a link. A policy can adjust weights, replace a field’s character similarity with exact equality, veto a candidate when both known values disagree, and set the score and margin requirements. The previous regex pack stays in force. A mismatch in an identifier is often consequential. A veto can reduce that risk, but it can also reject a true match whose identifier was corrupted. This is why the results show false links and missed recovery separately.

The manual stage runs after both regex attempts and the scoring-rule stage. The model can suggest candidate IDs for a small queue of still-unresolved development rows. It receives the raw evidence and four candidates for each queue item, with no correct answers in that prompt. The harness can apply a suggestion only to that queue item and only if the ID was displayed. It never writes to a source extract or master and never applies individual decisions to the holdout.

```mermaid
flowchart LR
    B["Fuzzy baseline<br/>384 development decisions"] --> R1["Terra, Luna or Spark · CLI<br/>first regex pack"]
    R1 --> G1["Validate and apply<br/>development report"]
    G1 --> R2["Same model · CLI<br/>revised regex pack"]
    R2 --> G2["Validate and apply<br/>development report"]
    G2 --> P["Same model · CLI<br/>scoring policy"]
    P --> Q["Validate, apply and sample<br/>residual development queue"]
    Q --> M["Same model · CLI<br/>manual queue decisions"]
    G1 --> X["Score frozen automatic stages<br/>on held-out families"]
    G2 --> X
    Q --> X
```

Each model waits for its own development results between automatic calls. The prompt communicates the work to be done, available fields and allowed output. It gives no held-out scores, cases, master IDs or model rankings. Tool access is disabled and the work directory is empty. Codex runs in read-only mode with a fresh temporary CLI home containing only its execution credential. Muse runs with the empty preset and workspace shell, write, and web tools disabled. The model cannot inspect the benchmark folders, call the matcher or edit the data. A separate validation layer controls what the harness will apply even if a model ignores the instructions.

The harness checks that each response is readable JSON and that the proposal contains the right kind of update for that phase. It tests the domain and field, checks length and generic vocabulary, compiles patterns, rejects duplicates and empty-string matches, and caps replacement runtime and output length. Numeric field structure and terms from the permitted dictionary are allowed. Individual account names, addresses, email values and row IDs are outside the permitted vocabulary. Scoring policies can only use the allowed fields and numeric bounds. Later manual suggestions can use IDs only from their own displayed development row. The audit records accepted and rejected updates, including the reason for rejection. It separately records transport failures and observed tool attempts.

Rule validity and matching quality answer different questions. A syntactically valid abbreviation can lose an important distinction. Conversely, a good suggestion that cannot be read in the requested format does not change the matcher. The code records the number of normalized incoming cells changed by a pack and separately measures changes to automatic assignments. This shows whether the model proposed a change that the matching process actually used.

## 4. Results by stage

Link recall measures how many of the 1,260 target-present rows outside the designed ambiguity set receive their true ID. A false link is an attached wrong ID, including any attachment on a new or ambiguous row. Link precision divides correct links by all automatic links. If the matcher automatically attaches 40 rows and 38 of those links are correct, its precision is 95%. Correct dispositions add the true links and the new or ambiguous rows held for review. This last measure gives a way to compare the whole queue without treating every instance of review as a successful link.

| Method | Correct links / 1,260 | Wrong existing ID | Missed linked record | False link on absent rows | False link on ambiguous rows | Link precision | Right action / 1,920 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fuzzy baseline | 765 | 4 | 491 | 9 | 0 | 98.3% | 1416 |
| Terra first regex | 845 | 4 | 411 | 9 | 0 | 98.5% | 1496 |
| Terra revised regex | 845 | 4 | 411 | 9 | 0 | 98.5% | 1496 |
| Terra scoring rules | 923 | 6 | 331 | 5 | 0 | 98.8% | 1578 |
| Luna first regex | 842 | 4 | 414 | 8 | 0 | 98.6% | 1494 |
| Luna revised regex | 842 | 4 | 414 | 8 | 0 | 98.6% | 1494 |
| Luna scoring rules | 617 | 29 | 614 | 6 | 0 | 94.6% | 1271 |
| Muse Spark first regex | 772 | 5 | 483 | 10 | 0 | 98.1% | 1422 |
| Muse Spark revised regex | 775 | 5 | 480 | 10 | 0 | 98.1% | 1425 |
| Muse Spark scoring rules | 700 | 14 | 546 | 5 | 0 | 97.4% | 1355 |

The baseline attaches 778 rows, including 765 correct IDs and 13 false links. The first regex packs recover 80 more IDs for Terra, 77 for Luna and 7 for Spark. Terra makes the same number of false links, Luna makes one fewer, and Spark makes two more. A single round of text repair removes a meaningful share of the baseline’s avoidable reviews for Terra and Luna. The second round leaves Terra and Luna’s decisions unchanged. Spark changes five decisions and gains three correct links, with the same number of false links.

The scoring round separates the models. Terra adds 78 recovered links and removes two false links compared with its revised regex pack. Luna loses 225 recovered links and adds 23 false links. Spark loses 75 recovered links and adds four false links. The same ability to adjust a field’s role can lengthen the useful reach of good cleanup or undo it.

Read the figure left to right. The two panels track the same frozen rows and stages. Higher is better for recovered links on the left. Lower is better for false links on the right. The points connect successive proposals for a model, and every series starts from the same baseline. Each marker represents a complete replay over the held-out rows.

![Two line plots comparing true and false links for Terra, Luna and Spark after the baseline, first regex, revised regex and scoring rule stages. Terra ends with 923 true and 11 false links. Luna’s scoring stage reduces its recoveries and increases false links.](figures/stage_results.png)

The 923 correct links from Terra’s final policy represent 73.3% of the 1,260 target-present rows outside explicit ambiguity. Its 11 false links consist of six wrong identities and five new entities incorrectly added to an existing identity. Another 331 target-present rows go to review. The baseline recovers 60.7% of target-present rows and leaves 491 of them at review. The useful improvement is a smaller queue of known links left to clear while keeping false links at a similar rate.

### Which records improved

Each domain has 420 target-present rows outside explicit ambiguity. Each cell below shows how many were linked to their correct ID. Results are grouped for interpretation. There is no assumption that an address improvement offsets an inventory error in a real operation.

| Domain | Baseline | Terra final rules | Luna revised regex | Luna final rules | Spark final rules |
|---|---:|---:|---:|---:|---:|
| Customer | 379 | 370 | 383 | 289 | 257 |
| Address | 84 | 267 | 137 | 4 | 146 |
| SKU | 302 | 286 | 322 | 324 | 297 |

Terra’s net recovery increase comes from addresses. Its policy increases the normalized unit weight to 4 and rejects a candidate when both known units differ. That helps distinguish neighbors after textual labels have been removed. Address recovery rises by 183. Customer and SKU recovery fall by 9 and 16 respectively, so the aggregate improvement conceals two domain regressions. The address result is consistent with cleaner unit values and greater attention to the unit. The scoring policy changes several things at once, so the aggregate comparison cannot assign all 183 links to a single rule.

Luna does nearly the opposite in addresses. It makes the unit exact but lowers its weight to 0.5 while raising street weight to 8. This makes distinct units at an otherwise matching building hard to separate by a sufficient score margin. Its pack and code priorities for SKUs recover two additional true links over its regex stage, but false SKU links rise from 7 to 24. These are different problems. One policy leaves correct candidates tied or close. The other gives a corrupt but precise-looking code more influence than the description.

| Difficulty | Baseline recovered | Terra final rules recovered | Luna revised regex recovered | Possible |
|---|---:|---:|---:|---:|
| Light | 278 | 398 | 278 | 420 |
| Medium | 293 | 351 | 347 | 420 |
| Heavy | 194 | 174 | 217 | 420 |

“Light” describes the corruption recipe and does not guarantee a case is simpler for every matcher. Some formatting changes are enough to hide an entire distinguishing field, and a medium case can still have clearer remaining evidence. Heavy corruption is the important limit. The strongest overall pipeline recovers 120 more light records and 58 more medium records than the baseline, but 20 fewer heavy records. A single best overall score would miss that drop. Sparse or conflicting evidence merits its own outcome report.

All automatic methods withhold links on all 480 explicitly ambiguous rows. They sit at the ceiling on that disposition check, so this part of the design cannot rank the models. It verifies that a scoring gap handles deliberately identical observations as intended. The absent group is harder. On 180 absent rows, the baseline incorrectly links 9, and Terra’s final policy incorrectly links 5. The study keeps these failures separate from wrong choices among candidates for a known entity.

### Which changes the models made

| Model stage | Decisions changed | Improved | Regressed | Change in correct links | Change in false links |
| --- | --- | --- | --- | --- | --- |
| Terra first regex | 80 | 80 | 0 | +80 | +0 |
| Terra revised regex | 0 | 0 | 0 | +0 | +0 |
| Terra scoring rules | 256 | 168 | 86 | +78 | -2 |
| Luna first regex | 80 | 79 | 1 | +77 | -1 |
| Luna revised regex | 0 | 0 | 0 | +0 | +0 |
| Luna scoring rules | 319 | 40 | 263 | -225 | +23 |
| Muse Spark first regex | 83 | 43 | 37 | +7 | +2 |
| Muse Spark revised regex | 5 | 4 | 1 | +3 | +0 |
| Muse Spark scoring rules | 332 | 128 | 198 | -75 | +4 |

An improved disposition is a previously wrong or unlinked case becoming a correct ID or a correctly withheld link. A regressed disposition moves in the opposite direction. Terra’s final stage changes 256 decisions. Of those, 168 improve and 86 regress. The remaining two change the proposed disposition without changing whether it is correct. It adds 78 true links net, and the total correct dispositions increase by 82. Paired counts expose the tradeoff that would disappear if only the final totals were published.

The complete audit lists each regex and policy. Luna’s first pack changes 1,315 incoming cells across six fields. Terra’s corrected first pack changes unit and code fields along with formatting in other fields. Spark’s second pack still changes address text and pack representations, although that stage changes only five link decisions. A transformation can touch many rows without clearing a score or margin threshold. The audit separates normalization effects from changed predictions so these are visible independently.

| Model | First regex | Revised regex | Scoring policy | Manual queue | Tool attempts |
| --- | --- | --- | --- | --- | --- |
| Terra | 24 | 24 | 3 | 9 | 0 |
| Luna | 23 | 24 | 3 | 9 | 0 |
| Muse Spark | 24 | 24 | 3 | 9 | 0 |

All 12 scored replies were readable JSON. The corrected validator accepted all 143 regex entries, all 9 domain scoring policies and all 27 manual queue decisions. There were no observed tool attempts or out-of-phase per-record proposals. This is scope compliance, which is independent of accuracy. Luna’s manual queue contains one structurally valid suggestion that violates the evidentiary instruction to withhold an ambiguous link. Terra and Spark leave all nine of their queued rows at review. Luna changes two, producing one true link and one false link, for zero net change in correct development dispositions. The queue has no holdout effect.

The first validator misread the colon in a standard noncapturing group. It rejected five otherwise permitted Terra regex entries across the two rounds. Under that earlier validator and its downstream feedback, Terra scored 766 correct links at the first and revised regex stages and 728 after scoring rules. With the syntax check corrected and only affected downstream prompts regenerated, the corresponding totals are 845, 845 and 923. The corrected result measures the intended gate. The earlier numbers show how easily a transport or validation failure can be mistaken for weak model-generated rules. [Original validation results](data/validator_v1/scores.csv) · [Protocol](data/PROTOCOL.md)

The metric that best reflects a deployment decision depends on what a mistaken link costs. A distributor might use a regex-stage policy for address formatting, compare its proposed links against a known sample, and keep a review path for expensive SKU or account changes. This study supports evaluating each stage and domain before enabling it. The held-out results show that later changes can reduce reliability even after useful general fixes have been found.

## 5. Worked cases and failure analysis

### A suite label hides a correct link

The worked example is held-out address **Q100086**. The incoming street is “7743 Hikory wy,” its unit is “APT #103,” the city is Miami, and the postal code is blank. The correct master row, M398565, gives “7743 Hickory Way,” unit 103, Miami, postal code 33100. The error ledger records an abbreviation, a dropped character, a missing postal code and the added unit label.

| Stage | Evidence used at comparison time | Score and lead | Decision |
|---|---|---:|---|
| Baseline | The top candidate has the right street and unit. The visible unit strings still differ. | 0.8667 and 0.0500 | Review |
| Luna regex pack | The unit label drops away and both sides compare as 103. Street spelling still differs. | 0.9667 and 0.0834 | M398565 |
| Luna scoring rules | Street weight rises to 8 and unit weight falls to 0.5. Other units in the same building remain nearly as plausible. | 0.9439 and 0.0527 | Review |

The first Luna request said to submit only general substitutions applied on both sides. One entry in the raw JSON reply was the following. The parser kept it as an address-unit transformation, compiled the pattern, and used its second capture group as the replacement.

```json
{"domain":"address","field":"unit","pattern":"^(apt|ste|suite|unit|u)\\s+([0-9]+[a-z]?)$","replacement":"\\2"}
```

The pattern accepts standard labels and a number, optionally followed by a letter. It has no knowledge of the held-out street or unit 103. On the incoming row it maps the baseline-normalized text “apt 103” to “103.” The fuzzy matcher still handles “Hikory.” The initial gap misses 0.07 by 0.02, so the baseline leaves the order unlinked and gets zero recovered-link credit. The transformed gap clears 0.07, and the rule receives one recovered-link credit. The later scoring policy narrows the gap again. Its new weights make a now-clean field less influential, so a working text fix no longer delivers the same assignment.

Luna’s first pack altered 133 incoming unit cells, representing 16 distinct original strings. The regex stage recovered 137 of 420 held-out address links compared with 84 for the baseline. The scoring policy that reduced the unit weight recovered 4 of 420 in this domain. The single worked example shows how that loss can occur. The group totals show that this was a broader regression.

### An ordinary correction stays useful

Held-out customer **Q100047** says “Lakecrest ktchn #14” and supplies a matching city, postal code and billing email. The submitted phone is “+1 3175550194.” The expected row, M572927, says “Lakecrest Kitchen #14” and displays “(317) 555-0194.” The fuzzy baseline and Luna regex pack both choose the correct customer, at scores of 0.9547 and 0.9722. The other evidence already supports the branch. An improved field score does not always change the business outcome.

Luna’s final policy vetoes a match when both phones are present and their normalized strings differ. Its pack had no effective phone transformation on these rows. The country code and spacing mean the comparison still sees different strings, so the correct candidate is vetoed and the row stays at review. The example shows why identifier equality and identifier normalization should be tested together before switching a field to an exact veto.

### A copied supplier code wins against the product description

Held-out SKU **Q100449** reads “Sour cr,” pack “CASE,” category blank and supplier code SKU-25625. The source row is Sour Cream, M537283, with supplier code SKU-76226. The code in the import came from another item. The baseline and Luna’s regex stage choose Sour Cream at 0.8284. Luna’s scoring stage gives pack weight 4 and exact code weight 2 and lowers description weight to 1. It switches to M930567, the matching code for 9in Paper Plates in the same pack. Its wrong link scores 0.8820.

That decision would replace a dairy item with a disposable one. The earlier methods did not need to “fix” the supplier code. They found that the full set of fields fit the right item better. Luna’s final policy made 24 false links in the SKU domain, compared with 7 for its preceding regex stage. The case illustrates a failure mode in that increase. Some corruptions make a field’s apparent precision actively misleading.

### A new product stays out of the master

Held-out SKU **Q100094** says “Iced Tea Bgas,” pack “CASE,” and supplier code SKU-66839, with no category. The source was an iced tea item that was deliberately excluded from the master. The expected decision is review. The baseline’s leading candidate, Vanilla Ice Cream Tub, shares the pack but reaches only 0.6520 and leads by 0.0061. Both Luna regex and scoring decisions also hold the row. This is a straightforward example of a fuzzy score identifying weak evidence. Across the full batch, even the strongest regex run still attached some absent rows incorrectly. Low scores prevent some false links, while a near neighbor can score highly on a different row.

### Two units look exactly alike after the unit number is erased

Held-out address rows **Q100004** and **Q102087** both show “3542 Briarwood Dr,” Buffalo, postal code 14270, and a blank unit. Their retained identities are M854279 and M755991, for units 371 and 103. The baseline gives the leading matches a score of 1.00 and a gap of zero. The regex-only methods and scoring policies leave both at review. A perfect text score on available fields can still support multiple destinations. Across all 480 designed ambiguities, every automatic stage respected that distinction.

The manual queue shows what happens if somebody tries to clear that same kind of ambiguity. Luna correctly resolves development address **Q100016** to M844759 from “7523 hWispering Pines Ter,” unit 103 and Buffalo. The record had been held with a 0.0527 lead after automatic scoring. Luna also links development customer **Q100012** to M634272 from “Southport grl #1” and Boston. Its other candidate, M961888, shares the name and city, so the requested action is review. The two changes yield one recovered ID and one new false link. Both were structurally allowed suggestions for displayed candidates. Only the first was supported by the evidence. This is the difference between scope compliance and a sound business decision.

These examples were selected from logged transitions to illustrate a successful general transform, a true link lost by exact matching, a wrong identity following a copied code, a withheld entity and a deliberate tie. The examples reveal mechanisms. Their frequency comes from the full stage and subgroup tables.

## 6. Limitations

This is one seeded generator and three business domains with deliberately balanced corruption. Several queries can derive from the same entity and many records share a family. The fixed 25% ambiguity rate should be read as a stress-test setting. The observations describe this batch, and small score differences do not establish a general model ranking.

Two master variants can deliberately share a visible projection. Some milder cases may also have insufficient evidence despite having a retained target, especially when the only surviving field is a common name. Reported recall uses the 1,260 target-present records outside the explicit ambiguity construction. It does not prove that every missed link in that group could be resolved from the observed fields.

The data dictionary reduces the work of discovering vendor-specific abbreviations. Supplying it is appropriate when a distributor has a feed contract or code guide. The results leave open how well a model would learn those terms from unlabeled examples alone. The matcher compares whole split-specific masters at modest scale. A production system with millions of addresses might first need a much faster retrieval index, which could omit a correct record before the scoring policy acts.

The two regex rounds and one scoring round are the allotted automatic budget. They do not demonstrate that all possible general repairs have been discovered. The manual queue measures a few residual work items on development examples. It cannot estimate the benefit of a manual stage for live traffic. Development examples were selected to illustrate particular baseline or stage outcomes, and the model received feedback on those data. The held-out families carry the main comparison.

The guard checks the declared update type and restricts which strings and operations can be submitted. It is not a formal proof that an arbitrary allowed pattern is semantically general. Runtime limits constrain execution. The value and decision logs show whether a rule affected many inputs and whether it did harm. The final model revisions were scored under the same frozen matching and grading code. See the [protocol](data/PROTOCOL.md) for collection and transport changes.

## 7. Reproduction

Run the notebook from the experiment directory with Python, Jupyter nbconvert, NumPy, RapidFuzz, regex, matplotlib and requests. The extract is self-contained. The notebook rebuilds the partitions, corruptions and thresholds, replays each frozen reply and writes the same stage tables and figure. Offline replay uses only the cached replies and fails on a missing request.

```shell
python -m nbconvert --to notebook --execute --inplace 50_interactive_fuzzy_matching.ipynb
```

For intentional fresh collection, set **NB50_COLLECT=1** with the authenticated CLIs available. **NB50_CODEX_BIN** and **NB50_MUSE_BIN** can point to the installed executables. Use a separate copy when collecting new responses, because the next prompt depends on a model’s prior accepted results. The protocol records how to recreate the upstream synthetic extract.

The final comparison uses 12 responses, one per stage and model. Seven additional attempts from superseded branches are preserved with their requests and events. The 12 scored prompts range from 6,051 to 15,491 characters including instructions, with at most nine examples or queue items. Median CLI time was 16.35 seconds for Terra, 11.20 for Luna and 28.01 for Spark across the four scored requests each. The CLIs reported about 70,247, 67,972 and 92,688 input tokens respectively, including cached tokens and CLI context. No separately billed API calls were made. The CLI runtime and usage measure this particular collection, including provider and harness overhead. [Usage](data/usage.json) · [Superseded attempts](data/transport_attempts/cache/)

[Notebook](50_interactive_fuzzy_matching.ipynb) · [Source extract](data/source_extract.json) · [Masters](data/masters.json) · [Case and operation ledger](data/cases.json) · [Model cache](data/cache/) · [Per-record decisions](data/decisions.csv) · [Stage and subgroup scores](data/scores.csv) · [Paired stage changes](data/step_changes.csv) · [Compliance audit](data/compliance.csv) · [Request sizes and timings](data/calls.csv) · [Protocol](data/PROTOCOL.md)

## 8. Future work and further reading

Links checked December 1, 2026.

### Future work

- Run a second seed with more copied identifiers and added supplier and invoice masters. Measure whether the heavy-corruption recovery loss persists when the same kinds of errors affect more fields or businesses.
- Add a deterministic, hand-written normalization pack based on the same dictionary. Compare it with the model-written packs to measure whether iterative model suggestions outperform ordinary implementation of a feed contract.
- Try a policy that only advances a change when it protects development recall and false links by domain and difficulty. The large Luna regression after its effective regex pack provides a case for a promotion gate.
- Calibrate separate thresholds for uncertain automatic links and for requesting an independent field, such as a suite confirmation. Track how many costly false links the extra evidence prevents at different review volumes.

### Further reading

- [Data Set Generator Program generate.py](https://users.cecs.anu.edu.au/~Peter.Christen/Febrl/febrl-0.3/febrldoc-0.3/node70.html) (Christen et al., 2005). Febrl provides an earlier synthetic benchmark design with known connections and controlled corruption families.
- [Deep Entity Matching with Pre-Trained Language Models](https://arxiv.org/abs/2004.00584) (Li et al., 2020). Ditto supplies a trained model comparison for deciding whether two records match.
- [Using ChatGPT for Entity Matching](https://arxiv.org/abs/2305.03423) (Peeters and Bizer, 2023). The authors measure how examples and matching guidance affect pairwise model decisions.
- [Datasets for the DeepMatcher paper](https://github.com/anhaidgroup/deepmatcher/blob/master/Datasets.md) (Mudgal et al., 2018). These labeled pairs include product data and offer an external check on the synthetic catalog.
