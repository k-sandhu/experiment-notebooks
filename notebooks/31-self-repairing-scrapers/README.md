# Can a language model write, check and repair the programs that watch 20 news pages?

Finance teams regularly track announcements on outside websites: central bank rates, tax deadlines, payment terms and supplier surcharges. Every Monday, an analyst visits each site and copies four facts from new releases into a spreadsheet: headline, publication date, author and full text. Across 20 sites that takes an hour or two a week, and on a busy morning an important change is easy to miss.

Consider one tax authority newsroom where each page prints both "Published 5 October" and "Last updated 9 October". Because the tracker sorts by original announcement date, copying the update date makes a deadline shift look four days newer and hides it from anyone filtering for last week's news. A careful reader checks both labels, whereas a hurried reader or a brittle script grabs the first date it sees.

Teams usually automate this with small copying programs called scrapers. Writing 20 scrapers by hand is tedious because every site has its own layout, and redesigns break them loudly by returning nothing or quietly by copying the wrong date. A language model offers two options: read every new release directly each week, or write a scraper once from an example page and repair it only when a check flags trouble.

Without a human answer key, those checks are either free automatic rules watching for crashes, bad dates, leftover markup and sudden drops in article counts, or a paid review where a stronger model compares two sampled records against the original pages. Everything here is fictional: the 20 Kestrian organisations, their `.example` sites and all 240 news releases were built for this test.

[![Interactive explainer: AI-written programs that copy news pages](https://k-sandhu.github.io/visual-explainer-skills/examples/31-self-repairing-scrapers/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=31-self-repairing-scrapers)

*Click the image to open the [interactive visual explainer](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=31-self-repairing-scrapers): A team copies new releases from 20 news pages into a tracker. Step through how an AI model writes the copying programs, which free checks catch breaks, and what repairs cost.*

## The question and headline results

Can a language model write working scrapers for 20 differently built news pages from one example, repair its own breaks across four weeks including six site redesigns using blind checks, and beat reading every page directly on accuracy and cost?

- Both Claude writers hit the test ceiling. Sonnet 5.5 got all 20 sources right on its first try, while Haiku 5.5 got 19 of 20 immediately and all 20 after one repair. Free rules caught all four week-3 redesign breaks and one repair fixed each. Because both finished with all 593 of 593 release-weeks right, the test cannot rank Haiku against Sonnet on accuracy.
- Granite 4.2 8B struggled to write code. Of its 20 first programs, 7 crashed and 4 returned nothing, leaving 11 unreadable or empty failures; 3 failed rules, 2 passed rules with wrong answers and 4 worked. Rules alone allowed 22 silent wrong source-weeks over the month, while Claude Opus 5.5 review cut silent errors to 1 and raised week-4 accuracy from 10 to 16 of 20 sources.
- Free rules catch loud breaks well but miss quiet bugs: across 135 planted errors, rules flagged 48 while Opus 5.5 caught all 135 with zero false alarms on 20 clean controls.
- Reused scrapers with free rules hit 100% accuracy at the lowest cost: \$0.28 over four weeks with Haiku 5.5 and \$1.76 with Sonnet 5.5, whereas weekly Opus reviews added about \$5 without catching extra Claude bugs. Direct reading cost \$4.25 with Sonnet at 100%, while Granite was far better at reading pages directly (96.5% for \$0.06) than at writing scrapers (49.6% to 68.1%).

For a finance team, Haiku 5.5 can write scrapers once, run them weekly at near-zero cost and lean on free rules for redesigns, saving paid reviews for new scrapers, repairs or weaker coders.

The main caveat is that these 20 websites are fictional, small at 3 to 8 KB per page and tidy, with one author designing the traps and rules. Real websites are much larger and messier, creating unexpected quiet bugs where free rules are weakest.

![Cumulative four-week cost and share of 593 release-weeks correct across nine methods](figures/cost_vs_accuracy.png)

## How the test worked

To prevent memorisation, GPT-6.1 Sol wrote 240 fresh releases spanning August to October 2026. Code wrapped them into 20 layouts over four Mondays, creating 80 snapshots and 593 release-weeks, with each listing showing up to 8 newest items. Every site had one layout quirk such as HTML tables, JavaScript feeds, French dates or split bodies, and six sites were redesigned before week 3.

Haiku 5.5, Sonnet 5.5 and Granite 4.2 8B each ran under free rules alone and under rules plus an Opus 5.5 review of two sampled records at roughly \$0.06 per check. The rules verified clean runs, valid fields, full bodies over 200 characters matching the fetched pages and week-to-week continuity; every true snapshot passed all rules. Failures triggered up to two repairs and one rewrite before flagging a human. As a baseline, all three models also read all 240 pages directly from their links.

The main score counts **sources extracted fully correctly** in a week: every listed release present, exact title, date and author, plus at least 95% word overlap with the true body (measured by F1 score). Pulling a 30-word newsletter box into a 200-word article scores 0.93 and fails, while trimming 10 words scores 0.97 and passes. One wrong date among eight releases marks the whole source wrong.

```mermaid
flowchart LR
    W["Writer model<br/>listing + 1 sample"] --> X["Sandbox run<br/>690 runs"]
    X --> R{"Free rules"}
    R -->|"fail"| P["Report: error,<br/>requests, checks"]
    R -->|"pass (rules)"| OK["Accept & reuse"]
    R -->|"pass (review)"| V["Opus 5.5 review<br/>2 records"]
    V -->|"ok"| OK
    V -->|"problem"| P
    P -->|"rounds 1-2: repair<br/>round 3: rewrite"| W
    P -->|"after round 3"| H["Flag for human"]
```

### Worked example: Harrow & Finch Bank

Harrow & Finch loads releases from a JSON feed where `published_at` is stored in milliseconds since 1970:

```json
{"id": 3837, "title": "Equipment programme expands after strong demand from regional ...",
 "published_at": 1790602200000, "author": {"display_name": "Devran Holt", "team": "Media relations"}}
```

Haiku 5.5's first scraper (`hfb_week1_round0_generate.py`) found the feed and copied all six titles, authors and bodies, but passed milliseconds to Python's `datetime.fromtimestamp`, which expects seconds. Every date became `None`, leaving 18 of 24 fields right.

The date rule flagged the missing dates immediately. Haiku's repair (`hfb_week1_round1_repair.py`, costing \$0.013) divided millisecond values by 1,000 and hit 24 of 24 fields. That code ran untouched in week 2; when the bank retired the feed with a "410 Gone" error in week 3, the empty-list rule caught the break and one repair switched versions.

<details>
<summary>Models and settings</summary>

| Role | Model | Version / provider | Call | Size & precision | Why included |
|---|---|---|---|---|---|
| Writer & reader | Claude Haiku 5.5 | Anthropic CLI | `claude -p` | Not published | Smallest current Claude, low-cost choice |
| Writer & reader | Claude Sonnet 5.5 | Anthropic CLI | `claude -p` | Not published | Mid-sized Claude, tests repair reduction |
| Writer & reader | Granite 4.2 8B | `ibm-granite/granite-4.2-8b-20260831` (DeepInfra) | OpenRouter | 8.8B, BF16 (Apache 2.0, Aug 2026) | Small open-weight model to self-host |
| Reviewer | Claude Opus 5.5 | Anthropic CLI | `claude -p` | Not published | Stronger tier so no writer reviews itself |
| Text author | GPT-6.1 Sol | OpenAI CLI | `codex exec` | Not published | Separate provider so models never read own text |

</details>

## Results and visuals

| Method | W1 first | W1 final | Release-weeks right (of 593) | Silent wrong source-weeks | Calls | 4-week cost |
|---|---|---|---|---|---|---|
| Haiku 5.5 programs, rules only | 19/20 | 20/20 | 593 (100%) | 0 | 25 | \$0.28 |
| Sonnet 5.5 programs, rules only | 20/20 | 20/20 | 593 (100%) | 0 | 24 | \$1.76 |
| Sonnet 5.5 reads every page | n/a | n/a | 593 (100%) | n/a | 240 | \$4.25 |
| Haiku 5.5 programs, rules + review | 19/20 | 20/20 | 593 (100%) | 0 | 107 | \$5.31 |
| Sonnet 5.5 programs, rules + review | 20/20 | 20/20 | 593 (100%) | 0 | 108 | \$7.03 |
| Granite 4.2 8B reads every page | n/a | n/a | 572 (96.5%) | n/a | 240 | \$0.06 |
| Haiku 5.5 reads every page | n/a | n/a | 560 (94.4%) | n/a | 240 | \$0.23 |
| Granite 4.2 8B programs, rules + review | 4/20 | 9/20 | 404 (68.1%) | 1 | 202 | \$4.87 |
| Granite 4.2 8B programs, rules only | 4/20 | 9/20 | 294 (49.6%) | 22 | 103 | \$0.06 |

![Week 1 correct sources by repair round and final week-1 outcome per condition](figures/build_rounds.png)

Writer quality decided week 1. Both Claude models handled nearly every trap immediately, while Granite 4.2 8B reached 9 of 20 sources after three repair rounds. Under rules alone, 6 broken Granite programs slipped past with cut-off bodies, swapped dates or leftover job titles; \$1.36 of Opus review caught 5 of those 6 silent bugs.

![20 sources across 4 weeks per condition showing unchanged passes, repairs, flags and silent errors](figures/weekly_grid.png)

In quiet weeks 2 and 4, all 40 Claude scrapers cost \$0.00 under rules alone, while weekly Opus reviews spent around \$1.25 a week finding nothing wrong. In week 3, four redesigns broke every Claude program; rules caught all 16 breaks and one repair fixed each, while the two subtler redesigns never broke Claude.

Granite behaved very differently. Its rules-only run carried 5 or 6 silently wrong sites each week, whereas Opus reviews forced extra repairs that lifted Granite from 9 correct sources in week 1 to 16 by week 4.

![Share of 135 planted errors and 20 controls flagged by free rules versus Opus review](figures/planted_errors.png)

Across 690 main runs, free rules caught 232 of 272 broken runs, including every Claude break, with zero false alarms on 418 good runs; every missed failure was Granite's. Opus reviewed 239 runs, catching 17 of 18 broken ones while rejecting 9 valid outputs over minor formatting quirks like single line breaks or French percent spacing.

The planted-error chart shows why free rules miss quiet mistakes: rules reliably spotted missing authors, swapped dates and dropped articles, but rarely caught trimmed paragraphs, shortened titles or shifted dates. Keep in mind too that direct reading looks unusually cheap here because our sample pages average 2,000 tokens; real corporate pages are 10 to 50 times larger, scaling reading bills up while reusable scrapers stay near zero.

## Where it went wrong

All 23 silent wrong source-weeks came from Granite 4.2 8B programs, with 22 under rules alone and 1 under review. Four cases in [`data/attempts.jsonl`](data/attempts.jsonl) and [`data/programs/`](data/programs/) show where each method hits its limit.

At Port of Kestrel Bay in week 1, only paragraph one sits in the initial page while the rest loads from a second link. Granite stopped at paragraph one, returning around 600 characters per story. That cleared the 200-character rule all month under rules alone; Opus spotted the missing `body-rest` section, though Granite needed seven tries over two weeks to fetch it.

At Ostara Commodities Exchange in week 1, Granite produced the one bug that slipped past review by reading "04.09.2026" as 9 April on the only release with day 12 or lower. Neither sampled record had the error; in week 2, "08.10.2026" landed in the sample, Opus caught the swap and one repair fixed it, while rules alone missed it all month.

At Corvel Packaging in week 3, Opus proved stricter than our score. Both Claude scrapers kept an inline "Related:" line inside two bodies; the text still passed the 95% overlap cutoff, yet Opus flagged the stray link and triggered a clean repair.

Direct page reading drifted at Meridian Ratings and Pensions Oversight Authority. Haiku left Meridian's disclaimer in 10 of 14 bodies and dropped dates on 2 of 13 Pensions Oversight releases despite having the dates in its prompt. A working scraper applies one consistent rule to every page.

## Takeaways and limitations

What the evidence supports:

- Have a capable model like Haiku 5.5 write scrapers once and reuse them at a sixth of Sonnet 5.5's cost.
- Run free automatic rules on every scrape and keep last week's summary so count or fill-rate drops catch redesigns.
- Reserve paid review for new scrapers, post-repair runs or weak coders rather than working code.
- If limited to an 8B open-weight model, read pages directly rather than generating scrapers.

Limitations:

- The 20 test sites are small and tidy with one quirk each; real sites add much larger pages, bot blocks, rate limits, scripts and PDFs.
- One author designed the site traps, field definitions and rules, likely helping Claude succeed on the first try.
- Each pairing ran once per site, so Granite's week-4 gap of 10 versus 16 shows direction rather than precision.
- Planted errors hit every record at once so two-record reviews always saw them; single-record bugs can still slip past, as Ostara Exchange showed.
- The study spans four weeks, six planned redesigns, list API prices, direct-reading prompts given each link and no relevance filter.

## Reproducing and further reading

Full code, cached replies and generated scrapers live in [31_self_repairing_scrapers.ipynb](31_self_repairing_scrapers.ipynb). Replay offline from `data/` with no API calls:

```bash
jupyter nbconvert --to notebook --execute --inplace 31_self_repairing_scrapers.ipynb
```

Set `NB_RERUN_PROGRAMS=1` to re-run saved scrapers (0.8 seconds median). Live runs need `NB_LIVE=1`, signed-in `claude` and `codex` CLIs and `OPENROUTER_API_KEY`. Total list-price spend across all 1,166 replies was \$22.16: \$15.33 for Opus reviews, \$4.54 for direct reads and \$2.29 for writing and repairing scrapers, while GPT-6.1 Sol ran on a subscription.

Good next steps would be repeating the test on 20 real 30 to 150 KB news pages, planting single-record errors (1 in 8) to measure two-record review recall, and testing a medium open-weight coder like Qwen3.8 27B.

Further reading (links checked on 2026-10-29):

- [Wrapper Maintenance: A Machine Learning Approach](https://arxiv.org/abs/1106.4872) (Lerman, Minton and Knoblock, 2003). Detected 35 of 37 site changes across 27 hand-built wrappers from learned output patterns.
- [Language Models Enable Simple Systems for Generating Structured Views of Heterogeneous Data Lakes](https://arxiv.org/abs/2304.09433) (Arora et al., 2023). Compares direct LLM reading with LLM-written extraction code, reporting a 110-fold token reduction.
- [Teaching Large Language Models to Self-Debug](https://arxiv.org/abs/2304.05128) (Chen et al., 2023). Shows models fix more of their own code when given execution feedback.
- [AutoScraper: A Progressive Understanding Web Agent for Web Scraper Generation](https://arxiv.org/abs/2404.12753) (Huang et al., 2024). Generates scrapers by stepping through page structure progressively.
