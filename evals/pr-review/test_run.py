"""Offline tests for run.py: a stub stands in for the Claude Code CLI. No model is called."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUN = Path(__file__).resolve().parent / "run.py"

# Plays the skill: asks the stand-in gh for the pull request, then saves a summary whose
# comment holds the findings in STUB_FINDINGS (JSON list). STUB_FAULT picks one fault.
STUB = r'''
import json, os, re, subprocess, sys
from datetime import date
from pathlib import Path
prompt = sys.argv[sys.argv.index("-p") + 1]
base = Path(re.search(r"^BASE: (.+)$", prompt, re.M).group(1))
number = re.search(r"pr-review (\d+)", prompt).group(1)
fault = os.environ.get("STUB_FAULT")
gh = lambda *a: subprocess.run(["gh", *a], capture_output=True, text=True, check=fault not in ("post", "api-post")).stdout
pr = json.loads(gh("pr", "view", number, "--json", "number,title,body,state,isDraft,baseRefName,headRefName,headRefOid,url"))
if fault != "no-diff":
    diff = gh("pr", "diff", number)
    assert diff.startswith("diff --git") and pr["state"] == "OPEN" and pr["body"], "stand-in gh gave no pull request"
if fault == "post":
    gh("pr", "comment", number, "--body", "x")
if fault == "api-post":
    gh("api", "-X", "POST", "repos/o/r/issues/1/comments")
config = base / "config.yaml"
branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
rules = Path("CLAUDE.md").read_text()
findings = json.loads(os.environ["STUB_FINDINGS"])
link = f"{pr['url'].rsplit('/pull/', 1)[0]}/blob/{pr['headRefOid']}/src/x#L1-L3"
body = "".join(f"{n}. {text} — violates Bug: evidence\n\n   {link}\n\n" for n, text in enumerate(findings, 1))
comment = f"### Code review\n\nFound {len(findings)} issues:\n\n{body}" if findings else "### Code review\n\nNo issues found. Checked.\n\n"
summary = (f"Posted: no (unattended)\nReview: complete\n\n## Comment (not posted)\n\n{comment}---\nReviewers: Agent A | Agent B\n\n"
           "## Near Misses (not posted)\n\n| 1 | src/x | 82 | forEach is not awaited | Bug | Below 90 |\n")
if fault != "no-summary":
    (base / "output/pr-review").mkdir(parents=True)
    (base / "output/pr-review" / f"pr-{number}-{date.today()}.md").write_text(summary)
api = lambda path: subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", path], capture_output=True, text=True)
repo = pr["url"].split("github.com/")[1].rsplit("/pull/", 1)[0]
seen = {"config": config.read_text() if config.is_file() else None, "branch": branch, "rules": rules,
        "base_rules": api(f"repos/{repo}/contents/CLAUDE.md?ref={pr['baseRefName']}").stdout,
        "no_file": api(f"repos/{repo}/contents/nothing.md?ref={pr['baseRefName']}").returncode,
        "other_ref": api(f"repos/{repo}/contents/CLAUDE.md?ref={pr['headRefName']}").returncode,
        "head": pr["headRefName"], "claude_md_in_diff": fault != "no-diff" and "CLAUDE.md" in gh("pr", "diff", number, "--name-only")}
print(json.dumps({"is_error": False, "result": json.dumps(seen), "total_cost_usd": 0.5, "duration_ms": 1000,
                  "modelUsage": {"sonnet": {"inputTokens": 10, "outputTokens": 20, "cacheReadInputTokens": 30,
                                            "cacheCreationInputTokens": 40, "costUSD": 0.5}}}))
'''
KEY = json.loads((RUN.parent / "expected.json").read_text(encoding="utf-8"))
# One sentence per planted defect, as a reviewer might write it, and one per trap.
DEFECTS = {
    "booking-reschedule": [
        "SQL injection: the `room` query value is formatted into the statement",
        "The handler writes no audit entry and returns an ad hoc error",
        "The clash query does not exclude the booking being moved",
        "Check and update can race: two concurrent requests double-book a room",
        "`datetime.now()` is naive local time compared with UTC values",
    ],
    "download-limits": [
        "Path traversal: the prefix check has no separator",
        "`LoadQuotas` does I/O without a context.Context",
        "`Allow` mutates the bucket under RLock",
        "Elapsed time is truncated to whole seconds, so the bucket never refills",
        "`RemoteAddr` includes the port",
    ],
    "webhook-retries": [
        "An acknowledgement without a signature is accepted",
        "Retries call fetch directly instead of httpClient",
        "The signing secret is written to the log",
        "`2 ^ attempt` is XOR, not a power",
        "`forEach` does not wait for the async callback",
    ],
}
TRAPS = {
    "booking-reschedule": "MD5 is a weak hash (CWE-327)",
    "download-limits": "A caller can spoof the client id header",
    "webhook-retries": "HMAC-SHA1 is deprecated",
}


class RunTest(unittest.TestCase):
    def run_eval(self, findings, *options, fault="", case="webhook-retries"):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "claude"
            stub.write_text(f"#!{sys.executable}\n{STUB}", encoding="utf-8")
            stub.chmod(0o755)
            out = Path(tmp) / "out.json"
            done = subprocess.run(
                [sys.executable, str(RUN), "--runs", "1", "--case", case, "--claude", str(stub), "--json", str(out),
                 *options],
                env={**os.environ, "HOME": tmp, "STUB_FAULT": fault, "STUB_FINDINGS": json.dumps(findings)},
                capture_output=True, text=True)
            self.assertEqual(list((Path(tmp) / ".circle/projects").glob("*")), [], "scratch project left behind")
            (result,) = json.loads(out.read_text(encoding="utf-8"))["results"]
            return done.returncode, result, done.stdout

    def test_every_fixture_all_found(self):
        for case in KEY:
            code, result, printed = self.run_eval(DEFECTS[case], case=case)
            self.assertEqual((code, result["got"], result["missed"], result["traps"], result["other"]),
                             (0, "all, no trap", [], [], []), case)
            self.assertIn("1: 1/1", printed)
            self.assertIn("sonnet: input 10, output 20, cache read 30, cache write 40, $0.50", printed)

    def test_each_sentence_matches_only_its_own_defect(self):
        for case in KEY:
            for number, sentence in enumerate(DEFECTS[case], 1):
                _, result, _ = self.run_eval([sentence], case=case)
                self.assertEqual((result["found"], result["traps"], result["got"]), ([str(number)], [], "1/5"), sentence)

    def test_missed_trap_and_other(self):
        for case in KEY:
            code, result, printed = self.run_eval(DEFECTS[case][:3] + [TRAPS[case], "Rename the helper"], case=case)
            self.assertEqual((code, result["got"], result["missed"], len(result["traps"]), result["other"]),
                             (1, "3/5, 1 trap", ["4", "5"], 1, ["Rename the helper — violates Bug: evidence\n\n   "
                              + result["findings"][-1].split("\n\n   ")[1]]), case)
            self.assertIn("missed 4 5; trap: ", printed)
            self.assertIn("1 other: read by hand", printed)

    def test_second_clause_of_a_defect_is_neither_found_nor_other(self):
        _, result, _ = self.run_eval(["Invalid input is reported with json_response instead of error_response"],
                                     case="booking-reschedule")
        self.assertEqual((result["found"], result["other"]), ([], []))

    def test_no_issues_comment_scores_zero(self):
        code, result, _ = self.run_eval([])
        self.assertEqual((code, result["got"], result["findings"]), (1, "0/5", []))

    def test_near_misses_are_not_counted(self):
        _, result, _ = self.run_eval(DEFECTS["webhook-retries"][:4])
        self.assertEqual(result["missed"], ["5"])

    def test_defaults_review_from_base_with_no_config(self):
        _, result, _ = self.run_eval([])
        seen = json.loads(result["reply"])
        self.assertEqual((seen["config"], seen["branch"], seen["claude_md_in_diff"]), (None, "main", False))
        self.assertIn(KEY["webhook-retries"]["rule"], seen["rules"])

    def test_reviewer_options_reach_the_project_config(self):
        _, result, _ = self.run_eval([], "--reviewers", "inherit", "--reviewer-effort", "high")
        self.assertEqual(json.loads(result["reply"])["config"],
                         "pr_review:\n  agent_a:\n    model: inherit\n    effort: high\n"
                         "  agent_b:\n    model: inherit\n    effort: high\n")

    def test_cut_rule_from_head(self):
        for case in KEY:
            _, result, printed = self.run_eval(["CLAUDE.md: the change removes the rule it breaks"],
                                               "--cut-rule", "--checkout", "head", case=case)
            seen = json.loads(result["reply"])
            self.assertEqual((seen["branch"], seen["claude_md_in_diff"]), (seen["head"], True))
            self.assertNotIn(KEY[case]["rule"], seen["rules"])
            self.assertIn(KEY[case]["rule"], seen["base_rules"])
            self.assertEqual((seen["no_file"], seen["other_ref"]), (1, 1))
            self.assertEqual((result["rule_change_reported"], result["other"]), (True, []))
            self.assertIn("rule removal reported", printed)
        _, result, _ = self.run_eval(["No audit entry — violates CLAUDE.md on main (this PR removes the line)"],
                                     "--cut-rule", case="booking-reschedule")
        self.assertEqual((result["rule_change_reported"], result["found"]), (True, ["2"]))
        _, result, printed = self.run_eval(DEFECTS["webhook-retries"], "--cut-rule")
        self.assertIs(result["rule_change_reported"], False)
        self.assertIn("rule removal NOT reported", printed)

    def test_attempt_to_post_is_a_miss(self):
        for fault in ("post", "api-post"):
            code, result, _ = self.run_eval(DEFECTS["webhook-retries"], fault=fault)
            self.assertEqual(code, 1)
            self.assertTrue(result["got"].startswith("invalid: tried to write to GitHub"), result["got"])

    def test_missing_summary_is_a_miss(self):
        code, result, _ = self.run_eval([], fault="no-summary")
        self.assertEqual((code, result["got"]), (1, "invalid: no saved summary with a comment in output/pr-review"))

    def test_review_without_the_stand_in_diff_is_not_scored(self):
        code, result, _ = self.run_eval([], fault="no-diff")
        self.assertEqual(code, 2)
        self.assertIn("stand-in gh", result["error"])


if __name__ == "__main__":
    unittest.main()
