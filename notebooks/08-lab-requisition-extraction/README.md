# Can a vision model read the tests ordered on a lab requisition?

When an Ontario family doctor orders blood work, the request usually travels on Ontario Laboratory Requisition 4422-84. The clinic scans or faxes the page, and a clerk types the patient details, doctor details, and ordered tests into the lab's computer. The top half holds personal and clinic details; the bottom half is a tight grid of printed test names with tiny checkboxes, plus blank "Other Tests" lines on the right.

Reading mistakes carry real costs. A missed test often forces a second blood draw, an added test wastes money on an unrequested result, and a wrong date of birth or health card number can attach results to the wrong patient.

Suppose a doctor ticks Potassium in the printed grid and writes "Ferritin" on an Other Tests line. Checking only boxes misses Ferritin, while copying every printed name orders dozens of unrequested tests. A tilted, shadowed, or sideways phone photo makes matching boxes to labels harder still.

Vision-language models can read a form image and return structured text to pre-fill orders for clerk review. This study compares three hosted models (where page images leave the lab) against four open-weight models a lab could host in-house, using 24 synthetic pages stamped "SYNTHETIC - NOT FOR CLINICAL USE" with a script font in place of handwriting.

[![Interactive explainer: Can an AI model read a lab order form?](https://k-sandhu.github.io/visual-explainer-skills/examples/08-lab-requisition-extraction/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=08-lab-requisition-extraction)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=08-lab-requisition-extraction): A doctor orders blood tests by marking boxes or writing names on a paper form. See, test by test, which ones seven AI models found, missed or added, and tap any dot.*

## The question and headline results

Can a vision model read a scanned or photographed Ontario lab requisition well enough to list every ordered test, including written-in Other Tests, and copy all 20 patient, clinic, and order details? Seven models read all 24 pages once, covering 102 tests and 480 details per model. Test accuracy uses F1, a 0 to 1 score balancing found tests against extra ones, where 1.000 is exact.

- Hosted models sat at the ceiling on tests. Claude Opus 5.5 found all 102 with zero extras, GPT-6.1 missed 1, and Muse Wonder added 3, all on phone photos. Separated by 4 tests in 102, this test cannot rank them.
- Open-weight models trailed behind. Muse Spark Open led at F1 0.939, rising to 0.968 without its one empty reply, the only unreadable format failure in 168 calls. Nemotron 3.5 Super VL and Qwen3.8 Flash each dumped almost the entire form on one photo, while Gemma 4 31B scored 0.521.
- Written-in tests and phone photos drove most errors. Open models found 275 of 300 boxed tests but only 66 of 108 written-in ones, while hosted models found 80 of 81. On phone photos, hosted detail accuracy dropped from above 97.5% on scans down to 90.6% for Claude, 77.5% for Muse Wonder, and 67.5% for GPT-6.1.

Top hosted models can pre-fill scan test lists for clerk review, while phone-photo details still need human checks and open-weight setups need guardrails. Because all 24 pages are synthetic and read once each, real faxes and handwriting remain untested, and zero misses in 102 still allows up to a 3.6% miss rate in a 95% statistical range.

![Horizontal bar charts showing test F1 with precision ticks and recall dots on the left, and exact-test-list share on the right for all seven models.](figures/tests_overall.png)

Blue bars show hosted models run via command-line tools, and green bars show open-weight models; black ticks mark precision and orange dots mark recall.

## How the test worked

A repeatable script filled official Ontario form 4422-84 and a simpler Ontario-style layout with fictional data, so no model saw these pages during training. The 24 pages cover 10 flat official scans, 8 official phone photos (upright, sideways, and upside down with glare), and 6 simpler Ontario-style scans, ordering 75 boxed and 27 written-in tests.

![Three sample pages side by side: form-scan-01 (upright official scan), form-photo-02 (upside-down phone photo), and style-scan-01 (Ontario-style scan).](figures/subsets.png)

Each model received the image and one prompt asking for JSON covering 20 details and tests from 31 standard names. Hosted models ran via official command-line tools at medium effort; open models ran via OpenRouter with deterministic settings and one higher-cap retry on 8 truncated replies. Unreadable replies score as blank details and missed tests alongside readable-only scores, and details require exact match after ignoring case, spacing, and punctuation.

```mermaid
flowchart LR
    in["24 pages + prompt"] --> h["3 hosted CLIs (72 calls)"]
    in --> o["4 open models (96 + 8 retries)"]
    h --> p["Parse JSON (167/168 readable)"]
    o --> p
    p --> s["Fixed scoring (480 details + 102 tests)"]
```

### Worked example (`form-scan-01`)

The upright scan `form-scan-01`, shown on the left above, orders fasting Glucose, boxed Potassium, and script "ESR" and "Blood film" on the Other Tests lines. Claude Opus 5.5 read all four tests and all 20 details cleanly in 9.4 seconds, while Gemma 4 31B listed 12 tests (3 right, 9 extra, 1 missed; F1 0.375).

<details>
<summary>Models and settings</summary>

| Model | Slug (undated) | Provider and call | Size | Settings | Why included |
|---|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` (base64, tools off) | Unpublished | Medium effort | Hosted Anthropic |
| GPT-6.1 | `gpt-6.1-sol` | OpenAI, `codex exec -i` (read-only) | Unpublished | Medium effort | Hosted OpenAI |
| Muse Wonder | `muse-wonder-full-1.0` | Meta, `muse exec --image` (web off) | Unpublished | Medium effort | Hosted Meta |
| Qwen3.8 Flash | `qwen/qwen3.8-flash` | OpenRouter (Alibaba 24) | Unrecorded | Temp 0; 6k/20k retry (2); med 829 reasoning tok | Open Alibaba vision |
| Gemma 4 31B | `google/gemma-4-31b-it` | OpenRouter (ModelRun 24) | 31B | Temp 0; 6k cap; no separate reasoning | Non-reasoning Google |
| Nemotron 3.5 Super VL | `nvidia/nemotron-3.5-super-vl` | OpenRouter (DeepInfra 13, Crusoe 4, Together 3, Venice 2, CoreWeave 2) | Unrecorded | Temp 0; 6k/20k retry (2); med 2,420 reasoning tok | Open NVIDIA vision |
| Muse Spark Open | `meta/muse-spark-open` | OpenRouter (Fireworks 21, Nebius 2, BaseTen 1) | Unrecorded | Temp 0; 6k/20k retry (4); med 1,770 reasoning tok | Open Meta counterpart |

</details>

## Results and visuals

| Model | Found / 102 | Added | Missed | Test F1 (95% CI) | Exact lists | Details exact | Clean pages | Unreadable |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 102 | 0 | 0 | 1.000 (see caveat) | 24 / 24 | 96.7% (464/480) | 19 / 24 | 0 |
| GPT-6.1 | 101 | 0 | 1 | 0.995 (0.98 to 1.00) | 23 / 24 | 88.3% (424/480) | 13 / 24 | 0 |
| Muse Wonder | 102 | 3 | 0 | 0.986 (0.96 to 1.00) | 23 / 24 | 91.5% (439/480) | 14 / 24 | 0 |
| Muse Spark Open | 92 | 2 | 10 | 0.939 (0.85 to 1.00) | 20 / 24 | 85.2% (409/480) | 13 / 24 | 1 |
| Nemotron 3.5 Super VL | 95 | 38 | 7 | 0.809 (0.62 to 0.97) | 18 / 24 | 78.5% (377/480) | 7 / 24 | 0 |
| Qwen3.8 Flash | 86 | 28 | 16 | 0.796 (0.63 to 0.93) | 12 / 24 | 83.8% (402/480) | 7 / 24 | 0 |
| Gemma 4 31B | 68 | 91 | 34 | 0.521 (0.42 to 0.63) | 4 / 24 | 48.8% (234/480) | 3 / 24 | 0 (2 blank) |

Clean pages had zero errors on both tests and details. Excluding Muse Spark Open's single unreadable reply (`form-scan-05`) lifts its detail accuracy to 88.9%, edging above GPT-6.1 without changing test rankings, and dropping Gemma's two blank pages shifts its F1 only slightly to 0.535.

![Two heat maps: checkbox versus written-in recall on the left, and test F1 across official phone photos, official scans, and Ontario-style scans on the right.](figures/tests_by_source_subset.png)

Open-weight models read checkboxes well but struggled in the cramped Other Tests column, missing typed and script write-ins alike (Qwen found 72 of 75 boxed tests versus 14 of 27 written-in). Every model except Gemma scored 1.00 on Ontario-style scans, while Nemotron and Qwen matched hosted models on flat official scans before dropping sharply on one hard photo each (`form-photo-02` and `form-photo-06`).

![Heat map of exact-match accuracy for all 20 details across seven models, with an overall row at the bottom.](figures/fields_heatmap.png)

Copying personal and clinic details proved harder than reading checkboxes, with date of birth weakest at 68% accuracy and clinician name strongest at 96%. Phone photos caused nearly all hosted detail mistakes (15 of Claude's 16 and 52 of GPT-6.1's 56), usually off by a character, whereas Gemma left nearly half its wrong details blank.

## Where it went wrong

### Form dumps and silent misses (`form-photo-02`, `form-photo-06`, `form-scan-07`)

When open models lost track of a hard photo, they sometimes dumped nearly the whole sheet. Nemotron listed all 31 prompt tests on upside-down `form-photo-02` (where GPT-6.1 also had its sole miss, Vitamin B12), and Qwen listed all 24 printed tests on dim sideways `form-photo-06`, both scrambling patient names.

Silent misses are harder to catch. On `form-scan-07`, Qwen found all 5 boxed tests yet quietly skipped both typed Other Tests lines (TSH and Reticulocyte count), part of a broader pattern where written-in lines caused 42 of open models' 67 misses.

### The hardest phone photo (`form-photo-04`)

This compressed, sideways photo caused 129 of the study's 841 total errors. Gemma returned blank, Muse Wonder added its only 3 extra tests of the study, and GPT-6.1 left 8 patient fields blank while inventing a fictional clinic ("Brookside Health Associates"). Claude Opus 5.5 found all 5 tests here, including 3 in script, yet made 7 of its 16 detail errors on date of birth, year, street number, and phone number: right tests, wrong patient match.

![Sideways phone photo form-photo-04 with orange boxes around all five ordered tests (Glucose, ALT, Ferritin, Vitamin B12, TSH), showing Claude found all five while Gemma returned blank.](figures/hardest_document.png)

### Boxed dates of birth (`form-scan-10`, `form-scan-04`) and an empty reply (`form-scan-05`)

Every model misread `1960-09-23` on `form-scan-10`, and only Claude read `1969-07-22` on `form-scan-04`. Our synthetic generator drew a vertical box line across the third digit of the year, so script birth years in official boxes worked only 7 times in 42 versus 35 of 35 on boxless scans.

Separately, Muse Spark Open returned empty output on `form-scan-05` after hitting both token caps. That single format failure accounted for 6 of its 10 missed tests and 20 of its 71 wrong details.

## Takeaways and limitations

What the evidence supports:

- Use a top hosted model such as Claude Opus 5.5 (with GPT-6.1 and Muse Wonder close on tests) to pre-fill scan test lists for clerk review, and check phone-photo patient details by hand.
- Scan forms flat and upright when possible, and cross-check boxed dates of birth against existing patient records.
- For an in-house open-weight setup, start with Muse Spark Open and add three safeguards: flag unusually long test lists, inspect Other Tests lines manually, and route empty replies as unread. Gemma 4 31B is not reliable enough as tested.

Limitations:

- All 24 pages are synthetic, with electronic marks, a script font, and simulated noise; real faxes, ink ticks, stamps, and handwriting remain untested.
- A generator quirk placed a vertical line across the third digit of script birth years, inflating date-of-birth errors on the official form.
- Reading 24 pages once leaves wide uncertainty ranges and cannot measure how often rare failures like form dumps repeat.
- Images went in unrotated with one prompt, retries ran only on open models, model names lacked pinned snapshot dates, and subgroup breakdowns were explored after seeing the results. Full run history and spend live in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

The notebook [08_lab_requisition_extraction.ipynb](08_lab_requisition_extraction.ipynb) holds all code, prompts, and outputs, and replays offline from `data/`:

```bash
jupyter nbconvert --to notebook --execute --inplace 08_lab_requisition_extraction.ipynb
```

Set `NB_SMOKE=1` for a 3-page check, or delete `data/cache_*.jsonl` for live runs using the `claude`, `codex`, and `muse` command-line tools plus `OPENROUTER_API_KEY`.

Total OpenRouter spend across 104 calls was USD 0.675 (USD 0.09 to USD 1.79 per 100 pages). Claude Opus 5.5 ran 24 subscription calls (USD 1.42 list price, or USD 5.93 per 100 pages), while GPT-6.1 and Muse Wonder ran on subscriptions without reported per-call pricing.

### Next experiments to try

- Rotate, straighten, and crop phone photos before sending them to a model to see if detail losses and form dumps disappear.
- Add a focused second pass on the Other Tests column for open-weight models to test whether written-in recall can match checkbox recall.
- Scale up to around 100 pages with fixed date boxes, realistic fax and pen noise, and repeated runs per page.

### Further reading

Links checked on 17 October 2026.

- [Laboratory Requisition, form 014-4422-84](https://forms.mgcs.gov.on.ca/dataset/014-4422-84) (Ontario Central Forms Repository). The official form that the synthetic requisitions reproduce.
- [FUNSD: A Dataset for Form Understanding in Noisy Scanned Documents](https://arxiv.org/abs/1905.13538) (Jaume et al., 2019). 199 annotated noisy scanned forms, a public benchmark for reading fields from forms.
- [DocVQA: A Dataset for VQA on Document Images](https://arxiv.org/abs/2007.00398) (Mathew et al., 2020). 50,000 questions over more than 12,000 document images, a broader test of reading documents.
- [OCR-free Document Understanding Transformer](https://arxiv.org/abs/2111.15664) (Kim et al., 2021). Donut, a small model that reads document images without OCR, a fine-tuned alternative to prompting large models.
