"""Pre-specified SECONDARY analysis (director #195): TEST-hard only, 4 repeats per arm, Luna worker.

  python3 -m pairbench.secondary_hard PAIR_DIR ADV_DIR --logs-a LOG [LOG ...] --logs-b LOG [LOG ...]

Runs only if the primary Luna TEST verdict is inconclusive. Each arm's records must hold exactly the
38 TEST-hard task ids x repeats {0,1,2,3} (repeats 0-1 from the confirmatory arm, 2-3 from the follow-up),
with protocol pair/adversarial, codex:gpt-5.6-luna, effort low and 5 calls on every row; easy/medium
rows from the confirmatory arm are ignored. Reports hard-stratum pair minus adversarial on per-task
means over 4 repeats, the paired bootstrap 95% CI (seed 0, 10k draws, as compare.py), and the
adverse one-arm errored-as-unsolved veto (as sensitivity.py). Labelled secondary: it does not overturn
the primary verdict.
"""
import argparse, json

from .compare import LUNA_WORKER, comparison_gate, load, refuse_bad_runs
from .run import load_tasks
from .sensitivity import errors, rates
from .slices import boot_ci

REPEATS = 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--logs-a", nargs="+", required=True); ap.add_argument("--logs-b", nargs="+", required=True)
    x = ap.parse_args()
    hard = sorted(t["id"] for t in load_tasks("test", difficulty="hard"))
    A0, B0 = load(x.a), load(x.b)
    A = {i: A0.get(i, []) for i in hard if i in A0}
    B = {i: B0.get(i, []) for i in hard if i in B0}
    gate, ok = comparison_gate(A, B, hard, REPEATS, confirmatory_test=True, worker=LUNA_WORKER)
    if not ok:
        refuse_bad_runs(gate)
    ea, _ = errors(x.logs_a, False)
    eb, _ = errors(x.logs_b, False)
    ea = [t for t in ea if t in A]; eb = [t for t in eb if t in B]  # only hard-task errors matter here
    ra0, _ = rates(A, []); rb0, _ = rates(B, [])
    ra, na = rates(A, ea); rb, nb = rates(B, eb)
    n = len(hard)

    def scen(xa, xb):
        d = [xa[i] - xb[i] for i in hard]
        return dict(diff=round(sum(d) / n, 4), ci95=boot_ci(d))

    primary = scen(ra0, rb0)
    lo, hi = primary["ci95"]
    adv_a, adv_b = scen(ra, rb0), scen(ra0, rb)
    veto = (adv_a["ci95"][0] <= 0) if lo > 0 else (adv_b["ci95"][1] >= 0) if hi < 0 else None
    direction = "pair>adv" if lo > 0 else "adv>pair" if hi < 0 else "includes 0"
    print(json.dumps(dict(
        label="SECONDARY (TEST-hard, 4 repeats); does not overturn the primary verdict",
        tasks=n, repeats=REPEATS, gate=gate,
        rate_pair=round(sum(ra0.values()) / n, 4), rate_adv=round(sum(rb0.values()) / n, 4),
        secondary=primary, direction=direction, hard_errors_pair=len(ea), hard_errors_adv=len(eb),
        adverse_to_pair=adv_a, adverse_to_adv=adv_b, sensitivity_veto=veto,
    ), indent=2))


if __name__ == "__main__":
    main()
