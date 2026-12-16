# Pair Programming vs. Adversarial Review
## Confirmatory report

> These are the original grades. See the [grading audit](analysis/README.md) for subsequent corrections and reproducible sensitivity estimates.

**Status:** The primary Luna TEST comparison and its conditional hard-only secondary are complete; both are inconclusive. Xenon independently reproduced the secondary. The secondary does not overturn the primary verdict.

## Executive summary

The primary comparison estimates pair programming minus adversarial review on 71 held-out TEST problems, with two repeats per task and the worker model frozen to `codex:gpt-5.6-luna` at low effort. Pair solved 116/142 episodes (81.7%); adversarial solved 114/142 (80.3%). The estimated difference is **+1.4 percentage points**, with a paired-bootstrap 95% CI of **[−4.9, +7.0] pp**. Because the CI includes zero, the internally pre-specified verdict is **inconclusive**: this experiment neither supports nor refutes the hypothesis.

The primary data passed the confirmatory completeness/provenance gates: 142 unique task-repeat keys per arm, expected model/effort/protocol/call counts, and zero logged execution errors. Both arms used five calls per episode; adversarial produced about 1.16× the output tokens overall. The incomplete Haiku 4.5 pilot is reported separately and remains unanalysed and unpooled.

## Question and protocol

**Hypothesis:** With other conditions held equal, two-agent pair programming solves more coding problems than two-agent adversarial review.

- **Primary outcome:** hidden-test solve rate, paired by task; positive difference favors pair.
- **Split:** 71 held-out TEST tasks × 2 repeats per arm (142 episodes per arm).
- **Worker:** `codex:gpt-5.6-luna`, low effort; four parallel execution slots per arm.
- **Budget:** five calls and three code turns per episode in each arm; shared transcript and public-test feedback; final program scored on hidden tests.
- **Inference:** paired task-level bootstrap 95% CI; exact McNemar on tasks where both repeats are solved; a CI containing zero means inconclusive. The sign test and per-repeat McNemar are robustness diagnostics.
- **Frozen implementation:** both TEST arms used snapshot `3845c73`; protocol, data, sandbox and scoring stayed frozen, with resume/error-summary plumbing only. The Codex invocation is the approved wrapper from `52e0d16`. Confirmatory report gate: `--confirmatory-test --worker luna`.

Primary runs: pair `33ce3416-8c85-4c89-8ad6-4c56fb1b0004`; adversarial `b2bcbf0d-1896-422f-b293-2be439e50055`.

## Primary result

| Measure | Pair | Adversarial | Pair − adversarial / result |
|---|---:|---:|---:|
| Hidden-test solved | 116/142 (81.7%) | 114/142 (80.3%) | +1.4 pp; 95% CI [−4.9, +7.0] pp |
| Both-repeats-solved discordances (1/2 counts as unsolved) | — | — | Pair-only 4, adversarial-only 5; exact McNemar p = 1.00 |
| Sign test on task-level means | — | — | Pair better on 9 tasks, adversarial on 6; p = 0.61 |
| Per-repeat discordances | — | — | Repeat 0: 5 vs. 4; repeat 1: 4 vs. 3; all p ≥ 0.73 |
| Execution/provenance gate | 142 unique keys; 0 setting mismatches; 0 errors | 142 unique keys; 0 setting mismatches; 0 errors | Passed |

**Verdict: INCONCLUSIVE.** The point estimate favors pair slightly, but the interval is compatible with a modest effect in either direction. Do not describe the observed +1.4 pp as evidence that pair programming is better.

## Exploratory strata

These are secondary, exploratory slices; none changes the primary verdict.

| Slice | Tasks | Pair | Adversarial | Difference (pp) | 95% CI |
|---|---:|---:|---:|---:|---:|
| Easy | 17 | 100.0% | 100.0% | 0.0 | — |
| Medium | 16 | 93.8% | 93.8% | 0.0 | — |
| Hard | 38 | 68.4% | 65.8% | +2.6 | [−7.9, +13.2] |
| Jan–Feb 2025 | 36 | — | — | +1.4 | [−8.3, +11.1] |
| Mar–Apr 2025 | 35 | — | — | +1.4 | [−4.3, +7.1] |

The easy slice is at ceiling, while the hard-only estimate is noisy and its interval includes zero. The date split is exploratory and does not establish or rule out training-data exposure.

## Output-token usage

Mean output tokens per episode (task × repeat). Both arms used five calls per episode. Adversarial/pair output-token ratios are shown to make the budget difference explicit; these measurements are within-model only.

| Difficulty | Pair output tokens | Adversarial output tokens | Adversarial / pair |
|---|---:|---:|---:|
| Easy | 500 | 695 | 1.39× |
| Medium | 2,507 | 3,045 | 1.21× |
| Hard | 5,036 | 5,722 | 1.14× |
| All | 3,380 | 3,915 | 1.16× |

Mean input tokens were approximately 46,107 per pair episode and 46,414 per adversarial episode. At full precision, all-TEST output usage was 3,380.37 pair vs. 3,915.24 adversarial tokens per episode (1.158×, reported as 1.16×). On matched primary keys the adversarial/pair ratios were 1.389× easy, 1.214× medium and 1.136× hard. The comparison is call-matched, not token-matched; adversarial used somewhat more output tokens and did not show a higher point estimate. These are Codex-reported `output_tokens`; the reasoning-token breakdown and subscription billing were not recorded. Compare these figures within Luna only, not across model families.

## Haiku 4.5 pilot — not analysed

The earlier Haiku 4.5 TEST checkpoints are incomplete (pair 43/142; adversarial 23/142) after Claude authentication failures. Treat them only as an operational pilot: **do not calculate or report a Haiku pair-vs-adversarial effect, and do not pool these records with Luna.**

## Pre-specified hard-only secondary — completed result

**Status: COMPLETE; INCONCLUSIVE.** This follow-up was triggered by the inconclusive primary and is secondary only. It cannot overturn the primary verdict.

- Scope: 38 TEST-hard tasks, four repeats per arm in total. Repeats 0–1 are retained from the primary; repeats 2–3 add 76 episodes per arm (380 calls per arm; 760 total).
- Pair run: `c41635f5-3f7d-442c-82f3-df53d2a1273c`.
- Adversarial run: `a75bf9b7-e733-4518-9399-88697a276767`.
- Frozen analysis: module `pairbench.secondary_hard` in `pairbench/secondary_hard.py` at commit `4ec3ae0`; require exact keys/settings, paired bootstrap CI, and the adverse one-arm-flip veto.

| Secondary result | Pair | Adversarial | Pair − adversarial | 95% CI | Veto/status |
|---|---:|---:|---:|---:|---|
| Hard tasks over four repeats | 105/152 (69.1%) | 106/152 (69.7%) | −0.7 pp | [−7.9, +5.9] pp | No errors; no veto; inconclusive |

Independent reproduction by Xenon gave −0.66 pp, 95% CI [−7.89, +5.92] pp, with the same counts; both arms had 152 valid keys, 76 byte-identical inherited rows per arm, and zero errors. No adverse one-arm-flip veto applied.

Across all four hard repeats, output tokens averaged 4,895 per pair episode and 5,692 per adversarial episode (1.16×). By block, adversarial/pair was 5,722/5,036 for repeats 0–1 and 5,661/4,754 for repeats 2–3, a 1.14–1.19× range; these token and block-rate differences are descriptive.

## Limitations and threats to interpretation

1. **Ceiling / limited headroom:** easy tasks are solved by both arms and medium is also high. The hard slice is more discriminating, but its interval remains wide.
2. **Worker-model deviation:** the initial confirmatory plan used Haiku 4.5 with prompts frozen at `1147dd9`. After the authentication/cost issue, the confirmatory TEST switched to Codex GPT‑5.6 Luna at low effort. The 12-task DEV-hard calibration was 18/24 solved (75%), inside the pre-set 20–80% gate, but it was only a small headroom screen (run `937dd7c4-3a10-4a43-8d8e-e51fc0638cf4`). The incomplete Haiku pilot remains unanalysed and separate.
3. **Training-data exposure:** AtCoder/LiveCodeBench problems are public. The exploratory date slices cannot determine whether either model saw a task during training.
4. **Single worker model:** the confirmatory comparison is limited to Codex GPT‑5.6 Luna at low effort; it does not establish cross-model generality.
5. **Token asymmetry:** calls and code turns match, but adversarial used 1.16× the Codex-reported output tokens overall and about 1.14× on hard. This is call-matched, not token-budget-matched; the reasoning-token breakdown and subscription billing were not recorded.
6. **Interim outcome visibility.** The primary decision rule was recorded before launch. An alert exposed the pair rate at 59/142 to the run operator before the director specified the conditional extension. The extension was specified before either primary arm finished and before the extra repeats started. The records do not establish that the director saw the estimate. See the [timeline](analysis/README.md#timeline).
7. **Sampling and equivalence:** two primary repeats and four hard repeats still leave intervals that include zero. These are null-detection results, not evidence of equivalence. The primary and secondary 95% intervals extend to +7.0 pp overall and +5.9 pp on hard, respectively; smaller pair advantages remain possible.

## Final conclusion

**Primary verdict: INCONCLUSIVE.** Current TEST evidence does not establish that pair programming outperforms adversarial review, nor that adversarial review is better. The hard-only secondary is also inconclusive (−0.7 pp, 95% CI [−7.9, +5.9]) and does not change the primary verdict. Neither result establishes equivalence; smaller effects remain possible. Keep the Haiku pilot separate and unanalysed.

## Sources

- Pair primary run: `33ce3416-8c85-4c89-8ad6-4c56fb1b0004`.
- Adversarial primary run: `b2bcbf0d-1896-422f-b293-2be439e50055`.
- Hard-only secondary pair run: `c41635f5-3f7d-442c-82f3-df53d2a1273c` (complete).
- Hard-only secondary adversarial run: `a75bf9b7-e733-4518-9399-88697a276767` (complete).
- Analysis code: `pairbench.compare`, `pairbench.slices`, and `pairbench.secondary_hard` (`pairbench/secondary_hard.py` at `4ec3ae0`).

## Reproducing

Code is on `main` at `d70d44b` in `~/OpenResearch/agents-pairing` (`pairbench/`). Primary: `python3 -m pairbench.compare <pair> <adv> --confirmatory-test --worker luna`. Secondary: `python3 -m pairbench.secondary_hard`. Per-run records are in `~/.local/share/openresearch/local-runs/<run-id>/repo/runs/`.
