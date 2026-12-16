"""Paired comparison of two run dirs on their shared tasks.

  python -m pairbench.compare runs/pair runs/adversarial
  python -m pairbench.compare --confirmatory-test runs/pair_test_r2 runs/adv_test_r2

Reports pass rates, difference with a task-level paired bootstrap 95% CI, exact McNemar p-value
(on per-task majority outcome), and mean token/cost per task.
"""
import argparse, json, math, random
from pathlib import Path

from .run import load_tasks


def load(d):
    by = {}
    for l in open(Path(d) / "records.jsonl"):
        r = json.loads(l)
        by.setdefault(r["task_id"], []).append(r)
    return by


PILOT_WORKER = ("claude:claude-haiku-4-5", None)      # Haiku 4.5 pilot (halted at 43/23 of 142; never pooled)
LUNA_WORKER = ("codex:gpt-5.6-luna", "low")          # confirmatory worker per director #138
WORKERS = {"haiku-pilot": PILOT_WORKER, "luna": LUNA_WORKER}


def completeness(records, want, protocol=None, worker=PILOT_WORKER):
    """Check the expected task/repeat keys and, for frozen TEST, worker settings."""
    keys = [(task_id, r.get("repeat")) for task_id, rows in records.items() for r in rows]
    seen = set(keys)
    missing = sorted(want - seen)
    result = dict(records=len(keys), unique=len(seen), duplicates=len(keys) - len(seen),
                  missing=missing[:10], n_missing=len(missing), extra=len(seen - want))
    if protocol is not None:
        expected = (protocol, worker[0], worker[1], 5)
        result["settings_mismatches"] = sum(
            (r.get("protocol"), r.get("model"), r.get("effort", "missing"), r.get("usage", {}).get("calls"))
            != expected for rows in records.values() for r in rows
        )
    return result


def comparison_gate(a, b, task_ids, repeats, *, confirmatory_test=False, worker=PILOT_WORKER):
    want = {(task_id, repeat) for task_id in task_ids for repeat in range(repeats)}
    check_a = completeness(a, want, "pair" if confirmatory_test else None, worker)
    check_b = completeness(b, want, "adversarial" if confirmatory_test else None, worker)
    gate = dict(expected=len(want), a=check_a, b=check_b)
    ok = all(not (c["n_missing"] or c["extra"] or c["duplicates"] or c.get("settings_mismatches"))
             for c in (check_a, check_b))
    return gate, ok


def refuse_bad_runs(gate):
    print(json.dumps(dict(gate=gate, error="incomplete or malformed run; refusing to analyse"), indent=2))
    raise SystemExit(2)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main(a_dir, b_dir, iters=10000, *, confirmatory_test=False, worker=PILOT_WORKER):
    A, B = load(a_dir), load(b_dir)
    if confirmatory_test:
        gate, ok = comparison_gate(A, B, (t["id"] for t in load_tasks("test")), 2, confirmatory_test=True,
                                   worker=worker)
        if not ok:
            refuse_bad_runs(gate)
    ids = sorted(set(A) & set(B))
    ra = [sum(r["solved"] for r in A[i]) / len(A[i]) for i in ids]
    rb = [sum(r["solved"] for r in B[i]) / len(B[i]) for i in ids]
    diffs = [x - y for x, y in zip(ra, rb)]
    n = len(ids)
    rng = random.Random(0)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(iters))
    b = sum(1 for x, y in zip(ra, rb) if x > 0.5 >= y)
    c = sum(1 for x, y in zip(ra, rb) if y > 0.5 >= x)

    def mean_usage(D, k):
        v = [r["usage"][k] for i in ids for r in D[i]]
        return sum(v) / len(v)

    out = dict(
        a=str(a_dir), b=str(b_dir), shared_tasks=n,
        pass_rate_a=sum(ra) / n, pass_rate_b=sum(rb) / n,
        diff_a_minus_b=sum(diffs) / n, ci95=[boots[int(0.025 * iters)], boots[int(0.975 * iters)]],
        a_only_wins=b, b_only_wins=c, mcnemar_p=mcnemar_exact(b, c),
        tokens_a=mean_usage(A, "input_tokens") + mean_usage(A, "output_tokens"),
        tokens_b=mean_usage(B, "input_tokens") + mean_usage(B, "output_tokens"),
        output_tokens_a=mean_usage(A, "output_tokens"), output_tokens_b=mean_usage(B, "output_tokens"),
    )
    if confirmatory_test:
        out["gate"] = gate
        out["worker"] = dict(model=worker[0], effort=worker[1])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a")
    parser.add_argument("b")
    parser.add_argument("--confirmatory-test", action="store_true",
                        help="require both complete frozen TEST arms (71x2, 5 calls), pair first")
    parser.add_argument("--worker", choices=sorted(WORKERS), default="haiku-pilot",
                        help="expected model/effort on every row under --confirmatory-test")
    args = parser.parse_args()
    main(args.a, args.b, confirmatory_test=args.confirmatory_test, worker=WORKERS[args.worker])
