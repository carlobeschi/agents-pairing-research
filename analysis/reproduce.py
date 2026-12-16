"""Offline analysis of the Luna low-effort export. Run from the repository root."""
import csv
from pathlib import Path

from pairbench.slices import boot_ci

ARMS = ("pair", "adversarial")
CSV = Path(__file__).with_name("episodes.csv")


def load(path=CSV):
    with CSV.with_name("split.csv").open(encoding="utf-8", newline="") as manifest:
        tasks = {t["id"]: t["difficulty"] for t in csv.DictReader(manifest) if t["split"] == "test"}
    if len(tasks) != 71:
        raise ValueError("Unexpected TEST task count")
    expected = {(t, a, j) for t, level in tasks.items() for a in ARMS
                for j in range(4 if level == "hard" else 2)}
    rows = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = row["task"], row["protocol"], int(row["repeat"])
            if key in rows or key not in expected:
                raise ValueError(f"Duplicate or unexpected episode {key}")
            values = tuple(int(row[k]) for k in ("frozen", "audited", "output_tokens"))
            if any(x not in (0, 1) for x in values[:2]) or values[2] < 0:
                raise ValueError(f"Invalid measurements for {key}")
            rows[key] = values
    if rows.keys() != expected or len(rows) != 436:
        raise ValueError("Incomplete or incompatible Luna sample")
    return tasks, rows


def summarize(tasks, rows, repeats):
    ids = sorted(t for t in tasks if repeats == 2 or tasks[t] == "hard")
    totals = {}
    for arm in ARMS:
        totals[arm] = [
            tuple(map(sum, zip(*(rows[t, arm, j] for j in range(repeats)))))
            for t in ids
        ]
    pair, adv = (totals[arm] for arm in ARMS)
    n = len(ids) * repeats
    for col, label in enumerate(("frozen", "audited")):
        a, b = (sum(x[col] for x in group) for group in (pair, adv))
        lo, hi = boot_ci([(x[col] - y[col]) / repeats for x, y in zip(pair, adv)])
        print(f"{label:8} {a}/{n} vs {b}/{n}   P-A {100*(a-b)/n:+.2f} pp "
              f"[{100*lo:+.2f}, {100*hi:+.2f}]")
    print(f"Mean output tokens A/P {sum(x[2] for x in adv)/sum(x[2] for x in pair):.3f}")


if __name__ == "__main__":
    tasks, rows = load()
    for repeats in (2, 4):
        print("Primary" if repeats == 2 else "Hard (includes primary hard repeats)")
        summarize(tasks, rows, repeats)
    print("Changed hidden grades (zero-based repeats)")
    for key, (before, after, _) in sorted(rows.items()):
        if before != after:
            print(*key, f"{before} -> {after}")
