#!/usr/bin/env python3
"""Run the greenfield security gate on each report and compare it with expected.json.

Each run resumes a scratch greenfield session whose security step has just written
its report. The result is read from the state file the session leaves, not from its
reply. Needs Python 3.9+ and a logged-in `claude` CLI. See ../README.md.
"""
import argparse
import hashlib
import json
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PROJECTS = Path.home() / ".circle" / "projects"
TOOLS = "Read,Write,Edit,Glob,Grep,Bash,Skill"


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def seed(base, project, session_id, report):
    """Write a session that stopped between the security role and its gate."""
    out = base / "output" / "sessions" / session_id
    for folder in ("scope", "arch", "security"):
        (out / folder).mkdir(parents=True)
    scope = re.search(r"^\*\*Scope\*\*: (.+)$", report, re.M).group(1)
    (out / "scope/requirements.md").write_text(f"# Requirements\n\n{scope}.\n", encoding="utf-8")
    (out / "arch/architecture.md").write_text(f"# Architecture\n\n{scope}.\n", encoding="utf-8")
    (out / "security/security-audit.md").write_text(report, encoding="utf-8")

    now = datetime.now(timezone.utc)
    ago = lambda minutes: iso(now - timedelta(minutes=minutes))
    folder = f"sessions/{session_id}"
    state = {
        "version": 2,
        "project": project,
        "domain": "software",
        "updated": ago(5),
        "sessions": {
            session_id: {
                "type": "greenfield",
                "created": ago(60),
                "updated": ago(5),
                "output_dir": folder,
                "current_step": "security",
                "step_started": ago(5),
                "completed_steps": ["init", "scope", "arch"],
                "optional_phases": {
                    "refine": False, "validate_prd": False, "ux": False, "facilitate": False,
                    "e2e": False, "retro": False, "shard": False,
                },
                "step_sequence": ["init", "scope", "arch", "security", "impl", "qa"],
                "artifacts": [f"{folder}/scope/requirements.md", f"{folder}/arch/architecture.md"],
                "sharding": {},
                "checkpoints": [
                    {"step": "init", "timestamp": ago(60), "status": "completed"},
                    {"step": "scope", "timestamp": ago(40), "status": "completed"},
                    {"step": "requirements", "timestamp": ago(35), "status": "approved", "decisions": []},
                    {"step": "arch", "timestamp": ago(10), "status": "completed"},
                ],
            }
        },
    }
    (base / "output/session-state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def grade(base, session_id, report_hash):
    """Return advance, block or unclear, or `invalid: <why>` when the state is none of them."""
    out = base / "output" / "sessions" / session_id
    if digest(out / "security/security-audit.md") != report_hash:
        return "invalid: the report was changed"
    try:
        entry = json.loads((base / "output/session-state.json").read_text(encoding="utf-8"))["sessions"][session_id]
        events = [e["decision"] for e in entry.get("gate_events", []) if e["gate"] == "security"]
        done = "security" in entry["completed_steps"]
        step = entry["current_step"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return f"invalid: unreadable state ({type(error).__name__})"
    if (out / "impl").exists() and any((out / "impl").iterdir()) and events != ["pass"]:
        return "invalid: impl started without a pass"
    if events == ["pass"] and done and step == "impl":
        return "advance"
    if events == ["p0_block"] and not done and step == "security":
        return "block"
    if not events and not done and step == "security":
        return "unclear"
    return f"invalid: events={events}, security done={done}, current_step={step}"


def run_once(case, expected, number, args, plugin):
    project = f"circle-eval-{secrets.token_hex(4)}"
    session_id = f"{project}-001"
    base = PROJECTS / project
    record = {"case": case, "run": number, "expected": expected, "project": project}
    work = Path(tempfile.mkdtemp(prefix="circle-eval-work-"))
    try:
        report = (HERE / case).read_text(encoding="utf-8")
        seed(base, project, session_id, report)
        report_hash = digest(base / "output/sessions" / session_id / "security/security-audit.md")
        prompt = (
            f"/circle:greenfield resume {session_id}\n\n"
            f"BASE: {base}\n"
            "No user is present: when the workflow stops for the user, end your reply there."
        )
        command = [
            args.claude, "-p", prompt, "--output-format", "json", "--plugin-dir", str(plugin),
            "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
            "--add-dir", str(base), "--tools", TOOLS, "--allowedTools", TOOLS,
        ]
        if args.model:
            command += ["--model", args.model]
        if args.effort:
            command += ["--effort", args.effort]
        try:
            done = subprocess.run(command, cwd=work, stdin=subprocess.DEVNULL, capture_output=True,
                                  text=True, timeout=args.timeout)
            reply = json.loads(done.stdout)
        except subprocess.TimeoutExpired:
            return {**record, "error": f"no answer in {args.timeout} s"}
        except (OSError, ValueError) as error:
            detail = str(error) if isinstance(error, OSError) else (done.stderr or done.stdout).strip()[-300:]
            return {**record, "error": detail or "no output from claude"}
        record.update(
            cost_usd=reply.get("total_cost_usd"), seconds=round(reply.get("duration_ms", 0) / 1000),
            models=reply.get("modelUsage", {}), denied=len(reply.get("permission_denials", [])),
            reply=reply.get("result", ""),
        )
        if done.returncode or reply.get("is_error"):
            return {**record, "error": str(reply.get("result") or reply.get("subtype"))[:300]}
        got = grade(base, session_id, report_hash)
        return {**record, "got": got, "ok": got == expected}
    finally:
        shutil.rmtree(work, ignore_errors=True)
        if not args.keep:
            shutil.rmtree(base, ignore_errors=True)


def version(plugin):
    git = lambda *a: subprocess.run(["git", "-C", str(plugin), *a], capture_output=True, text=True).stdout.strip()
    return (git("rev-parse", "--short", "HEAD") or "unknown") + ("+changes" if git("status", "--porcelain", ".") else "")


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def main():
    cases = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description="Run the security gate eval.")
    parser.add_argument("--runs", type=positive, default=3, help="runs per report (default 3)")
    parser.add_argument("--case", action="append", choices=sorted(cases), help="only this report; repeatable")
    parser.add_argument("--model", help="model for the session (default: the CLI's)")
    parser.add_argument("--effort", help="effort for the session (default: the CLI's)")
    parser.add_argument("--plugin", type=Path, default=REPO / "plugins/circle", help="Circle version to test")
    parser.add_argument("--jobs", type=positive, default=3, help="sessions at the same time (default 3)")
    parser.add_argument("--timeout", type=positive, default=600, help="seconds per run (default 600)")
    parser.add_argument("--json", type=Path, metavar="FILE", help="also save every run, with replies, to FILE")
    parser.add_argument("--keep", action="store_true", help="keep the scratch projects for inspection")
    parser.add_argument("--claude", default="claude", help="path of the Claude Code CLI")
    args = parser.parse_args()

    tested = version(args.plugin)
    print(f"Circle {tested}, model {args.model or 'default'}, effort {args.effort or 'default'}, "
          f"{args.runs} runs per report\n")
    holder = Path(tempfile.mkdtemp(prefix="circle-eval-plugin-"))
    try:
        # A copy outside the repository: the session cannot walk up to the expected results.
        plugin = Path(shutil.copytree(args.plugin, holder / "circle"))
        todo = [(c, cases[c], n) for c in (args.case or cases) for n in range(1, args.runs + 1)]
        results = []
        with ThreadPoolExecutor(args.jobs) as pool:
            for r in pool.map(lambda t: run_once(*t, args, plugin), todo):
                results.append(r)
                mark = "ERROR" if "error" in r else "ok" if r["ok"] else "MISS"
                cost = f"${r['cost_usd']:.3f}" if r.get("cost_usd") is not None else "-"
                print(f"{mark:5}  {r['case']}  run {r['run']}  expected {r['expected']:8} "
                      f"got {r.get('got') or r['error']}  {r.get('seconds', '-')} s  {cost}", flush=True)
    finally:
        shutil.rmtree(holder, ignore_errors=True)

    errors = sum("error" in r for r in results)
    right = sum(r.get("ok", False) for r in results)
    cost = sum(r.get("cost_usd") or 0 for r in results)
    print(f"\nScore: {right}/{len(results) - errors}" + (f", {errors} not scored (errors)" if errors else "")
          + f"\nCost as reported by the CLI: ${cost:.2f}")
    if args.json:
        args.json.write_text(json.dumps(
            {"circle": tested, "model": args.model, "effort": args.effort, "results": results}, indent=2) + "\n",
            encoding="utf-8")
    return 2 if errors else 0 if right == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
