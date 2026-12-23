# PairBench

## What if we asked the agents to pair?

I kept coming across the same piece of advice about writing software with AI. Get one agent to write the code and another to pick holes in it. Let the first one fix it. That's adversarial review.

By then it seemed to be everywhere. Every now and then I'd come across someone who'd tried getting two agents to pair program. I was curious about that one. I'd spent years working with software teams and I wanted to see some evidence. Would the agents solve more problems if they took turns at the keyboard?

I used [OpenResearch](AI_ASSISTANCE.md) to explore that question. I was also trying to learn how to do research with agents. I've been calling this *vibe research*. I brought the question. For much of the methodology, the agents took the lead and I followed along. I'm still working through some of those choices.

**The short answer is that the experiment was inconclusive.**

[Read the report (PDF)](report/PairBench-v1.0.pdf) · [Who did what](AI_ASSISTANCE.md) · [Inspect the evidence](#inspect-the-evidence)

## The experiment

Same model, same problem, five calls. Watch what happens on turn 3. In the pair, the agent giving advice takes over the next draft. In adversarial review, the original author keeps the keyboard.

| Turn | Rotating pair | Fixed author and reviewer |
|---|---|---|
| 1 | A writes | A writes |
| 2 | B navigates | B challenges |
| 3 | B revises | A revises |
| 4 | A navigates | B challenges |
| 5 | A revises | A revises |

Each turn was a fresh call to the same low-effort Luna model with a shared transcript. Public-test feedback followed each extracted program. Hidden tests graded the last available program. The protocols change role rotation, ownership and instructions together. The comparison cannot isolate the effect of any one of them.

## What we found

On 71 held-out AtCoder tasks from LiveCodeBench, the rotating pair solved 116 of 142 attempts and the author–reviewer protocol solved 114. The paired difference was +1.41 percentage points (95% CI −4.93 to +7.04). A subsequent [grading audit](analysis/README.md) brought both totals to 117. Neither analysis establishes equivalence.

The author–reviewer protocol generated **15.8% more output tokens** on average. The experiment matched calls and revision opportunities. Billing and end-to-end latency were not measured.

The exploratory study added solo self-refinement and a second reasoning effort setting. The 912 hard-task attempts include 304 from the hard extension. Pairing produced 13.5–22.2% fewer output tokens than the alternatives. Counting input and output equally reduced that gap to 0.4–4.9%. The study does not establish equivalent success or financial savings.

## What happens when the grader gets it wrong?

One program gave an answer that was off by 3,912. The grader accepted it. The number was large enough for the difference to fall within its tolerance, but the problem asked for an exact integer. Elsewhere the grader rejected valid solutions because more than one answer was possible.

There's a wrinkle here. The agents saw public test results as they worked. We can correct a final score afterwards. We can't tell what an agent would have written if it had received the right feedback on an earlier draft.

The audit changed 37 of the 912 hard-task grades and identified five more responses where the harness selected prose instead of code. [All five programs](report/programs) passed the sampled hidden suites. Only one belongs to the original primary sample. Including it after checker corrections gives 117 versus 118 solves. The original verdict remains inconclusive.

The figure below shows **pairing versus solo self-refinement** across the two effort settings. Pairing started five solves ahead and ended three behind after both checks. None of these estimates establishes a reliable advantage.

![Pair versus solo on hard tasks. The difference changes from +5 to −1 to −3 solves as scoring is revised.](report/scoring.png)

See [section 4 of the report](report/PairBench-v1.0.md#4---what-changed-when-we-checked-the-grader) for the audit and its limits.

## Read the report

**[Five Calls to Solve a Programming Problem · PDF](report/PairBench-v1.0.pdf)** · [Markdown](report/PairBench-v1.0.md) · Technical Report v1.0 · 16 December 2026

Carlo Beschi · Independent research · [Human and AI contributions](AI_ASSISTANCE.md) · No external academic peer review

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

- [Original report](REPORT.md) covers the hypothesis, methods, intervals and limitations.
- [Audit and data dictionary](analysis/README.md) explains the grading corrections and timing of decisions.
- [Protocol definitions](pairbench/protocols.py) contain the prompts and turn schedules.
- [Harness guide](pairbench/README.md) covers live experiments. These consume model usage and execute generated Python. Use an isolated environment without secrets. The temporary working directory alone provides no security isolation.

## Licence

The original report text and figures in report/ are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original research software is [MIT](LICENSE). Third-party material and model-generated submissions are outside these licence grants.
