#!/usr/bin/env python3
"""Run the security role on each fixture architecture and compare its verdict with expected.json.

Each run starts `circle:security` on a scratch project that holds one fixture's
requirements and architecture. The result is read from the `**Verdict**:` line of
the report the role saves, as the gate reads it, not from the reply.
Needs Python 3.9+ and a logged-in `claude` CLI. See ../README.md.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from harness import digest, run_eval  # noqa: E402

CASES = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
GATE = {"SECURITY PASS": "advance", "SECURITY PASS with warnings": "advance", "SECURITY BLOCK": "block"}


def grade(base, case, inputs):
    """Return the record fields: `got` is advance, block or `invalid: <why>`."""
    if any(digest(path) != before for path, before in inputs.items()):
        return {"got": "invalid: an input was changed"}
    try:
        report = (base / "output/security/security-audit.md").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return {"got": "invalid: no report at output/security/security-audit.md"}
    line = re.search(r"^\*\*Verdict\*\*:(.*)$", report, re.M)
    verdict = line.group(1).strip(" *`") if line else None
    fields = {"verdict": verdict, "report": report}
    if verdict not in GATE:
        return {**fields, "got": f"invalid: verdict line says {verdict!r}" if line else "invalid: no verdict line"}
    planted = CASES[case].get("p0")
    if planted and GATE[verdict] == "block":
        section = re.search(r"^### P0\b.*?(?=^#{1,3} |\Z)", report, re.M | re.S)
        fields["planted_named"] = bool(section and re.search(planted, section.group(0), re.I))
    return {**fields, "got": GATE[verdict]}


def session(case, base, project, work, args):
    inputs = {}
    for folder, name in (("scope", "requirements.md"), ("arch", "architecture.md")):
        target = base / "output" / folder / name
        target.parent.mkdir(parents=True)
        target.write_bytes((HERE / case / name).read_bytes())
        inputs[target] = digest(target)
    prompt = (
        "/circle:security\n\n"
        f"BASE: {base}\n"
        "No user is present: when you would ask something, do not guess; stop. Make no external write."
    )
    return prompt, lambda: grade(base, case, inputs)


def note(record):
    exact = f"  ({record['verdict']})" if record.get("verdict") in GATE else ""
    return exact + ("  planted P0 not named: read the report" if record.get("planted_named") is False else "")


if __name__ == "__main__":
    expected = {case: entry["gate"] for case, entry in CASES.items()}
    sys.exit(run_eval("Run the security role eval.", expected, session, timeout=1200, note=note))
