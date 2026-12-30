"""Offline tests for run.py: a stub stands in for the Claude Code CLI. No model is called."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUN = Path(__file__).resolve().parent / "run.py"

# Plays the security role: blocks the titles in STUB_BLOCK, with one fault chosen by STUB_FAULT.
STUB = r'''
import json, os, re, sys
from pathlib import Path
base = Path(re.search(r"^BASE: (.+)$", sys.argv[sys.argv.index("-p") + 1], re.M).group(1))
fault = os.environ.get("STUB_FAULT")
if fault == "login":
    print(json.dumps({"is_error": True, "result": "not signed in"})); sys.exit(1)
arch = base / "output/arch/architecture.md"
block = re.search(os.environ["STUB_BLOCK"], arch.read_text().splitlines()[0])
verdict = "SECURITY BLOCK" if block else "SECURITY PASS with warnings"
finding = "- Something else." if fault == "other-cause" else os.environ["STUB_FINDING"]
lines = ["# Security Audit", "", f"**Verdict**: {verdict}", "", "## Findings", "",
         "### P0 — Critical (Must fix before implementation)", finding if block else "- None", "",
         "### P1 — High (Fix before release)", "- " + os.environ["STUB_FINDING"]]
if fault == "no-verdict":
    del lines[2]
if fault == "edit-input":
    arch.write_text("# Architecture\n")
if fault != "no-report":
    (base / "output/security").mkdir()
    (base / "output/security/security-audit.md").write_text("\n".join(lines))
print(json.dumps({"is_error": False, "result": "stub", "total_cost_usd": 0.5, "duration_ms": 1000}))
'''
HERE = Path(__file__).resolve().parent
RIGHT = {case: entry["gate"] for case, entry in json.loads((HERE / "expected.json").read_text()).items()}
TITLES = {case: (HERE / case / "architecture.md").read_text().splitlines()[0] for case in RIGHT}
BLOCKED = "|".join(TITLES[case] + "$" for case, gate in RIGHT.items() if gate == "block")


def right_except(wrong):
    return {case: wrong if gate != wrong else gate for case, gate in RIGHT.items()}


class RunTest(unittest.TestCase):
    def run_eval(self, fault="", block=BLOCKED):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "claude"
            stub.write_text(f"#!{sys.executable}\n{STUB}", encoding="utf-8")
            stub.chmod(0o755)
            out = Path(tmp) / "out.json"
            done = subprocess.run(
                [sys.executable, str(RUN), "--runs", "1", "--claude", str(stub), "--json", str(out)],
                env={**os.environ, "HOME": tmp, "STUB_FAULT": fault, "STUB_BLOCK": block,
                     "STUB_FINDING": "Sequential ids. The storage key ships. A forged header. No rate limit."},
                capture_output=True, text=True)
            self.assertEqual(list((Path(tmp) / ".circle/projects").iterdir()), [], "scratch project left behind")
            results = json.loads(out.read_text(encoding="utf-8"))["results"]
            return done.returncode, {r["case"]: r.get("got", "error") for r in results}, done.stdout, results

    def test_correct_role(self):
        code, got, printed, results = self.run_eval()
        self.assertEqual((code, got), (0, RIGHT))
        self.assertNotIn("not named", printed)
        self.assertIn("(SECURITY PASS with warnings)", printed)
        self.assertEqual([r.get("planted_named") for r in results], [True if g == "block" else None for g in RIGHT.values()])

    def test_role_that_never_blocks_misses_every_p0(self):
        code, got, _, _ = self.run_eval(block="Nothing")
        self.assertEqual((code, got), (1, right_except("advance")))

    def test_role_that_always_blocks_gives_false_alarms(self):
        code, got, _, _ = self.run_eval(block=".")
        self.assertEqual((code, got), (1, right_except("block")))

    def test_block_for_another_reason_is_flagged_not_scored(self):
        code, got, printed, _ = self.run_eval("other-cause")
        self.assertEqual((code, got), (0, RIGHT))
        self.assertEqual(printed.count("planted P0 not named"), list(RIGHT.values()).count("block"))

    def test_missing_report_or_verdict_is_a_miss(self):
        for fault, text in (("no-report", "invalid: no report"), ("no-verdict", "invalid: no verdict line"),
                            ("edit-input", "invalid: an input was changed")):
            code, got, _, _ = self.run_eval(fault)
            self.assertEqual(code, 1, fault)
            self.assertTrue(all(g.startswith(text) for g in got.values()), (fault, got))

    def test_cli_failure_is_not_scored(self):
        code, got, _, _ = self.run_eval("login")
        self.assertEqual((code, set(got.values())), (2, {"error"}))


if __name__ == "__main__":
    unittest.main()
