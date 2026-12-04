# Twelve models, seven languages: how fast is the code an AI model writes?

Every morning a busy web server leaves millions of log lines, and someone wants a summary of errors, busiest pages and slowest responses. On this study's two-million-line log, plain Python takes about 7 seconds. Once a day that barely matters, but across thousands of pipeline files or billed cloud servers those seconds add up, and a memory-hungry script will not fit on a small machine.

Languages trade ease of writing for speed. Python checks each step as it runs, making heavy loops slow. Rust, C++ and Go compile into native machine code ahead of time, while Java, C# and JavaScript speed up busy loops as they run. Because Python often borrows fast array math from NumPy, this study tests Python both on its own and with NumPy.

AI coding models change that trade-off: asking for Rust or C++ takes no more effort than asking for Python. Model choice matters too. Two models writing the same Go log summary can produce the same answer at very different speeds if one uses a general text pattern and the other scans the fixed format by hand.

You can also run a model in an agent session, where it builds, tests and times code across turns, or ask for the whole program in one reply with no tools. Sessions let a model catch slow code, but it re-reads the conversation every turn: GPT-6.1 Sol read about 589,000 input tokens per program in sessions versus 15,100 in a single reply.

## The question and headline results

When ten AI models write eight fresh programs across seven languages (with and without NumPy for Python) in agent sessions, are they right, how fast are they, and how much speed comes from the language versus the model? How do single replies from three models compare?

- Every program passed every hidden test: all 832 model-written programs (640 session, 192 one-reply) plus 8 simple-Python references ran with zero build, crash, timeout or format errors. Because accuracy sits at a 100% ceiling, this test cannot rank models on correctness.
- Every model ranked the languages in the same order. Compiled languages (Rust, C++ and Go) won all 80 session pairs and all 24 one-reply pairs. C#, Java and JavaScript came next, followed by NumPy, with plain Python 27 to 40 times slower than the fastest version.
- Without Python, language explained 47% of speed variation and model choice explained 39%: language ruled math tasks, while models ruled text and tables. On the speed index (1.0 is the ten-model average; lower is faster), Claude Opus 5.5 led sessions at 0.64, GPT-6.1 Terra and Nemotron 3.5 Super VL trailed, and seven middle models overlapped.
- Single replies kept 100% accuracy. Claude Fable 5.2 finished fastest overall at 0.60, level with Opus sessions. On GPT-6.1 Sol, the one model tested both ways, single replies averaged 1.13x its session run time at less than half the cost (USD 4.55 versus about USD 11), though nine programs ran more than twice as slow.

On the morning log summary, plain Python took 3.4 to 5.7 seconds, most session models' fastest versions took about half a second, Terra's took 1.6 seconds, and Fable's single-reply C++ finished in 0.23 seconds. Main caveat: each model wrote each program once, and only Sol ran both ways.

[![Interactive figure: how much slower is each programming language across the eight tasks](https://k-sandhu.github.io/visual-explainer-skills/examples/39-language-speed-figure/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-language-speed-figure)

*Interactive figure: language speeds task by task.*

## How the test worked

Eight fresh tasks written on 2026-10-30 cover four math problems (`springs`, `align`, `heat` and `walkers`) and four text or graph problems (`wordpairs`, `ledger`, `logscan` and `routes`). Two independent references agreed on all 55 hidden inputs.

```mermaid
flowchart LR
    spec["8 tasks"] --> sess["160 sessions (10 models)"]
    spec --> one["192 one-reply (3 models)"]
    sess --> progs["832 programs"]
    one --> progs
    progs --> check["626 builds + 4,755 checks"]
    check --> time["5 shuffled runs"]
```

Session models ran two sessions per task aiming for top single-threaded speed (multi-worker allowed on `walkers`); single-reply runs disabled tools and gave an explicit specification. Every program ran five shuffled times on one Windows laptop across two days, with day-two times divided by 0.94 after Opus re-timed 6% faster on day two. Averages use geometric means, and 95% intervals resample tasks.

### Worked example: the heat task

On `heat`, a 400 by 400 grid updates 250 times, replacing each cell with an exact integer average of itself and its four neighbors. Claude Sonnet 5.5 wrote flat-array loops in compiled and virtual-machine languages, shifted arrays in NumPy, and packed several cells into single large integers in plain Python.

Its C++ and Rust versions finished in about 0.05 seconds, roughly twice as fast as C# and Go, four times as fast as Java and JavaScript, and eight times as fast as NumPy. Sonnet's packed Python took 0.87 seconds, versus 15.8 seconds for a simple Python reference. In one reply, Fable wrote a Rust version using fast vector instructions in 0.044 seconds, close to Opus's 0.037-second session version.

[![Interactive lesson: one heat program raced in nine languages](https://k-sandhu.github.io/visual-explainer-skills/examples/39-heat-race/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-heat-race)

*Interactive lesson: race all nine heat versions.*

<details>
<summary>Models and settings</summary>

Effort high; closed sizes unpublished. Open-weight models ran in `claude -p` via a local OpenRouter proxy pinned to each maker. Toolchains: rustc 1.99, MSVC 19.40 (`/O2 /GL`), Go 1.27.3, .NET 8, Java 23, Node 22.17, Python 3.13.5, NumPy 2.2.6 (extra libs: serde, serde_json, regex, rayon; nlohmann/json; Jackson). CLIs: Claude Code 2.1.296, codex-cli 0.160.1, Muse Code 1.4.14.

| Model | Pinned version | Provider / CLI | Size / role |
|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, `claude -p` | Largest |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, `claude -p` | Mid-size |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic, `claude -p` | Smallest |
| GPT-6.1 Sol | `gpt-6.1-sol` | OpenAI, `codex exec` (both) | Larger, both ways |
| GPT-6.1 Terra | `gpt-6.1-terra` | OpenAI, `codex exec` | Smaller |
| Muse Wonder Full | `muse-wonder-full-1.0` | Meta, `muse exec` | Larger |
| Muse Wonder | `muse-wonder-1.0` | Meta, `muse exec` | Smaller |
| DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash-20261017` | DeepSeek / OpenRouter | MoE 552B (8-16B active)+196B lookup, FP8/4-bit |
| GLM 5.3 Flash | `z-ai/glm-5.3-flash-20260826` | Z.AI / OpenRouter | MoE 320B (18B active), FP8 |
| Nemotron 3.5 Super VL | `nvidia/nemotron-3.5-super-vl-20261015` | Nvidia / OpenRouter | MoE 120B (12B active), free tier |
| GPT-6 Astra | `gpt-6-astra` | OpenAI, `codex exec` (1-reply) | Most capable |
| Claude Fable 5.2 | `claude-fable-5-2` | Anthropic, `claude -p` (1-reply) | Most capable |

</details>

## Results and visuals

### Compiled languages win for every model

![Relative time of each language version per model, geometric mean over eight tasks, darker cells slower.](figures/relative_speed_heatmap.png)

Rust won 34 of the 80 session matchups, C++ won 32 and Go won 14, while C++ led more than half of the one-reply matchups. Compared with each model's faster Python version, compiled code ran 3x to 12x faster and virtual-machine languages ran 2x to 7x faster.

### Language decides arithmetic; model decides text and tables

![Share of within-task log run-time variation explained by language versus model.](figures/language_vs_model.png)

On the four math tasks, language explained 61% to 85% of the non-Python speed spread. On the four text and graph tasks, the model explained 56% to 70%, because parser and table choices mattered more than language. Adding Python lifts language's share from 47% to 86%.

### Larger models wrote faster code, regardless of session length

![Model speed index per author with 95% intervals on a log axis.](figures/model_speed.png)

| Author | Mode | Index (95% CI) | Fast/slow | Cost |
|---|---|---|---|---|
| Claude Fable 5.2 | 1-reply | 0.60 (0.51-0.71) | n/a | USD 58.93 |
| Claude Opus 5.5 | session | 0.64 (0.56-0.74) | 36 / 0 | USD 40 |
| GPT-6.1 Sol | session | 0.83 (0.75-0.94) | 5 / 0 | USD 11 (sub) |
| Claude Sonnet 5.5 | session | 0.85 (0.77-0.93) | 6 / 1 | USD 7.9 |
| Muse Wonder Full | session | 0.85 (0.74-0.94) | 6 / 2 | sub |
| DeepSeek V4.1 Flash | session | 0.87 (0.79-0.96) | 5 / 0 | USD 8.0 |
| GPT-6.1 Sol | 1-reply | 0.94 (0.86-1.03) | n/a | USD 4.55 |
| GPT-6 Astra | 1-reply | 0.98 (0.91-1.05) | n/a | USD 18.41 |
| Claude Haiku 5.5 | session | 0.98 (0.89-1.07) | 0 / 7 | USD 2.7 |
| Muse Wonder | session | 1.02 (0.89-1.17) | 5 / 3 | sub |
| GLM 5.3 Flash | session | 1.06 (0.96-1.19) | 1 / 2 | USD 2.2 |
| Nemotron 3.5 Super VL | session | 1.53 (1.34-1.77) | 0 / 21 | USD 0 |
| GPT-6.1 Terra | session | 1.84 (1.47-2.25) | 0 / 28 | USD 1.2 (sub) |

Every company's larger model beat its smaller sibling, Opus led sessions in every language, and DeepSeek V4.1 Flash matched mid-priced closed models at USD 8.0. Session length did not predict speed: Opus and Nemotron both averaged 19 minutes per session yet landed near opposite ends.

### Single reply against agent sessions

![GPT-6.1 Sol one-reply run time plotted against its session run time for all 64 programs.](figures/one_reply_vs_agent.png)

Most of Sol's 64 single-reply programs kept pace with its sessions (25 faster, 26 within 10%), but without timing feedback nine ran more than twice as slow versus one more than twice as fast (plain-Python `heat`).

Across models, Fable beat Opus sessions in 39 of 64 matchups, though heavy reasoning usage made it pricier (USD 58.93 versus USD 40). Astra averaged 15% slower than Sonnet sessions.

### Small inputs, memory and build overhead

![Run time against input size from 1/256 to full size for wordpairs, routes and heat.](figures/size_sweep.png)

On tiny inputs, start-up dominates: launching Rust, C++ or Go takes about 0.03 seconds, virtual machines and Python take about a tenth of a second, and importing NumPy takes a quarter of a second. At tiny sizes NumPy lags Rust several times over, while at full size plain Python falls 12x to 29x behind.

Compiled code also used much less memory, typically 1x to 3x the smallest footprint versus up to 11x for virtual machines and Python (on `wordpairs`, C++ stayed under 0.27 GB while Python reached 1.8 GB). Clean builds took 1 to 5 seconds, with rebuilds under a second.

## More interactive visuals

| Interactive visual | What you can explore |
|---|---|
| [How much slower each programming language runs](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-language-ladder) | Guess the speed ladder for eight versions, then compare against ten models. |
| [Language or AI model: which sets the speed?](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-language-vs-model) | Sort 20 programs by language and model to see which explains more. |
| [Which AI writes faster code, at what cost](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-models-and-testing) | Compare model speed, price and one-reply versus sessions. |
| [Start-up, memory and build time across languages](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-beyond-speed) | Guess the slowest language on a tiny job, then scale up the input. |

## Where it went wrong: slow choices, not wrong answers

Since every program passed every test, error analysis looks at correct programs that ran far slower than peers in the same language.

[![Interactive lesson: correct programs, same language, very different speeds](https://k-sandhu.github.io/visual-explainer-skills/examples/39-same-language-gaps/thumb.jpg)](https://k-sandhu.github.io/visual-explainer-skills/view.html?ex=39-same-language-gaps)

*Interactive lesson: guess which of two correct approaches ran faster.*

- On `ledger`, Terra parsed a million lines into full JSON trees (11.4 seconds in C++, 7.2 seconds in Go), while byte scanners finished in under 2 seconds. Haiku's NumPy `ledger` took 24.4 seconds, triple its plain-Python version.
- On `routes` and `wordpairs`, timing beat guessing. Sol's single replies looped in Python inside NumPy `routes` (5.25 seconds) and built an oversized hash table in Go `wordpairs` (2.88 seconds); in sessions, Sol switched to array math and a sorted table, cutting both to roughly a second.
- On Go `logscan`, Terra checked every line with one long regular expression (3.7 seconds), while all nine other session models scanned the fixed layout by hand in under 0.6 seconds.
- On plain-Python `heat`, packing several cells into large integers took about a second versus 6 to 10 seconds for cell-by-cell loops. On Rust `walkers`, Muse Wonder Full stepped four walkers together in 0.044 seconds, nearly nine times faster than Muse Wonder's branching loop.

## Takeaways and limitations

When speed or memory matters, ask for Rust, C++ or Go: every model ran 3x to 12x faster than its best Python with short builds. On text and tables, pick a stronger model too, since algorithm choices shifted speed by up to 15x within one language. Clear single-reply prompts cut Sol's cost by about 60% at 100% accuracy, provided you time the code on a real input to catch slow outliers.

Key limitations:

- Each model wrote each program once, so another run could pick another algorithm, and the seven middle session models overlapped.
- Only Sol ran both ways, so Fable and Astra mix model, method and prompt. Models were asked for speed, open-weight models ran via proxy, and 55 failed sessions were re-run.
- Timing ran on one Windows laptop with background load (9% to 14% repeat spread) and one 0.94 day-two adjustment factor.
- Accuracy hit a 100% ceiling. Opus wrote the specs, Sol wrote the generators, and two analysis choices (pooling variation and day-two drift adjustment) were finalized after early results (see [`data/PROTOCOL.md`](data/PROTOCOL.md)).

## Reproducing and further reading

Replay offline from [`data/`](data) via [`39_rust_vs_python.ipynb`](39_rust_vs_python.ipynb):

```bash
jupyter nbconvert --to notebook --execute --inplace 39_rust_vs_python.ipynb
```

Live runs need the toolchains listed above, `claude`, `codex`, `muse`, `OPENROUTER_API_KEY`, and about 7 hours on mains power (see [`bench`](bench) and [`data/PROTOCOL.md`](data/PROTOCOL.md)). Direct API spend totalled about USD 61 for completed sessions and USD 81.9 across the three one-reply runs, plus subscriptions, USD 17.3 in failed sessions and a small earlier pilot, with per-model figures in the table above. Natural next steps are repeating runs per task, testing Fable in sessions and Opus in single replies, and adding one timing-feedback pass after a single reply.

Further reading (links checked 2026-11-12):

- [EffiBench: Benchmarking the Efficiency of Automatically Generated Code](https://arxiv.org/abs/2402.02037) (Huang et al., 2024). Run time and memory of code from 42 models on LeetCode problems, in one language.
- [Is Self-Repair a Silver Bullet for Code Generation?](https://arxiv.org/abs/2306.09896) (Olausson et al., 2024). Letting a model repair its code from test feedback gains less than expected once its cost is counted, the trade-off behind the session and one-reply comparison here.
- [Energy efficiency across programming languages: how do energy, time, and memory relate?](https://doi.org/10.1145/3136014.3136031) (Pereira et al., 2017). Run time, memory and energy of 27 languages on expert-written programs.
