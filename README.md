# Pair programming vs. adversarial review

Does a coding model solve more problems when two roles share ownership and rotate, or when one author revises code in response to a skeptical reviewer?

**The comparison was inconclusive.** On 71 held-out AtCoder tasks from LiveCodeBench, the rotating pair solved 116 of 142 attempts and the author–reviewer protocol solved 114. The paired difference was +1.41 percentage points (95% CI −4.93 to +7.04). A subsequent [grading audit](analysis/README.md) brought both totals to 117. Neither analysis establishes equivalence.

The author–reviewer protocol generated **15.8% more output tokens** on average. The experiment matched calls and revision opportunities. Billing and end-to-end latency were not measured.

## Paper and research materials

[Five Calls to Solve a Programming Problem · PDF](paper/PairBench-Draft-2.pdf) · [Markdown](paper/PairBench-Draft-2.md) · Draft 2, 15 December 2026

The [16 December supplement](paper/provenance/README.md) verifies the prompt templates and program extractor against the retained harness. Read it alongside the paper. The [expanded public-test audit](public-audit/PairBench-public-audit.md) examines all 38 hard tasks and distinguishes checker errors from code extraction failures.

The exploratory study compared solo, pair and adversarial workflows at two effort settings. Its 912 attempts include 304 from the hard extension. Pair generated 13.5–22.2% fewer output tokens than the other workflows. With equal weight for input and output the differences were 0.4–4.9%. Monetary savings and equivalent solve rates remain unestablished.

- [Reproduce the six-condition analysis](paper/README.md) from derived measurements.
- [Inspect the 38-task audit](public-audit/README.md) and regenerate its summary.
- [Read the prompt examples](paper/provenance/prompts.json) for all three schedules.

## Reproduce the comparison offline

From the repository root, using Python 3.10+ and the standard library, run

```sh
python3 -m analysis.reproduce
```

This reads the [436 distinct Luna episodes](analysis/episodes.csv) and the [task split manifest](analysis/split.csv). It prints the original and audited estimates, token ratios and every changed grade. It makes no model calls and executes no generated submissions.

## Data availability

This standalone research snapshot contains code, derived measurements, problem identifiers and split assignments. Original problem statements, test inputs and answers, raw conversations and generated submissions are excluded. The MIT license does not grant rights to third-party benchmark material. The original experiment commit IDs refer to the private source history.

The primary analysis requires no benchmark download. For separate generation work see [LiveCodeBench test6](https://huggingface.co/datasets/livecodebench/code_generation_lite) and the [preparation code](pairbench/prepare_data.py). Only process trusted data in an isolated environment. The legacy loader uses Python pickle. The original decompressed tasks JSONL had SHA-256 `6b677e88389c31814802c408f66f9e0a49546ffa1a0e7abeed1615a58a89804a`. Rebuilding from a mutable upstream source may yield different bytes.

The archived harness preserves the original checker and extraction limitations for inspection. See the [public-test audit](public-audit/PairBench-public-audit.md) before reusing it.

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
