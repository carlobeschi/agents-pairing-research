# Research contributions and AI assistance

## A note from Carlo · 23 December 2026

I directed the study. I chose the research question, approved the staged analyses, reviewed the findings and decided which follow-up checks to pursue. I ran the six-condition regrade using a script written by Claude and read the manuscript drafts. I take responsibility for how I interpret and report the findings.

Part of my reason for using OpenResearch was to learn how to do research with agents. They took the lead on much of the methodology and analysis. I often followed their lead and I'm still working through the reasoning behind some of those decisions.

For the original account of contributions, see [section 9 of the report](report/PairBench-v1.0.md#9---author-contributions-and-ai-assistance).

## How the research was carried out

OpenResearch was the main environment for coordinating the experiment. Agents worked on implementing the evaluation harness, running the original comparisons, recording decisions and analysing the results. Codex GPT-5.6 Luna was the worker whose coding performance was measured. The research assistants described below supported the investigation and did not constitute additional experimental conditions.

ChatGPT and Codex assisted with the statistical analysis, checks of the saved records, public-test replay, code extraction audit, figures, manuscript drafting and preparation of the public repository. Claude contributed to diagnostic analysis and wrote the script used to regrade the six hard-task conditions. Both analyses drew on shared validators. Agreement between them checks consistency but cannot exclude a shared error.

## How critique changed the study

Gemini provided three rounds of AI-assisted manuscript critique. Its first review raised the possibility that the checker had misled agents during generation. That question led to a replay of intermediate drafts. Its second review challenged the scope of that replay, prompting an audit of all 38 hard tasks. The expanded audit exposed a separate problem in how the harness selected code from a response. The third round focused on public access to the evidence and the distinction between public and hidden grading errors.

These reviews were part of the author’s revision process. The manuscript has not undergone external scholarly peer review. The experiment records identify the coding worker and effort settings. Exact model versions for every research and editorial interaction could not be verified from the retained records.


[Prompt provenance](paper/provenance/README.md) · [Report](report/PairBench-v1.0.pdf)
