# pairbench

Tests the claim: *with everything else held equal, two agents pair programming solve more problems than two agents using the adversarial review pattern.*

## Setup
- **Tasks**: 109 AtCoder problems from LiveCodeBench `test6` (Jan to Apr 2025), stdin/stdout, with up to 25 hidden tests each. Split by difficulty, seeded: `dev` (38 tasks, used to iterate on protocols) and `test` (71 tasks, used for final claims only). Rebuild with `python3 pairbench/prepare_data.py`.
- **Agents**: every turn is one stateless call with no tools, through the `claude` CLI (`claude:<model>`) or `codex exec` (`codex:<model>`). The default worker is `claude:claude-haiku-4-5`. `claude:haiku` (Haiku 5.5) is near ceiling: 90% solo on dev-hard.
- **Shared tool**: after every code turn the harness runs the public tests and adds the report to the shared transcript.
- **Score**: the last program written must pass all hidden tests (`solved`).

## Protocols (`protocols.py`)
| protocol | calls | code turns | agents | roles |
|---|---|---|---|---|
| solo | 5 | 3 | 1 | code, reflect, code, reflect, code |
| adversarial | 5 | 3 | 2 | A author, B adversarial reviewer (fixed) |
| pair | 5 | 3 | 2 | driver/navigator, roles swap after each review |
| pair_plan | 6 | 3 | 2 | navigator kickoff first, then as `pair` |

## Commands
```
python3 -m pairbench.run --protocol pair --split dev --workers 8 --out runs/pair_dev
python3 -m pairbench.compare runs/pair_dev runs/adversarial_dev
```
Runs resume from `records.jsonl`. `--repeats k` re-runs every task to reduce sampling noise.

## Reference
`solo`, `claude-haiku-4-5`, dev: 25/38 = 65.8% (easy 100%, medium 77.8%, hard 45%). This took about 26 minutes with 8 workers, at about 34k output tokens per task.
