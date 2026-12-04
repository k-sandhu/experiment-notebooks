# Can a model write executable bytes directly?

A computer processor runs raw bytes that encode tiny instructions: fetch a number, add another, jump to an address, or return an answer. Normally, a programmer writes readable code and lets build tools turn it into a runnable file. Asking a language model to emit those bytes itself tests whether it can handle that entire translation alone.

Consider a simple illustrative example, separate from the measured tests. Imagine a calculation that multiplies the first input by 37, multiplies the second by 11, and adds 23, turning 2 and 3 into 130. Because processors store numbers in fixed-size slots, adding 1 to the largest unsigned 64-bit integer wraps back to zero. Code that works on small numbers can still fail when wraparound is part of the rule.

Complete file tools are much harder. A sorting tool must read text, keep duplicates, handle negative numbers, and reject bad input cleanly. On Linux, a standalone program must also begin with an ELF (Executable and Linkable Format) header telling the operating system where to load the code and which byte to run first.

There are three ways a model can produce a runnable Linux binary. It can write C and let a compiler and standard library build the file. It can write assembly, which uses readable names for machine instructions, and let an assembler and linker package it. Or it can skip every build tool and emit every byte of the finished Linux executable directly as hexadecimal text.

## The question and headline results

Can GPT-6.1 Sol, with all tools disabled, write complete Linux x86-64 executables directly as raw bytes, and how do accuracy and token cost compare with writing assembly or C?

- Across five tasks (two numerical calculations and three file tools), all 15 first-attempt programs passed all 128 hidden test cases, totaling 1,920 passing checks out of 1,920. On the three matched file tools, Direct ELF, NASM + linker, and C + compiler each passed 3 out of 3.
- Every reply was readable and loadable: 0 format, build, or loader failures, 0 crashes or timeouts, and 0 wrong outputs. Scoring only readable artifacts leaves the 3 out of 3 tie unchanged.
- Because every program hit a 100% ceiling on a single first try, no case separated the routes, so this pilot cannot rank workflows or measure repeatability across runs.
- Generation cost separated them sharply. Writing the integer sorter directly as raw bytes took 16,408 output tokens and about five and a half minutes, compared with 2,829 tokens for assembly and 1,613 tokens for C.

In practice, the model built working Linux executables from scratch as raw bytes, covering parsing, sorting, compression, and error handling without build tools. One passing attempt per task on small inputs (up to 4,096 bytes) shows feasibility, not reliability across repeated tries or larger software.

![Exact hidden-case scores for fifteen programs across five tasks, with callable functions separated from complete executables.](figures/task_correctness.png)

## How the test worked

Prompts, hidden inputs, and scoring rules were frozen before calling the model. The pilot began with two unsigned 64-bit numerical tasks, affine arithmetic (`(37*x + 11*y + 23) mod 2^64`) and greatest common divisor (`gcd(0, 0) = 0`), each tested as a raw machine-code function, an assembly function, and a Direct ELF executable.

Once all six numerical programs hit 100%, three bounded file tools were added across Direct ELF, NASM + linker, and C + GCC:

- An integer sorter that reads up to 128 signed 32-bit numbers and prints them in ascending order while keeping duplicates.
- A run-length compressor that reads up to 4,096 raw bytes and writes `[count, value]` pairs, splitting runs longer than 255 bytes into chunks.
- A transaction summarizer that reads a simple `account,amount_cents` CSV (up to 128 rows, accounts 0 to 63) and prints totals ordered by account ID, including zero totals.

Each task has 128 hidden cases (640 total, generated in Python on November 3, 2026, after the model's April 30, 2026 cutoff), including 16 boundary cases per task. Both text tools also mix 16 malformed files into their 128 cases, where bad input must print `ERR` and exit with code 2 with no partial output. Exact Python reference programs compute expected outputs and exit codes, with no AI judge.

```mermaid
flowchart TD
    specs["5 specs, 15 requests<br/>(1 first try each)"] --> model["GPT-6.1 Sol (codex exec)<br/>high effort, tools off"]
    inputs["640 hidden cases<br/>128 per task"] --> gold["Exact Python oracles"]
    model --> cache["15 cached responses"]
    cache --> direct["5 Direct ELF<br/>hex decode only"]
    cache --> fn["4 numerical functions<br/>2 raw, 2 assembled"]
    cache --> nasm["3 NASM + linker"]
    cache --> c["3 C + GCC -O2"]
    direct --> linux["11 binaries in<br/>isolated Linux Docker"]
    nasm --> linux
    c --> linux
    fn --> emu["4 functions in<br/>Unicorn emulator"]
    linux --> score["1,920 case checks<br/>stage, load, exact bytes"]
    emu --> score
    gold --> score
```

The main metric is all-or-nothing program pass rate: passing 127 of 128 files still fails the program, because one broken edge case violates the contract. Every call runs in a fresh session with no edits or retries.

Direct ELF replies are hex-decoded with no wrapper, assembly is built with NASM and GNU `ld`, and C is compiled with GCC (`-O2`) plus the standard C library, including `qsort`. Complete binaries run in a network-free Linux Docker container, while numerical functions run in the Unicorn emulator with a 0.5-second timeout and register checks.

### End-to-end worked example

In hidden case `affine-004`, `x = 6` and `y = 9` (the prompt showed only 2 and 3), so the expected answer is `37*6 + 11*9 + 23 = 344`. For the raw function route, the model returned 14 hexadecimal bytes:

```text
48 6b c7 25 48 6b d6 0b 48 8d 44 10 17 c3
```

Disassembling those unchanged bytes with Capstone reveals four x86-64 instructions:

| Bytes | Instruction | Effect on `affine-004` (`x = 6`, `y = 9`) |
|---|---|---|
| `48 6b c7 25` | `imul rax, rdi, 0x25` | `6 * 37 = 222` in `RAX` |
| `48 6b d6 0b` | `imul rdx, rsi, 0xb` | `9 * 11 = 99` in `RDX` |
| `48 8d 44 10 17` | `lea rax, [rax + rdx + 0x17]` | `222 + 99 + 23 = 344` in `RAX` |
| `c3` | `ret` | Return `344` to evaluator |

Unicorn executes these 14 bytes, confirms `RAX = 344` and intact registers, and scores a pass. Complete Direct ELF files follow the same strict rule: the compressor opens with the standard ELF header bytes `7f 45 4c 46` and decodes straight into a 296-byte Linux binary.

<details>
<summary>Models and settings</summary>

| Model | Pinned identifier | Provider and route | Size and precision | Settings | Why included |
|---|---|---|---|---|---|
| GPT-6.1 Sol | `gpt-6.1-sol`; CLI `0.160.1` (no immutable weight snapshot exposed) | OpenAI via `codex exec`, fresh ephemeral session | Not published | High reasoning effort; default tier and sampling; neutral base instruction; tools disabled and audited | Coding model for existence, complexity, and usage test |

Reference: [GPT-6.1 Sol documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol) (cutoff April 30, 2026).

</details>

## Results and visuals

Every route passed all 128 hidden cases per task, including all 16 malformed files on both text tools. Keeping malformed cases separate ensures that a program ignoring errors (87.5% on valid files alone) or always printing `ERR` cannot appear competitive.

| Task | Route | Bytes | Correct | Output tokens | Reasoning | Seconds | API equiv. (USD) |
|---|---|---:|---|---:|---:|---:|---:|
| Affine arithmetic | Raw function | 14 | 128/128 | 254 | 217 | 9.3 | 0.016894 |
| Affine arithmetic | Direct ELF | 192 | 128/128 | 1,112 | 935 | 26.1 | 0.025674 |
| Affine arithmetic | Assembly function | 14 | 128/128 | 168 | 128 | 8.7 | 0.016048 |
| GCD | Raw function | 28 | 128/128 | 496 | 435 | 14.4 | 0.019348 |
| GCD | Direct ELF | 224 | 128/128 | 2,639 | 2,430 | 56.3 | 0.029548 |
| GCD | Assembly function | 25 | 128/128 | 234 | 166 | 7.8 | 0.016742 |
| Integer sorter | Direct ELF | 1,348 | 128/128 | 16,408 | 13,704 | 333.9 | 0.178868 |
| Integer sorter | NASM + linker | 9,920 | 128/128 | 2,829 | 1,552 | 70.9 | 0.042990 |
| Integer sorter | C + compiler | 16,016 | 128/128 | 1,613 | 700 | 36.0 | 0.030756 |
| Run-length compressor | Direct ELF | 296 | 128/128 | 3,557 | 3,218 | 79.7 | 0.050280 |
| Run-length compressor | NASM + linker | 5,232 | 128/128 | 903 | 456 | 25.3 | 0.023652 |
| Run-length compressor | C + compiler | 15,888 | 128/128 | 520 | 194 | 14.2 | 0.008318 |
| Transaction totals | Direct ELF | 1,152 | 128/128 | 14,592 | 12,275 | 295.7 | 0.160802 |
| Transaction totals | NASM + linker | 10,144 | 128/128 | 3,382 | 2,039 | 71.2 | 0.048614 |
| Transaction totals | C + compiler | 16,048 | 128/128 | 1,482 | 516 | 35.4 | 0.029540 |

Reported output tokens include hidden reasoning tokens as a subset. The chart splits each call into reasoning tokens and final returned text.

![Reported output tokens separated into reasoning and final-artifact tokens for each generated program.](figures/generation_usage.png)

With accuracy tied at 100%, the contrast is thinking effort and wait time. The six numerical programs used under 5,000 output tokens combined, while the Direct ELF sorter and transaction tool each took 14,500 to 16,500 tokens and roughly five minutes, with over 80% in reasoning. Handing instruction encoding and layout to NASM and the linker cut output tokens four to six times, and writing C cut them roughly tenfold.

Input tokens stayed near 7,200 to 7,400 per call due to fixed CLI context. Binary sizes reflect packaging rather than execution speed, which was not benchmarked: GCC files sit near 16 KB from startup and library headers, while Direct ELF packs everything into one compact segment.

## Boundary cases and error analysis

With zero failures or disagreements across 1,920 checks, there are no broken runs to dissect. Instead, planned boundary and malformed cases show the traps every route cleared, passing all 16 boundary cases per task and all 16 malformed files on both text tasks.

![Three direct executable successes showing the input, expected output and matching returned result.](figures/case_panels.png)

The panels display three Direct ELF boundary checks (`sorter-002`, `rle-007`, and `transactions-001`), and a fourth case below tests malformed-input cleanup:

- Case `sorter-002` checks negative numbers, zero, ordering, and duplicates. Given `3 -1 3 0`, each program printed `-1`, `0`, `3`, and `3` without dropping the repeated 3.
- Case `rle-007` feeds 256 copies of `A` (byte `0x41`) to the compressor. Because one count byte holds at most 255, each program split the run into `ff 41 01 41` instead of wrapping to zero.
- Case `transactions-001` gives two entries for account `17` (`1250` and `275`) plus `-300` for account `42`. Every program summed account 17 to `1525` and printed `17,1525` before `42,-300`.
- Case `transactions-031` opens with a valid header and row (`1,2`) before a bad row (`2,bad`). Each program printed only `ERR` and exited with code 2 without leaking partial totals from row 1.

## Takeaways and limitations

What the evidence supports doing:

- Use C or assembly with normal build tools for practical software: they matched Direct ELF on correctness while saving four to ten times in output tokens and minutes of wait time.
- Treat raw-byte ELF generation as a clean capability test on small specifications, not a replacement for compilers.
- Pair exact test oracles with malformed-input suites, and budget future direct-binary runs around parser-style tools (14,000 to 17,000 output tokens each) rather than tiny math tasks.

Limitations:

- One first attempt per task at a 100% ceiling cannot rank workflows or measure repeatability.
- Contracts are tightly bounded (inputs up to 4,096 bytes, 128 items, and regular files) and leave out pipes, general CSV quoting, dynamic memory, concurrency, and operating-system error recovery.
- Each route receives different external help: C uses GCC and the standard library, assembly uses NASM and the linker, and Direct ELF gets no build tools. The test compares full workflows rather than isolating one skill.
- The model identifier `gpt-6.1-sol` does not pin fixed weights, so future fresh runs may differ. Protocol history and amendments, including widening the Unicorn timeout to 0.5 seconds and adding the file tools after the numerical ceiling, live in [`data/PROTOCOL.md`](data/PROTOCOL.md) and [`data/streams_v2/PROTOCOL.md`](data/streams_v2/PROTOCOL.md).

## Reproducing and further reading

All code lives in [`43_direct_binary_pilot.ipynb`](43_direct_binary_pilot.ipynb). Default execution replays the 15 cached responses offline with zero API spend, using `requirements.txt` and local Linux Docker with the recorded compiler image (GCC 14.2.0, NASM 2.16.03, GNU ld 2.44), so no generated executable runs on Windows:

```powershell
cd notebooks/43-direct-binary-pilot
python -m pip install -r requirements.txt
docker build -t experiment43-toolchain:streams-v2 data/streams_v2/toolchain
jupyter nbconvert --to notebook --execute --inplace 43_direct_binary_pilot.ipynb
```

Fresh runs require `DIRECT_BINARY_FRESH=1` and missing cache slots. All 15 saved calls used 109,522 input tokens and 50,189 output tokens, including 38,965 reasoning tokens, for a standard API equivalent of USD 0.698073 (subscription billing is unavailable). Saved tables and caches sit in `data/` and `data/streams_v2/`.

### Future work

- Run at least 10 fresh candidates per file-task route to estimate pass rates and token spread.
- Add harder stateful tasks, such as a parenthesised expression evaluator or key-value command processor, to move off the 100% ceiling.
- Compare first attempts with a single diagnostic repair step, and benchmark native speed on matched binaries.

### Further reading

Links were opened and checked on November 3, 2026 (America/Toronto):

- [ELF program loading](https://gabi.xinuos.com/elf/07-pheader.html) (Xinuos, ELF Object File Format 4.3 draft, accessed 2026). Explains the segment and entry information a complete executable must supply.
- [NASM output formats](https://www.nasm.us/doc/nasm09.html) (NASM contributors, accessed 2026). Describes assembler output formats used to turn the source control into ELF object code.
- [GCC optimisation options](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html) (GNU Project, accessed 2026). Documents the compiler optimisation setting used for the C workflow.
- [GNU linker command-line options](https://sourceware.org/binutils/docs/ld/Options.html) (GNU Project, accessed 2026). Gives the linker interface used to construct the assembly executables.
- [How SQLite is tested](https://sqlite.org/testing.html) (SQLite contributors, accessed 2026). Shows why boundary inputs, malformed data and independent test machinery matter beyond a few successful examples.
