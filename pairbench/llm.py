"""Stateless chat backend. Every agent turn is one call with the full transcript, no tools.

Backends:
  claude:<alias>  -> `claude -p` (Claude Code subscription), e.g. claude:haiku, claude:sonnet
  codex:<model>   -> `codex exec` (ChatGPT subscription), e.g. codex:gpt-5.5
"""
import json, os, re, subprocess, tempfile, time

CALL_TIMEOUT_S = int(os.environ.get("PAIRBENCH_CALL_TIMEOUT", "600"))


class LLMError(RuntimeError):
    pass


def _claude(model, system, prompt, effort=None):
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--system-prompt", system,
           "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
           "--output-format", "json"]
    if effort:
        cmd += ["--effort", effort]
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=CALL_TIMEOUT_S, cwd=d)
    if p.returncode != 0:
        raise LLMError(f"claude exit {p.returncode}: {p.stderr[-500:]} {p.stdout[-500:]}")
    d = json.loads(p.stdout)
    if d.get("is_error"):
        raise LLMError(f"claude error: {str(d)[:500]}")
    u = d.get("usage", {})
    inp = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    return d["result"], dict(input_tokens=inp, output_tokens=u.get("output_tokens", 0),
                             cost_usd=d.get("total_cost_usd", 0.0))


def _codex(model, system, prompt, effort=None):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "out.txt")
        # Benchmark turns are fresh, non-interactive calls without personal connectors or tools.
        cmd = [
            "codex", "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
            "--sandbox", "read-only", "-c", 'approval_policy="never"',
            "--disable", "shell_tool", "--disable", "unified_exec", "--disable", "apps",
            "-c", 'web_search="disabled"', "-m", model,
            "--output-last-message", out, "--json",
        ]
        if effort:
            cmd += ["-c", f"model_reasoning_effort={effort}"]
        full = f"<system>\n{system}\n</system>\n\nDo not run any commands or tools; answer directly.\n\n{prompt}"
        p = subprocess.run(cmd + ["-"], input=full, capture_output=True, text=True, timeout=CALL_TIMEOUT_S, cwd=d)
        inp = outp = 0
        error_message = None
        for line in p.stdout.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "error":
                error_message = ev.get("message")
            if ev.get("type") == "turn.failed":
                message = (ev.get("error") or {}).get("message") or error_message or "no error message"
                raise LLMError(f"codex turn failed: {message}")
            u = ev.get("usage") or (ev.get("msg") or {}).get("usage") or {}
            inp += u.get("input_tokens", 0)
            outp += u.get("output_tokens", 0)
        if p.returncode != 0:
            detail = error_message or p.stderr[-2000:].strip() or "no error message"
            raise LLMError(f"codex exit {p.returncode}: {detail}")
        with open(out) as output:
            text = output.read()
    return text, dict(input_tokens=inp, output_tokens=outp, cost_usd=0.0)


def chat(model, system, prompt, effort=None, retries=3):
    backend, _, name = model.partition(":")
    fn = {"claude": _claude, "codex": _codex}[backend]
    last = None
    for i in range(retries):
        try:
            t0 = time.time()
            text, usage = fn(name, system, prompt, effort)
            usage["latency_s"] = round(time.time() - t0, 2)
            return text, usage
        except (LLMError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            last = e
            time.sleep(5 * (i + 1))
    raise LLMError(f"failed after {retries} tries: {last}")


CODE_RE = re.compile(r"```(?:python|py|python3)?\s*\n(.*?)```", re.S)


def extract_code(text):
    blocks = CODE_RE.findall(text)
    return blocks[-1].strip() + "\n" if blocks else None
