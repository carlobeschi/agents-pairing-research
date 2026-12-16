# Grading audit and reproducibility

The [original report](../REPORT.md) retains the grades used for the planned analysis. The audit is a **post hoc sensitivity analysis**. The frozen harness is unchanged.

| Sample and scoring | Pair | Adversarial | Pair minus adversarial, percentage points (95% CI) |
|---|---:|---:|---:|
| Primary, original | 116/142 | 114/142 | +1.41 [−4.93, +7.04] |
| Primary, audited | 117/142 | 117/142 | 0.00 [−5.63, +5.63] |
| Hard, original | 105/152 | 106/152 | −0.66 [−7.89, +5.92] |
| Hard, audited | 109/152 | 112/152 | −1.97 [−8.55, +4.61] |

## Data and analysis

Run `python3 -m analysis.reproduce` from the repository root. The script checks coverage against the TEST rows in [the split manifest](split.csv) and uses [the original bootstrap](../pairbench/slices.py) with sorted task IDs, seed 0 and 10,000 paired task resamples. It also divides total adversarial output tokens by total pair output tokens. Sample sizes match across arms.

[episodes.csv](episodes.csv) contains one row per task, protocol and zero-based repeat. The four Luna run IDs are listed in the [report](../REPORT.md). Repeats 0–1 come from the primary runs for all 71 tasks. Repeats 2–3 come from the extension for 38 hard tasks. The hard analysis includes all four repeats and therefore overlaps the primary. The partial Haiku pilot and subsequent diagnostics are excluded.

- `task`, `protocol`, `repeat` form the unique key.
- `frozen` is the original hidden-test result (1 for solved, 0 otherwise).
- `audited` retains that result except for the 11 documented changes below. Unchanged values include submissions outside the targeted replay.
- `output_tokens` sums the reported output counts across five successful calls. It does not measure money spent.

The export permits statistical reproduction. Independent regrading would additionally require the original generated programs, which are omitted along with transcripts and operational logs.

## Why 11 grades changed

The [original checker](../pairbench/sandbox.py) compared whitespace-separated tokens with a generic numeric tolerance. The audit replayed selected final submissions against the available cases. Each change below counts once, even when an episode enters both analyses.

| Task | Changed episodes | Reason |
|---|---|---|
| [abc396_e](https://atcoder.jp/contests/abc396/tasks/abc396_e) | Both protocols, repeats 0–3, fail → pass | Multiple minimum-sum XOR assignments exist. Check all constraints and the minimum achievable sum by choosing the less frequent bit value per connected component. |
| [arc191_c](https://atcoder.jp/contests/arc191/tasks/arc191_c) | Adversarial 0, fail → pass | Check bounds and multiplicative order. Verify the requested exponent and exclude its quotient by each distinct prime factor. |
| [arc191_a](https://atcoder.jp/contests/arc191/tasks/arc191_a) | Pair 1, pass → fail | A large exact integer was four below the maximum. Relative tolerance accepted it. |
| [arc195_c](https://atcoder.jp/contests/arc195/editorial/12524) | Adversarial 2, fail → pass | Check feasibility, counts, coordinates, uniqueness and every move including the closing edge. Different valid cycles need not match the reference. |

The [LiveCodeBench errata](https://github.com/LiveCodeBench/LiveCodeBench/blob/main/ERRATA.md) discuss multiple valid answers. An [independent audit](https://simoneresearch.com/evidence/livecodebench-audit-2026.json) prompted further checks. Our local numeric comparison rule is specific to this harness. Regrading cannot undo misleading public feedback during generation. This targeted review cannot estimate the prevalence of grading errors.

## Timeline

Internal records on 15 December 2026, GMT. These timestamps document the sequence of decisions and do not imply an external registration.

| Time | Event |
|---|---|
| 10:37 | Primary plan and settings recorded internally (#148). |
| 10:58 | Both primary arms launched after calibration. |
| 11:16 | A monitoring alert showed the operator a pair solve rate of 0.881 at 59/142. |
| 11:44 | The director specified the hard-only extension conditional on an inconclusive primary (#195). The records do not establish director exposure to the alert. |
| 11:45 | Secondary analysis frozen in `4ec3ae0`. |
| 11:47–11:53 | Primary arms finished and the primary verdict was reported. |
| 11:58 | Additional hard repeats authorised. |

The primary plan preceded interim visibility. The secondary was specified during primary data collection and before additional repeats, with incomplete blinding.
