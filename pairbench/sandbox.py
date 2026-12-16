import os, subprocess, sys, tempfile

PY = os.environ.get("PAIRBENCH_PYTHON", sys.executable)
TIMEOUT_S = float(os.environ.get("PAIRBENCH_TEST_TIMEOUT", "10"))


def _tokens_equal(a, b):
    ta, tb = a.split(), b.split()
    if len(ta) != len(tb):
        return False
    for x, y in zip(ta, tb):
        if x == y:
            continue
        try:
            fx, fy = float(x), float(y)
        except ValueError:
            return False
        if abs(fx - fy) > 1e-6 * max(1.0, abs(fy)):
            return False
    return True


def run_tests(code, tests, stop_on_fail=True, timeout=TIMEOUT_S):
    """Run a stdin/stdout Python program on tests. Returns dict(passed, total, results=[...])."""
    results = []
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "sol.py")
        with open(path, "w") as f:
            f.write(code)
        for t in tests:
            try:
                p = subprocess.run([PY, path], input=t["input"], capture_output=True, text=True,
                                   timeout=timeout, cwd=d)
                if p.returncode != 0:
                    r = dict(ok=False, kind="runtime_error", stderr=p.stderr[-1500:], stdout=p.stdout[:500])
                elif _tokens_equal(p.stdout, t["output"]):
                    r = dict(ok=True, kind="pass")
                else:
                    r = dict(ok=False, kind="wrong_answer", stdout=p.stdout[:500])
            except subprocess.TimeoutExpired:
                r = dict(ok=False, kind="timeout")
            results.append(r)
            if stop_on_fail and not r["ok"]:
                break
    passed = sum(r["ok"] for r in results)
    return dict(passed=passed, total=len(tests), all_pass=passed == len(tests), results=results)


def format_public_feedback(task, res):
    """Human-readable public-test report, identical across protocols."""
    lines = [f"Public tests: {res['passed']}/{res['total']} passed."]
    for i, (t, r) in enumerate(zip(task["public_tests"], res["results"])):
        if r["ok"]:
            continue
        lines.append(f"- Test {i+1} {r['kind']}.")
        lines.append(f"  input:\n{t['input'][:800]}")
        lines.append(f"  expected:\n{t['output'][:500]}")
        if "stdout" in r:
            lines.append(f"  got:\n{r['stdout']}")
        if r.get("stderr"):
            lines.append(f"  stderr:\n{r['stderr']}")
    return "\n".join(lines)
