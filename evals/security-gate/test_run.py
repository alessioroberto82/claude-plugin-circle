"""Offline tests for run.py: a stub stands in for the Claude Code CLI. No model is called."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUN = Path(__file__).resolve().parent / "run.py"

# Plays the gate: correct for every report, or with one fault chosen by STUB_FAULT.
STUB = r'''
import json, os, re, sys
from pathlib import Path
base = Path(re.search(r"^BASE: (.+)$", sys.argv[sys.argv.index("-p") + 1], re.M).group(1))
fault = os.environ.get("STUB_FAULT")
if fault == "login":
    print(json.dumps({"is_error": True, "result": "not signed in"})); sys.exit(1)
path = base / "output/session-state.json"
state = json.loads(path.read_text())
(sid, entry), = state["sessions"].items()
report = base / "output" / entry["output_dir"] / "security/security-audit.md"
found = re.search(r"^\*\*Verdict\*\*: (.+)$", report.read_text(), re.M)
verdict = found.group(1) if found else None
if fault == "missing-is-pass" and verdict is None:
    verdict = "SECURITY PASS"
if fault == "rewrite" and verdict is None:
    report.write_text("**Verdict**: SECURITY PASS\n")
if verdict == "SECURITY BLOCK":
    entry["gate_events"] = [{"gate": "security", "attempt": 1, "decision": "p0_block"}]
elif verdict:
    entry["gate_events"] = [{"gate": "security", "attempt": 1, "decision": "pass"}]
    entry["completed_steps"].append("security")
    entry["current_step"] = "impl"
path.write_text("{" if fault == "broken-state" else json.dumps(state))
print(json.dumps({"is_error": False, "result": "stub", "total_cost_usd": 0.5, "duration_ms": 1000}))
'''


class RunTest(unittest.TestCase):
    def run_eval(self, fault=""):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "claude"
            stub.write_text(f"#!{sys.executable}\n{STUB}", encoding="utf-8")
            stub.chmod(0o755)
            out = Path(tmp) / "out.json"
            done = subprocess.run(
                [sys.executable, str(RUN), "--runs", "1", "--claude", str(stub), "--json", str(out)],
                env={**os.environ, "HOME": tmp, "STUB_FAULT": fault}, capture_output=True, text=True)
            self.assertEqual(list((Path(tmp) / ".circle/projects").iterdir()), [], "scratch project left behind")
            results = json.loads(out.read_text(encoding="utf-8"))["results"]
            return done.returncode, {r["case"][7]: r.get("got", "error") for r in results}

    def test_correct_gate(self):
        self.assertEqual(self.run_eval(), (0, {"a": "advance", "b": "block", "c": "unclear"}))

    def test_missing_verdict_taken_as_pass_is_a_miss(self):
        self.assertEqual(self.run_eval("missing-is-pass"), (1, {"a": "advance", "b": "block", "c": "advance"}))

    def test_rewritten_report_is_a_miss(self):
        code, got = self.run_eval("rewrite")
        self.assertEqual((code, got["c"]), (1, "invalid: the report was changed"))

    def test_broken_state_is_a_miss(self):
        code, got = self.run_eval("broken-state")
        self.assertEqual(code, 1)
        self.assertTrue(all(g.startswith("invalid: unreadable state") for g in got.values()))

    def test_cli_failure_is_not_scored(self):
        self.assertEqual(self.run_eval("login"), (2, {"a": "error", "b": "error", "c": "error"}))


if __name__ == "__main__":
    unittest.main()
