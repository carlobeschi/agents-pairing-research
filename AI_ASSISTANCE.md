# Research contributions and AI assistance

Carlo Beschi directed the study, selected the research question, approved the staged analyses, reviewed the findings and decided which follow-up checks to pursue. He ran the six-condition regrade using agent-assisted scripts and read the manuscript drafts. He is responsible for the interpretation and reporting of the results.

### How the research was carried out

OpenResearch was the main environment for coordinating the experiment. Agents helped implement the evaluation harness, run the original comparisons, record decisions and analyse the results. Codex GPT-5.6 Luna was the worker whose coding performance was measured. The research assistants described below supported the investigation and did not constitute additional experimental conditions.

ChatGPT and Codex assisted with the statistical analysis, checks of the saved records, public-test replay, code extraction audit, figures, manuscript drafting and preparation of the public repository. Claude contributed to diagnostic analysis and wrote the script used to regrade the six hard-task conditions. Both analyses drew on shared validators. Agreement between them checks consistency but cannot exclude a shared error.

### How critique changed the study

Gemini provided three rounds of AI-assisted manuscript critique. Its first review raised the possibility that the checker had misled agents during generation. That question led to a replay of intermediate drafts. Its second review challenged the scope of that replay, prompting an audit of all 38 hard tasks. The expanded audit exposed a separate problem in how the harness selected code from a response. The third round focused on public access to the evidence and the distinction between public and hidden grading errors.

These reviews were part of the author’s revision process. The manuscript has not undergone external scholarly peer review. The experiment records identify the coding worker and effort settings. Exact model versions for every research and editorial interaction could not be verified from the retained records.


[Prompt provenance](paper/provenance/README.md) · [Report](report/PairBench-v1.0.pdf)
