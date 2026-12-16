> **16 December follow-up.** The [original extractor](../paper/provenance/README.md) was verified. All five [recovered final programs](../report/programs) passed 25/25 sampled hidden cases each. See [Section 4.5](../report/PairBench-v1.0.md). The dated audit below preserves what was known before that check.

# What did the coding agents actually get tested on?

PairBench · 15 December 2026 · Public feedback audit across 38 hard tasks

## Finding

Two different steps in our evaluation pipeline could give an agent misleading feedback. The checker sometimes rejected a valid answer. Separately, the program extractor sometimes appears to have selected explanatory text instead of the Python program. The distinction matters because fixing an answer checker cannot rescue a program that never reached it.

In 36 of 912 episodes, the checker rejected at least one valid public solution before the final turn. In a further 24 episodes, selecting the last explicitly labelled Python block would have converted at least one early failure into a public pass on replay. These observations identify exposure to a problem. They cannot tell us what a model would have generated after different feedback.

## Coverage and evidence

All six protocol and effort combinations contributed 38 tasks × four repeats. Each episode scheduled three code turns. Of 2,736 slots, 2,726 logged a public result. Five intermediate turns and five final turns had no fresh result. Nine were adversarial and one was pair. These absences stay separate from grading failures.

The dataset contains 99 distinct task/example positions, giving 7,106 scheduled example checks on logged turns. Eleven example outcomes across six turns remained unresolved after isolated retries. These six low-effort turns span abc389_g, abc390_g, abc392_g, abc397_g and arc194_b. Replay ran under Linux resource limits and cannot establish timings on the original Mac. The original public logs contain per-turn pass counts, not per-case histories.

For 2,720 fully assessed turns the replay using reference output tokens matched every logged pass count. That result verifies the reconstruction at the count level. It says nothing by itself about the validity of the reference rule.

## Checker audit

We reviewed all 38 output specifications. For unique answers we used stored reference tokens, preserving leading zeros in bit strings and avoiding numerical tolerance for integers. We allowed the case variation explicitly specified for arc192_b and checked the shortest palindrome constraint for abc398_f. Problem-specific checks covered minimum-sum XOR assignments, multiplicative order and legal cycles. All 99 reference answers passed these checks. This audit does not independently solve every problem or certify the dataset’s reference answers.

| Task | First draft | Revision | Final draft | All |
|---|---:|---:|---:|---:|
| arc191_c | 24 | 23 | 20 | 67 |
| arc195_c | 6 | 12 | 14 | 32 |
| Total false public rejections | 30 | 35 | 34 | 99 |

Only 65 rejections precede a possible revision. No additional checker discrepancy was observed on fully replayed turns. In particular, abc396_e had substantial hidden-test corrections but no public mismatch. The evidence concerns this harness and these examples. Attribution to an upstream benchmark would require checking its implementation separately.

## Program extraction

We reconstructed a candidate rule that scans Markdown for fenced blocks with an optional Python language label, taking the last match. This reproduced the saved final program in all 912 episodes after trimming outer whitespace, including fallback to an earlier submission. The harness source still needs verification. Intermediate source selection is inferred from response text and counts.

A closing fence from an explanatory block can be misread as an opening fence. The following prose can then be captured up to the opening fence of the actual program. In 33 turns the candidate rule and the last explicitly Python-labelled block selected different text. All 33 logged zero public passes.

| Turn | Different selections | Alternative passed all examples |
|---|---:|---:|
| First draft | 12 | 11 |
| Revision | 16 | 14 |
| Final draft | 5 | 5 |

Five final records provide direct evidence of prose saved as code. The following explicitly labelled programs passed the public examples in the audit. Their hidden-test outcomes remain unknown under the alternative extraction. No study scores were changed.

| Problem | Effort | Protocol | Repeat, zero-based |
|---|---|---|---:|
| abc388_g | Low | Adversarial | 3 |
| abc398_f | Low | Adversarial | 0 |
| abc388_g | Medium | Solo | 0 |
| abc388_g | Medium | Solo | 3 |
| abc388_g | Medium | Adversarial | 3 |

## Early feedback by condition

| Condition | Checker events | Alternative extraction passes | Distinct episodes with either /152 |
|---|---:|---:|---:|
| Low solo | 8 | 2 | 6 |
| Low pair | 11 | 4 | 10 |
| Low adversarial | 10 | 5 | 11 |
| Medium solo | 12 | 7 | 13 |
| Medium pair | 11 | 1 | 7 |
| Medium adversarial | 13 | 6 | 13 |

A single episode can have two affected turns. The final column counts each episode once. The distribution varies by condition, so a common implementation does not guarantee identical exposure.

## Does the output difference survive exclusions?

Percentages measure lower reported output for pair relative to the named comparator. The 25-task analysis removes every task with an observed early failure that changes to a pass under either check. The 20-task analysis also excludes any task with differing extraction at any turn, even without a pass, and any unresolved case. Brackets give nominal paired 95% task-bootstrap intervals for that last subset.

| Comparator | All 38 | Exclude checker tasks, 36 | Exclude early issues, 25 | Strict subset, 20 |
|---|---:|---:|---:|---:|
| Low solo | 13.5% | 12.7% | 11.8% | 12.0% [6.5, 16.9] |
| Low adversarial | 14.0% | 13.9% | 13.4% | 13.45% [7.7, 18.4] |
| Medium solo | 14.8% | 16.9% | 15.7% | 14.1% [9.1, 19.8] |
| Medium adversarial | 22.2% | 24.6% | 24.95% | 22.54% [18.2, 26.6] |

These post hoc subsets change the task distribution. They show that the observed output gap extends beyond the flagged tasks. They cannot isolate role rotation, reconstruct corrected conversations or establish financial savings. The primary verdict remains inconclusive.

## Next verification in the repository

Compare the reconstructed rule with the exact extractor and add regression examples with explanatory fences, multiple Python blocks and no code. Preserve the original scores. Separately test the five recovered final programs on their original hidden cases before drawing any conclusion about solve rates. In future runs retain the extracted source digest, per-example verdict and validator version on every turn.
