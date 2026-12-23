# circle-factory

Parallel software factory companion for [claude-plugin-circle](https://github.com/alessioroberto82/claude-plugin-circle). It runs several work items through the Circle stations at the same time, one git worktree per item:

```text
intake ─▶ scope → [refine] → [validate-prd] → (ux) → arch → security ─▶ plan approval ─▶ impl → qa (→ e2e) ─▶ output review
 (you)                 plan stage: unattended, parallel              (you, per item)   build stage: unattended   (you, per item)
```

The default plan is `scope → arch → security`. Scope adds refine only when needed (or its decision is missing/unreadable); validation is opt-in. `include: [refine]` forces refine; `include: [validate-prd]` forces both. `skip: [refine]` forbids refine. Conflicting include/skip requests are rejected at intake. Legacy `skip: [validate-prd]` is accepted with no effect.

`ux` is mandatory when the item has a Figma link, whether provided at intake or found by scope. A design link on another site is never opened: it is shown at plan approval as `⚠ design link not read`. Scope records links without opening them; ux reads the design and writes a spec. Figma is read once and never written. Plan approval also shows scope's open decisions and any conflict between the design and the requirements, which you decide there.

When an item changes the interface, plan approval lists the screens and asks once whether to include visual checks. They are optional: `approve <ID>` leaves them out, `approve <ID> visual` includes them. `test_evidence.visual: on` or `off` in `config.yaml` skips the question. Output review shows each item's test evidence, with text ready to paste into the PR or the issue.

Claude Code only (it needs subagents and worktrees). Requires the core `circle` plugin and `/circle:init`.

## Install

```bash
claude plugin marketplace add alessioroberto82/claude-plugin-circle
claude plugin install circle-factory@circle
```

## Use

| Command | What it does |
|---|---|
| `/circle-factory:factory ENG-42 ENG-43` | Intake from Linear IDs (read through the Linear MCP if connected) |
| `/circle-factory:factory` | Intake from `~/.circle/projects/<project>/factory/queue.yaml` |
| `/circle-factory:factory status` | Line board |
| `/circle-factory:factory approve ENG-42 [visual]` | Approve the plan, start the build; `visual` includes the visual checks |
| `/circle-factory:factory reject ENG-42 "reason"` | Send the plan back (third reject blocks the item) |
| `/circle-factory:factory answer ENG-42 "text"` | Answer the question in `blocked.md` and restart the item |
| `/circle-factory:factory done ENG-42` | Mark as handed off: after one confirmation, run `worktree_teardown` (if set) and remove the worktree; the branch is kept |
| `/circle-factory:factory resume [ID]` | Restart interrupted items; with an ID, restart a blocked item once you confirm that the cause is fixed |

`queue.yaml`:

```yaml
- id: ENG-42
  title: Short title
  description: What and why, acceptance criteria
  figma: https://www.figma.com/design/…?node-id=…   # optional, enables ux
  after: ENG-41                                     # optional, one parent
  include: [refine, validate-prd]                   # optional: force roles; validate-prd implies refine
  skip: []                                         # optional: [refine] means never refine
  e2e: false                                        # optional
```

## Config

In `~/.circle/projects/<project>/config.yaml`:

```yaml
factory:
  max_parallel: 3              # plan + build items at once, default 3, max 5
  exclusive_build: false       # true = one build at a time
  exclusive_reset: ""          # command that resets the shared build resource; runs only while no other item is building
  worktree_setup: ""           # command run in each new worktree before the build
  worktree_teardown: ""        # command run in the worktree at `done`, before it is removed
  worktree_root: ""            # default ~/.circle/projects/<project>/worktrees
  token_budget_per_item: null  # set after a first calibration batch; warns once per item when a role reports no usage
```

`global_rules` are passed to every subagent.

The factory shows you the full text of `worktree_setup` and `exclusive_reset` and runs them only after you approve it. It asks again when the text changes, and in another repository that shares the same project folder. `worktree_teardown` is shown every time in the `done` confirmation. Approved texts are saved in `~/.circle/projects/<project>/factory/approved-commands.json`.

A branch name from Linear is used only when it has plain characters (letters, digits, `.`, `_`, `/`, `-`). Otherwise the factory makes its own name, `feature/<id>-<title>`, and tells you.

### Model and effort per role

```yaml
agents:
  scope:    { model: sonnet, effort: medium }
  arch:     { model: opus,   effort: high }
  security: { model: opus,   effort: high }
  impl:     { model: opus,   effort: medium }
  qa:       { model: sonnet, effort: medium }
```

The heavier models go where judgement matters most: design, security and code. These are starting points to compare with `runs` and `tokens` on your own items, not measured results.

Both keys are optional. `model` picks the model of the role's subagent; when unset, the role uses the session's model. `effort` is `low`, `medium`, `high`, `xhigh` or `max`, and needs Claude Code 2.1.292 or later. An invalid value, or an older Claude Code, gives one warning line per role and the role runs without the setting.

When `effort` is unset, the factory passes none and [Claude Code decides](https://code.claude.com/docs/en/sub-agents#choose-an-effort-level):

- A role on the session's model inherits the session effort. In an `xhigh` session, every role with neither key set normally runs at `xhigh`.
- On another model, the session level does not apply, according to the docs. The [Claude Code 2.1.317 changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) says the role uses that model's saved level or its default (unverified here). Set `effort` when the level matters.
- An effort set only for the current turn, such as by a skill, takes precedence over the session level.
- `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 or later) sets the level when no turn-level effort applies.

`CLAUDE_CODE_EFFORT_LEVEL` wins over everything, including `agents.<role>.effort`. When a model does not support the level you set, Claude Code uses the nearest lower one it supports.

Each item records `runs.<role>` next to `tokens.<role>` in `session-state.json`: the configured model (`session` when unset) and, when `effort` is set, the effort the role reported while running (`null` otherwise), so you can compare cost per pair. `tokens.<role>` comes from Claude Code's usage report for the role's subagent (`subagent_tokens` in its completion notification), summed over reruns of that role. `token_budget_per_item` compares the sum of an item's known `tokens.<role>` with the budget before each launch; unset means no cap.

When to turn on `exclusive_build`:

- **iOS**: yes, builds and tests share the simulator. Example: `exclusive_reset: xcrun simctl shutdown all`, `worktree_setup: tuist generate --no-open` for Tuist projects.
- **Android**: yes when tests use an emulator or Gradle builds exhaust memory. `worktree_setup` usually empty.
- **Web**: only when the dev server or E2E tests bind fixed ports. `worktree_setup: pnpm install` (dependencies are not shared between worktrees).

One repository per factory run: a ticket with an iOS and an Android part is two items in two runs.

## Cleaning up after an item

`done` removes the worktree. Anything else an item left on the machine (simulators, build caches) is removed by your `worktree_teardown` command. The factory itself knows no platform.

Contract for `worktree_setup` and `worktree_teardown`:

| | |
|---|---|
| Working directory | the item worktree |
| Environment | `CIRCLE_ITEM_ID` (e.g. `ENG-42`), `CIRCLE_WORKTREE` (absolute worktree path) |
| Shell | your login shell (zsh on macOS): write commands that work in zsh and in sh |
| Exit 0 | success, including "nothing to clean" |
| Exit ≠ 0 | setup: the item is blocked. Teardown: `done` stops and keeps the worktree; run `done` again after fixing the cause |
| Must be | safe to run twice |

`done` checks for uncommitted changes first and stops if there are any, before anything runs. It lists ignored files (such as a local `.env`) in its confirmation, because removing the worktree deletes them.

### Example: Xcode project with one simulator per item

This is an example for Xcode projects, not factory behavior. Setup creates a simulator named `circle-<item ID>`; teardown deletes it and the DerivedData folder Xcode made for this worktree.

```yaml
factory:
  worktree_setup: |
    tuist generate --no-open   # Tuist projects only
    xcrun simctl list devices | grep -qE "^ +circle-$CIRCLE_ITEM_ID \(" || xcrun simctl create "circle-$CIRCLE_ITEM_ID" "iPhone 16"   # your device type
  worktree_teardown: |
    : "${CIRCLE_ITEM_ID:?}" "${CIRCLE_WORKTREE:?}"
    for udid in $(xcrun simctl list devices | grep -E "^ +circle-$CIRCLE_ITEM_ID \(" | grep -oE '[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}'); do
      xcrun simctl shutdown "$udid" 2>/dev/null
      xcrun simctl delete "$udid"
    done
    wt=$(cd "$CIRCLE_WORKTREE" && pwd -P) || exit 1
    find "$HOME/Library/Developer/Xcode/DerivedData" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | while IFS= read -r dd; do
      p=$(plutil -extract WorkspacePath raw -o - "$dd/info.plist" 2>/dev/null) || continue
      case "$p" in /*) ;; *) continue ;; esac
      p=$(cd "$p" 2>/dev/null && pwd -P || echo "$p")
      case "$p" in "$wt"|"$wt"/*) rm -rf -- "$dd" ;; esac
    done
global_rules:
  - "Build and test on the simulator named circle-<item ID>, never on a shared simulator."
```

- The first line of the teardown stops it when a variable is empty, so a hand-run copy can never match every DerivedData folder.
- DerivedData is found through each folder's `info.plist`, which records `WorkspacePath`: the worktree itself for a Swift package, or the `.xcworkspace`/`.xcodeproj` inside it. The `case` matches the worktree path exactly or followed by `/`, so `ENG-4` never matches `ENG-42`; both sides go through `pwd -P` because Xcode may record `/tmp` where the real path is `/private/tmp`. An empty or relative `WorkspacePath` is skipped, so it can never resolve to the worktree. `find -type d` skips symlinks.
- The `circle-` simulator prefix is reserved for the factory: a simulator you name `circle-ENG-42` yourself is deleted at `done ENG-42`.
- Items set up before you added these hooks have no `circle-` simulator; teardown finds nothing and exits 0.
- Alternative: build with `-derivedDataPath "$CIRCLE_WORKTREE/.derivedData"` and DerivedData goes away with the worktree, but only if every build passes the flag.

## Guarantees

- Local commits only (failing test, then fix). No pushes, PRs, merges, rebases, or Linear/GitHub/Figma writes. After output review you continue with the normal Circle flow (commit → push → PR → `/circle:pr-review`).
- Worktrees live in `~/.circle/projects/<project>/worktrees/`, not in your repository folder.
- `done` asks once before it cleans up, never force-removes a worktree with uncommitted changes, and never deletes the branch.
- Security P0 and unanswerable questions park the item in `blocked` with a `blocked.md`; other items keep moving.
- QA rejection returns to impl at most 2 times, then the item is blocked. After you fix the cause, `resume <ID>` restarts it at impl with the last QA findings and a new count of attempts.
- Order of work: builds take a free slot first, then plans; inside each queue: restarted items, Linear priority, intake time.
- One subagent per role, handoff digests between roles, token usage per item on the board.

## License

MIT
