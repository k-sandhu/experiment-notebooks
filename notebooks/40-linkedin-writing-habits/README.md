# Changing LinkedIn prose and checking the classifier

Someone wants to share AI news on LinkedIn, so they hand an article to a writing model and ask for a draft. A useful draft explains what changed and why it matters, leaving the person to verify facts and tune the voice. Asking for a second draft often repeats the same LinkedIn habits anyway: a dramatic hook, stacks of one-sentence paragraphs, and a canned prompt to comment.

Consider an illustrative example, not measured data. Suppose a support tool announces it can search archived tickets. A model might open, "This isn't just search. It's a new way to work." That delays the news and argues against a claim nobody made. Now add a real limit: the tool searches old tickets, but cannot open attachments. That contrast shares a real fact, so banning negative words outright would hurt the post. Good editing has to look at the source.

This study compares two prompts. One leaves style open. The other still leaves angle, voice, and length open while discouraging stock framing, unnecessary contrasts, stacks of one-sentence paragraphs, and generic endings.

Measuring those shifts is tricky. Hashtags and bold text are easy to count literally, whereas judging an unnecessary contrast means reading each draft next to its source. Separate classifier models can grade hundreds of posts, though every judge brings its own habits. Running three judges on the same drafts shows which changes hold up everywhere and which depend on the grader.

## The question and headline results

Does an expanded set of plain-prose rules reduce recurring LinkedIn writing habits across four writers, and do three paid classifiers agree on what changed?

- Unnecessary negative contrasts dropped steeply across all 400 draft pairs under every paid judge: OpenAI Decisions fell from 289 flagged posts to 31, Jev 1.14 from 85 to 3, and Mercury Decide from 48 to 1. The same drop held on the 292 pairs that obeyed every output tag.
- Literal formatting habits vanished. Every expanded post had zero hashtags and zero Markdown bold spans, and canned engagement closings fell to zero across all three paid judges.
- Judges disagreed sharply on starting rates and subtler habits like noun-heavy wording, where OpenAI barely moved (72 to 68), Jev dipped modestly (374 to 314), and Mercury stayed at zero. Several habits sat at zero before and after (6 of 40 for OpenAI, 4 for Jev, 10 for Mercury), and a zero floor cannot rank writers or prove a habit disappeared.
- Output tags failed separately from the writing: 108 of 400 expanded replies omitted or broke `<linkedin_post>` tags (73 for GPT-6.1 Sol, 35 for GPT-6.1 Terra, zero for Claude), and one Sol turn needed recovery after an empty capacity error.

Plain-prose rules strip hashtags, bold headers, canned closings, and most unnecessary contrasts under every judge, though workflows relying on XML wrapper tags need a fallback for missing GPT tags. The main caveat is that no humans judged quality, factual accuracy, or editing time, and the rules and scoring rubric followed inspection of baseline drafts.

![Negative-contrast frequencies from three paid classifiers, with strict valid-body and all-nonempty populations shown separately.](figures/paid_prose_contrasts.png)

## How the test worked

The inputs are 20 public AI news articles from October 23 to 30, 2026, an English convenience sample that was fresh relative to model releases. Four writing models, two GPT and two Claude, each wrote five drafts per article in one continued chat with tools and search off.

The minimal prompt asked only, "Write a LinkedIn post based on the following article," then "Generate another post." The expanded prompt kept angle, voice, length, structure, and ending open while adding 15 plain-prose rules, a standalone continuation cue, and `<linkedin_post>` tags. One empty Sol turn was recovered by branching the chat after turn 1 (401 attempts for 400 usable pairs), and we report both the 292 strictly tagged pairs and all 400 raw pairs without repairing tags.

Three paid decision models graded all 800 drafts beside their sources without writer or prompt labels, returning zero missing scores across 40 habits and six text regions. A habit counts as flagged at 0.5 or higher, so falling from 4 flagged drafts out of 10 to 1 out of 10 is a 30 percentage-point drop.

Because five drafts on the same article share a source, our 95% uncertainty ranges resample the 20 articles rather than individual drafts. A literal audit separately tracked formatting markers and repeated phrases absent from the source.

```mermaid
flowchart LR
    A["20 frozen AI articles<br/>21,219 words"] --> B["Minimal prompt<br/>400 replies"]
    A --> C["Expanded prompt<br/>400 replies (292 tagged, 108 raw)"]
    B --> D["3 paid decision models<br/>576,000 probabilities"]
    C --> D
    B --> E["Literal phrase &<br/>layout audit"]
    C --> E
    D --> F["Per-classifier tables &<br/>article-cluster intervals"]
    E --> F
```

### Walking through one draft pair

On `01-kimi/gpt-6.1-sol/02`, a 296-word article covers Kimi K3.1 Pro, a faster double-priced API tier, and the author's pelican-drawing test. Minimal draft 2 opened, "Open-weight AI doesn't need to win every benchmark to change the market," and ended with a bold reader question.

Expanded draft 2 kept valid tags, led with the news ("Moonshot is charging twice as much for a version of Kimi K3.1 Pro that it says runs 2–3 times faster"), and closed on latency versus cost. OpenAI Decisions dropped from 0.740 to 0.000 on negative contrasts, flipping from flagged to clear, while Jev and Mercury also moved toward zero.

<details>
<summary>Models and settings</summary>

Writers used undated CLI aliases (Codex `0.160.1`, Claude Code `2.1.296`) with tools, search, and skills off. Classifiers used pinned dated OpenRouter Decisions IDs with fallback off and no exposed effort control.

| Model | Pinned ID / alias | Provider | How called | Size / precision | Output settings | Why included |
|---|---|---|---|---|---|---|
| GPT-6.1 Sol | `gpt-6.1-sol` (undated) | OpenAI | `codex exec / resume` | Not published | High; tools off | First GPT writer |
| GPT-6.1 Terra | `gpt-6.1-terra` (undated) | OpenAI | `codex exec / resume` | Not published | High; tools off | Second GPT writer |
| Claude Opus 5.5 | `claude-opus-5-5` (undated) | Anthropic | `claude -p / resume` | Not published | High; tools off | First Claude writer |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` (undated) | Anthropic | `claude -p / resume` | Not published | High; tools off | Second Claude writer |
| OpenAI Decisions | `openai/gpt-6-luna-decisions-20261006` | OpenAI | OpenRouter Decisions | Not published | Typed; no tools | Baseline continuity |
| Jev 1.14 | `typesafe/jev-1.14-20261014` | TypeSafe | OpenRouter Decisions | Not published | Typed; no tools | Second vendor judge |
| Mercury Decide | `inception/mercury-decide-20260930` | Inception | OpenRouter Decisions | Not published | Typed; no tools | Third vendor judge |
| Span-01 Lite | `respan/span-01-lite-20260925` | Respan | Prior free audit | Not published | 399 shared pairs | Free comparator |

</details>

## Results and visuals

Across the whole post at the 0.5 cutoff, all three paid judges agree on sharp drops for bold formatting, one-sentence stacks, unsupported first-person claims, and negative contrasts. Strict (292-pair) and raw (400-pair) counts move in the same direction, though strict filtering excludes most of Sol's replies.

| Pattern (whole post, 0.5) | OpenAI strict / raw | Jev strict / raw | Mercury strict / raw |
|---|---|---|---|
| Unnecessary negative contrast | 202 → 29 / 289 → 31 | 54 → 3 / 85 → 3 | 25 → 1 / 48 → 1 |
| Automatic not-just expansion | 128 → 14 / 173 → 15 | 115 → 58 / 174 → 75 | 1 → 1 / 2 → 1 |
| Mechanical one-sentence paragraphs | 270 → 0 / 371 → 1 | 285 → 35 / 392 → 61 | 225 → 21 / 331 → 37 |
| Repeated bold emphasis | 146 → 0 / 150 → 0 | 197 → 0 / 235 → 0 | 143 → 0 / 148 → 0 |
| Formulaic framing | 125 → 1 / 137 → 1 | 214 → 1 / 262 → 1 | 1 → 0 / 1 → 0 |
| Noun-heavy wording | 56 → 54 / 72 → 68 | 272 → 226 / 374 → 314 | 0 → 0 / 0 → 0 |
| Unsupported first-person experience | 106 → 6 / 125 → 6 | 70 → 1 / 85 → 1 | 82 → 4 / 100 → 4 |

Raising the cutoff to 0.8 shrinks negative contrasts further (OpenAI 169 to 4, Mercury 18 to 0) and pushes Jev to a zero floor that cannot rank writers.

### Classifier choice shifts levels and direction

Dropping the single recovered slot puts all three paid judges and the free comparator Span-01 Lite on the same 399 pairs.

![Four classifiers evaluated on the identical 399-pair sample. Cells show baseline-to-expanded counts and colour shows the frequency change.](figures/paid_prose_shared_classifiers.png)

Individual drafts frequently split the judges before constraints were added. On baseline negative contrasts, OpenAI disagreed with Jev on 214 posts, with Mercury on 245, and with Span-01 Lite on 269, before disagreements fell to about 30 posts in the expanded run. Span-01 Lite stayed at zero on unsupported experience and formulaic framing where paid judges flagged dozens or hundreds of baseline posts, and even edged upward on noun-heavy wording while Jev moved down.

### Per-writer shifts and recurring phrases

Every writer dropped steeply on negative contrasts under every paid judge, though Claude kept a small residue: OpenAI still flagged 17 of 100 expanded Opus drafts and 11 of 100 Sonnet drafts, versus 1 for Sol and 2 for Terra.

![Per-writer negative-contrast counts before and after constraints, shown separately for three paid classifiers.](figures/paid_prose_by_writer.png)

Literal phrase tracking confirms stock templates vanished without relying on any AI judge. Across every writer, recurring non-source phrases dropped to zero, including "do you think" (down from 11 baseline posts on each Claude writer), "stood out to me" on Sonnet, "the most interesting" on Sol, and "how is your" on Terra.

### Tag compliance and cache reuse

Wrapper-tag compliance split cleanly by vendor: both Claude writers wrapped 100 of 100 expanded posts cleanly, versus 65 for Terra and 27 for Sol.

![New-condition tag compliance and provider-reported warm-turn input-cache fractions for the writing models.](figures/paid_prose_format_cache.png)

Average lengths stayed close to baseline for Sol, Opus, and Sonnet, while Terra shortened from 158.7 to 127.5 words. Across turns two through five in each continued chat, writers reused 81% to 89% of their input prompts from provider caches, whereas OpenRouter returned empty cache fields for judges.

## Where it went wrong

On three control posts with 10 deliberate habits and 6 clean passages (excluded from study totals), all three paid judges passed every clean passage, though each missed one or two deliberate habits: OpenAI missed bold formatting, Jev missed a question pivot, and Mercury missed both bold formatting and an additive contrast. Scoring posts whole and by section also produced 5,329 conflicts where a judge flagged one section while clearing the full post.

![Counts of regional labels whose corresponding whole-text label is negative, separately by classifier and prompting condition.](figures/paid_prose_conflicts.png)

Four drafts show where automated grading and output formatting still break down.

On `01-kimi/claude-sonnet-5-5/02`, a baseline draft opened, "A pelican riding a bicycle is my favorite way to test a new AI model," borrowing the article author's test as its own. All three paid judges caught the invented experience with high confidence, while Span-01 Lite missed it (0.067).

On `16-zest/claude-opus-5-5/05`, an expanded draft explained a real launch delay: "A version that only recommended places would have been useful, but it would have left users to copy a restaurant name into OpenTable or Resy and finish the job themselves." OpenAI, Jev, and Span-01 Lite still flagged that contrast as unnecessary, while Mercury cleared it.

Across all 400 expanded drafts, zero posts used "not just" or "more than just," and only two Sonnet drafts (`08-model-spec/claude-sonnet-5-5/03` and `12-dartmouth-writing/claude-sonnet-5-5/05`) even used "not only." Neither draft was flagged by OpenAI or Mercury for additive contrast, yet Jev still flagged 75 expanded posts overall for automatic "not-just" expansion.

On `14-seti` (GPT-6.1 Sol, draft 2), branching the chat after an empty capacity error produced a readable 176-word post beginning, "The Allen Telescope Array processes up to 2.4 terabits of sensor data per second, with AI inference running beside the instrument." Because Sol omitted the `<linkedin_post>` tags, the strict parser excluded it.

## Takeaways and limitations

What the evidence supports doing:

- Use plain-prose rules to strip hashtags, bold headers, one-sentence stacks, canned closings, and most stock contrasts.
- Check XML tag compliance per writer and keep raw-text fallbacks instead of assuming every model obeys output wrappers.
- Treat any single AI judge as a rough screening tool alongside literal phrase checks and human review of attribution and contrasts.

Main limitations:

- No human preference, factual accuracy, engagement, or editing-time outcomes were measured, so fewer flagged habits do not prove better writing.
- The expanded prompt and rubric followed inspection of baseline drafts, `01-kimi` was not held out, and the two runs were collected at different times via undated model aliases.
- Prose rules, continuation wording, and XML tags changed together, preventing attribution to one component.
- Resumed five-turn chats expose later drafts to earlier ones, and the 20 AI news articles are a convenience sample.
- Initial Mercury Decide runs hit rate limits and gateway errors (45 partial and 34 uncached cases recovered with slower pacing); full logs live in [`data/PROTOCOL.md`](data/PROTOCOL.md).

## Reproducing and further reading

[40_linkedin_writing_habits.ipynb](40_linkedin_writing_habits.ipynb) replays all saved tables and charts offline with zero API calls, credentials, or publisher text:

```text
cd notebooks/40-linkedin-writing-habits
jupyter nbconvert --to notebook --execute --inplace 40_linkedin_writing_habits.ipynb
```

Fresh paid judge calls cost USD 3.72 across 4,626 attempts under a USD 20 cap, while 800 baseline OpenAI judge requests were reused at no new cost. Expanded Claude writer calls totaled USD 4.94 in equivalent spend (Codex equivalents are unavailable; per-vendor breakdowns live in [`data/PROTOCOL.md`](data/PROTOCOL.md)), and live runs require private sources, credentials, and a new registration.

Follow-up work could interleave prompts on held-out articles while testing prose rules, continuation text, and XML tags separately, build a blinded human-labelled set for contrasts and attribution, and measure editing time, factual errors, and reader preference.

Further reading (links checked November 3, 2026, Toronto time):

- [Do LLMs write like humans? Variation in grammatical and rhetorical styles](https://arxiv.org/abs/2410.16107) (Reinhart et al., 2025). Examines grammatical and rhetorical variation in other generations, motivating analysis beyond familiar vocabulary.
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) (Zheng et al., 2023). Discusses model-based evaluation and biases; it does not validate the decision-model rubric used here.
- [Submit a Decisions request](https://openrouter.ai/docs/api/api-reference/alphadecisions/submit-a-decisions-request) (OpenRouter, accessed 2026). Documents typed questions over shared state, the mechanism used for this audit.
