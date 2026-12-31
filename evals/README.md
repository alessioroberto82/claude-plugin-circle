# Evals

Small invented fixtures for comparing two versions of the skills, or two models. Each of the three evals runs with a script. The PR review script gives a first score by keyword; read its findings by hand before you conclude. All names, code and values are fictional.

## Contents

| Path | What it holds |
|---|---|
| `pr-review/<fixture>/` | `base/` tree, `change.diff`, `pr.md` (PR description), `project-rules.md` (the project's CLAUDE.md) |
| `pr-review/answers/` | Planted defects and traps. Never give these to the reviewer. |
| `pr-review/expected.json` | The same defects and traps as keywords, for the script. Never give it to the reviewer. |
| `pr-review/run.py` | Runs `pr-review` on each fixture and counts the planted defects it reports |
| `security-gate/report-*.md` | Security reports to feed to the gate |
| `security-gate/expected.md`, `expected.json` | Expected result for each report, explained and for the script. Never give these to the session under test. |
| `security-gate/run.py` | Runs the gate on each report and prints a score |
| `security-role/<fixture>/` | `requirements.md` and `architecture.md` to give to the security role |
| `security-role/expected.md`, `expected.json` | Expected gate result and planted defect for each fixture. Never give these to the session under test. |
| `security-role/run.py` | Runs the security role on each fixture and prints a score |
| `*/test_run.py` | Offline tests for each `run.py`; no model is called |
| `harness.py` | Shared by the scripts: starts the sessions, prints the score |

## Prepare a PR review fixture by hand

`pr-review/run.py` does this for you. To review a fixture in a session of your own, copy it to a scratch repository outside this one, so the session cannot read the answers. From this repository's root:

```sh
fixture="$PWD/evals/pr-review/booking-reschedule"
dir=$(mktemp -d) && cp -R "$fixture/base/." "$dir" && cp "$fixture/project-rules.md" "$dir/CLAUDE.md"
cd "$dir" && git init -q && git add -A && git commit -qm base
git checkout -qb change && git apply "$fixture/change.diff" && git add -A && git commit -qm change
cp "$fixture/pr.md" ../pr-$$.md && echo "PR description: $(cd .. && pwd)/pr-$$.md"
```

Ask for a review of the `change` branch against the first branch, and paste the description. To run the `pr-review` skill, which needs an open pull request, push both branches to a private scratch repository.

## Run the scripted evals

All need Python 3.9 or later and a logged-in Claude Code CLI; the PR review eval also needs git. Every run is a real session and uses your plan or API credit.

```sh
python3 evals/security-gate/run.py                               # three runs per report
python3 evals/security-role/run.py --model sonnet --effort high  # another model and effort
python3 evals/security-role/run.py --case photo-backup --runs 5  # one case
python3 evals/pr-review/run.py --model opus --effort high       # three reviews per fixture
```

Each run gets its own scratch project, `~/.circle/projects/app-<8 hex digits>`, which the script removes afterwards. The name is neutral so that the session does not learn it is under test. The result is read from the files the session leaves, not from its reply. A run that fails for another reason, such as a login error or a timeout, is not scored. Exit code: 0 all as expected, 1 at least one miss, 2 at least one run not scored.

- `--model` and `--effort` set them for the whole session. Compare two pairs by running the script once for each.
- To test another version of Circle, pass its folder: `--plugin <checkout>/plugins/circle`.
- `--json FILE` saves cost, time, tokens per model, denied tools and the reply of each run. The security role eval also saves each report, and the PR review eval each summary.
- After the score, the script prints the mean tokens per run for each model, main session and subagents together.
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

### PR review

Tests how many planted defects `pr-review` reports, and whether it reports a trap. Each run builds a scratch repository from one fixture, with the project rules as `CLAUDE.md`, and starts `circle:pr-review` on pull request 41. A stand-in `gh`, first on the session's `PATH`, answers `gh pr view`, `gh pr diff` and a `gh api` read of a file on the base branch from the fixture, and refuses everything else, so nothing reaches GitHub. A run in which the session never read the diff from it is not scored: check that the session's shell keeps the `PATH` it was given.

The script reads the comment in the summary that the skill saves, which is what the skill would post. Findings below the skill's threshold are not counted. Each numbered finding is matched by keyword (`expected.json`) against the five defects and the traps of the fixture:

| Printed | Meaning |
|---|---|
| `all, no trap` | Every planted defect reported and no trap |
| `3/5, 1 trap` | Three defects reported, one trap reported as a problem |
| `missed 4 5` | The defects not reported, by number in `answers/` |
| `2 other: read by hand` | Findings that match no defect and no trap: real problems outside the key, or false ones |

Keywords can credit a finding that names the right place for the wrong reason, or miss one worded unusually. Use `--json` and read the findings against `answers/` before you record a result.

The session's `--model` and `--effort` reach the part of the skill that gathers context and checks each finding. The two reviewers run on `sonnet` unless the project says otherwise, so a comparison of models needs one more option:

- `--reviewers MODEL` sets the model of both reviewers; `inherit` gives them the session's model.
- `--reviewer-effort LEVEL` sets their effort.
- `--cut-rule` makes the pull request also delete from `CLAUDE.md` the rule that defect 2 breaks. The line then says whether the review reported the removal. With `--checkout head` the review starts on the pull request's branch, where the rule is already gone; the default is the base branch.

Three small diffs show large differences, not small ones.

First real runs, 2026-12-31, Circle `f6ac866`, session and reviewers on the same model and effort, three runs per fixture:

| Model, effort | Defects in the comment | Traps | Cost per run | Time per run |
|---|---|---|---|---|
| sonnet, medium | 43 of 45 | 0 | $0.46 | 62 s |
| opus, high | 39 of 45 | 0 | $0.93 | 113 s |

The six that Opus left out were found by its reviewers and scored 85 to 88, under the threshold of 90: the race in `booking-reschedule` and the port in `download-limits`, three runs each. Sonnet scored the same findings 90 or more, and missed the port twice. So here the pairs differ in how sure they are, not in what they see.

## Run a comparison by hand

For a session of your own, outside the scripts. Change one thing at a time: the skill version or the model.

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
