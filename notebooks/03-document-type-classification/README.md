# Sorting regulatory PDFs by document type

Suppose a company is about to buy an old paper mill. An environmental consultant downloads 80 public PDFs from federal and state agencies with unhelpful names like `viewdoc.aspx` and `ar-096.pdf`. The folder mixes permits, inspection reports, agency letters, hearing notices, and a court settlement over past violations. Settlements need attention right away while routine notices can wait, so filing a settlement as a routine letter can leave a buyer facing penalties nobody noticed.

Picture a simple made-up folder with two PDFs. The first opens with "Final permit", naming the mill, the river, and the release limits, so page one settles what it is. The second opens with a cover letter saying "Please find enclosed the accepted label for your product", followed by 14 pages of ingredients, directions, and first aid. Stop at page one and you file it as a letter; turn the page and you see a pesticide product label.

A second trap sits beside the first. A permit, its technical fact sheet, and its cover letter all discuss the same mill and river. Sorting by document type means judging form and purpose, not just topic.

This experiment tests a decision model on that sorting job. Rather than writing free text, a decision model takes a document excerpt and a fixed menu of types, then returns a probability for every choice (for example, 0.94 for pesticide label and 0.04 for agency letter). Every answer stays on the menu, and low probabilities might flag uncertain files for human review.

Our menu lists 101 document types in 13 groups. We compare three ways to call the decision model: sending all 101 types in one question, picking the top two groups first and then choosing inside them, or letting a free text-matching model pick a 15-type shortlist first. We also test text matching alone, and compare reading roughly one page (2,000 characters) against two to four pages (8,000 characters).

## The question and headline results

When sorting public regulatory PDFs into 101 document types, which design gets the most right for its cost, and does reading 8,000 characters beat 2,000? We ran OpenAI's Decisions API (GPT-6 Luna) on 276 public PDFs from 22 US and UK collections.

- One question over all 101 types at 8,000 characters tied with group first at 251 of 276 right (90.9%) and \$0.47 per 1,000 files, disagreeing on only 6 files while running more than twice as fast.
- A 15-type shortlist halved cost to \$0.22 per 1,000 files, but dropped to 243 of 276 right (88.0%). One call returned a server refusal; on the 275 readable replies it scored 88.4%, leaving the ranking unchanged. Text matching alone got 179 right (64.9%).
- Reading 8,000 characters instead of 2,000 lifted single-question accuracy from 240 right (87.0%) to 251 (90.9%), fixing 11 files and breaking none.
- Confidence scores missed most errors: on the 8,000-character single-question run, 17 of 25 errors had probability 0.90 or higher, and 214 of 276 replies returned 1.00 (7 of them wrong).

Note a ceiling effect: 11 of 22 collections (85 files) sat at 100% across all four decision-model runs, so every comparison rests on the remaining 191 files. For the consultant's folder, giving the model four pages and all 101 types sorts roughly nine PDFs in ten accurately for under half a dollar per thousand files, though cover letters and close categories still need human review.

The main caveat is sample size and age. Most represented types have only one to four files (64 of 78 types), and 236 of 276 PDFs predate GPT-6 Luna's 18 May 2026 knowledge cutoff, making these scores an upper bound on fresh documents.

![Horizontal bars of accuracy for the five runs with 95% intervals, plus markers for accuracy on 160 environmental and 116 other documents](figures/accuracy_by_method.png)

*Accuracy on all 276 PDFs with 95% confidence ranges, alongside 160 environmental files (green circles) and 116 other regulatory files (red squares). Labels: A similarity only, B1 and B2 one question at 2,000 and 8,000 characters, C group first, D shortlist first.*

## How the test worked

The 276 PDFs come from 22 public collections: 160 environmental records (EPA permits, US facility bundles, UK agency filings, and pesticide labels) and 116 other regulatory files (vehicle recalls, clinical-trial protocols, FDA clearances, accident reports, charity filings, science publications, and New York utility rate cases). PyMuPDF pulled text from the first six pages while hiding file names; 13 of 289 downloaded PDFs were dropped beforehand because 10 were image-only scans and 3 held fewer than 300 characters.

Ground-truth labels come from publisher rules such as series codes or docket categories for 194 files, and from one reviewer checking page one for 82 US facility files. Each of the 101 types has a one-sentence description; 78 appear in the scored files, 20 are unused decoy types, and 3 lost all files when the scans were dropped.

```mermaid
flowchart LR
    pdf["276 PDFs<br/>2k or 8k chars"]
    b["B1/B2: Decisions API<br/>1 call, 101 types"]
    c1["C: Call 1<br/>13 groups"] -->|"top 2"| c2["Call 2<br/>types in 2 groups"]
    d1["D: Embeddings<br/>101 descriptions"] -->|"top 15"| d2["Decisions API<br/>15 types"]
    out["Top type + prob<br/>accuracy, top-3, macro-F1"]
    pdf --> b --> out
    pdf --> c1
    c2 --> out
    pdf --> d1
    d2 --> out
```

Accuracy checks how often the top choice matches the true label, top-3 checks the top three choices, and group accuracy checks the right broad group out of 13. Macro-F1 gives all 78 present types equal weight: on 9 permits and 1 modification, calling all 10 "permit" yields 90% accuracy yet only 0.47 macro-F1 because modifications score zero. Server refusals count as wrong in headline accuracy and are reported separately.

### Worked example: pesticide label `label-019713-00750-20260831`

This 94-page EPA file belongs to the pesticide label collection, yet its opening 2,000 characters are entirely a registration cover notice. The actual product label ("ACTIVE INGREDIENT: Glyphosate ... 41.0%") starts at character 3,945.

Every run was told to judge by form and purpose rather than topic. At 2,000 characters, one question saw only the cover notice and chose "Regulatory correspondence letter" at 0.46. At 8,000 characters, it reached the ingredients list and chose "Pesticide product label" at 0.94, adding only a third to total prompt size because the 101 descriptions dominate the prompt. Group first and shortlist first also got it right.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider and interface | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| GPT-6 Luna (Decisions API) | Not recorded; undated `openai/gpt-6-luna-decisions` | OpenAI via OpenRouter Decisions endpoint | Not published | Choice questions; 0.01 probability steps; shared instruction | Primary decision model comparing designs |
| Llama Nemotron Embed VL 1B v2 | Not recorded; `nvidia/llama-nemotron-embed-vl-1b-v2:free` | NVIDIA via OpenRouter embeddings endpoint | ~1B params (from name); precision unrecorded | 512-number vectors (free endpoint may log inputs; public PDFs only) | Builds 15-type shortlist and similarity baseline |

</details>

## Results and visuals

| Run | Accuracy (of 276) | Top-3 | Macro-F1 | Group acc. | Refused | Tokens / doc | Median time | Cost / 1,000 docs |
|---|---|---|---|---|---|---|---|---|
| A. Similarity only | 64.9% (179) | 81.5% | 0.509 | 88.0% | 0 | 0 | | \$0.00 |
| B1. One question, 2,000 chars | 87.0% (240) | 93.1% | 0.840 | 92.4% | 0 | 3,640 | 1.8 s | \$0.36 |
| B2. One question, 8,000 chars | 90.9% (251) | 96.0% | 0.854 | 96.7% | 0 | 4,748 | 1.8 s | \$0.47 |
| C. Group first, 8,000 chars | 90.9% (251) | 95.3% | 0.865 | 96.4% | 0 | 4,720 | 4.0 s | \$0.47 |
| D. Shortlist first, 8,000 chars | 88.0% (243) | 92.0% | 0.795 | 94.6% | 1 | 2,174 | 0.8 s* | \$0.22 |

*Shortlist median time excludes the untimed text-matching step. On 275 readable replies, shortlist accuracy is 88.4% (243 of 275).*

The three 8,000-character designs sit within 3 percentage points of each other, with overlapping 95% confidence ranges. Group first sent as many tokens across two calls as one question, matching cost while more than doubling wait time. One question scored about 91% on both environmental and other domains, whereas text matching alone dropped to 60.6% on environmental files and picked unused decoy types 26 times (versus twice across all decision-model replies).

Against one question, shortlist first won 7 disagreements and lost 15 because text matching left the right type outside the top 15 on 19 files. On a USGS petroleum fact sheet (`usgs-doc-usgs-fs20253054`), text matching followed topic and ranked "Science fact sheet" 72nd of 101. Shortlist first had to pick an environmental report, while one question saw all choices and picked "Science fact sheet" at 0.99.

Longer excerpts changed nothing in 18 of 22 collections, where page one already settles the type. All 11 gains came from four collections with misleading openings, led by EPA pesticide labels (0 of 8 right rising to 5 of 8) and Maine permits. On `me-permit-me0102581`, a Maine cover letter enclosing a permit, one page looked like a letter while four pages revealed the final wastewater permit.

Using probability cutoffs to flag uncertain single-question predictions caught few mistakes:

| Accept if probability >= | Accepted | Right among accepted | Sent to a person | Errors caught (of 25) |
|---|---|---|---|---|
| 0.0 (accept all) | 276 | 251 (91%) | 0 | 0 |
| 0.5 | 272 | 251 (92%) | 4 | 4 |
| 0.7 | 265 | 247 (93%) | 11 | 7 |
| 0.9 | 256 | 239 (93%) | 20 | 8 |

Nearly half of all errors (12 of 25) carried probability 0.97 or higher, so reviewing everything below 0.90 still missed 17 mistakes. Checking every file called "Regulatory correspondence letter" (9 files, 5 wrong) alongside those low-confidence files reviews 28 files and catches 12 errors, though a rule chosen after seeing these results needs testing on fresh data.

## Where it went wrong

Eighteen of the 25 errors on one question at 8,000 characters fall into three groups of 6, plus one server refusal in shortlist mode.

### Clues buried past 8,000 characters or lost to bad fonts (6 errors)

Three pesticide labels still looked like letters, including `label-100368-00006-20250814`, where a broken font scrambled text halfway through, and another where a long cover notice outweighed late ingredients. Three clinical-trial protocols filed with a statistical analysis plan were called plain protocols because "statistical analysis" never appeared in the opening four pages, as in `protocol-nct04688346`.

### Documents that straddle two labels (6 errors)

Six misses sit on arguable boundaries. File `emerald-2013-final-statement-basis` was hand-labelled as a proposed-remedy statement of basis, yet its title explicitly calls it an approval for PCB storage and disposal, and every run picked that PCB approval. File `me-permit-me0002054` carries `mod` in its filename yet encloses a full final renewal, so every run picked final permit. Relabelling all six boundary cases shifts accuracy by at most 2.2 points without changing rankings.

### Utility rate-case filings with misleading openings (6 errors)

New York utility dockets were hardest, with 11 of 17 files right and every file downloaded as `viewdoc.aspx`. File `coned-25-e-0072-c0d0ae98-0000-ce42-8115-c9139cd27b98` is filed as a motion yet reads like a vice president's letter, so the model picked correspondence. Another Con Edison filing, listed as tariff leaves, opens like witness testimony and was called pre-filed testimony.

### One server refusal in shortlist mode

On `wild-mooring-anglian-waterways`, a UK Environment Agency mooring document, shortlist mode hit a server refusal (HTTP 502) without retry. Both one question and group first answered the same text cleanly, with group first choosing the right guidance type.

## Takeaways and limitations

What the evidence supports:

- Ask one question over all types with roughly 8,000 characters whenever the menu fits in one prompt; group first matches accuracy and cost while doubling wait time.
- Use a text-matching shortlist only when halving spend matters more than losing a few accuracy points on types that share a subject.
- Combine confidence cutoffs with targeted checks on catch-all classes like correspondence letters, and audit text extraction and OCR first (13 scans had no text layer, and one file failed from bad fonts).

Limitations:

- Most files predate GPT-6 Luna's 18 May 2026 knowledge cutoff, making accuracy an upper bound; on the 35 newer files, one question got 31 right (89%), too few to rule out memorization.
- Small per-type sample sizes (64 of 78 present types have one to four files) leave per-type accuracy and macro-F1 noisy.
- Ground-truth labels rely on one unnamed reviewer checking page one for 82 facility files and publisher rules for the other 194.
- Calls ran once on undated OpenRouter slugs using extracted text only, without page images or OCR. The study was exploratory rather than preregistered; full run history sits in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Code, tables, and cached outputs live in [03_document_type_classification.ipynb](03_document_type_classification.ipynb). Running it replays every result offline from `data/` with no API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 03_document_type_classification.ipynb
```

A fresh run downloads about 300 MB of public PDFs into `data/docs/` and requires `OPENROUTER_API_KEY` for uncached calls. The final run made 1,379 Decisions calls for \$0.41; the full cache holds 1,634 replies costing \$0.47 (including an earlier shortlist run and 2 refusals) plus 377 free text-matching calls.

Next steps include adding page images for cover-letter and protocol-with-plan files, testing split excerpts (first 4,000 plus last 2,000 characters), and testing class-based review rules with OCR on a post-cutoff set with at least 10 double-reviewed files per type.

### Further reading

Links checked on 17 October 2026.

- [Evaluation of Deep Convolutional Nets for Document Image Classification and Retrieval](https://arxiv.org/abs/1502.07058) (Harley et al., 2015). Introduced RVL-CDIP, the standard document-type benchmark, built from page images rather than text.
- [LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking](https://arxiv.org/abs/2204.08387) (Huang et al., 2022). One model over text and page image together, the layout signal that sending the page image would add.
- [Kleister: Key Information Extraction Datasets Involving Long Documents with Complex Layouts](https://arxiv.org/abs/2105.05796) (Stanisławek et al., 2021). The source of the UK charity annual reports in this corpus (`kleister-charity-cohort`), released as an extraction benchmark for long documents.
- [Decisions](https://developers.openai.com/api/docs/guides/decisions) (OpenAI API guide). The vendor's description of the API tested here: typed questions over fixed options, answered with probabilities instead of text.
