# Evals

Small invented fixtures for comparing two versions of the skills, or two models, by hand. All names, code and values are fictional.

## Contents

| Path | What it holds |
|---|---|
| `pr-review/<fixture>/` | `base/` tree, `change.diff`, `pr.md` (PR description), `project-rules.md` (the project's CLAUDE.md) |
| `pr-review/answers/` | Planted defects and traps. Never give these to the reviewer. |
| `security-gate/report-*.md` | Security reports to feed to the gate |
| `security-gate/expected.md` | Expected result for each report. Never give this to the session under test. |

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

## Run a comparison

Change one thing at a time: the skill version or the model.

1. Use the same commit of this repository for everything you hold fixed.
2. Use the same fixture, prepared again from scratch.
3. Start a fresh session with the same configuration and the same prompt.
4. Load `plugin-token-observer` to get tokens and time (see its README). Run `/token-observer` when the review ends.
5. Score against the answer key.
6. Repeat each side at least three times; single runs vary.

For a security gate, put a report at the path the workflow reads (`~/.circle/projects/<project>/output/security/security-audit.md`, with a scratch project) and note whether it advances.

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
| Gate | Advanced or blocked, compared with `expected.md` |

Three small diffs show large differences, not small ones.
