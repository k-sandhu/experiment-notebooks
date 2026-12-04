# Can a model that answers with probabilities name a car from one photo?

Someone selling a car online uploads a photo and picks its make and model from a drop-down list: Volkswagen, then Polo. File a Polo as a Golf and it vanishes from Polo searches while showing the wrong price guide. Listing sites handling thousands of photos a day need software that picks one entry from a fixed list, not free text like "a small red hatchback".

Imagine a small red hatchback seen from the front corner. A Volkswagen badge narrows 109 options down to 8 Volkswagens, yet no model name shows on the car, so telling a Polo from a Golf comes down to shape. A careful clerk files obvious cars right away and passes doubtful photos to a colleague, because a wrong label costs a buyer while a quick check takes a minute.

Two kinds of AI model can try this job. A large chat model such as Claude, GPT, or Muse reads the photo and list, writes out text that software must read back, and takes several seconds; any confidence number it reports is just text it chose to write. A decision model, here OpenAI's Decisions API (`openai/gpt-6-luna-decisions` on OpenRouter), treats the list as a multiple-choice question: it generates no text and returns a probability for every label, summing to 1.

Software can treat that probability like the careful clerk, auto-accepting confident answers and routing doubtful ones to a person. That works only if the probabilities are **calibrated**, meaning answers scored at 0.90 really are right about 9 times in 10.

## The question and headline results

Given one car photo and 109 fixed labels, how well does a decision model compare with three large chat models on accuracy, cost, and speed? And are its probabilities reliable enough to decide which photos need human review?

We tested all six setups on 146 photos covering 73 car models from 28 makers, scoring whether the first-ranked label was right:

- Sending all 109 labels in one Decisions call ("full list") named 138 of 146 photos right (94.5%) at \$0.20 per 1,000 photos and under a second each. Seven misses were wrong cars and one was an API refusal.
- The chat models hit a ceiling: GPT-6.1 and Muse Wonder named all 146 photos right, and Claude Opus 5.5 named 145 (99.3%), in 4 to 12 seconds median. Because one photo separates them, this test cannot rank them against each other, though all three beat Decisions.
- Picking the maker first ("make first") matched the full list at 137 of 146 with zero refusals, while shrinking the image ("low detail") dropped to 131 with 2 refusals. Ignoring refusals leaves the ranking unchanged.
- Decisions probabilities cleanly separated safe labels from risky ones. At a 0.90 cutoff, full list accepted 97 photos (66%) and make first accepted 118 (81%), both with zero errors; every full-list miss sat at 0.79 or lower.

On a listing site with similar photos, a team could let Decisions auto-fill most adverts and route the rest to a person. The main caveat is the photo set: clean, public Wikipedia lead images mostly older than the models, so treat these numbers as an upper bound for phone or parking-lot shots. Zero errors in 97 or 118 accepted photos on this same sample also permits a true error rate up to 3.8% or 3.2% on fresh photos.

![Top-1, top-3, and make accuracy for all six methods with 95% bootstrap intervals; chat models sit at 99 to 100%, Decisions methods at 90 to 95%](figures/accuracy_by_method.png)

Blue bars are Decisions setups and purple bars are chat models; orange dots mark top-3 accuracy and green squares mark make accuracy. Error bars collapse at 100%, so the table below gives 95% ranges, and Muse Wonder ties GPT-6.1 despite the chart title.

## How the test worked

The drop-down list covers 28 makers: 73 tested cars plus 36 look-alike distractors with no photos, such as Toyota Yaris and Highlander. Each tested car has two freely licensed Wikipedia lead images, mostly from 2023 or earlier. Because Wikipedia labels were kept unchecked, the set includes 4 badge close-ups, 4 collages, and one older Audi 80 filed under Audi A4 (`audi-a4-de`).

Every photo ran through the three Decisions setups and three chat models below, with chat models returning a JSON top-3 list and written confidence. Claude Opus 5.5 also tagged readable logos and model badges on each photo, kept hidden during testing.

```mermaid
flowchart LR
    data["146 Wikipedia photos<br/>+ 109 labels (36 distractors)"]
    a["Decisions full list<br/>1 call, 109 labels"]
    b["Decisions make first<br/>28 makers -> top-2 makers"]
    c["Decisions low detail<br/>1 call, small image"]
    chat["3 chat models (JSON top-3)<br/>Claude Opus 5.5, GPT-6.1, Muse Wonder"]
    score["Score on 146 photos<br/>accuracy, refusals, calibration"]
    data --> a & b & c & chat
    a & b & c & chat --> score
```

We scored top-1, top-3, and make accuracy, keeping API refusals separate from wrong answers. To check calibration, we compared stated confidence against actual accuracy across confidence bands, and tracked **coverage**: the share of photos accepted above a cutoff.

### Worked example: `volkswagen-polo-es`

This Spanish Wikipedia photo shows a red 2018 Volkswagen Polo SE from the front corner, with a VW grille badge and no visible model name.

Full list ranked Golf at 0.79 and Polo at 0.12. That counts as wrong on top-1 and right on top-3 and make, and because 0.79 sits below 0.90, software safely sends the photo to a human reviewer.

Make first also picked Golf over Polo (0.59 to 0.39) and routed it to review, while low detail got Polo right at 0.78. All three chat models named Polo on the first try at high written confidence (0.93 to 0.99), taking 6 to 16 seconds.

<details>
<summary>Models and settings</summary>

| Model | Pinned version | Provider / CLI | Settings | Why included |
|---|---|---|---|---|
| Decisions API | `openai/gpt-6-luna-decisions` (no version returned) | OpenAI via OpenRouter HTTP | High detail (full list, make first) or low detail; probabilities only | Method under test |
| Claude Opus 5.5 | `claude-opus-5-5` (no dated version) | Anthropic, `claude -p` (tools off) | Effort medium (low for badge slices) | Large chat model; also ran badge slices |
| GPT-6.1 | `gpt-6.1-sol` (no version returned) | OpenAI, `codex exec` (read-only) | Reasoning effort medium | OpenAI chat baseline |
| Muse Wonder | `muse-wonder-full-1.0` (no dated version) | Meta, `muse exec` (web tools off) | Reasoning effort medium | Third-provider chat baseline |

Size and precision are unpublished for all four models. Chart labels: "A. Decisions flat" = full list, "B. Decisions make→model" = make first, "C. Decisions flat, low detail" = low detail, "E. GPT-6.1 (Codex)" = GPT-6.1. Concurrency: 8 (Decisions), 4 (Claude), 2 (GPT-6.1), 3 (Muse).

</details>

## Results and visuals

| Method | Top-1 (of 146) | 95% range | Top-3 | Make | Unreadable / Wrong | Cost / 1,000 | Median time |
|---|---:|---|---:|---:|---|---:|---:|
| Decisions full list | 138 (94.5%) | 89.6% to 97.2% | 144 | 143 | 1 refusal / 7 wrong | \$0.20 | 0.9 s |
| Decisions make first | 137 (93.8%) | 88.7% to 96.7% | 144 | 144 | 0 / 9 wrong | \$0.16 | 1.8 s |
| Decisions low detail | 131 (89.7%) | 83.7% to 93.7% | 141 | 142 | 2 refusals / 13 wrong | \$0.16 | 0.9 s |
| Claude Opus 5.5 | 145 (99.3%) | 96.2% to 99.9% | 146 | 146 | 0 / 1 wrong | \$23 list (sub) | 5.6 s |
| GPT-6.1 | 146 (100%) | 97.4% to 100% | 146 | 146 | 0 / 0 wrong | Subscription | 4.4 s |
| Muse Wonder | 146 (100%) | 97.4% to 100% | 146 | 146 | 0 / 0 wrong | Subscription | 11.8 s |

Full list and make first disagreed on just 7 photos, while low detail saved a fifth of the input tokens at the cost of 7 right answers. Removing the 3 Decisions refusals lifts full list to 95.2% and low detail to 91.0% without changing the ranking; chat models had zero unreadable top-1 replies. Make first cost slightly less than full list because shorter prompts used fewer tokens overall, while doubling wait time; Claude cost over 100 times more at list price and Muse Wonder's slowest call passed three minutes.

Models were not just reading text off the car: full list got 95% right without a readable model name versus 94% with one. A clear maker logo helped more (97% vs 87%), and dropping the 8 close-ups and collages lifts full list to 95.7%.

![Reliability diagram (left) and selective accuracy versus coverage curve (right) for all six methods](figures/calibration.png)

Left: points above the diagonal show slight caution, plotting bands with at least 5 photos. Right: accuracy as photos are auto-accepted from most to least confident, with the vertical axis starting at 0.80.

Both high-detail Decisions setups were well calibrated and slightly cautious. Full list stayed error-free through its top 113 photos (77%) and make first through 126 (86%), while low detail erred halfway down the list. Chat models had too few errors to calibrate, though Claude's single miss carried 0.90 confidence, above 9 of its right answers.

| Cutoff | Full list accepted (right) | Make first accepted (right) |
|---|---:|---:|
| 0.50 | 134 (131) | 139 (133) |
| 0.70 | 121 (120) | 132 (127) |
| 0.90 | 97 (97) | 118 (118) |
| 0.97 | 78 (78) | 88 (88) |

At a 0.90 cutoff, make first shrinks the review queue from 49 photos down to 28 while catching every miss. Low detail accepts 83 photos (57%) at 0.90 and lets 2 errors slip through.

## Where it went wrong

![Grid of all eight Decisions full-list misses showing true label, top prediction, and probability (all 0.79 or lower)](figures/decisions_misses.png)

Every full-list miss above carries a probability of 0.79 or lower, with `(none) (0.00)` marking its single API refusal.

All six methods got 123 of 146 photos right, and 80% of all wrong answers still named the right manufacturer.

Classic sibling models caused the most misses. All three Decisions setups mistook both Dodge Chargers (`dodge-charger-en` and `dodge-charger-fr`) for a Dodge Challenger, causing 6 of the 30 errors in the study. Every chat model named the Charger cleanly, while Decisions kept its confidence between 0.43 and 0.76 so both photos went to review.

The newest photo (`subaru-outback-en`, May 2026) was the only case that split the chat models. Every Decisions setup and Claude Opus 5.5 mistook it for a Subaru Forester, while GPT-6.1 and Muse Wonder named the Outback. Decisions sent it to review (0.21 full list, 0.75 make first), whereas Claude wrote 0.90 confidence and would have passed a 0.90 auto-accept rule.

Tight badge close-ups caused Decisions' sharpest misses and refusals. On `bmw-5-series-de`, showing only a "5" on the pillar, full list guessed Tesla Model Y at 0.08 and low detail refused; an "i3" badge close-up (`bmw-i3-it`) caused full list's lone refusal. All three chat models read both BMW badges cleanly.

What breaks auto-accept is a confident mistake. Full list stayed unsure when it missed, whereas low detail called `land-rover-defender-de` a Land Cruiser at 0.95 and `tesla-model-x-en` a Model Y at 0.90, letting both errors slip past a 0.90 cutoff.

## Takeaways and limitations

What the evidence supports:

- With human review, Decisions automates most clean car labelling at \$0.16 to \$0.20 per 1,000 photos; verify the cutoff on fresh photos first.
- Prefer make first when review volume matters: it matched full-list accuracy, cost slightly less, and cut the 0.90 review queue from 49 photos to 28, at twice the wait time.
- Skip low detail: saving a fifth of input tokens lost 7 right answers and added high-confidence misses that break auto-accept.
- Use chat models only when no human review is allowed and budget and latency permit, and never trust written confidence numbers without calibration tests.

Limitations:

- Clean, mostly older Wikipedia photos are an upper bound for phone, street, or parking-lot shots.
- Single runs on 146 photos leave wide 95% ranges, untested repeatability, and cutoffs checked on the same sample.
- Out-of-list cars were not tested, and Wikipedia labels and Claude's badge tags were not manually audited.
- Providers did not pin exact model versions, chat timings include CLI startup, and the study plan was not locked in beforehand. Full run logs and refusals are in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

Full code, caches, and plots live in [06_car_make_model_from_image.ipynb](06_car_make_model_from_image.ipynb). Replay offline from `data/` without API calls:

```bash
pip install -r ../../requirements.txt
jupyter nbconvert --to notebook --execute --inplace 06_car_make_model_from_image.ipynb
```

Live spend was \$0.0749 for 584 Decisions calls on OpenRouter, while chat and tagging runs used subscriptions (Claude reported \$5.64 list price). To re-collect live results, delete `data/cache_*.jsonl` and run with `OPENROUTER_API_KEY` plus signed-in `claude`, `codex`, and `muse` CLIs (`NB_SMOKE=1` runs 6 photos). Good follow-ups would test street or newly released photos, validate 0.90 on fresh data, and add out-of-list cars plus a local CLIP baseline.

### Further reading

Links checked on 17 October 2026.

- [3D Object Representations for Fine-Grained Categorization](https://openaccess.thecvf.com/content_iccv_workshops_2013/W19/html/Krause_3D_Object_Representations_2013_ICCV_paper.html) (Krause et al., 2013). Introduced the Stanford Cars dataset, the usual fine-grained car benchmark.
- [A Large-Scale Car Dataset for Fine-Grained Categorization and Verification](https://arxiv.org/abs/1506.08959) (Yang et al., 2015). CompCars, with web and surveillance photos; the surveillance set is the harder kind of photo suggested above.
- [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020) (Radford et al., 2021). CLIP, the zero-shot image-text baseline suggested above.
- [Multimodal Decisions: Images, Audio, and Video in the Decisions API](https://openrouter.ai/docs/guides/community/multimodal-decisions) (OpenRouter guide). How images go into a Decisions API request, as the notebook's `decide()` function does.
