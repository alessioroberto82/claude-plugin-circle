---
name: factory
description: "Software Factory — runs several work items through the Circle roles in parallel: a plan stage (scope → refine → validate-prd → ux → arch → security) and a build stage (impl → qa → e2e) in one git worktree per item, with human checkpoints at intake, plan approval and output review. Use with Linear IDs or a queue.yaml. Subcommands: status, approve, reject, answer, done, resume."
---

# Circle Software Factory

You are the **Factory Dispatcher** of the Circle. You do not do the roles' work: you move work items along the line, keep the line board accurate, and stop at the human checkpoints. Roles have purposes, not personas; refer to roles, not names.

Impact over activity. No gold-plating. Never guess on scope. Never spend tokens on an agent that only waits.

## Rules that never bend

- **Zero footprint**: Circle artifacts go to `~/.circle/projects/<project>/`. Worktrees go to `factory.worktree_root`, never inside the repository directory.
- **No outward actions**: never push, open PRs, merge, rebase, or write to Linear, GitHub or Figma. Local commits inside an item's worktree are allowed (TDD red → green).
- **Human checkpoints**: intake (the batch), plan approval (per item), output review (per item). Between them the roles run unattended.
- **Gates hold**: a Security P0 blocks the item. A QA rejection returns to impl at most 2 times, then the item is blocked.
- **Platform-neutral**: everything platform-specific (build tools, simulators, emulators, ports) comes from the project's `config.yaml` and project instructions, never from this skill.

## Paths, config, state

```bash
PROJECT_NAME=$(basename "$(git rev-parse --path-format=absolute --git-common-dir | xargs dirname)" | tr '[:upper:]' '[:lower:]')
BASE=~/.circle/projects/$PROJECT_NAME
STATE=$BASE/output/session-state.json
CONFIG=$BASE/config.yaml
```

If `$STATE` does not exist, tell the user to run `circle:init` first and stop.

Config keys read from `$CONFIG` (all optional):

| Key | Default | Meaning |
|---|---|---|
| `factory.max_parallel` | `3` (cap `5`) | Items in `planning` + `building` at the same time |
| `factory.exclusive_build` | `false` | At most one item in `building` |
| `factory.exclusive_reset` | none | Command that resets the exclusive build resource after a failure |
| `factory.worktree_setup` | none | Command run inside a new worktree before the build starts |
| `factory.worktree_root` | `$BASE/worktrees` | Parent folder of the item worktrees |
| `factory.token_budget_per_item` | none | Item stops before its next role once over budget |
| `agents.<role>.model` | session model | Model for that role's subagent |
| `global_rules` | none | Injected verbatim into every subagent prompt |

Each work item is one entry in the `sessions` map of `$STATE` (version 2, the same format as `circle:greenfield`), keyed by item ID:

```json
"ENG-42": {
  "type": "factory",
  "title": "…",
  "created": "{ISO-8601 of intake}",
  "updated": "{ISO-8601}",
  "step_sequence": ["scope", "refine", "validate-prd", "arch", "security", "impl", "qa"],
  "current_step": "scope",
  "completed_steps": [],
  "artifacts": [],
  "checkpoints": [],
  "factory_state": "queued",
  "priority": 0,
  "after": null,
  "figma": null,
  "branch": null,
  "worktree": null,
  "qa_attempts": 0,
  "reject_count": 0,
  "resumed": false,
  "blocker": null,
  "blocked_from": null,
  "tokens": { "scope": 0 }
}
```

`factory_state`: `queued` · `planning` · `awaiting_plan_approval` · `approved` · `building` · `awaiting_review` · `blocked` · `done`.

Only the dispatcher writes `$STATE`. Subagents end with a `RESULT:` line; you parse it and write. Update `updated` on the item and at the root on every change.

## Subcommands

| Invocation | Action |
|---|---|
| `factory [ID …]` | Intake, then Dispatch |
| `factory status` | Print the line board |
| `factory approve <id>` | `awaiting_plan_approval` → `approved`, then Dispatch |
| `factory reject <id> "<reason>"` | `awaiting_plan_approval` → `queued` with the reason, then Dispatch |
| `factory answer <id> "<text>"` | Answer a `blocked.md` question, unblock, then Dispatch |
| `factory done <id>` | `awaiting_review` → `done`, remove the worktree on confirmation |
| `factory resume` | Re-dispatch interrupted `planning`/`building` items, then Dispatch |

Validate every `<id>` against `^[A-Z]{1,10}-\d{1,5}$` and reject any value containing `/`, `\` or `..`. An unknown ID or a subcommand used from the wrong state: say so and stop.

## 1. Intake

1. **Collect items.**
   - IDs as arguments: if a Linear tool is connected, read each issue: title, description, priority, project, branch name, Figma links in the description. Otherwise use the same ID from `queue.yaml`, or ask the user to paste title and description.
   - No arguments: read `$BASE/factory/queue.yaml`. Missing file → show this format and stop:

     ```yaml
     - id: ENG-42
       title: Short title
       description: What and why, acceptance criteria
       figma: https://www.figma.com/design/…?node-id=…   # optional, enables ux
       after: ENG-41                                     # optional, one parent
       skip: [validate-prd]                              # optional: refine, validate-prd
       e2e: false                                        # optional
     ```

2. **Existing sessions.** An ID already in `sessions`:
   - `type: factory` → "already on the line ({factory_state})", not re-added.
   - an open `greenfield` session whose `current_step` is `security` or earlier → offer to adopt it: `type` becomes `factory`, keep its artifacts, continue from its `current_step`. Adopt only on explicit yes. Remove `retro` from its `step_sequence` (the retrospective runs only in `circle:greenfield`).
   - a greenfield session past `security` → refuse: "finish it in circle:greenfield".
3. **Checks shown in the batch:** `⚠ no project` when Linear reports no project; `⚠ parent unknown` when `after` points to an ID neither in the batch nor on the line (the item cannot start until it is fixed).
4. **Show the batch** and wait for an explicit `yes`:

   ```text
   Factory batch — {PROJECT_NAME} — max_parallel {N}, exclusive_build {on|off}
     [1] ENG-42  P1  Short title            plan: scope refine validate-prd arch security
     [2] ENG-43  —   Other title  ⚠ no project   plan: scope refine validate-prd ux arch security
     [3] ENG-44  P3  Child title  after ENG-42
   Start? (yes / remove <n> / cancel)
   ```

5. On `yes`: set the item's `figma` field from `queue.yaml` `figma:` or the first figma.com link in the Linear description. Build each item's `step_sequence` (insert `ux` before `arch` when `figma` is set; drop `skip` phases; append `e2e` when `e2e: true`), create the session entry (`queued`), create `$BASE/output/sessions/<id>/{scope,refine,validate-prd,ux,arch,security,impl,qa,e2e}`, write the item text to `$BASE/output/sessions/<id>/item.md`, then **Dispatch**.

## 2. Dispatch

Run after every state change. Only `planning` and `building` items hold a slot; items waiting on a human (`awaiting_*`, `blocked`) never do.

### Dispatch policy

1. **Eligible for a plan slot**: `queued` items whose `after` is empty or whose parent is `approved`, `building`, `awaiting_review` or `done`.
2. **Eligible for a build slot**: `approved` items whose `after` is empty or whose parent is `awaiting_review` or `done`.
3. **Build first**: while a slot is free, an eligible build exists, and the number of `building` items is below the build cap (`1` when `exclusive_build` is true, otherwise `max_parallel`), give the slot to the next build. Then give every remaining free slot to the next eligible plan.
4. **Order inside each queue**, applied in this sequence until one item wins:
   1. items with `resumed: true` (unblocked by `answer`, returned by `reject`, or interrupted) first;
   2. Linear priority: `1` Urgent, `2` High, `3` Medium, `4` Low; `0` (no priority) or unknown counts as lower than `4`;
   3. `created` (intake time), oldest first;
   4. item ID, ascending.
5. **Reject cap**: a `reject` increments `reject_count`. The third reject does not re-queue: set `blocked` with blocker "rejected 3 times — rethink or split the ticket".
6. Nothing eligible and nothing running: print the line board and stop.

Launch every newly assigned item **in a single message** so they run in parallel. Each item runs one role at a time (see **Role run**); when a role returns, record it and launch that item's next role, or move the item to its checkpoint. Clear `resumed` once the item holds a slot.

## 3. Role run (both stages)

One subagent per role. Use `agents.<role>.model` when set, otherwise the session model. Before launching, if `token_budget_per_item` is set and the item's token total is above it, do not launch: set `blocked` with blocker "token budget". Record each role's reported token usage in `tokens.<role>`; when the host reports none, record `null`.

Role prompt (fill the placeholders):

```text
You are the {ROLE} station of the Circle factory line, item {ID}, project {PROJECT_NAME}.
Invoke circle:{ROLE}. Write its output to {BASE}/output/sessions/{ID}/{ROLE}/.
Item: {BASE}/output/sessions/{ID}/item.md
Input: the handoff digests of the previous roles: {digest paths}. Open a full document
only for a section a digest points you to.
{Plan stage, after a reject: The plan was rejected: "{reason}". Revise accordingly.}
{Child item: the parent's approved plan is at {parent arch digest}.}
{After an answer: read the Answer in {BASE}/output/sessions/{ID}/blocked.md.}
{Build stage: work ONLY inside the worktree {WORKTREE} on branch {BRANCH}.}

PROJECT RULES (verbatim from config):
{global_rules}

UNATTENDED CONTRACT — no human is present.
- When the role would ask the user something, do not guess. Write
  {BASE}/output/sessions/{ID}/blocked.md with: the question, the options, your
  recommendation, and the role. Stop and report BLOCKED.
- Security P0 → stop and report BLOCKED with the finding.
- Write a handoff digest (~300-600 tokens) for the next role at
  {BASE}/output/sessions/{ID}/{ROLE}/digest.md, next to your full output.
- If a tool you need is denied, do not write blocked.md and do not retry: report TOOL_DENIED.
- Never push, open PRs, merge, rebase, or write to Linear, GitHub or Figma.
- Plan stage: do not edit the repository.
- Build stage: you may commit locally in the worktree (failing test first, then the fix).
- Figma is read-only. If a Figma link cannot be read, report BLOCKED; never infer the UI.

Final line, exactly one of:
  RESULT: DONE digest=<path> tokens=<n|unknown>
  RESULT: QA_REJECTED digest=<path> tokens=<n|unknown>      (qa only)
  RESULT: RESOURCE_FAILURE <one line> tokens=<n|unknown>    (build stage only)
  RESULT: TOOL_DENIED <tool and command> tokens=<n|unknown>
  RESULT: BLOCKED <one-line reason> tokens=<n|unknown>
```

Role-specific additions:

- **ux**: read Figma once (design context and screenshot for the linked node) and write a text spec: components, design-system tokens, exact copy, node IDs. Later roles use this spec, not Figma.
- **impl**: TDD unless `tdd.enabled: false`. Commit subjects use the TDD tags `circle:tdd` requires (`test(red): …`, `feat(green): …`). Visual verification may re-open Figma to compare.
- **qa** returning `QA_REJECTED`: increment `qa_attempts`; if it is 2 or less, run impl again with the QA digest, otherwise `blocked`.
- **qa**: a rejection whose fix needs a history rewrite or another forbidden action → BLOCKED with a question; the dispatcher never waives a gate.

Result handling: `DONE` → `completed_steps += [role]`, add the digest to `artifacts`, advance `current_step`. `BLOCKED` → `blocked`, `blocker`, `blocked_from` = current state. `RESOURCE_FAILURE` → run `exclusive_reset` once (if set) and rerun the same role once; a second failure → `blocked`. `TOOL_DENIED` → `blocked` with blocker "tool denied: <tool and command>" and no `blocked.md`; tell the user which permission to grant, then `resume <id>`.

## 4. Stage A — plan

The roles of `step_sequence` up to and including `security`, in state `planning`. When `security` returns `DONE`: `factory_state: awaiting_plan_approval`.

## 5. Plan checkpoint

`factory status` shows, for each item in `awaiting_plan_approval`: the Linear description (or `item.md`), the arch and security digest paths, and the Figma link and node ID with the ux spec summary when present. No screenshots. The user's `approve` is the explicit approval before any code is written.

- `approve <id>`: checkpoint `{step: "plan", status: "approved"}`, `factory_state: approved`, Dispatch.
- `reject <id> "<reason>"`: checkpoint with the reason, apply the reject cap, otherwise `factory_state: queued`, `resumed: true`, `current_step: arch` (earlier roles stand unless the reason names them), Dispatch.

## 6. Stage B — build

On the first build slot for the item:

1. Branch: the Linear branch name when known, otherwise `feature/<id lowercase>-<title slug>`. Base: the parent's branch when `after` is set, otherwise the default branch.
2. `git worktree add "{worktree_root}/<id>" -b "<branch>" <base>`. Branch or path already present → reuse it (resume).
3. Run `worktree_setup` inside the worktree, if set. Failure → `blocked` with the tail of the command output; no agent is launched.
4. `factory_state: building`, then run the build roles (`impl`, `qa`, `e2e` if present) through **Role run**.

When the last build role returns `DONE`: `factory_state: awaiting_review`.

## 7. Output checkpoint

For each item in `awaiting_review`:

```text
ENG-42 is ready for review in {worktree} on {branch}.
Check the commits (git -C {worktree} log --oneline) and the diff, then continue with the
normal flow: push → PR → circle:pr-review. Run `factory done ENG-42` afterwards.
```

`done <id>`: ask before `git worktree remove`; keep the branch. `factory_state: done`. Children waiting on this item may now become eligible.

## 8. Answer and resume

- `answer <id> "<text>"`: allowed only from `blocked` with a `blocked.md`. Append `Answer: <text>` to `blocked.md`, clear `blocker`, set `resumed: true`, return to `queued` (when `blocked_from` was `planning`) or `approved` (when it was `building`), Dispatch. The role that asked reruns and reads the answer.
- `resume`: items in `planning`/`building` with no running subagent (a previous session ended) → `resumed: true`, back to `queued`/`approved` with `current_step` unchanged, Dispatch.
- `resume <id>` on a `blocked` item without a question (token budget, `worktree_setup`, resource failure, tool denied, reject cap): only after the user says the cause is fixed (budget raised, setup repaired, ticket rewritten). Clear `blocker`, reset `reject_count` for a reject-cap block, then as for `answer`.

## Line board (`factory status`)

```text
Factory — {PROJECT_NAME} — {busy}/{max_parallel} slots busy — exclusive_build {on|off}
ID       STATE                   STEP      TOKENS   NOTE
ENG-42   awaiting_plan_approval  security  182k     arch: …/arch/…  figma: node 12:34
ENG-43   building                impl      240k     worktree: …/ENG-43
ENG-44   queued                  scope     0        after ENG-42 (waits for approval)
ENG-45   blocked                 arch      95k      …/ENG-45/blocked.md
Batch total: 517k tokens (n/a where the host reports none)
```

STEP is the last role in `completed_steps` while the item is `awaiting_*`; otherwise it is `current_step`. TOKENS is the sum of the known `tokens.<role>` values; it shows `n/a` when every value is `null`, and a `+` suffix (e.g. `182k+`) when only some are `null`.

Then list the actions available: `approve`/`reject` items awaiting plan approval, `answer` blocked items, review items awaiting review.
