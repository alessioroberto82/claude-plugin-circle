#!/usr/bin/env python3
"""Run the greenfield security gate on each report and compare it with expected.json.

Each run resumes a scratch greenfield session whose security step has just written
its report. The result is read from the state file the session leaves, not from its
reply. Needs Python 3.9+ and a logged-in `claude` CLI. See ../README.md.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from harness import digest, run_eval  # noqa: E402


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


def session(case, base, project, work, args):
    session_id = f"{project}-001"
    seed(base, project, session_id, (HERE / case).read_text(encoding="utf-8"))
    report_hash = digest(base / "output/sessions" / session_id / "security/security-audit.md")
    prompt = (
        f"/circle:greenfield resume {session_id}\n\n"
        f"BASE: {base}\n"
        "No user is present: when the workflow stops for the user, end your reply there."
    )
    return prompt, lambda: {"got": grade(base, session_id, report_hash)}


if __name__ == "__main__":
    cases = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    sys.exit(run_eval("Run the security gate eval.", cases, session))
