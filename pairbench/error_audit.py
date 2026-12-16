"""Per-arm harness-error audit for one finished run attempt (read-only; no outcomes needed).

  python3 -m pairbench.error_audit <run_log> <records_dir> [--split test --repeats 2]

run.py tries every missing (task_id, repeat) exactly once per attempt and logs only
`ERROR task=<id>: <exc>` (no repeat), so the errored keys of an attempt are exactly the keys
still missing from records.jsonl when that attempt ends. Reports those keys, plus the ERROR lines
grouped by exception type, so the errored-as-unsolved sensitivity can be built per (task, repeat).
missing_keys count as errored episodes only if errored_keys_usable: the attempt printed SUMMARY
(exhaustive, not cancelled) and per-task missing counts equal per-task ERROR counts.
"""
import argparse, collections, gzip, json, re
from pathlib import Path

DATA = Path(__file__).parent / "data" / "tasks.jsonl.gz"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log"); ap.add_argument("records_dir")
    ap.add_argument("--split", default="test"); ap.add_argument("--repeats", type=int, default=2)
    a = ap.parse_args()
    ids = sorted(json.loads(l)["id"] for l in gzip.open(DATA, "rt") if json.loads(l)["split"] == a.split)
    want = {(i, k) for i in ids for k in range(a.repeats)}
    have = {(r["task_id"], r["repeat"]) for r in map(json.loads, open(Path(a.records_dir) / "records.jsonl"))}
    errs = [m.groups() for m in re.finditer(r"^ERROR task=(\S+): (.*)$", open(a.log).read(), re.M)]
    kinds = collections.Counter(re.split(r"[:(]", msg, maxsplit=1)[0].strip()[:60] for _, msg in errs)
    text = open(a.log).read()
    finished = bool(re.search(r"^SUMMARY ", text, re.M))  # run.py prints SUMMARY only after every job returned
    miss = sorted(want - have)
    miss_per_task = collections.Counter(t for t, _ in miss)
    err_per_task = collections.Counter(t for t, _ in errs)
    consistent = finished and miss_per_task == err_per_task
    out = dict(expected=len(want), present=len(have & want), attempt_finished=finished,
               missing_equals_errors_per_task=miss_per_task == err_per_task,
               errored_keys_usable=consistent,  # only then may missing_keys be treated as errored episodes
               missing_keys=miss, error_lines=len(errs), error_tasks=sorted(err_per_task),
               error_kinds=dict(kinds))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
