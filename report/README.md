# PairBench Technical Report v1.0 · 16 December 2026

The paper and this supplement refer to the public snapshot at https://github.com/carlobeschi/agents-pairing-research/tree/1407d82d30a84c72c1e84137f049ad0172b297af. This supplement records an additional post hoc check. The original results are unchanged.

## Recalculate differences

With Python 3.10+ and a local copy of that repository, run `python3 sensitivity.py /path/to/agents-pairing-research`. Compare output with sensitivity.txt. No dependencies, private test inputs or model calls are needed for this calculation. The two blocks use checker-only scoring and then add extraction recoveries. Primary counts are pair then adversarial. Hard counts are solo, pair, adversarial. Each effort block gives pair minus solo, pair minus adversarial and adversarial minus solo in percentage points with 95% task bootstrap intervals. Effort is medium minus low, averaged equally across protocols.

## Replay evidence

recovered.csv contains 125 execution records. The zero-based case_index is local to the original sampled hidden suite for each task. The SHA-256 of the stripped Python block is checked against public-audit/alternative.csv. The decompressed original tasks file matched the published digest. Four programs used the same abc388_g suite, one used abc398_f. Times are local elapsed seconds including startup, rounded to four decimals. They should not be interpreted as benchmark performance measurements.

The original macOS sandbox profile could not be nested in this session. After reviewing the five sources we used a fresh Python 3.15.2 process with -I -S, an empty environment and a temporary working directory, one case per process with a ten-second limit. Python isolated mode does not provide OS-level confinement. Every process exited successfully. All outputs matched the reference after whitespace tokenization. The palindrome was also checked for prefix, symmetry and length. The five extracted programs are in programs/. The full responses and test contents are excluded. See [data access](../DATA_ACCESS.md) for independent replay.

## Manuscript

The Markdown references four PNG figures. The PDF embeds the corresponding vector figures. Regenerate the workflow and scoring diagrams with `python3 visuals.py`. Run `python3 render.py` from this folder with ReportLab and PyMuPDF, and macOS Arial and Times New Roman or Linux Liberation fonts. The renderer uses fixed page breaks. Inspect pagination after edits.
