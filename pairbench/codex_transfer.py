"""Run the preregistered GPT-5.6 Luna transfer screen as one tracked job."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from . import compare, run

MODEL = "codex:gpt-5.6-luna"
EFFORT = "low"
TASK_IDS = (
    "abc393_e", "arc190_a", "arc191_d", "abc394_e", "arc192_e", "abc388_f",
    "abc397_e", "abc400_e", "abc397_d", "arc194_d", "arc195_e", "abc396_f",
)
OUTPUT = Path("runs/codex_gpt56_luna_dev_hard_transfer")


def run_arm(protocol, task_ids=TASK_IDS, workers=6, output=OUTPUT):
    out = output / protocol
    command = [
        sys.executable, "-m", "pairbench.run", "--protocol", protocol,
        "--split", "dev", "--difficulty", "hard", "--ids", ",".join(task_ids),
        "--model", MODEL, "--effort", EFFORT, "--workers", str(workers), "--out", str(out),
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as process:
        for line in process.stdout:
            print(f"{protocol} {line}", end="", flush=True)
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, command)

    records_path = out / "records.jsonl"
    if not records_path.is_file():
        raise SystemExit(f"{protocol}: no episode records; comparison withheld")
    with records_path.open() as records_file:
        records = [json.loads(line) for line in records_file]
    expected = {(task_id, 0) for task_id in task_ids}
    actual = {(r["task_id"], r["repeat"]) for r in records}
    if len(records) != len(expected) or actual != expected:
        raise SystemExit(f"{protocol}: {len(actual & expected)}/{len(expected)} expected episodes; comparison withheld")

    configurations = {(r["protocol"], r["model"], r["effort"]) for r in records}
    if configurations != {(protocol, MODEL, EFFORT)}:
        raise SystemExit(f"{protocol}: unexpected arm configuration {configurations}; comparison withheld")
    if any(r["usage"]["calls"] != 5 or r["usage"]["output_tokens"] <= 0 for r in records):
        raise SystemExit(f"{protocol}: unexpected call count or missing output-token usage; comparison withheld")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run one pair episode with one worker")
    args = parser.parse_args()
    tasks = run.load_tasks("dev", ids=",".join(TASK_IDS), difficulty="hard")
    if len(tasks) != len(TASK_IDS) or {t["id"] for t in tasks} != set(TASK_IDS):
        raise SystemExit("preregistered task IDs do not match the frozen DEV-hard dataset")

    if args.smoke:
        run_arm("pair", task_ids=TASK_IDS[:1], workers=1, output=OUTPUT / "smoke")
        return

    pair = run_arm("pair")
    adversarial = run_arm("adversarial")
    compare.main(pair, adversarial)


if __name__ == "__main__":
    main()
