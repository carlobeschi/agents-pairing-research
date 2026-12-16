"""Pre-registered secondary analysis for a paired head-to-head (does not replace pairbench.compare).

  python3 -m pairbench.slices runs/A runs/B
  python3 -m pairbench.slices --confirmatory-test runs/pair_test_r2 runs/adv_test_r2

Per slice (all, difficulty, contest date Jan-Feb vs Mar-Apr 2025, hard-only) reports:
  * per-task mean solve rate over repeats for A and B, the difference, and a paired task-level bootstrap 95% CI
  * McNemar exact p on per-task majority (as compare.py: a 1/2 split counts as unsolved)
  * an exact sign test on per-task mean differences (ties dropped), which keeps the 1/2 splits
  * per-repeat McNemar (repeat k of A vs repeat k of B, same task) as a robustness check
  * mean output tokens per episode for each arm
Slices other than "all" are exploratory. Refuses to run (exit 2) unless both arms hold exactly
len(split) x repeats unique (task_id, repeat) records with no duplicates; --allow-incomplete overrides.
"""
import argparse, json, random

from .compare import PILOT_WORKER, WORKERS, comparison_gate, load, mcnemar_exact, refuse_bad_runs
from .run import load_tasks


def boot_ci(diffs, iters=10000, seed=0):
    n = len(diffs)
    if n == 0:
        return [float("nan")] * 2
    rng = random.Random(seed)
    bs = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(iters))
    return [round(bs[int(0.025 * iters)], 4), round(bs[int(0.975 * iters)], 4)]


def slice_stats(ids, A, B):
    ra = [sum(r["solved"] for r in A[i]) / len(A[i]) for i in ids]
    rb = [sum(r["solved"] for r in B[i]) / len(B[i]) for i in ids]
    d = [x - y for x, y in zip(ra, rb)]
    n = len(ids)
    maj_b = sum(1 for x, y in zip(ra, rb) if x > 0.5 >= y)
    maj_c = sum(1 for x, y in zip(ra, rb) if y > 0.5 >= x)
    sign_pos = sum(1 for v in d if v > 0)
    sign_neg = sum(1 for v in d if v < 0)
    # per-repeat pairing
    rep = {}
    for i in ids:
        a_by = {r["repeat"]: r["solved"] for r in A[i]}
        b_by = {r["repeat"]: r["solved"] for r in B[i]}
        for k in set(a_by) & set(b_by):
            rep.setdefault(k, [0, 0])
            if a_by[k] and not b_by[k]:
                rep[k][0] += 1
            elif b_by[k] and not a_by[k]:
                rep[k][1] += 1
    otok = lambda D: sum(r["usage"]["output_tokens"] for i in ids for r in D[i]) / max(1, sum(len(D[i]) for i in ids))
    return dict(
        n_tasks=n,
        rate_a=round(sum(ra) / n, 4) if n else None, rate_b=round(sum(rb) / n, 4) if n else None,
        diff=round(sum(d) / n, 4) if n else None, ci95=boot_ci(d),
        majority_a_only=maj_b, majority_b_only=maj_c, mcnemar_majority_p=round(mcnemar_exact(maj_b, maj_c), 4),
        sign_a_better=sign_pos, sign_b_better=sign_neg, sign_test_p=round(mcnemar_exact(sign_pos, sign_neg), 4),
        per_repeat_discordant={k: dict(a_only=v[0], b_only=v[1], p=round(mcnemar_exact(*v), 4)) for k, v in sorted(rep.items())},
        out_tokens_a=round(otok(A)), out_tokens_b=round(otok(B)),
    )


def main(a_dir, b_dir, split="test", repeats=2, allow_incomplete=False, *, confirmatory_test=False,
         worker=PILOT_WORKER):
    if confirmatory_test and (split != "test" or repeats != 2 or allow_incomplete):
        raise ValueError("confirmatory TEST requires the TEST split, two repeats, and complete arms")
    A, B = load(a_dir), load(b_dir)
    tasks = load_tasks("all")
    meta = {t["id"]: t for t in tasks}
    expect = (t["id"] for t in tasks if t["split"] == split)
    gate, ok = comparison_gate(A, B, expect, repeats, confirmatory_test=confirmatory_test, worker=worker)
    if not ok and not allow_incomplete:
        refuse_bad_runs(gate)
    ids = sorted(set(A) & set(B))
    month = lambda i: int(meta[i]["date"][5:7])
    slices = {
        "all": ids,
        "easy": [i for i in ids if meta[i]["difficulty"] == "easy"],
        "medium": [i for i in ids if meta[i]["difficulty"] == "medium"],
        "hard": [i for i in ids if meta[i]["difficulty"] == "hard"],
        "medium+hard": [i for i in ids if meta[i]["difficulty"] != "easy"],
        "jan-feb_2025": [i for i in ids if month(i) <= 2],
        "mar-apr_2025": [i for i in ids if month(i) >= 3],
    }
    out = dict(a=str(a_dir), b=str(b_dir), complete=ok, gate=gate,
               slices={k: slice_stats(v, A, B) for k, v in slices.items()})
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--split", default="test"); ap.add_argument("--repeats", type=int, default=2)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--allow-incomplete", action="store_true")
    mode.add_argument("--confirmatory-test", action="store_true",
                      help="require both complete frozen TEST arms (71x2, 5 calls), pair first")
    ap.add_argument("--worker", choices=sorted(WORKERS), default="haiku-pilot")
    x = ap.parse_args()
    if x.confirmatory_test and (x.split != "test" or x.repeats != 2):
        ap.error("--confirmatory-test requires --split test and --repeats 2")
    main(x.a, x.b, x.split, x.repeats, x.allow_incomplete, confirmatory_test=x.confirmatory_test,
         worker=WORKERS[x.worker])
