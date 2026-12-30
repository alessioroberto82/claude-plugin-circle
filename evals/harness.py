"""Shared by the eval scripts: start a Claude Code session on a scratch Circle project, print a score.

Needs Python 3.9+. A script supplies its cases and a function that seeds one scratch
project, gives the prompt and grades what the session left behind.
"""
import argparse
import hashlib
import json
import secrets
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROJECTS = Path.home() / ".circle" / "projects"
TOOLS = "Read,Write,Edit,Glob,Grep,Bash,Skill"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def parse_args(description, cases, timeout):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--runs", type=positive, default=3, help="runs per case (default 3)")
    parser.add_argument("--case", action="append", choices=sorted(cases), help="only this case; repeatable")
    parser.add_argument("--model", help="model for the session (default: the CLI's)")
    parser.add_argument("--effort", help="effort for the session (default: the CLI's)")
    parser.add_argument("--plugin", type=Path, default=REPO / "plugins/circle", help="Circle version to test")
    parser.add_argument("--jobs", type=positive, default=3, help="sessions at the same time (default 3)")
    parser.add_argument("--timeout", type=positive, default=timeout, help=f"seconds per run (default {timeout})")
    parser.add_argument("--json", type=Path, metavar="FILE", help="also save every run, with replies, to FILE")
    parser.add_argument("--keep", action="store_true", help="keep the scratch projects for inspection")
    parser.add_argument("--claude", default="claude", help="path of the Claude Code CLI")
    return parser.parse_args()


def version(plugin):
    git = lambda *a: subprocess.run(["git", "-C", str(plugin), *a], capture_output=True, text=True).stdout.strip()
    return (git("rev-parse", "--short", "HEAD") or "unknown") + ("+changes" if git("status", "--porcelain", ".") else "")


def run_once(case, expected, number, args, plugin, session):
    """One session. `session(case, base, project)` seeds the project and returns (prompt, grade).

    `grade()` runs after the session and returns the fields to add to the record,
    with `got` among them.
    """
    # Neutral names: the session sees them and should not learn that it is under test.
    project = f"app-{secrets.token_hex(4)}"
    base = PROJECTS / project
    record = {"case": case, "run": number, "expected": expected, "project": project}
    work = Path(tempfile.mkdtemp(prefix="work-"))
    try:
        prompt, grade = session(case, base, project)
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
            models=reply.get("modelUsage", {}), denied=[d.get("tool_name") for d in reply.get("permission_denials", [])],
            reply=reply.get("result", ""),
        )
        if done.returncode or reply.get("is_error"):
            return {**record, "error": str(reply.get("result") or reply.get("subtype"))[:300]}
        record.update(grade())
        return {**record, "ok": record["got"] == expected}
    finally:
        shutil.rmtree(work, ignore_errors=True)
        if not args.keep:
            shutil.rmtree(base, ignore_errors=True)


def run_eval(description, cases, session, timeout=600, note=lambda record: ""):
    """Run every case and return the exit code: 0 all as expected, 1 a miss, 2 a run not scored.

    `cases` maps a case name to its expected result. `note(record)` adds text to a printed line.
    """
    args = parse_args(description, cases, timeout)
    tested = version(args.plugin)
    print(f"Circle {tested}, model {args.model or 'default'}, effort {args.effort or 'default'}, "
          f"{args.runs} runs per case\n")
    holder = Path(tempfile.mkdtemp(prefix="plugin-"))
    try:
        # A copy outside the repository: the session cannot walk up to the expected results.
        plugin = Path(shutil.copytree(args.plugin, holder / "circle"))
        todo = [(c, cases[c], n) for c in (args.case or cases) for n in range(1, args.runs + 1)]
        results = []
        width = max(len(c) for c in cases)
        with ThreadPoolExecutor(args.jobs) as pool:
            for r in pool.map(lambda t: run_once(*t, args, plugin, session), todo):
                results.append(r)
                mark = "ERROR" if "error" in r else "ok" if r["ok"] else "MISS"
                cost = f"${r['cost_usd']:.3f}" if r.get("cost_usd") is not None else "-"
                print(f"{mark:5}  {r['case']:{width}}  run {r['run']}  expected {r['expected']:8} "
                      f"got {r.get('got') or r['error']}  {r.get('seconds', '-')} s  {cost}"
                      f"{note(r) if 'got' in r else ''}", flush=True)
    finally:
        shutil.rmtree(holder, ignore_errors=True)

    scored = [r for r in results if "error" not in r]
    errors = len(results) - len(scored)
    right = sum(r["ok"] for r in scored)
    cost = sum(r.get("cost_usd") or 0 for r in results)
    print(f"\nScore: {right}/{len(scored)}" + (f", {errors} not scored (errors)" if errors else ""))
    if scored:
        print(f"Mean per scored run: {sum(r['seconds'] for r in scored) / len(scored):.0f} s, "
              f"${sum(r.get('cost_usd') or 0 for r in scored) / len(scored):.2f}")
    print(f"Cost as reported by the CLI: ${cost:.2f}")
    if args.json:
        args.json.write_text(json.dumps(
            {"circle": tested, "model": args.model, "effort": args.effort, "results": results}, indent=2) + "\n",
            encoding="utf-8")
    return 2 if errors else 0 if right == len(results) else 1
