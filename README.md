# Experiment notebooks

This repository is a collection of small, practical tests of AI tools on everyday work.

It is easy to hear big claims about what AI can do and hard to tell where it holds up, where it breaks, and what it costs. Each experiment here takes one concrete task with known right answers, tries AI tools on it, and reports what happened, mistakes included.

You do not need a background in AI or coding to read these. Every experiment lives in its own folder with a plain-English `README.md` that explains the topic from scratch, walks through real examples, shows charts, and says what the results support and where they stop.

## What is in here

The experiments are grouped into four collections:

- [`notebooks/`](notebooks/) holds the main collection. It covers tasks like reading paper forms and PDFs, turning messy spreadsheets into reports, editing long documents, making charts and slides, writing code, planning delivery routes, forecasting numbers, and checking whether AI tools follow safety rules.
- [`notebooks/harnesses/`](notebooks/harnesses/) holds nine experiments on how tools, feedback, software checks and handoffs to helpers affect an AI model's work. Its [overview](notebooks/harnesses/) compares the tasks and results.
- [`notebooks/judges/`](notebooks/judges/) tests using one AI system to grade the work of another. Its [overview](notebooks/judges/) explains how AI grading works and the ways it can go wrong.
- [`econ/`](econ/) looks at the economics of using AI on office work, such as whether checking a cheap model's answers actually saves money and whether splitting a job across several AI workers helps or hurts. See its [overview](econ/).

## A few places to start

If you are browsing for the first time, these five experiments need no technical background:

- [Reading paper lab forms](notebooks/08-lab-requisition-extraction/) checks whether AI tools can read scanned and photographed medical lab forms without missing a checked test.
- [Splitting one case among several agents](econ/48-agent-team-designs/) tests whether passing an office task down a chain of AI workers works better or worse than giving the whole case to one.
- [Staying safe with database queries](notebooks/05-text-to-sql-safety/) tests whether an AI that turns plain questions into database lookups follows read-only rules instead of changing records.
- [Turning messy spreadsheets into financial statements](notebooks/30-workbook-to-statements/) tests whether an AI can convert twenty differently formatted company spreadsheets into one standard report.
- [What changes an AI judge's writing score](notebooks/judges/15-analytical-writing-style/) checks whether an AI grader's score reflects the writing or simply which grader was asked.

## How the tests work

- Tests are small on purpose, usually tens to a few hundred cases. That is enough to show how a method behaves and where it breaks, not enough to rank AI systems in general.
- Most tests use new data written for the experiment or published after the AI models were trained, so a model cannot score well by remembering answers it saw before. The earliest notebooks (01 to 06) used older public data and note that clearly.
- Broken or empty replies are counted separately from wrong answers. When every method scores near 100% or near 0%, the write-up says the test cannot tell them apart.
- Every AI reply is saved in the experiment's `data/` folder. You can read every write-up on GitHub, or re-run any notebook offline without paying for AI calls.

## Re-running a notebook locally

You can read every experiment on GitHub without running any code. To replay a notebook on your own computer using its saved replies (no API keys needed):

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # macOS/Linux: .venv/bin/pip
.venv/Scripts/jupyter lab
```

Open any `.ipynb` file and run all cells. If you want to collect fresh replies from AI providers, each experiment's own `README.md` lists the exact settings and keys required.

## More information

- Ideas for future experiments are listed under [open `notebook-proposal` issues](https://github.com/k-sandhu/experiment-notebooks/issues?q=is%3Aissue+is%3Aopen+label%3Anotebook-proposal).
- All experiments use public or made-up data, with no private or client records. Code and text are MIT licensed (see [`LICENSE`](LICENSE)); third-party data in `notebooks/*/data` keeps its own licence, recorded in each notebook's README (OpenAlex CC0, Chinook MIT, Wikimedia Commons per `images.csv`, and public documents referenced by URL).
- Guidelines for AI coding agents working in this repository are in [`AGENTS.md`](AGENTS.md).
