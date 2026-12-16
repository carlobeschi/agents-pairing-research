"""Run one protocol over a task split and score on hidden tests.

  python -m pairbench.run --protocol pair --model claude:haiku --split dev --limit 10 --workers 6 --out runs/x

Writes <out>/records.jsonl (one line per task x repeat, resumable) and <out>/summary.json.
"""
import argparse, concurrent.futures as cf, gzip, json, os, sys, threading, time
from pathlib import Path
from tempfile import TemporaryDirectory

from . import llm, protocols, sandbox

DATA = Path(__file__).parent / "data" / "tasks.jsonl.gz"
RESUME_MANIFEST = Path(__file__).with_name("local_resume.json")


def load_tasks(split, limit=None, ids=None, difficulty=None):
    ts = [json.loads(l) for l in gzip.open(DATA, "rt")]
    if split != "all":
        ts = [t for t in ts if t["split"] == split]
    if difficulty:
        ts = [t for t in ts if t["difficulty"] in difficulty.split(",")]
    if ids:
        ts = [t for t in ts if t["id"] in ids.split(",")]
    return ts[:limit] if limit else ts


def problem_block(task):
    ex = "\n".join(f"Example {i+1} input:\n{t['input']}\nExample {i+1} output:\n{t['output']}"
                   for i, t in enumerate(task["public_tests"]))
    return f"# Problem: {task['title']}\n\n{task['statement']}\n\n{ex}"


def run_episode(task, protocol, model, effort=None):
    spec = protocols.PROTOCOLS[protocol]
    sched = spec["schedule"]
    log, turns, last_code = [], [], None
    usage = dict(calls=0, input_tokens=0, output_tokens=0, cost_usd=0.0, latency_s=0.0)
    for i, (agent, role) in enumerate(sched):
        name = protocols.NAMES[agent]
        hist = "\n\n".join(log) if log else "(empty: no work yet)"
        prompt = (f"{problem_block(task)}\n\n# Shared transcript\n\n{hist}\n\n"
                  f"# Your turn ({name}, turn {i+1} of {len(sched)})\n\n{protocols.turn_instruction(role, agent)}")
        text, u = llm.chat(model, protocols.system_prompt(protocol, agent), prompt, effort=effort)
        usage["calls"] += 1
        for k in ("input_tokens", "output_tokens", "cost_usd", "latency_s"):
            usage[k] += u.get(k, 0) or 0
        log.append(f"## Turn {i+1} - {name} ({role})\n\n{text.strip()}")
        turn = dict(agent=agent, role=role, text=text, usage=u)
        if role in protocols.CODE_ROLES:
            code = llm.extract_code(text)
            if code:
                last_code = code
                pub = sandbox.run_tests(code, task["public_tests"], stop_on_fail=False)
                fb = sandbox.format_public_feedback(task, pub)
                turn["public"] = dict(passed=pub["passed"], total=pub["total"])
            else:
                fb = "No ```python block found in this turn; the previous program (if any) stands."
            log.append(f"## Harness - public test run\n\n{fb}")
        turns.append(turn)
    hidden = sandbox.run_tests(last_code, task["hidden_tests"]) if last_code else dict(passed=0, total=len(task["hidden_tests"]), all_pass=False, results=[])
    first_kind = next((r["kind"] for r in hidden["results"] if not r["ok"]), None)
    return dict(task_id=task["id"], difficulty=task["difficulty"], protocol=protocol, model=model, effort=effort,
                solved=hidden["all_pass"], hidden_passed=hidden["passed"], hidden_total=hidden["total"],
                fail_kind=first_kind, usage=usage, final_code=last_code, turns=turns)


def summarize(recs):
    n = len(recs)
    if not n:
        return {}
    s = dict(n=n, solved=sum(r["solved"] for r in recs))
    s["pass_rate"] = s["solved"] / n
    for k in ("calls", "input_tokens", "output_tokens", "cost_usd"):
        s[f"mean_{k}"] = sum(r["usage"][k] for r in recs) / n
    by = {}
    for r in recs:
        by.setdefault(r["difficulty"], []).append(r["solved"])
    s["pass_rate_by_difficulty"] = {d: round(sum(v) / len(v), 4) for d, v in sorted(by.items())}
    return s


def restore_local_checkpoint(rec_path, args, keys):
    """Seed a fresh tracked local run from its explicitly named predecessor."""
    if rec_path.exists() or not RESUME_MANIFEST.is_file():
        return
    entry = json.loads(RESUME_MANIFEST.read_text()).get(os.environ.get("ORX_EXPERIMENT"))
    if entry is None:
        return
    # {"run": id, "subset": true} seeds only the checkpoint rows inside this run's key set (e.g. the
    # TEST-hard follow-up seeded from a full 71-task arm); every kept row is still validated.
    previous_run, subset = (entry["run"], bool(entry.get("subset"))) if isinstance(entry, dict) else (entry, False)

    repo = Path.cwd().resolve()
    if repo.name != "repo" or repo.parent.name != os.environ.get("ORX_RUN_ID") or rec_path.is_absolute():
        raise ValueError("This checkpoint requires a tracked local run with a relative output path")
    source = repo.parent.parent / previous_run / "repo" / rec_path
    raw = source.read_bytes()
    if not raw.endswith(b"\n"):
        raise ValueError(f"Incomplete checkpoint: {source}")
    calls = len(protocols.PROTOCOLS[args.protocol]["schedule"])
    expected = (args.protocol, args.model, args.effort, calls)
    seen, kept, skipped = set(), [], 0
    for line in raw.splitlines():
        record = json.loads(line)
        key = (record["task_id"], record["repeat"])
        settings = (record["protocol"], record["model"], record["effort"], record["usage"]["calls"])
        if subset and key not in keys:
            skipped += 1
            continue
        if key not in keys or key in seen or settings != expected:
            raise ValueError(f"Unexpected record {key!r} in checkpoint: {source}")
        seen.add(key)
        kept.append(line)
    raw = b"\n".join(kept) + b"\n" if kept else b""

    with TemporaryDirectory(dir=rec_path.parent) as staging_dir:
        checkpoint = Path(staging_dir) / rec_path.name
        checkpoint.write_bytes(raw)
        checkpoint.replace(rec_path)
    print(f"Restored {len(seen)} completed episodes from local run {previous_run}"
          + (f" (skipped {skipped} rows outside this run's tasks)" if subset else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--protocol", required=True, choices=sorted(protocols.PROTOCOLS))
    ap.add_argument("--model", default="claude:claude-haiku-4-5")
    ap.add_argument("--effort", default=None)
    ap.add_argument("--split", default="dev", choices=["dev", "test", "all"])
    ap.add_argument("--difficulty", default=None, help="comma list, e.g. medium,hard")
    ap.add_argument("--ids", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rec_path = out / "records.jsonl"
    tasks = load_tasks(a.split, a.limit, a.ids, a.difficulty)
    keys = {(t["id"], k) for k in range(a.repeats) for t in tasks}
    restore_local_checkpoint(rec_path, a, keys)
    done = set()
    if rec_path.exists():
        for l in open(rec_path):
            r = json.loads(l)
            done.add((r["task_id"], r["repeat"]))
    jobs = [(t, k) for k in range(a.repeats) for t in tasks if (t["id"], k) not in done]
    total = len(tasks) * a.repeats
    print(f"protocol={a.protocol} model={a.model} split={a.split} tasks={len(tasks)} repeats={a.repeats} "
          f"todo={len(jobs)}", flush=True)
    lock = threading.Lock()
    t0 = time.time()

    def work(job):
        t, k = job
        r = run_episode(t, a.protocol, a.model, a.effort)
        r["repeat"] = k
        return r

    errors = 0
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(work, j): j for j in jobs}
        for f in cf.as_completed(futs):
            try:
                r = f.result()
            except Exception as e:
                errors += 1
                print(f"ERROR task={futs[f][0]['id']}: {e}", file=sys.stderr, flush=True)
                continue
            with lock:
                with open(rec_path, "a") as fh:
                    fh.write(json.dumps(r) + "\n")
                done.add((r["task_id"], r["repeat"]))
                recs = [json.loads(l) for l in open(rec_path)]
                s = summarize(recs)
                print(f"[{len(done)}/{total}] {r['task_id']} {r['difficulty']} solved={r['solved']} "
                      f"pass_rate={s['pass_rate']:.3f} elapsed={time.time()-t0:.0f}s", flush=True)
    # an attempt where every episode errored writes no records file; still print SUMMARY with errors
    recs = [json.loads(l) for l in open(rec_path)] if rec_path.exists() else []
    s = summarize(recs)
    s.update(protocol=a.protocol, model=a.model, effort=a.effort, split=a.split, errors=errors)
    (out / "summary.json").write_text(json.dumps(s, indent=2))
    print("SUMMARY " + json.dumps(s), flush=True)


if __name__ == "__main__":
    main()
