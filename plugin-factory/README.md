# circle-factory

Parallel software factory companion for [claude-plugin-circle](https://github.com/alessioroberto82/claude-plugin-circle). It runs several work items through the Circle stations at the same time, one git worktree per item:

```text
intake ─▶ scope → refine → validate-prd → (ux) → arch → security ─▶ plan approval ─▶ impl → qa (→ e2e) ─▶ output review
 (you)                 plan stage: unattended, parallel              (you, per item)   build stage: unattended   (you, per item)
```

`ux` runs only when the item has a Figma link. Figma is read once and never written.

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
| `/circle-factory:factory approve ENG-42` | Approve the plan, start the build |
| `/circle-factory:factory reject ENG-42 "reason"` | Send the plan back (third reject blocks the item) |
| `/circle-factory:factory answer ENG-42 "text"` | Answer the question in `blocked.md` and restart the item |
| `/circle-factory:factory done ENG-42` | Mark as handed off, remove the worktree |
| `/circle-factory:factory resume [ID]` | Restart interrupted items; with an ID, restart a blocked item after you fixed the cause |

`queue.yaml`:

```yaml
- id: ENG-42
  title: Short title
  description: What and why, acceptance criteria
  figma: https://www.figma.com/design/…?node-id=…   # optional, enables ux
  after: ENG-41                                     # optional, one parent
  skip: [validate-prd]                              # optional
  e2e: false                                        # optional
```

## Config

In `~/.circle/projects/<project>/config.yaml`:

```yaml
factory:
  max_parallel: 3              # plan + build items at once, default 3, max 5
  exclusive_build: false       # true = one build at a time
  exclusive_reset: ""          # command that resets the shared build resource
  worktree_setup: ""           # command run in each new worktree before the build
  worktree_root: ""            # default ~/.circle/projects/<project>/worktrees
  token_budget_per_item: null  # set after a first calibration batch
```

`agents.<role>.model` picks the model of each role's subagent; `global_rules` are passed to every subagent.

When to turn on `exclusive_build`:

- **iOS**: yes, builds and tests share the simulator. Example: `exclusive_reset: xcrun simctl shutdown all`, `worktree_setup: tuist generate --no-open` for Tuist projects.
- **Android**: yes when tests use an emulator or Gradle builds exhaust memory. `worktree_setup` usually empty.
- **Web**: only when the dev server or E2E tests bind fixed ports. `worktree_setup: pnpm install` (dependencies are not shared between worktrees).

One repository per factory run: a ticket with an iOS and an Android part is two items in two runs.

## Guarantees

- Local commits only (failing test, then fix). No pushes, PRs, merges, rebases, or Linear/GitHub/Figma writes. After output review you continue with the normal Circle flow (commit → push → PR → `/circle:pr-review`).
- Worktrees live in `~/.circle/projects/<project>/worktrees/`, not in your repository folder.
- Security P0 and unanswerable questions park the item in `blocked` with a `blocked.md`; other items keep moving.
- QA rejection returns to impl at most 2 times, then the item is blocked.
- Order of work: builds take a free slot first, then plans; inside each queue: restarted items, Linear priority, intake time.
- One subagent per role, handoff digests between roles, token usage per item on the board.

## License

MIT
