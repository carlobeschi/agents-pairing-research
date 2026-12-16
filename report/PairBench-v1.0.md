# Five Calls to Solve a Programming Problem

## Pairing, adversarial review and self-refinement on AtCoder

Carlo Beschi  ·  Independent researcher  ·  16 December 2026  ·  Technical Report v1.0

[Public repository · github.com/carlobeschi/agents-pairing-research](https://github.com/carlobeschi/agents-pairing-research)

*Independent report without external academic peer review. Original report and figures © Carlo Beschi, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Research software [MIT](https://github.com/carlobeschi/agents-pairing-research/blob/main/LICENSE). See Section 9 for AI assistance.*

### Abstract

We compared rotating driver–navigator pairing with fixed adversarial review using the same coding model, five calls and three code turns. On 71 held-out AtCoder problems, pairing solved 116/142 attempts and adversarial review 114/142 (difference +1.4 percentage points, 95% interval −4.9 to +7.0). A conditional extension on 38 hard problems was also inconclusive.

An exploratory comparison added solo self-refinement and a second reasoning effort setting. Correcting the grader changed 37 of 912 outcomes. We also found five final responses where the harness selected prose instead of Python. All five recovered programs passed every sampled hidden test. Crediting them changed the ordering of some protocols, while all within-effort solve-rate intervals still included zero.

Pairing generated 13.5–22.2% fewer reported output tokens than the alternatives. With equal weight for input and output, the difference shrank to 0.4–4.9%. The output gap began before review and persisted after excluding tasks with identified feedback problems. Prompt wording and role rotation varied together. The results establish neither a causal mechanism nor equivalent effectiveness.

## 1   Introduction

A model that reviews another model’s program consumes a turn that the author could have used to inspect its own work. The practical question is how best to spend that turn. A navigator can help develop a solution and then take responsibility for revising it. A dedicated reviewer can keep challenging the same author. A solo author can reconsider its own assumptions. Comparing any of these with a single draft would also change the number of revision opportunities.

Our contribution is an empirical comparison of three implementations and an audit of how grading and token accounting affect the conclusions. We first tested the directional hypothesis that rotating pairs solve more problems than adversarial review. We then asked two exploratory questions. How do both compare with a solo author given the same number of calls? How much text does each workflow generate? These questions lead to different decisions for a team that limits calls, one that limits tokens and one that needs a specified probability of success.

---

## 2   Related work and experimental design

Self-Refine [1] uses a model’s own feedback to revise its answer. Our solo condition follows that pattern and also receives public-test feedback. PairCoder [2] studies driver–navigator collaboration and role switching. Here, the driver changes on a fixed schedule even when the first program passes every public test.

The object of criticism also matters. DebateCoder [3] uses generated test cases and execution to challenge solutions. Qiu and Gill [4] introduce a critic who assesses a reviewer’s advice. Our adversarial reviewer challenges the program directly. The author can respond, but no third agent adjudicates the review. A proposed counterexample does not automatically become an executable test.

### 2.1   What an agent means in this experiment

Every call was a fresh invocation of the same worker, codex:gpt-5.6-luna. Names, role instructions and the shared transcript carried identity across turns. Alex and Blair are names assigned to that model in the prompts. Four concurrent runners per arm handled separate episodes in the primary experiment.

![Five turns. Solo uses Alex throughout. Pair uses Alex, Blair, Blair, Alex, Alex. Adversarial uses Alex, Blair, Alex, Blair, Alex.](workflow.png)

*Table 1. Read turns 2 and 3 together. In pairing, the agent giving advice takes over the next draft. In adversarial review, the author responds to the reviewer. Solo entered only in the exploratory study.*

Imagine Blair spots an input that breaks Alex’s solution. In the pair, Blair writes the fix. In adversarial review, Blair challenges Alex to fix it. In solo refinement, Alex must first spot the problem and then revise the code. The prompts vary stance, ownership and wording together.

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

A second analysis replayed 72 final programs on the three multiple-answer problems and checked 256 other original passes for large-integer errors. The two analyses agreed on all 912 hidden grades. Section 9 describes their shared validators.

### 4.2   How the audit changes interpretation

![Pair leads solo by five solves under original scoring, trails by one after checker corrections and by three after extraction corrections.](scoring.png)

*The third row previews the separate extraction check in Section 4.5. None of the three comparisons establishes a reliable solve-rate advantage.*

Post hoc rescoring of the 71-task primary sample, including a separate integer correction on arc191_a, yielded 117/142 for both arms (difference 0.0 points, 95% interval −5.6 to +5.6). These estimates supplement Table 2. Rescoring final programs cannot undo the influence of incorrect public feedback during generation.

---

## 4.3   Did the checker give misleading feedback?

Across 38 hard problems we audited all 2,736 scheduled code turns. Ten lacked a fresh public result. Of 2,726 logged turns, 2,720 could be fully checked. Exact reference-token comparison reproduced the stored pass count on each of those turns. Eleven cases across six turns remained unresolved under replay limits. Matching counts alone cannot establish that each individual verdict was correct.

We reviewed the output specifications and applied problem-specific checks for alternative valid answers. For example, a different legal cycle can pass even when it looks nothing like the reference. The following three tasks had caused multiple-answer errors on hidden tests.

| Problem | First draft | Second draft | Final draft |
|---|---:|---:|---:|
| arc191_c | 24 | 23 | 20 |
| arc195_c | 6 | 12 | 14 |
| abc396_e | 0 | 0 | 0 |

*Table 4. Public suites falsely marked as failed, out of 24 attempts per problem per turn. Only the first two columns could affect later generation.*

The 65 early false rejections affected 36 distinct episodes. In solo, pair and adversarial order, the numbers of exposed episodes were 4, 6 and 6 at low effort and 7, 6 and 7 at medium. All 24 first drafts for arc191_c were valid on the public example, yet every one received a failure. By contrast, abc396_e accounted for 24 hidden-grade corrections without an observed public mismatch.

### 4.4   Which program reached the checker?

The harness used a regular expression to find a final fenced code block. When an explanation included a block labelled “text”, the closing fence could be mistaken for a new opening fence. The extractor then selected prose up to the next Python block. Reapplying the original extractor matched all 2,736 source or absence records and all 912 stored final programs.

Selecting the last explicitly Python-labelled block changed 33 selections. Each originally received zero public passes. Thirty alternative programs passed every public example, including 25 early turns across 24 episodes and five final turns. Together with the 36 checker-affected episodes, 60 distinct episodes experienced an early discrepancy that could change subsequent feedback.

---

## 4.5   Hidden tests for the five recovered programs

We identified all five final extraction differences before examining their hidden results. We matched the stripped Python source to the SHA-256 recorded in the public audit and ran each unchanged program on its original sampled hidden suite. Every case ran in a fresh Python process on macOS with a ten-second limit. We required exact output tokens. For abc398_f we also checked the prefix, palindrome property and minimum length against the reference.

| Task | Effort | Protocol | Repeat | Public | Hidden |
|---|---|---|---|---|---|
| abc388_g | Low | Adversarial | 3 | 2/2 | 25/25 |
| abc398_f | Low | Adversarial | 0 | 3/3 | 25/25 |
| abc388_g | Medium | Adversarial | 3 | 2/2 | 25/25 |
| abc388_g | Medium | Solo | 0 | 2/2 | 25/25 |
| abc388_g | Medium | Solo | 3 | 2/2 | 25/25 |

*Table 5a. All five saved submissions contained prose. Repeats start at zero. Four programs shared the same test suite, yielding 125 executions across 50 task–case positions.*

These five failures arose at extraction. They are additional to the 37 checker changes. We kept the original timeout decisions and substituted only the five recovered final programs. No new model calls were made. One of the five episodes also had an earlier extraction discrepancy. Replaying its final answer cannot tell us what a corrected conversation would have produced.

### Which comparisons change?

Only low-effort adversarial abc398_f repeat 0 falls in the 71-task primary comparison. Starting from the checker-corrected tie, crediting this submission gives pair 117/142 and adversarial 118/142 (−0.70 points, 95% interval −6.34 to +4.23). The original confirmatory verdict is unchanged.

On hard tasks the corresponding pair–adversarial gap is −3.29 points [−9.87, +2.63] at low effort and 0.00 [−5.26, +4.61] at medium effort. The pooled medium-minus-low estimate becomes +8.55 points [4.39, 13.16]. This sensitivity analysis changes which program is scored. We retain the checker-only analysis as the main exploratory comparison so that the two decisions remain visible.

---

## 4.6   Sensitivity to the evaluation pipeline

| Effort | Protocol | Original | Checker corrected | Plus extraction | Final rate |
|---|---|---|---|---|---|
| Low | Solo | 104 | 110 | 110 | 72.4% |
| Low | Pair | 105 | 109 | 109 | 71.7% |
| Low | Adversarial | 106 | 112 | 114 | 75.0% |
| Medium | Solo | 115 | 124 | 126 | 82.9% |
| Medium | Pair | 120 | 123 | 123 | 80.9% |
| Medium | Adversarial | 115 | 122 | 123 | 80.9% |

*Table 5b. Solves per 152 attempts. Final rate includes the five extraction changes and retains original timeouts. Table 6 and Figure 1 use the middle scoring rule.*

At medium effort, pairing went from five solves ahead of solo to one behind after checker corrections and three behind after extraction changes. The same stored responses produce all three comparisons. With extraction changes, pair minus solo is −1.97 points [−8.55, +3.95] at medium effort. All six within-effort intervals still include zero.

### Does the output difference depend on faulty feedback?

| Comparator | All 38 | Exclude 2 | Exclude 13 | Strict subset of 20 [95% CI] |
|---|---|---|---|---|
| Low solo | 13.5% | 12.7% | 11.8% | 12.0% [6.5, 16.9] |
| Low adversarial | 14.0% | 13.9% | 13.4% | 13.5% [7.7, 18.4] |
| Medium solo | 14.8% | 16.9% | 15.7% | 14.1% [9.1, 19.8] |
| Medium adversarial | 22.2% | 24.6% | 25.0% | 22.5% [18.2, 26.6] |

*Table 5c. Percentage reduction in pair output relative to the named comparator. Exclusions apply to entire tasks across all six conditions.*

We removed arc191_c and arc195_c because both had false public rejections. The third task, abc396_e, had 24 hidden corrections but zero public corrections. We then excluded all 13 problems with early checker or extraction discrepancies that turned a public failure into a pass. The strict subset also excludes any differing extraction at any turn and any incomplete replay. Pair used less output in each comparison. These post hoc exclusions change the task mix. They cannot reconstruct the output under corrected feedback.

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

### 7.1   Isolated reruns under checker-only scoring

Here we vary timing alone, without crediting extraction recoveries. Twelve low-effort and two medium-effort attempts first failed on time. Each program ran once in isolation on the Mac with a 60-second safety limit. We credited a recovery in sensitivity analysis only when every answer passed and the slowest case took under ten seconds. Nine low and two medium attempts qualified. Eight recoveries came from abc392_g alone.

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

The extractor failed before the checker could evaluate the program. For future audits, retaining the selected source, its digest and the per-case verdict would let a reader separate model errors from extraction and scoring errors.

The choice of denominator matters. At low effort, pair used 14.0% fewer output tokens than adversarial review on hard tasks. Including input tokens at equal weight shrinks the difference to about 2.2%. Actual billing depends on pricing and caching. The records lack a separate reasoning-token breakdown and invoice data. Moving from low to medium increased output by 62–79%, so the observed improvement in solves also came with substantially greater generation.

A follow-up could give every protocol the same initial draft, randomize execution order within task and vary reviewer stance separately from who revises. That design would ask whether interaction after a shared starting point changes resource use. A study intended to establish acceptable quality loss would also need a prespecified margin and enough new tasks to estimate it precisely.

The original hypothesis remains unresolved. The clearest result is that rotating pairs used fewer reported output tokens across both effort settings in this implementation. The grading audit shows why claims about a small accuracy advantage deserve particular scrutiny.

### Analysis and transparency

For exploratory intervals we drew 10,000 paired bootstrap samples of the tasks in each analysis with replacement (sorted task IDs, Python random seed 0), carrying all conditions and repeats together. We recomputed ratios within draws and used percentile endpoints. The main intervals are nominal. Appendix B reports a multiplicity check. The original primary analysis used its frozen comparison routine.

The study used internal time-stamped plans. The solo and effort analyses, regrading and timing checks are exploratory. Appendix A documents the study records. Section 9 distinguishes the author’s decisions, the work delegated to AI systems and the model under evaluation.

---

## 9   Author contributions and AI assistance

Carlo Beschi directed the study, selected the research question, approved the staged analyses, reviewed the findings and decided which follow-up checks to pursue. He ran the six-condition regrade using agent-assisted scripts and read the manuscript drafts. He is responsible for the interpretation and reporting of the results.

### How the research was carried out

OpenResearch was the main environment for coordinating the experiment. Agents helped implement the evaluation harness, run the original comparisons, record decisions and analyse the results. Codex GPT-5.6 Luna was the worker whose coding performance was measured. The research assistants described below supported the investigation and did not constitute additional experimental conditions.

ChatGPT and Codex assisted with the statistical analysis, checks of the saved records, public-test replay, code extraction audit, figures, manuscript drafting and preparation of the public repository. Claude contributed to diagnostic analysis and wrote the script used to regrade the six hard-task conditions. Both analyses drew on shared validators. Agreement between them checks consistency but cannot exclude a shared error.

### How critique changed the study

Gemini provided three rounds of AI-assisted manuscript critique. Its first review raised the possibility that the checker had misled agents during generation. That question led to a replay of intermediate drafts. Its second review challenged the scope of that replay, prompting an audit of all 38 hard tasks. The expanded audit exposed a separate problem in how the harness selected code from a response. The third round focused on public access to the evidence and the distinction between public and hidden grading errors.

These reviews were part of the author’s revision process. The manuscript has not undergone external scholarly peer review. The experiment records identify the coding worker and effort settings. Exact model versions for every research and editorial interaction could not be verified from the retained records.

---

## Appendix A   Reproduction record

### A.1   Identifying the original experiments

The [public research repository](https://github.com/carlobeschi/agents-pairing-research) contains the harness, prompts, measurements and analyses. The [original public snapshot](https://github.com/carlobeschi/agents-pairing-research/tree/1407d82d30a84c72c1e84137f049ad0172b297af) predates this five-program replay. The following revision identifiers refer to the original experiment history. The prompt revision was 1147dd9, the Codex wrapper 52e0d16 and the primary execution snapshot 3845c73. The hard follow-up analysis was frozen at 4ec3ae0. The primary analysis used pairbench.compare with the confirmatory Luna checks. The conditional follow-up used pairbench.secondary_hard.

| Original run | OpenResearch identifier |
|---|---|
| Primary pair | 33ce3416-8c85-4c89-8ad6-4c56fb1b0004 |
| Primary adversarial | b2bcbf0d-1896-422f-b293-2be439e50055 |
| Hard pair | c41635f5-3f7d-442c-82f3-df53d2a1273c |
| Hard adversarial | a75bf9b7-e733-4518-9399-88697a276767 |

### A.2   Reconstructing the exploratory estimates

Join records on task identifier, zero-based repeat, protocol and effort. Require one observation per key. The 38 hard tasks contribute four repeats to each of six cells. For each task, subtract the mean of its twelve low-effort outcomes from the mean of its twelve medium-effort outcomes. Average the 38 differences to reproduce the effort estimate. For protocol contrasts, difference the four-repeat means at fixed effort before averaging over tasks.

From the [repository root](https://github.com/carlobeschi/agents-pairing-research), install requirements.txt and run python3 reproduce.py to check the derived results. The [five recovered programs](https://github.com/carlobeschi/agents-pairing-research/tree/main/report/programs) are linked to 125 verdicts by source hash. Replaying them requires a separate copy of the benchmark. The [data access guide](https://github.com/carlobeschi/agents-pairing-research/blob/main/DATA_ACCESS.md) explains these steps. Test contents, raw conversations and other submissions are excluded. The complete set of grading decisions cannot be independently regenerated from the published records alone.

### A.3   Prompt provenance

We verified the [prompt templates](https://github.com/carlobeschi/agents-pairing-research/blob/main/paper/provenance/prompts.json), wrapper, transcript assembly and checker against five retained source snapshots. The diagnostic copy matches 3c08c59. Pair and adversarial share an opening system string but receive different role instructions. Solo omits the team description. The wrapper embeds the system string in the same input as the task and transcript. The published examples use a synthetic task. Original complete model inputs were not logged.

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
