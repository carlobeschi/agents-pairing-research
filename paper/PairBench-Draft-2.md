# Five Calls to Solve a Programming Problem

## Pairing, adversarial review and self-refinement on AtCoder

Carlo Beschi  ·  Independent researcher  ·  15 December 2026  ·  Draft 2

### Abstract

We compared rotating driver–navigator pairing with a fixed author and adversarial reviewer using one coding model, five calls and three code turns per attempt. On 71 held-out AtCoder problems with two repeats, pairing solved 116/142 attempts and adversarial review solved 114/142 (paired difference +1.4 percentage points, 95% interval −4.9 to +7.0). A conditional extension on 38 hard problems was also inconclusive. An exploratory comparison added solo self-refinement and a second reasoning effort setting. Correcting 37 of 912 grades reversed the small observed lead of pairing over solo at medium effort. Pairing generated 13.5–22.2% fewer reported output tokens than the other workflows. Counting input and output equally reduced this difference to 0.4–4.9%. Neither measure establishes monetary savings. Output differences began before review and persisted after excluding two problems with documented false public feedback. Medium effort was associated with an 8.3-point increase in solve rate across protocols, subject to execution-order confounding. The data resolve neither equivalence nor the separate contributions of prompt wording and role rotation.

## 1   Introduction

A model that reviews another model’s program consumes a turn that the author could have used to inspect its own work. The practical question is how best to spend that turn. A navigator can help develop a solution and then take responsibility for revising it. A dedicated reviewer can keep challenging the same author. A solo author can reconsider its own assumptions. Comparing any of these with a single draft would also change the number of revision opportunities.

Our contribution is an empirical comparison of three implementations and an audit of how grading and token accounting affect the conclusions. We first tested the directional hypothesis that rotating pairs solve more problems than adversarial review. We then asked two exploratory questions. How do both compare with a solo author given the same number of calls? How much text does each workflow generate? These questions lead to different decisions for a team that limits calls, one that limits tokens and one that needs a specified probability of success.

---

## 2   Related work and experimental design

Self-Refine [1] uses a model’s own feedback to revise its answer. Our solo condition follows that pattern and also receives public-test feedback. PairCoder [2] studies driver–navigator collaboration and role switching. Here, the driver changes on a fixed schedule even when the first program passes every public test.

The object of criticism also matters. DebateCoder [3] uses generated test cases and execution to challenge solutions. Qiu and Gill [4] introduce a critic who assesses a reviewer’s advice. Our adversarial reviewer challenges the program directly. The author can respond, but no third agent adjudicates the review. A proposed counterexample does not automatically become an executable test.

### 2.1   What an agent means in this experiment

Every call was a fresh invocation of the same worker, codex:gpt-5.6-luna. Names, role instructions and the shared transcript carried identity across turns. A and B below denote roles enacted by that model. Four concurrent runners per arm handled separate episodes in the primary experiment.

| Protocol | Code 1 | Feedback 1 | Code 2 | Feedback 2 | Code 3 |
|---|---|---|---|---|---|
| Pair | A drives | B navigates | B drives | A navigates | A drives |
| Adversarial | A writes | B reviews | A revises | B reviews | A revises |
| Solo | A writes | A reflects | A revises | A reflects | A revises |

*Table 1. Each row describes one five-call episode. Solo entered only in the exploratory study.*

The navigator offers constructive advice and takes over the next draft. The fixed reviewer looks for defects and counterexamples, and the author addresses objections. These prompts jointly vary stance, ownership and wording. The comparison estimates the result of deploying each complete protocol.

### 2.2   Tasks and outcomes

We used 109 AtCoder problems from January–April 2025 in LiveCodeBench [5], code_generation_lite, test6. A seeded split stratified by difficulty allocated 38 problems to development and 71 to held-out testing. The test set comprised 17 easy, 16 medium and 38 hard problems. The public suite ran after extracted programs. The last available program had to pass every sampled hidden test, up to 25 per problem, with a ten-second limit per case. A solve therefore measures success on the sampled tests. It does not certify correctness on every valid input.

---

## 3   Confirmatory comparison

### 3.1   Decision rule and chronology

We averaged the two binary outcomes for each task within each protocol, subtracted adversarial from pair, and averaged the 71 differences. The paired percentile bootstrap resampled tasks with their repeats intact. The prespecified rule classified a 95% interval containing zero as inconclusive. A separate exact McNemar test classified a task as solved only when both repeats passed. This stricter measure asks about consistent success.

An earlier Haiku 4.5 pilot stopped after authentication problems with 43 pair and 23 adversarial episodes. We excluded those records. After switching models, a low-effort Luna calibration solved 18 of 24 attempts on 12 hard development problems, inside the planned 20–80% range. The fixed primary sample size and decision rules were recorded internally before the Luna test launch. During execution, an operator saw the interim pair rate (59 attempts) and an individual adversarial result. The conditional hard follow-up was specified during the primary run before completion. The record provides no indication that the agent setting the follow-up saw the interim rate. Blinding was incomplete.

### 3.2   Results under the original scoring rule

| Comparison | Tasks | Repeats | Pair | Adversarial | Difference in pp [95% CI] |
|---|---|---|---|---|---|
| Primary | 71 | 2 | 116/142 | 114/142 | +1.4 [−4.9, +7.0] |
| Hard follow-up | 38 | 4 | 105/152 | 106/152 | −0.7 [−7.9, +5.9] |

*Table 2. Both comparisons used low effort. The follow-up retained the first two hard repeats and added two more. The rows overlap.*

The primary solve rates were 81.7% and 80.3%. Four tasks passed both repeats only for pair and five only for adversarial review (exact McNemar p = 1.00). On task means, pair led on nine problems and adversarial on six (two-sided sign test p = 0.61). The other 56 tied. Every expected task–repeat key was present and neither arm logged an episode error.

Both protocols solved every easy attempt and 30 of 32 medium attempts each. The conditional follow-up concentrated additional sampling on the hard tasks. All 76 inherited records per arm matched the original rows and no error-based veto applied. Both comparisons were inconclusive. The primary interval still permits a seven-point advantage for pair.

The primary ran to its planned endpoint. The hard extension reused data and provides no independent replication.

The protocols used different amounts of output even in the primary run. Mean reported output was 3,380 tokens for pair and 3,915 for adversarial review. The exploratory adversarial-to-pair ratio was 1.16 (95% interval 1.09–1.23).

---

## 4   What changed when we checked the grader?

The exploratory study crossed three protocols with low and medium reasoning effort on the same 38 hard tasks. Each cell contained four attempts per task. The 912 episodes include the 304 from the hard follow-up. Across all stages there were 1,044 distinct Luna test episodes, including the 132 easy and medium-difficulty attempts. The same problems recur throughout this design.

### 4.1   Valid answers rejected and invalid answers accepted

Comparing the submitted output with one stored answer can reject correct programs when several answers are valid. We checked problem-specific requirements on three tasks and examined exact integer outputs. The audit changed 37 of 912 hidden grades, concentrated in four problems.

| Task | Original error | Corrected decisions |
|---|---|---|
| abc396_e | Other optimal assignments satisfy the XOR constraints | 24 gained |
| arc191_c | Other answers have the required multiplicative order | 6 gained |
| arc195_c | Other cycles satisfy the construction rules | 6 gained |
| arc194_c | Relative tolerance accepted wrong exact integers | 1 lost |

*Table 3. Changes to hard-task outcomes. A gain is an originally rejected submission that passed the corrected checks.*

For example, a medium-effort pair returned 7,225,631,181,857 where the required answer was 7,225,627,269,581. The difference of 3,912 was small relative to the magnitude of the answer. It was still an error on an exact-integer task.

Carlo Beschi conducted the six-condition regrade using validators developed in an earlier agent-assisted audit. The earlier Phase 1B table covered selected low-effort pair and adversarial submissions. A separate targeted analysis replayed 72 final programs on the three multiple-answer problems and checked 256 other original passes for large-integer issues. Reconciliation matched all 912 original and corrected hidden outcomes. Shared validation rules limit the independence of that check.

### 4.2   How the audit changes interpretation

With the original grader, medium-effort pair led solo by five solves. Solo gained nine solves on audit, while pair gained four and lost one. The apparent lead became a deficit of one. A small ordering difference can depend on how a handful of problems are scored.

Post hoc rescoring of the 71-task primary sample, including a separate integer correction on arc191_a, yielded 117/142 for both arms (difference 0.0 points, 95% interval −5.6 to +5.6). These estimates supplement Table 2. Rescoring final programs cannot undo the influence of incorrect public feedback during generation.

---

## 4.3   Did the checker give misleading feedback?

If the checker rejected a valid first draft, the next two calls could spend time fixing a program that already worked. Regrading only the final program would miss this pathway. We therefore examined every code turn on the three known multiple-answer problems.

We extracted the Python block from each stored response and replayed 216 programs on the public examples. Reference comparison reproduced every recorded public pass count. All 72 final blocks agreed with the saved programs after stripping outer whitespace. We then checked each output against the task constraints.

| Problem | First draft | Second draft | Final draft |
|---|---:|---:|---:|
| arc191_c | 24 | 23 | 20 |
| arc195_c | 6 | 12 | 14 |
| abc396_e | 0 | 0 | 0 |

*Table 4. Public suites falsely marked as failed, out of 24 attempts per problem per turn. Only the first two columns could affect later generation.*

The 65 early false rejections affected 36 distinct episodes. In solo, pair and adversarial order, the numbers of exposed episodes were 4, 6 and 6 at low effort and 7, 6 and 7 at medium. All 24 first drafts for arc191_c were valid on the public example, yet every one received a failure. By contrast, abc396_e accounted for 24 hidden-grade corrections without an observed public mismatch.

### Sensitivity to excluding affected problems

| Pair compared with | Output reduction, 38 tasks | Output reduction, 36 tasks [95% CI] |
|---|---:|---:|
| Low solo | 13.5% | 12.7% [8.7, 16.7] |
| Low adversarial | 14.0% | 13.9% [9.8, 17.8] |
| Medium solo | 14.8% | 16.9% [12.7, 21.3] |
| Medium adversarial | 22.2% | 24.6% [20.0, 29.0] |

*Table 5. The 36-task analysis removes arc191_c and arc195_c from every condition. Each reduction uses the named comparator’s mean as denominator.*

Excluding the two affected tasks preserves the output difference. Excluding all four tasks with hidden-grade changes gives reductions of 13.3–24.6%. Neither analysis can recover the trajectories that correct feedback would have produced. The replay targeted the three known multiple-answer problems and cannot certify the remaining 35.

---

## 5   Solve rates and reasoning effort

The main exploratory analysis retains all original timeouts as failures. We selected this rule after data collection to preserve the original execution conditions. All six cells had complete coverage, five recorded calls per episode and no failed episodes. The number of internal retries is unknown.

| Effort | Protocol | Original | Corrected | Solve rate | Input | Output |
|---|---|---|---|---|---|---|
| Low | Solo | 104 | 110 | 72.4% | 47,279 | 5,656 |
| Low | Pair | 105 | 109 | 71.7% | 47,807 | 4,895 |
| Low | Adversarial | 106 | 112 | 73.7% | 48,181 | 5,692 |
| Medium | Solo | 115 | 124 | 81.6% | 47,948 | 9,314 |
| Medium | Pair | 120 | 123 | 80.9% | 48,172 | 7,936 |
| Medium | Adversarial | 115 | 122 | 80.3% | 48,802 | 10,205 |

*Table 6. Solves out of 152 attempts per row. Rates use corrected grades. Input and output are mean reported tokens per attempt.*

![Solve differences](01-solve-differences.png)

*Figure 1. Positive values favour the first protocol or medium effort. All comparisons use the same 38 problems.*

Medium effort added 14 solves for solo, 14 for pair and 10 for adversarial review. Averaging protocols equally gives +8.3 percentage points [4.2, 12.9]. The difference in effort gains between pair and solo was 0.0 points [−9.9, +9.9]. The data cannot resolve whether protocols respond differently to increased effort.

---

## 6   How much output did each protocol use?

For each comparator we measured the percentage reduction as one minus the ratio of pair’s mean output to the comparator’s mean output. This weights tokens equally across attempts. Pair used less output on 35 of 38 tasks against low-effort solo and 36 of 38 in each other comparison. Removing any single problem preserved all four average reductions.

![Output consumption](02-output-tokens.png)

*Figure 2. The first code turn separates output generated before any peer feedback from output generated during the rest of the episode.*

| Comparator | Full reduction [95% CI] | First turn’s share of gap | Turns 2–5 reduction |
|---|---|---|---|
| Low solo | 13.5% [9.5, 17.2] | 25.8% | 14.5% |
| Low adversarial | 14.0% [10.0, 17.7] | 16.8% | 16.6% |
| Medium solo | 14.8% [8.6, 20.5] | 14.9% | 18.9% |
| Medium adversarial | 22.2% [15.7, 27.9] | 10.3% | 28.8% |

*Table 7. The first-turn share divides the absolute opening gap by the absolute five-call gap. The final column uses only comparator tokens on turns 2–5 as its denominator.*

The first draft already differed by 134–233 tokens. The opening prompts gave different instructions about future responsibilities. Actual peer feedback could not have produced that initial gap. Later turns inherit the initial draft, so discarding turn one cannot isolate a causal effect of interaction. At medium effort the two code revisions account for about half of the pair–adversarial gap. Reviewer verbosity alone cannot explain it.

---

## 6.1   What changes when input counts too?

The same workflow can look economical on output and nearly indistinguishable on total tokens. Low-effort pair generated about 761 fewer output tokens than solo per attempt, but it also took in about 528 more input tokens. Most of the output difference disappears when a token on either side counts equally.

| Comparator | Output reduction | Combined reduction [95% CI] | Visible character reduction |
|---|---:|---:|---:|
| Low solo | 13.5% | 0.4% [−0.2, 1.1] | 17.3% |
| Low adversarial | 14.0% | 2.2% [1.5, 2.8] | 11.7% |
| Medium solo | 14.8% | 2.0% [0.8, 3.2] | 13.0% |
| Medium adversarial | 22.2% | 4.9% [3.6, 6.1] | 13.4% |

*Table 8. Pair relative to the comparator across all 38 hard problems. Combined counts weight input and output equally. Characters measure the length of stored responses.*

All 4,560 call records retained input and output counts, latency and a cost field. They lack a separate reasoning-token count. We counted characters in the recorded response text as a separate measure of what a reader could see. Across the four comparisons, pair produced 8.9–14.7% fewer characters on code turns, including any accompanying prose, and 5.8–26.5% fewer on feedback turns.

The initial responses were already 5.7–14.2% shorter in characters. The records cannot establish whether particular words induced brevity or whether hidden reasoning changed. Converting characters back to tokens would not resolve that question.

### 6.2   Resource trade-offs

The medium pair solved 14 more attempts than the low pair across 152 matched slots. It also generated about 3,041 additional output tokens per attempt. That increase is larger than the largest within-effort output difference between protocols, about 2,269 tokens for medium pair versus adversarial review.

Which quantity matters depends on the constraint. A limit on generated output makes Table 7 relevant. An equal-weight token budget makes Table 8 relevant. A monetary comparison would require the applicable input, output and cached-input prices and billing records. The stored cost field alone cannot establish what a user paid.

---

## 7   Sensitivity and limitations

### 7.1   A second chance for timed-out programs

Twelve low-effort and two medium-effort attempts first failed on time. Each program ran once in isolation on the Mac with a 60-second safety limit. We credited a recovery in sensitivity analysis only when every answer passed and the slowest case took under ten seconds. Nine low and two medium attempts qualified. Eight recoveries came from abc392_g alone.

| Scoring assumption | Low /456 | Medium /456 | Medium minus low, pp [95% CI] |
|---|---|---|---|
| Retain original timeouts | 331 | 369 | +8.33 [4.17, 12.94] |
| Credit all 11 recoveries | 340 | 371 | +6.80 [2.41, 11.40] |
| Withhold the 9.9-second case | 340 | 370 | +6.58 [2.19, 11.18] |

*Table 9. The borderline case was medium-effort pair, arc196_d, repeat 2. Intervals describe task sampling. One isolated rerun cannot estimate runtime variability.*

Crediting all recoveries gave solo, pair and adversarial counts of 111, 113 and 116 at low effort and 125, 124 and 122 at medium effort. All within-effort intervals still included zero. Separately, excluding all four tasks with grading changes left an effort difference of +8.1 points [3.7, 12.9] across 34 tasks under strict timing.

### 7.2   What the design can distinguish

The two solo settings ran concurrently, after the low-effort collaboration runs and before the medium-effort collaboration runs. Service conditions, local contention and run order may contribute to observed differences. Concurrent solo runs provide a useful check (+9.2 points [2.0, 16.4]), although time and load were not randomized.

The effective sample for hard-task comparisons is 38 problems. Repetition helps estimate performance on those problems while leaving uncertainty about other tasks. No equivalence or noninferiority margin was set. For example, the low-effort pair–solo interval extends from a 9.9-point loss to an 8.6-point gain. That range matters to anyone considering a switch.

We studied one worker and one prompt set per protocol. Public tasks may have appeared in training. Benchmarks of short programs say little about maintaining a repository, sharing knowledge or reviewing changes over months. These results also do not describe how human pairs work.

---

## 8   Discussion and conclusion

A practitioner choosing a five-call workflow faces two distinct uncertainties. The output difference was consistent across most tasks, while the solve-rate difference was small relative to its uncertainty. At medium effort, pair generated 1,378 fewer output tokens per attempt than solo and solved 123 versus 124 attempts. A team with a strict output budget has reason to evaluate this pair implementation. A team requiring a guarantee of at most a two-point success loss cannot infer that guarantee from these data.

The choice of denominator matters. At low effort, pair used 14.0% fewer output tokens than adversarial review on hard tasks. Including input tokens at equal weight shrinks the difference to about 2.2%. Actual billing depends on pricing and caching. The records lack a separate reasoning-token breakdown and invoice data. Moving from low to medium increased output by 62–79%, so the observed improvement in solves also came with substantially greater generation.

A follow-up could give every protocol the same initial draft, randomize execution order within task and vary reviewer stance separately from who revises. That design would ask whether interaction after a shared starting point changes resource use. A study intended to establish acceptable quality loss would also need a prespecified margin and enough new tasks to estimate it precisely.

The original hypothesis remains unresolved. The clearest result is that rotating pairs used fewer reported output tokens across both effort settings in this implementation. The grading audit shows why claims about a small accuracy advantage deserve particular scrutiny.

### Analysis and transparency

For the exploratory intervals we drew 10,000 paired bootstrap samples of 38 tasks with replacement (sorted task IDs, Python random seed 0), carrying all conditions and repeats together. We recomputed ratios within draws and used percentile endpoints. The main intervals are nominal. Appendix B reports a multiplicity check. The original primary analysis used its frozen comparison routine.

The study used internal time-stamped plans. The solo and effort analyses, regrading and timing checks are exploratory. AI assistants contributed to experiment orchestration, code, grading checks, analysis and manuscript drafting. This draft awaits author review. The study records and reproduction instructions are described in Appendix A.

---

## Appendix A   Reproduction record

### A.1   Identifying the original experiments

The project repository is [carlobeschi/agents-pairing](https://github.com/carlobeschi/agents-pairing). Access may be restricted. The prompt revision was 1147dd9, the Codex wrapper 52e0d16 and the primary execution snapshot 3845c73. The hard follow-up analysis was frozen at 4ec3ae0. The primary analysis used pairbench.compare with the confirmatory Luna checks. The conditional follow-up used pairbench.secondary_hard.

| Original run | OpenResearch identifier |
|---|---|
| Primary pair | 33ce3416-8c85-4c89-8ad6-4c56fb1b0004 |
| Primary adversarial | b2bcbf0d-1896-422f-b293-2be439e50055 |
| Hard pair | c41635f5-3f7d-442c-82f3-df53d2a1273c |
| Hard adversarial | a75bf9b7-e733-4518-9399-88697a276767 |

### A.2   Reconstructing the exploratory estimates

Join records on task identifier, zero-based repeat, protocol and effort. Require one observation per key. The 38 hard tasks contribute four repeats to each of six cells. For each task, subtract the mean of its twelve low-effort outcomes from the mean of its twelve medium-effort outcomes. Average the 38 differences to reproduce the effort estimate. For protocol contrasts, difference the four-repeat means at fixed effort before averaging over tasks.

The accompanying archive contains the 912 hard-task records as derived measurements, public audit counts, character lengths, timing decisions, validators and analysis code. Run reproduce.py to regenerate the estimates and figures offline. Raw transcripts, hidden tests and the execution harness are excluded. The original primary sample is available here only through aggregate reconstruction and the overlapping hard rows.

### A.3   Prompt provenance

The logged turns preserve role names and returned text. They omit the full model inputs. Section 2 describes the roles. Verbatim system and user templates, transcript assembly and the solo execution revision still require verification against the original harness. This limits independent replication of generation.

---

## Appendix B   Statistical checks

### B.1   Signed differences in solve rate

| Contrast | Low, pp [95% CI] | Medium, pp [95% CI] |
|---|---:|---:|
| Pair minus solo | −0.7 [−9.9, +8.6] | −0.7 [−7.2, +5.9] |
| Pair minus adversarial | −2.0 [−8.6, +4.6] | +0.7 [−4.6, +5.3] |
| Adversarial minus solo | +1.3 [−6.6, +8.6] | −1.3 [−7.2, +5.3] |

*Table 10. Strict corrected grades, 38 tasks. Positive differences favour the first protocol.*

Medium minus low was +9.2 points for solo [2.0, 16.4], +9.2 for pair [2.6, 16.4] and +6.6 for adversarial review [0.0, 13.2]. Pair’s gain minus adversarial’s was +2.6 points [−4.6, +9.9]. The uncertainty allows meaningful differences in responsiveness.

A post hoc Bonferroni check used 99.5% marginal percentile intervals for the ten solve contrasts in Figure 1. All six within-effort intervals included zero. The pooled effort interval was +2.6 to +14.9 points. For the four full-output contrasts in Table 7, all approximately 98.75% marginal intervals excluded zero. These families were chosen after review. Tail estimates use only about 25 or 62 draws per end and are approximate.

### B.2   Checking the primary interval

The primary differences in numbers solved per task over two repeats were −2 for one task, −1 for five, zero for 56 and +1 for nine. We reconstructed this distribution from hard-task rows and the original sign and discordance totals. The first two hard repeats account for 14 of the 16 discordant repeat pairs. Easy tasks all tied. Two medium tasks therefore contribute one discordance in each direction.

Convolving the empirical distribution over 71 draws gives an exact percentile interval for this bootstrap distribution of −4.2 to +7.0 points. The cumulative probability through −4.93 points is 2.43%, close to the 2.5% cutoff. Finite sampling can shift the lower endpoint one step. Table 2 retains the original simulated interval of −4.9 to +7.0. Both include zero.

---

## Appendix C   Planning a future comparison

How many new problems might distinguish a five-point improvement from sampling noise? We estimated the variance of paired differences between task-level repeat means. This retains within-task dependence at the observed repeat count. The five-point threshold was proposed during review and played no role in the original decisions.

| Pair comparator | Repeats | SD | Detect 5 pp | Exclude 5 pp loss | Equivalence ±5 pp |
|---|---:|---:|---:|---:|---:|
| Primary adversarial | 2 | 0.253 | 202 | 159 | 220 |
| Hard low solo | 4 | 0.299 | 281 | 222 | 307 |
| Hard low adversarial | 4 | 0.213 | 142 | 112 | 155 |
| Hard medium solo | 4 | 0.214 | 144 | 113 | 157 |
| Hard medium adversarial | 4 | 0.159 | 80 | 63 | 87 |

*Table 11. Approximate independent tasks for 80% power at 5% significance for one contrast. The primary row uses frozen grades. Hard rows use strict corrected grades.*

Under a normal approximation, multiply the paired variance by the squared sum of two quantiles and divide by 0.05 squared. Two-sided detection assumes a true five-point difference and uses 1.960 and 0.842. One-sided noninferiority assumes a tie and uses 1.645 and 0.842. Equivalence uses two one-sided tests at a true tie with 1.645 and 1.282 to cover the central 80%. Estimates use the observed task mix and may change substantially with new tasks. A future study would need to justify its own margin.

## References

[1] Madaan, A., et al. (2023). [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651). NeurIPS.

[2] Chen et al. (2026). [PairCoder: Pair Programming-Inspired Two-Agent Collaboration for Code Generation](https://aclanthology.org/2026.findings-acl.149/). Findings of ACL.

[3] Chen et al. (2025). [DebateCoder: Towards Collective Intelligence of LLMs via Test Case Driven LLM Debate for Code Generation](https://aclanthology.org/2025.acl-long.589/). ACL.

[4] Qiu and Gill (2026). [Adversarial Review: Structured Disagreement for Grounded Agentic Code Review](https://arxiv.org/abs/2608.18167). arXiv:2608.18167.

[5] Jain, N., et al. (2024). [LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code](https://arxiv.org/abs/2403.07974). arXiv:2403.07974.
