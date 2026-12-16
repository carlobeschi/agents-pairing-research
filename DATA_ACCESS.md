# Evidence and reuse

## What readers can check

| Question | Evidence | Boundary |
|---|---|---|
| Do the reported differences follow from the scores? | [Offline entry point](reproduce.py) and episode CSVs | Original grades are observations. Recomputing their mean does not validate each program. |
| Which turns could have received misleading feedback? | [Audit decisions](public-audit/audit_results.csv), code hashes and [validators](public-audit/validators.py) | Six incomplete public replays. The raw responses are absent. |
| Which code was recovered? | [Five Python files](report/programs), [alternative extraction hashes](public-audit/alternative.csv), [case verdicts](report/recovered.csv) | Sources are the stripped code blocks. Full conversations and prose are omitted. |
| Can the five programs be retested? | [Replay script](report/replay.py) plus a separately obtained, matching benchmark | Four programs share one problem. The 125 rows cover 50 task–case positions. |
| What was sent to the worker? | [Prompt templates and synthetic examples](paper/provenance/prompts.json) | The exact original stdin for each invocation was never logged. Synthetic examples are identified as such. |

The 436 primary and follow-up rows overlap the 912 hard-task rows by 304. There are 1,044 distinct test episodes. The public release includes no authentication material, unredacted conversations, benchmark statements, examples or hidden test contents. Other generated submissions have not been cleared for redistribution. Private run identifiers are provenance labels, not access links.

## Replaying the five programs

Run `python3 report/replay.py` to verify the five source digests without executing them. To repeat the actual test runs, review the sources first. Work only in a disposable isolated environment without credentials, with network disabled during execution and appropriate resource limits. Python -I -S and a working directory are not an OS sandbox.

1. Obtain [test6.jsonl from the original dataset](https://huggingface.co/datasets/livecodebench/code_generation_lite/tree/main) separately under the terms applicable to you. Check the provenance of the download. The original [preparation script](pairbench/prepare_data.py) deserializes pickle payloads. Do not run that legacy loader on untrusted data. The ordinary offline analysis never uses it.
2. In isolation, use `python3 pairbench/prepare_data.py /path/to/test6.jsonl` on a trusted copy, or provide the matching previously prepared tasks archive directly.
3. Run `python3 report/replay.py --execute pairbench/data/tasks.jsonl.gz`. The script checks the SHA-256 of the decompressed original tasks file before executing any program. A different upstream revision or serialization may fail the check. No benchmark bytes are part of this repository.

The original digest is `6b677e88389c31814802c408f66f9e0a49546ffa1a0e7abeed1615a58a89804a`. We verified execution against the retained original archive. We have not verified that a fresh download today yields identical bytes. Reproduction concerns pass/fail, not identical wall-clock times.

## Rights and provenance · checked 16 December 2026

- Carlo Beschi makes the original v1.0 report and its figures available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit the author, link to the licence and indicate changes. Original research code retains the [MIT licence](LICENSE).
- The five files in report/programs are model-generated outputs from Codex GPT-5.6 Luna. They are published for inspection and testing, separately from the MIT research software. No independent authorship, exclusivity or third-party rights clearance is claimed. See the [OpenAI Europe terms](https://openai.com/en-GB/policies/eu-terms-of-use/) and [service terms on code generation](https://openai.com/policies/service-terms/).
- Derived measurements are provided for verification. No additional open licence for the CSVs or generated submissions is declared in this release. No licence here grants rights over third-party materials.
- The [LiveCodeBench code licence](https://github.com/LiveCodeBench/LiveCodeBench/blob/main/LICENSE) is MIT. The [dataset metadata](https://huggingface.co/datasets/livecodebench/code_generation_lite/raw/main/README.md) identifies only “cc”. That label does not identify a specific grant. The [AtCoder terms](https://atcoder.jp/tos?lang=en) reserve rights to AtCoder or the relevant rights holders. We found no clear authorisation there for republication of the entire task archive. For clarification use [AtCoder contact](https://atcoder.jp/contact?lang=en) and the [dataset discussion board](https://huggingface.co/datasets/livecodebench/code_generation_lite/discussions).

## Trace records for a future run

Store one private record for every turn, including missing submissions. A suggested structure is below. It is a proposal and was not retroactively filled with inferred observations. Separate raw storage from public exports. Review rights and remove secrets, test contents and private identifiers before publishing.

```json
{
  "run_id": "example",
  "protocol": "solo",
  "worker": "model-and-revision",
  "effort": "low",
  "task_id": "synthetic",
  "repeat": 0,
  "turn": 1,
  "response_sha256": null,
  "prompt_sha256": null,
  "extractor_revision": "commit",
  "extracted_source": null,
  "source_sha256": null,
  "extraction_status": "no_code",
  "validator_revision": "commit",
  "cases": []
}
```

For a submitted program, store exact UTF-8 source bytes or a private content-addressed path, hash the same bytes and record the normalization rule. Each case entry should include suite, case index, input digest, reference digest, output digest, exit status, timeout limit, elapsed time, grader verdict and reason. Record the environment, randomization and retries once per run or when they change. Keep absent values distinct from failed tests.
