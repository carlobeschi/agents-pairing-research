# Pair programming vs. adversarial review

Does a coding model solve more problems when two roles share ownership and rotate, or when one author revises code in response to a skeptical reviewer?

**The comparison was inconclusive.** On 71 held-out AtCoder tasks from LiveCodeBench, the rotating pair solved 116 of 142 attempts and the author–reviewer protocol solved 114. The paired difference was +1.41 percentage points (95% CI −4.93 to +7.04). A subsequent [grading audit](analysis/README.md) brought both totals to 117. Neither analysis establishes equivalence.

The author–reviewer protocol generated **15.8% more output tokens** on average. The experiment matched calls and revision opportunities. Billing and end-to-end latency were not measured.

## Read the report

**[Five Calls to Solve a Programming Problem · PDF](report/PairBench-v1.0.pdf)** · [Markdown](report/PairBench-v1.0.md) · Technical Report v1.0 · 16 December 2026

Carlo Beschi · Independent research · [Human and AI contributions](AI_ASSISTANCE.md) · No external academic peer review

The exploratory study compared three workflows at two effort settings. The 912 hard-task attempts include 304 from the hard extension. Pair produced 13.5–22.2% fewer output tokens. Counting input and output equally reduced that gap to 0.4–4.9%. The study does not establish equivalent success or financial savings.

The audit changed 37 grades and identified five more responses where the harness selected prose instead of code. [All five programs](report/programs) passed the sampled hidden suites. Only one belongs to the original primary sample. Including it after checker corrections gives 117 versus 118 solves. The original verdict remains inconclusive.

## Reproduce the results

Use Python 3.14 in a clean environment. The analysis is offline after package installation.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 reproduce.py
```

The last command works in a temporary copy. It checks input hashes, regenerates the primary comparison, the six-condition analysis and the public feedback summaries, and verifies the five source hashes and extraction sensitivity against 125 saved verdicts. It neither invokes models nor executes generated programs. It checks numerical results, not byte-identical charts or every sentence in the report.

For the original primary comparison alone, run `python3 -m analysis.reproduce` with standard-library Python 3.10+. [Instructions for actual program replay](DATA_ACCESS.md) describe the separate benchmark requirement.

## Inspect the evidence

- [Primary and hard follow-up](analysis/README.md) · [436 episode rows](analysis/episodes.csv)
- [Six-condition analysis](paper/README.md) · [912 episode rows](paper/episodes.csv)
- [All 38 tasks](public-audit/PairBench-public-audit.md) · [2,736 scheduled code turns](public-audit/audit_results.csv)
- [Recovered code](report/programs) · [125 hidden verdicts](report/recovered.csv) · [Sensitivity estimates](report/sensitivity.txt)
- [15 prompt examples](paper/provenance/prompts.json) · [Provenance](paper/provenance/README.md)
- [Data access and scope of licences](DATA_ACCESS.md) · [Version history](CHANGELOG.md)

The original report text and figures in report/ are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original research software is [MIT](LICENSE). Third-party material and model-generated submissions are outside these licence grants.

## What changed between arms?

| Turn | Rotating pair | Fixed author and reviewer |
|---|---|---|
| 1 | A writes | A writes |
| 2 | B navigates | B challenges |
| 3 | B revises | A revises |
| 4 | A navigates | B challenges |
| 5 | A revises | A revises |

Each turn was a fresh call to the same low-effort Luna model with a shared transcript. Public-test feedback followed each extracted program. Hidden tests graded the last available program. The protocols change role rotation, ownership and instructions together. The comparison cannot isolate the effect of any one of them.

- [Original report](REPORT.md) covers the hypothesis, methods, intervals and limitations.
- [Audit and data dictionary](analysis/README.md) explains the grading corrections and timing of decisions.
- [Protocol definitions](pairbench/protocols.py) contain the prompts and turn schedules.
- [Harness guide](pairbench/README.md) covers live experiments. These consume model usage and execute generated Python. Use an isolated environment without secrets. The temporary working directory alone provides no security isolation.
