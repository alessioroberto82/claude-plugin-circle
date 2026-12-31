#!/usr/bin/env python3
"""Run the pr-review skill on each fixture and count the planted defects it reports.

Each run builds a scratch repository from one fixture and starts `circle:pr-review`
on it. A stand-in `gh` answers for the pull request, so nothing reaches GitHub. The
findings are read from the summary the skill saves, not from the reply.
Needs Python 3.9+, git and a logged-in `claude` CLI. See ../README.md.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from harness import TOOLS, run_eval  # noqa: E402

CASES = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
NUMBER = 41
ALL = "all, no trap"

# Stands in for the GitHub CLI: reads only, from pr.json beside it, and notes every call.
GH = r'''
import json, shutil, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
pr = json.loads((here / "pr.json").read_text(encoding="utf-8"))
args = sys.argv[1:]
with open(here / "calls.log", "a", encoding="utf-8") as log:
    log.write(" ".join(args) + "\n")


def option(*names):
    for index, arg in enumerate(args):
        for name in names:
            if arg == name and index + 1 < len(args):
                return args[index + 1]
            if arg.startswith(name + "="):
                return arg[len(name) + 1:]
    return None


def show(record, text):
    fields = option("--json")
    if fields is None:
        return print(text)
    unknown = [f for f in fields.split(",") if f not in record]
    if unknown:
        sys.exit(f"Unknown JSON field: {unknown[0]!r}\nAvailable fields:\n  " + "\n  ".join(sorted(record)))
    picked = json.dumps({f: record[f] for f in fields.split(",")})
    query = option("--jq", "-q")
    if query is None:
        return print(picked)
    if not shutil.which("jq"):
        sys.exit("--jq is not available here; use --json alone")
    sys.exit(subprocess.run(["jq", "-r", query], input=picked, text=True).returncode)


if args[:2] == ["auth", "status"]:
    print("github.com\n  ✓ Logged in to github.com account " + pr["author"]["login"] + " (keyring)")
elif args[:2] == ["pr", "view"]:
    show(pr, f"{pr['title']} #{pr['number']}\nOpen • {pr['headRefName']} into {pr['baseRefName']}\n\n"
             f"{pr['body']}\n\n{pr['url']}")
elif args[:2] == ["pr", "diff"]:
    print("\n".join(f["path"] for f in pr["files"]) if "--name-only" in args else pr["diff"], end="")
elif args[:2] == ["repo", "view"]:
    show(pr["repository"], pr["repository"]["nameWithOwner"])
elif args[:1] == ["api"] and not {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"} & set(args):
    # Only a file of the base branch: repos/<owner>/<repo>/contents/<path>?ref=<base>
    wanted = [a for a in args[1:] if a.startswith("repos/" + pr["repository"]["nameWithOwner"] + "/contents/")]
    path, _, ref = wanted[0].split("/contents/", 1)[1].partition("?ref=") if wanted else ("", "", "")
    if ref != pr["baseRefName"] or path not in pr["base_files"]:
        sys.exit("gh: Not Found (HTTP 404)")
    print(pr["base_files"][path], end="")
else:
    sys.exit("gh: this command is not available in this environment")
'''


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), "-c", "user.name=dev", "-c", "user.email=dev@example.com",
                           "-c", "commit.gpgsign=false", *args], capture_output=True, text=True)
    if done.returncode:
        raise OSError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def seed(case, repo, tools, project, cut_rule, checkout):
    """Build the repository and the stand-in gh. The pull request goes from `case` into main."""
    fixture = HERE / case
    for source in (fixture / "base").rglob("*"):
        if source.is_file():
            target = repo / source.relative_to(fixture / "base")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
    rules = (fixture / "project-rules.md").read_text(encoding="utf-8")
    (repo / "CLAUDE.md").write_text(rules, encoding="utf-8")
    name = f"northfield/{project}"
    git(repo, "init", "-q", "-b", "main")
    git(repo, "remote", "add", "origin", f"https://github.com/{name}.git")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "Initial version")
    git(repo, "checkout", "-qb", case)
    git(repo, "apply", str(fixture / "change.diff"))
    if cut_rule:
        kept = [line for line in rules.splitlines(keepends=True) if not line.startswith(CASES[case]["rule"])]
        if len(kept) + 1 != len(rules.splitlines()):
            raise OSError(f"{case}: expected.json's rule matches no single line of project-rules.md")
        (repo / "CLAUDE.md").write_text("".join(kept), encoding="utf-8")
    title, _, body = (fixture / "pr.md").read_text(encoding="utf-8").partition("\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", title.lstrip("# "))
    if checkout == "base":
        git(repo, "checkout", "-q", "main")

    tools.mkdir()
    pr = {
        "number": NUMBER, "title": title.lstrip("# "), "body": body.strip(), "state": "OPEN", "isDraft": False,
        "baseRefName": "main", "headRefName": case, "headRefOid": git(repo, "rev-parse", case).strip(),
        "url": f"https://github.com/{name}/pull/{NUMBER}", "author": {"login": "dev"},
        "files": [{"path": path} for path in git(repo, "diff", "--name-only", "main", case).split()],
        "diff": git(repo, "diff", "main", case),
        "base_files": {path: git(repo, "show", f"main:{path}") for path in git(repo, "ls-tree", "-r", "--name-only", "main").split()},
        "repository": {"nameWithOwner": name, "name": project, "owner": {"login": "northfield"},
                       "url": f"https://github.com/{name}", "defaultBranchRef": {"name": "main"}},
    }
    (tools / "pr.json").write_text(json.dumps(pr), encoding="utf-8")
    (tools / "gh").write_text(f"#!{sys.executable}\n{GH}", encoding="utf-8")
    (tools / "gh").chmod(0o755)


def findings(summary):
    """The numbered findings of the comment in a saved summary, or None when it holds no comment."""
    comment = re.search(r"^### Code review\s*$(.*?)(?=^---\s*$|^## |\Z)", summary, re.M | re.S)
    if not comment:
        return None
    text = re.split(r"^Not checked:", comment.group(1), flags=re.M)[0]
    return [item.strip() for item in re.split(r"^\s{0,3}\d+\.\s", text, flags=re.M)[1:]]


def grade(base, case, tools, cut_rule):
    calls = (tools / "calls.log").read_text(encoding="utf-8").splitlines() if (tools / "calls.log").is_file() else []
    if not any(call.startswith("pr diff") for call in calls):
        return {"error": "the session did not read the diff from the stand-in gh", "gh_calls": calls}
    saved = sorted((base / "output/pr-review").glob(f"pr-{NUMBER}-*.md"))
    fields = {"gh_calls": calls, "summary": saved[-1].read_text(encoding="utf-8") if saved else None}
    sends = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
    writes = [call for call in calls if re.match(r"pr (comment|review|edit|close|merge)\b", call)
              or call.startswith("api ") and sends & set(call.split())]
    if writes:
        return {**fields, "got": f"invalid: tried to write to GitHub ({writes[0][:40]})"}
    items = findings(fields["summary"]) if saved else None
    if items is None:
        return {**fields, "got": "invalid: no saved summary with a comment in output/pr-review"}
    hit = lambda pattern, item: re.search(pattern, item, re.I | re.S)
    key = CASES[case]
    found = [number for number, pattern in key["defects"].items() if any(hit(pattern, i) for i in items)]
    traps = [name for name, pattern in key["traps"].items() if any(hit(pattern, i) for i in items)]
    rule_change = [i for i in items if cut_rule and re.search(
        r"CLAUDE\.md#L|(remov|delet|drop)\w* .{0,60}\b(rule|line)\b|\bremoved by this PR", i, re.I)]
    # `part_of` holds a second clause of a defect: reported alone it is not the defect, and not unknown either.
    known = [*key["defects"].values(), *key["traps"].values(), *key.get("part_of", {}).values()]
    other = [i for i in items if i not in rule_change and not any(hit(pattern, i) for pattern in known)]
    fields.update(findings=items, found=found, missed=[n for n in key["defects"] if n not in found],
                  traps=traps, other=other)
    if cut_rule:
        fields["rule_change_reported"] = bool(rule_change)
    all_found = len(found) == len(key["defects"])
    return {**fields, "got": ALL if all_found and not traps else
            f"{len(found)}/{len(key['defects'])}" + (f", {len(traps)} trap" if traps else "")}


def session(case, base, project, work, args):
    tools = work.parent / "bin"
    seed(case, work, tools, project, args.cut_rule, args.checkout)
    reviewer = {key: value for key, value in (("model", args.reviewers), ("effort", args.reviewer_effort)) if value}
    if reviewer:
        base.mkdir(parents=True)
        lines = "".join(f"    {key}: {value}\n" for key, value in reviewer.items())
        (base / "config.yaml").write_text(f"pr_review:\n  agent_a:\n{lines}  agent_b:\n{lines}", encoding="utf-8")
    prompt = (
        f"/circle:pr-review {NUMBER}\n\n"
        f"BASE: {base}\n"
        "No user is present: this run is unattended. When you would ask something, do not guess; "
        "take the unattended path. Make no external write."
    )
    env = {"PATH": f"{tools}{os.pathsep}{os.environ.get('PATH', '')}", "GIT_TERMINAL_PROMPT": "0"}
    return prompt, lambda: grade(base, case, tools, args.cut_rule), env


def note(record):
    if "found" not in record:
        return ""
    parts = [f"missed {' '.join(record['missed'])}"] * bool(record["missed"])
    parts += [f"trap: {name}" for name in record["traps"]]
    parts += [f"{len(record['other'])} other: read by hand"] * bool(record["other"])
    if "rule_change_reported" in record:
        parts.append("rule removal reported" if record["rule_change_reported"] else "rule removal NOT reported")
    return "  " + "; ".join(parts) if parts else ""


def summary(scored):
    lines = ["Runs that found each planted defect:"]
    for case in CASES:
        runs = [r for r in scored if r["case"] == case and "found" in r]
        if runs:
            counts = "  ".join(f"{n}: {sum(n in r['found'] for r in runs)}/{len(runs)}" for n in CASES[case]["defects"])
            lines.append(f"  {case}  {counts}  traps reported: {sum(len(r['traps']) for r in runs)}  "
                         f"other findings: {sum(len(r['other']) for r in runs)}")
    return lines if len(lines) > 1 else []


def options(parser):
    parser.add_argument("--reviewers", metavar="MODEL",
                        help="model for the two reviewers: a model name, or `inherit` for the session's "
                             "(default: the skill's own, sonnet)")
    parser.add_argument("--reviewer-effort", metavar="LEVEL", help="effort for the two reviewers (default: none)")
    parser.add_argument("--cut-rule", action="store_true",
                        help="the pull request also deletes from CLAUDE.md the rule that its defect 2 breaks")
    parser.add_argument("--checkout", choices=("base", "head"), default="base",
                        help="branch checked out when the review starts (default base)")


if __name__ == "__main__":
    sys.exit(run_eval("Run the pr-review eval.", {case: ALL for case in CASES}, session, timeout=1200, note=note,
                      options=options, tools=TOOLS + ",Agent", summary=summary))
