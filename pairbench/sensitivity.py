"""Errored-as-unsolved sensitivity for a paired head-to-head, re-bootstrapped (pre-registered, #75/#90).

  python3 -m pairbench.sensitivity RUN_A RUN_B --logs-a LOG [LOG ...] --logs-b LOG [LOG ...]

Every `ERROR task=<id>: ...` line in an arm's attempt logs is one dropped attempt of some repeat of
<id> that was later re-run to completion. The log names the task but not the repeat, so for each error
we set one *solved* episode of that task to unsolved (worst case for that arm; if no repeat is solved
the error cannot change the outcome). Flips are applied per scenario (A only, B only, both), then the paired
task-level bootstrap is recomputed with the same seed and iterations as compare.py, so the result is a
real CI and not a shifted endpoint (a bootstrap draw can resample an affected task several times).
Decision use (#93): if the primary CI is above 0, veto when the A-only flip (adverse to A) CI reaches 0;
if below 0, veto when the B-only flip reaches 0. Both-arm flips are reported only as a labeled scenario,
since simultaneous flips can cancel and hide sensitivity.
`--infra` also applies login/credit/rate-limit errors; by default those are listed but not applied.
"""
import argparse, json, re
from pathlib import Path

from .compare import load
from .slices import boot_ci

ERROR_RE = re.compile(r"^ERROR task=([^:\s]+): (.*)$", re.M)
INFRA_RE = re.compile(r"authenticat|log ?in\b|logged in|login|credit|billing|rate.?limit|overload|"
                      r"\b(401|403|429|529)\b|api key|connection refused", re.I)


def errors(paths, include_infra):
    out, infra = [], 0
    for p in paths:
        for tid, msg in ERROR_RE.findall(Path(p).read_text(errors="replace")):
            if INFRA_RE.search(msg) and not include_infra:
                infra += 1
                continue
            out.append(tid)
    return out, infra


def rates(D, errs):
    solved = {i: sorted((r["solved"] for r in rs), reverse=True) for i, rs in D.items()}
    applied = 0
    for tid in errs:
        s = solved.get(tid)
        if s and s[0]:
            s[s.index(True)] = False  # flip one solved repeat to unsolved
            s.sort(reverse=True)
            applied += 1
    return {i: sum(v) / len(v) for i, v in solved.items()}, applied


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--logs-a", nargs="+", required=True); ap.add_argument("--logs-b", nargs="+", required=True)
    ap.add_argument("--infra", action="store_true")
    x = ap.parse_args()
    A, B = load(x.a), load(x.b)
    ids = sorted(set(A) & set(B))
    ea, ia = errors(x.logs_a, x.infra)
    eb, ib = errors(x.logs_b, x.infra)
    ra0, _ = rates(A, []); rb0, _ = rates(B, [])
    ra, na = rates(A, ea); rb, nb = rates(B, eb)
    n = len(ids)

    def scen(xa, xb):
        d = [xa[i] - xb[i] for i in ids]
        return dict(diff=round(sum(d) / n, 4), ci95=boot_ci(d))

    primary = scen(ra0, rb0)
    adverse_a, adverse_b = scen(ra, rb0), scen(ra0, rb)  # flip only A (against A>B) / only B (against B>A)
    lo, hi = primary["ci95"]
    if lo > 0:
        veto = adverse_a["ci95"][0] <= 0
    elif hi < 0:
        veto = adverse_b["ci95"][1] >= 0
    else:
        veto = None  # primary already includes 0: inconclusive regardless
    print(json.dumps(dict(
        shared_tasks=n, errors_a=len(ea), errors_b=len(eb), infra_skipped_a=ia, infra_skipped_b=ib,
        flips_applied_a=na, flips_applied_b=nb, primary=primary,
        adverse_to_a=adverse_a, adverse_to_b=adverse_b, both_flipped_scenario=scen(ra, rb),
        sensitivity_veto=veto,
    ), indent=2))


if __name__ == "__main__":
    main()
