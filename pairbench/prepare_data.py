"""Build pairbench/data/tasks.jsonl.gz from LiveCodeBench code_generation_lite (test6, 2025 AtCoder stdin problems).

Each task keeps its public tests (shown to agents) and up to MAX_PRIVATE hidden tests (used only for scoring).
The split is fixed by a seeded shuffle stratified by difficulty: 'dev' for protocol iteration, 'test' for final claims.
"""
import base64, gzip, json, pickle, random, sys, urllib.request, zlib
from pathlib import Path

URL = "https://huggingface.co/datasets/livecodebench/code_generation_lite/resolve/main/test6.jsonl"
MAX_PRIVATE = 25
MAX_TEST_BYTES = 400_000
DEV_FRACTION = 0.35
OUT = Path(__file__).parent / "data" / "tasks.jsonl.gz"


def decode_private(s):
    try:
        return json.loads(s)
    except Exception:
        return json.loads(pickle.loads(zlib.decompress(base64.b64decode(s.encode()))))


def main(src=None):
    if src is None:
        src = Path("/tmp/lcb_test6.jsonl")
        if not src.exists():
            urllib.request.urlretrieve(URL, src)
    rows = [json.loads(l) for l in open(src)]
    tasks = []
    for r in rows:
        if r["platform"] != "atcoder":
            continue
        pub = json.loads(r["public_test_cases"])
        priv = decode_private(r["private_test_cases"])
        priv = [t for t in priv if len(t["input"]) + len(t["output"]) <= MAX_TEST_BYTES]
        rng = random.Random(r["question_id"])
        rng.shuffle(priv)
        priv = priv[:MAX_PRIVATE]
        if not priv:
            continue
        tasks.append(dict(
            id=r["question_id"], title=r["question_title"], difficulty=r["difficulty"],
            date=r["contest_date"], statement=r["question_content"],
            public_tests=[{"input": t["input"], "output": t["output"]} for t in pub],
            hidden_tests=[{"input": t["input"], "output": t["output"]} for t in priv],
        ))
    rng = random.Random(0)
    by_diff = {}
    for t in sorted(tasks, key=lambda t: t["id"]):
        by_diff.setdefault(t["difficulty"], []).append(t)
    for d, ts in by_diff.items():
        rng.shuffle(ts)
        k = round(len(ts) * DEV_FRACTION)
        for i, t in enumerate(ts):
            t["split"] = "dev" if i < k else "test"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT, "wt") as f:
        for t in sorted(tasks, key=lambda t: t["id"]):
            f.write(json.dumps(t) + "\n")
    print(f"wrote {len(tasks)} tasks to {OUT}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
