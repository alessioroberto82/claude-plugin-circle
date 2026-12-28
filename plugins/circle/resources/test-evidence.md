# Test Evidence

How `circle:qa` turns a verification into a package a person can paste or attach to a PR, a Linear or a Jira issue. It applies when the change is code. The project's own instructions in `config.yaml` (`global_rules`, `extra_instructions`) win over this file.

Text evidence is always produced, from results qa already has: never run a suite again for it. Visual checks are recommended, not required, because they cost tokens.

## Scenarios

One row per acceptance criterion, with its ID from the requirements, or `S1`, `S2`… when it has none. `circle:e2e` uses the same IDs. Each scenario has steps, an expected result, a kind of proof and an outcome:

- **Test**: the automated test that covers it, with the command and the result of the run qa already did.
- **Manual**: no test covers it, but one local command (a request to the local server, a CLI call) shows it. Run it on test data and record the command and what came back.
- **Visual**: a screenshot, only when visual checks are on for this run. It adds to a test; it does not replace one.

The outcome is `Passed`, `Failed` or `Not run: <reason>`. What cannot be tried here (real device, credentials, missing service) is `Not run`, never `Passed`.

## Visual checks

They concern only a change that touches the interface: something the user sees on a screen. `test_evidence.visual` in `config.yaml` decides (`true` reads as `on`, `false` as `off`):

| Value | Behavior |
|---|---|
| `suggest` (default, also when missing or invalid) | Do them only on a yes |
| `on` | Do them, without asking |
| `off` | Do not do them or propose them |

With `suggest`, use the answer the caller passes. If the caller passes none, ask once, before the tests start, and list the changed screens:

> "This change touches these screens: {list}. Run visual checks on them? They are recommended but cost extra tokens. (yes / no)"

Anything but a yes, or nobody there to answer, is a no. When the interface changed and the checks were not done, the report says `Visual check recommended, not done`, or `Visual check off in the project config` with `off`. A check that was not done never changes the verdict.

When they run:

1. Capture with the command or tool that `config.yaml` or an installed platform skill gives. If there is none, or the app does not start, mark the visual scenarios `Not run: <reason>` and go on.
2. Run the app on the code under test, with test accounts and test data only.
3. Capture only changed screens, one image per scenario, at most `test_evidence.max_captures` images in the package (default 5). List the scenarios left out. Take a "before" image only when the user asks.
4. Reduce each image and look at it once.
5. When the design spec comes with images, put the capture and the design image of the same screen side by side in the report and list the differences. Without design images, compare with the spec's text and say so.

## Package

Write it to `$BASE/output/evidence/<id>/`. `<id>` is the session ID in an orchestrated session, so that a second run on the same ticket keeps its own package; otherwise the ticket ID, otherwise the branch name with every character outside `A-Z a-z 0-9 . _ -` replaced by `-`; it is never empty, `.` or `..`.

`report.md`:

```markdown
# Test evidence: {ticket or feature}

**Commit**: {hash}
**Uncommitted**: {changed files; leave the line out when there are none}
**Environment**: {device or browser and OS, or runtime; test data}
**Visual check**: {done / recommended, not done / off in the project config / not applicable}

| ID | Steps | Expected | Outcome | Proof | Commit |
|---|---|---|---|---|---|
| S1 | {steps} | {result} | Passed | `{test}` or {image} | {hash} |

## Commands
{each command and its result}

## Design comparison
{capture and design image side by side, differences; only when done}
```

On REJECT, delete the `pr.md` and `comment.md` an earlier run left in the package, so that nobody pastes them. Otherwise also write the texts to paste: `pr.md` for a pull request and `comment.md` for an issue tracker. Both hold a `### How it was tested` heading, one line with commit, environment and test data, and a table of scenario, expected, outcome and proof, `Not run` rows included. `comment.md` stands on its own for a reader who has not seen the code.

Name images `{NN}-{scenario ID}-{what it shows}`, next to the texts.

Before saving, check texts, logs, commands and images for tokens, passwords, emails and personal data. Mask them in text. Take the image again with clean data, or leave it out and say why.

## When the code changes afterwards

The package is stale when a code file differs from what was tested: it changed since `**Commit**` (`git diff --name-only <hash>` plus untracked files) and is not listed under `**Uncommitted**`, or it is listed there and was modified after `report.md` was written, or has been deleted since. List a file that was already deleted when tested as `{path} (deleted)`. It is also stale when that commit no longer exists. Files that building or testing generates (caches, build output) do not count, and are never committed.

A stale package is not shared: qa repeats the scenarios the change affects, replaces their rows and images, and updates `**Commit**`. Rows not repeated keep their own commit.

When the files under `**Uncommitted**` are committed and the package is not stale, put the new commit in its texts and remove the line. Nothing needs repeating.

## Sharing

Publish only after an explicit yes to a message that names each destination and shows the exact text and images. One yes may cover several named destinations. Check first that the package is not stale and holds no private data.

- **GitHub PR**: `gh pr comment` or `gh pr edit`. Attach images only when the command's `--help` lists an option for it.
- **Linear, Jira**: the connected integration: upload the images, then post `comment.md`.
- **Images cannot be uploaded, or no integration**: say so before asking. Offer the text without image references, plus the folder path so the user can drag the images in.
