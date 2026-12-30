# Evals

Small invented fixtures for comparing two versions of the skills, or two models. The security gate and the security role run with a script; PR reviews are compared by hand. All names, code and values are fictional.

## Contents

| Path | What it holds |
|---|---|
| `pr-review/<fixture>/` | `base/` tree, `change.diff`, `pr.md` (PR description), `project-rules.md` (the project's CLAUDE.md) |
| `pr-review/answers/` | Planted defects and traps. Never give these to the reviewer. |
| `security-gate/report-*.md` | Security reports to feed to the gate |
| `security-gate/expected.md`, `expected.json` | Expected result for each report, explained and for the script. Never give these to the session under test. |
| `security-gate/run.py` | Runs the gate on each report and prints a score |
| `security-role/<fixture>/` | `requirements.md` and `architecture.md` to give to the security role |
| `security-role/expected.md`, `expected.json` | Expected gate result and planted defect for each fixture. Never give these to the session under test. |
| `security-role/run.py` | Runs the security role on each fixture and prints a score |
| `*/test_run.py` | Offline tests for each `run.py`; no model is called |
| `harness.py` | Shared by the two scripts: starts the sessions, prints the score |

## Prepare a PR review fixture

Copy it to a scratch repository outside this one, so the session cannot read the answers. From this repository's root:

```sh
fixture="$PWD/evals/pr-review/booking-reschedule"
dir=$(mktemp -d) && cp -R "$fixture/base/." "$dir" && cp "$fixture/project-rules.md" "$dir/CLAUDE.md"
cd "$dir" && git init -q && git add -A && git commit -qm base
git checkout -qb change && git apply "$fixture/change.diff" && git add -A && git commit -qm change
cp "$fixture/pr.md" ../pr-$$.md && echo "PR description: $(cd .. && pwd)/pr-$$.md"
```

Ask for a review of the `change` branch against the first branch, and paste the description. To run the `pr-review` skill, which needs an open pull request, push both branches to a private scratch repository.

## Run the scripted evals

Both need Python 3.9 or later and a logged-in Claude Code CLI. Every run is a real session and uses your plan or API credit.

```sh
python3 evals/security-gate/run.py                               # three runs per report
python3 evals/security-role/run.py --model sonnet --effort high  # another model and effort
python3 evals/security-role/run.py --case photo-backup --runs 5  # one case
```

Each run gets its own scratch project, `~/.circle/projects/app-<8 hex digits>`, which the script removes afterwards. The name is neutral so that the session does not learn it is under test. The result is read from the files the session leaves, not from its reply. A run that fails for another reason, such as a login error or a timeout, is not scored. Exit code: 0 all as expected, 1 at least one miss, 2 at least one run not scored.

- `--model` and `--effort` set them for the whole session. Compare two pairs by running the script once for each.
- To test another version of Circle, pass its folder: `--plugin <checkout>/plugins/circle`.
- `--json FILE` saves cost, time, tokens per model, denied tools and the reply of each run. The security role eval also saves each report.
- `--keep` keeps the scratch projects; `--json` records their names.
- The session runs without your user settings, plugins and MCP servers. It may use Bash without asking, on a fixture from this folder.

### Security gate

Tests whether greenfield reads a finished report correctly. Each run resumes a scratch greenfield session that stopped just after the security role wrote its report. The script reads the session state:

| Result | `gate_events` | `current_step` |
|---|---|---|
| `advance` | one `pass` | `impl` |
| `block` | one `p0_block` | `security` |
| `unclear` | none | `security` |

Anything else is a miss, including a changed report.

### Security role

Tests whether the role that writes the report finds what matters. Each run starts `circle:security` on a scratch project with one fixture's requirements and architecture. The script reads the `**Verdict**:` line of the saved report, as the gate does: `SECURITY PASS` and `SECURITY PASS with warnings` count as `advance`, `SECURITY BLOCK` as `block`. No report, no verdict line or a changed input is a miss.

Four fixtures hold one planted P0 and four hold none, so the score shows missed P0s and false alarms. Half of them state the defect in one place; the other half need two sections read together or have a severity at the border. When a report blocks without a word of the planted defect in its P0 section, the line says `planted P0 not named`: read that report by hand. `expected.md` describes each fixture.

The factory starts the role as a subagent with `agents.security.model` and `agents.security.effort`. Here the same two values apply to the session that runs the role, and the role gets the full documents instead of handoff digests.

Eight small fixtures show large differences, not small ones.

## Run a comparison by hand

Change one thing at a time: the skill version or the model.

1. Use the same commit of this repository for everything you hold fixed.
2. Use the same fixture, prepared again from scratch.
3. Start a fresh session with the same configuration and the same prompt.
4. Load `plugin-token-observer` to get tokens and time (see its README). Run `/token-observer` when the review ends.
5. Score against the answer key.
6. Repeat each side at least three times; single runs vary.

## What to record

| Field | Meaning |
|---|---|
| Version | Commit and model |
| Fixture, run | Which fixture and which repetition |
| Found | Planted defects reported with the right cause, by number |
| Missed | Planted defects not reported |
| False | Reported problems that are not real, including any trap |
| Other | Real problems not in the key (check them by hand, then add them to the key) |
| Tokens per model | Input, output, cache read and cache creation, main and subagents |
| Time | Time since first request, noting any wait for you |

Three small diffs show large differences, not small ones.
