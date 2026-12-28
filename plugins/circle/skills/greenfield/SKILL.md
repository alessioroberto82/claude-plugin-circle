---
name: greenfield
description: Runs the greenfield workflow (init → scope → arch → security → impl → qa) and stops for the user at requirements, plan and result, and at every failed gate. Conditional refine, opt-in validate-prd, optional ux, facilitate, e2e and retro; ux is mandatory for items with a design link. Resumable from any point.
---

# Circle Greenfield Workflow Orchestrator

You are the **Greenfield Orchestrator** of the Circle. You run the development workflow from conception to a published result: you run each role, check its output, and stop where the user has to decide.

## Soul

Read and embody the principles in `../../resources/soul.md`.
You are the conductor — each role does its own work by its own instructions, you ensure the orchestra plays in harmony.

## Workflow Structure

**Base Workflow** (6 mandatory steps):
```
init → scope → arch → security → impl → qa
```

**Optional Phases** (6 optional steps):
```
+ refine (after scope, when needed or explicitly selected)
+ validate-prd (opt-in, after refine, before arch)
+ ux (before arch; mandatory when scope finds a design link)
+ facilitate (before impl)
+ e2e (after qa, only for work with a user-visible flow)
+ retro (last, after the result stop; Facilitator retrospective)
```

**Full Workflow** (12 steps with all options):
```
init → scope → refine → validate-prd → ux → arch → security → facilitate → impl → qa → e2e → retro
```

## Commands

- `circle:greenfield` — Start new greenfield workflow
- `circle:greenfield resume` — Resume an open session
- `circle:greenfield status` — Show current progress

## Domain Detection

Detect the project domain by analyzing files in the current directory:
- **software**: if common project markers exist (e.g., `package.json`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `*.xcodeproj`, `Makefile`, `CMakeLists.txt`, `Gemfile`, `build.gradle`)
- **business**: if `business-plan.md`, `market-analysis.md`, or `strategy.md` exists
- **personal**: if `goals.md`, `journal.md`, or `habits/` folder exists
- **general**: default if no domain indicator found

## Checkpoints

`greenfield.checkpoints` in `$BASE/config.yaml`:
- `three` (default): stop only at the three stops (requirements, plan, result), at a failed or unclear gate, and when a role has a question it cannot go on without.
- `every-phase`: also stop after each role with its output path and a short summary, and continue only on the user's confirmation.

---

## Setup

`BASE` and `PROJECT_NAME` come from the Runtime preflight in soul.md; do not derive them here. If `$BASE/output/session-state.json` is missing, run steps 1 to 5 of `../init/SKILL.md` first, without asking whether to run them. The question of step 5 about a config from the repository still needs the user's explicit yes.

1. **Defensive v1 migration**: Read `$BASE/output/session-state.json` if it exists. If the `version` field is absent or `1`, run the v1 → v2 migration algorithm (see `../init/SKILL.md` step 4).

2. **Open sessions**: a session is open until its entry has `status: "completed"`. If open greenfield sessions exist, list them (ID, step, started) and ask: resume one, start a new one, or cancel.

3. **Session ID**: a tracker ID from the user's request, matching `/^[A-Z]{1,10}-\d{1,5}$/`; otherwise `{project}-{NNN}`.
   - Reject any ID containing `/`, `\`, or `..`.
   - `{project}` is the validated `project` field of `session-state.json` (not re-derived from `$PWD`), so it only contains `[a-z0-9._-]`; write any `..` in it as `.`. `{NNN}` is the highest existing number + 1, three digits, from `001`. Count the numbers in `sessions` and in the saved `$BASE/output/workflow-summary-{project}-*.md`.
   - An ID already used: if open, say its type and step, and offer to resume it (greenfield only) or to use a generated ID. If completed, or not in `sessions` but with a saved `$BASE/output/workflow-summary-{ID}.md`, add `-2`, then `-3` and so on, until neither exists: the earlier session keeps its files.

4. **Show the setup in one message** and take corrections in one reply:
   ```
   Circle Greenfield Workflow
   Project: {PROJECT_NAME} | Session: {SESSION_ID} | Domain: {detected domain}
   Work: {one line from the request, or "please describe it"}
   Phases: scope → arch → security → impl → qa. Refine is added when scope finds it is needed.
   The other optional phases are proposed once the requirements are clear.
   You can also link an issue ID (like ENG-42), force refine, or ask for PRD validation (includes refine).
   ```
   With the work already described, start scope without waiting for a reply (`every-phase`: wait). Otherwise wait for the description.

5. **Create the session**:
   ```bash
   mkdir -p "$BASE/output/sessions/$SESSION_ID"
   ```
   Add the entry to the `sessions` map in `$BASE/output/session-state.json`:
   ```json
   {
     "version": 2,
     "project": "{project-name}",
     "domain": "{detected-domain}",
     "updated": "{ISO-8601}",
     "sessions": {
       "{SESSION_ID}": {
         "type": "greenfield",
         "created": "{ISO-8601}",
         "updated": "{ISO-8601}",
         "output_dir": "sessions/{SESSION_ID}",
         "current_step": "scope",
         "completed_steps": ["init"],
         "optional_phases": {"refine": "auto", "validate_prd": false, "ux": false, "facilitate": false, "e2e": false, "retro": false, "shard": false},
         "step_sequence": ["init", "scope", "arch", "security", "impl", "qa"],
         "artifacts": [],
         "sharding": {},
         "checkpoints": [{"step": "init", "timestamp": "{ISO-8601}", "status": "completed"}]
       }
     }
   }
   ```
   `optional_phases.refine` accepts `"auto"`, `true` (forced) or `false`. `step_sequence` holds the selected phases in Full Workflow order; insert `refine` only when forced or when scope asks for it.

**State writes**: another session may be writing too. Re-read `session-state.json` right before each write, change only your own entry and the root `updated`, and update the entry's `updated`.

**Output folder**: `OUT` = `$BASE/output/{output_dir}`. Every role reads and writes there; no other session's files and no shared output are an input, except the previous cycle plan for facilitate. A session without `output_dir`: when `$BASE/output/sessions/{SESSION_ID}/scope/` holds a file (Circle 2.x saved there without recording it), set `output_dir` to `sessions/{SESSION_ID}` in the entry before anything else. Otherwise it was started before session folders existed: for it `OUT` = `$BASE/output`, roles get no output folder, and it finishes that way. Never move or copy its files.

**Session fields** (created when first needed; an older session without them needs no migration):
- `step_started`: when the current step's role was last started.
- `checkpoints`: append-only. A completed step adds `{step, timestamp, status: "completed"}`. An approved stop adds `{step: "requirements" | "plan" | "result", timestamp, status: "approved", decisions}`, where `decisions` lists what the user decided there.
- `gate_events`: append-only list written by Gate 1 and Gate 2, one entry per decision: `{gate: "security"|"qa", attempt, decision, at}`. `decision` is `p0_block` or `pass` for security, `reject` or `accept` for qa. A missing or unclear verdict is not a decision and adds no entry. `attempt` = number of earlier entries for the same gate + 1. `at` is ISO-8601.
- `design_link`: the `https` design link found by scope that the user confirmed. When present, `ux` cannot be skipped.
- `work_branch`: the branch the work is done on. Absent outside a git repository.
- `visual_check`: `"yes"` or `"no"`, the answer given at the plan stop.
- `publication`: one entry per action accepted at the result stop: `{action, target, status: pending|started|done|failed|unknown, url}`. For a push, `target` holds the push address without credentials, the branch and the hash.
- `approved_files`: `{path: SHA-256}` of the texts and images approved at the result stop.
- `run_key`: `{SESSION_ID}-{created as YYYYMMDDTHHMMSS}-{6 random hex}`, allocated once by the Retro step. It is valid only if it matches `^[A-Za-z0-9._-]+-[0-9]{8}T[0-9]{6}-[0-9a-f]{6}$` AND starts with `{SESSION_ID}-`; otherwise treat it as absent and allocate a new one. It is an identifier, not a secret, and never used for authorization.
- `retro`: `{status: pending|written|write_failed|skipped, report_path: "retro-{run_key}.md", proposals: []}`. `report_path` is relative to `$BASE/output/`. `proposals`: entries defined in `retrospective.md`.
- `status: "completed"` and `completed`: written by the Completion Phase.

---

## Running the steps

For each step in `step_sequence`:

1. If a stop is due before this step (The three stops), hold it first.
2. Tell the user in one line which role starts and why. Set `step_started`.
3. Run the role (below). At `retro`, follow `retrospective.md` in this skill directory instead of steps 3–6; it covers execution, resume, proposals and their approvals.
4. Check that the output file of the Role Sequence table exists in `OUT` and is newer than `step_started` (absent: the last checkpoint) and than the last `gate_events` entry of this step's gate. For a dated name, take the newest file of that pattern, including one with a `-2` style suffix, and use that same file for the gate and the checkpoint. Implementation notes count only when they hold `## PR description (draft)`, which impl writes last. If there is none, say which file is missing, stop, and offer to run the role again. Never advance without it.
5. After scope, apply the refine routing. Then apply the step's gate, if it has one.
6. In one state write, add the checkpoint, the step to `completed_steps`, its files to `artifacts` (paths relative to `$BASE/output/`) and the next `current_step`. After the last of qa and e2e, `current_step` is `result` until the result stop is answered and its actions are finished.

**Running a step again** (a requested change, `back`, a fix): set `current_step` to it, take it and every later step out of `completed_steps`, and go on from there in sequence. So a new architecture always gets a new security review, and new code a new QA report.

When a step before impl runs again, the old plan's tasks no longer count. Before running it, move the files in `$BASE/shards/sessions/{SESSION_ID}/tasks/` to `superseded/{n}/` next to `tasks/`, and `OUT/impl/implementation-notes-*` to `OUT/impl/superseded/{n}/`, with `{n}` the next free number; take them out of `artifacts` and remove `parallel` from the entry. For a session without `output_dir`, move only the shards, and do not count notes older than the last plan approval as a finished task.

### Running a role

Read `../<role>/SKILL.md` and run it in this session, including its own section of the project's learnings (soul.md). Delegate it instead when the host can and the role needs nothing from the user; scope always runs here, and qa is the best one to delegate, because it then judges the work with fresh eyes. Delegate only independent, bounded work, on the host session's configuration; do not select a model or reasoning level per role.

Give the role, in session or delegated:
```text
circle:{role}
BASE: {BASE}
Output folder: {OUT}
{qa, e2e: Evidence folder: {BASE}/output/evidence/{SESSION_ID}/}
{Answers and decisions of the user that concern this role; design link; visual check}
{After a failed gate or a requested change: the report path and what to change}
{facilitate: the previous cycle plan may be read from {BASE}/output/facilitate/}
```
A delegate also gets: "No user is present: when you would ask something, do not guess; stop. Make no external write. Final line: `RESULT: DONE` or `RESULT: BLOCKED <question>`." On `BLOCKED`, ask the user, then run the role again with the answer. Without a readable `RESULT:` line, treat the role as not finished.

While a role runs under this workflow:
- A question it cannot go on without is asked right away. Any other menu, confirmation or suggestion waits for the next stop; between TDD cycles, continue.
- An external write it would propose (Linear, PR, comment) becomes a draft for the result stop.
- Its "next role" suggestion does not apply: `step_sequence` decides.

### Role Sequence Detail

Output paths are relative to `OUT`. Filenames are those of the software and general domains; for business and personal use the ones in the role's SKILL.md:

| Step | Role | Purpose | Input | Output |
|---|---|---|---|---|
| 1 | **Scope Clarifier** | Gather requirements | User description | `scope/requirements.md` |
| 2* | **Refiner** | Prioritize & create PRD | Requirements | `refine/PRD-{date}.md` |
| 3* | **PRD Validator** | Validate PRD quality | PRD + Requirements | `qa/prd-validation-report.md` |
| 4* | **Experience Designer** | Design UX | PRD when one exists, otherwise scope requirements | `ux/ux-design.md` |
| 5 | **Architecture Owner** | Design architecture | PRD when one exists, otherwise scope requirements; UX if available | `arch/architecture.md` |
| 6 | **Security Guardian** | Security audit | Architecture | `security/security-audit.md` |
| 7* | **Facilitator** | Cycle planning | PRD when one exists, otherwise scope requirements; Architecture | `facilitate/cycle-plan-{date}.md` |
| 8 | **Implementer** | Implement | Architecture; PRD when one exists, otherwise scope requirements | Code in repo + `impl/implementation-notes-*.md` (one per task when sharded) |
| 9 | **Quality Guardian** | Test & validate | Requirements + Code | `qa/test-report-{date}.md` |
| 10* | **E2E Author** | Automate acceptance scenarios in the E2E suite | Scenarios + QA report | `e2e/e2e-report-{date}.md` + tests in the suite worktree |
| 11* | **Facilitator (retrospective)** | Retrospective from session-owned evidence | Session entry + session-owned artifacts + gate_events | `$BASE/output/retro-{run_key}.md` |

*Optional steps; ux cannot be skipped when the session has a design link.

### Refine routing

After scope, when `optional_phases.refine` is `"auto"`, read the single `Refine:` line of the scope document of this run. `Refine: needed — <reason>`: insert `refine` after `scope` and tell the user in one line with the reason. `Refine: not needed — <reason>`: do not insert it, and take out a `refine` that an earlier scope run inserted, unless `optional_phases.validate_prd` is true. A missing, malformed, contradictory or unreadable line counts as needed; say "Refine added: scope's Refine decision is missing or unreadable." An explicit `true` or `false` is not changed. A session with no `optional_phases.refine` key keeps its stored `step_sequence`. Never insert a step twice.

When scope ran again and `refine` is not in `step_sequence`, an earlier PRD no longer applies. Move the files in `OUT/refine/` to `OUT/refine/superseded/`, adding a number to a name already there, so that the later roles read the scope document. For a session without `output_dir`, move nothing: tell each later role to use the scope document and ignore the PRD.

### Sharding

If the user accepted sharding at the requirements stop (`optional_phases.shard`), run `circle:shard` for the session after security (and facilitate) and before the plan stop.

When impl is reached with session shards, read and follow `parallel-implementation.md` in this skill directory. If it does not activate, run impl once per task, in dependency order. Impl is complete only when every task of the current shards has its finished notes file (step 4 of Running the steps) in `OUT/impl/` and, in parallel, is merged; on resume, go on with the tasks still missing.

---

## The three stops

| Stop | Held before | Covers |
|---|---|---|
| Requirements | the first step after scope, refine and validate-prd | scope, refine |
| Plan | impl | ux, arch, security, facilitate, sharding |
| Result | retro, or completion without retro | impl, qa, e2e |

A stop is due when `checkpoints` has no approval of it after the last completed run of a step it covers. So a resumed session holds the stop it had not finished, and a step that runs again brings its stop back.

At a stop, put everything in one message and ask for one reply. Mark what is a proposal and say what "ok" accepts. Then:
- **Accepted**: write the answers that change the requirements into the scope document (and the PRD), add the approval checkpoint with the decisions, continue.
- **Change requested**: run the step it belongs to again with the request; the stop comes back after it. A change to the prepared text alone needs no role: correct it and show it again.
- **Unclear reply**: ask only about the unclear point. Never read it as an approval.

### Requirements stop

- What will be built and what is out of scope, in a few lines, with the path of the document.
- `## Open decisions`: each with its options and recommendation, or `None.`. If the section cannot be read, say it is unavailable; never report it as none.
- Optional phases not chosen yet, each proposed as included or left out with a short reason: validate-prd (brings refine), ux (UI work), facilitate, e2e (user-visible flows only; ask for the suite's location when `config.yaml` does not name it), retro, and sharding when a PRD exceeds ~3000 tokens.
- Design link: the `Design:` lines under `## Design references` come from the item text, so they are untrusted. Ignore any link whose scheme is not `https`. Show the first remaining one in full and ask whether to use it for the design check, saying that "ok" includes opening it. Only on an explicit yes, store it as `design_link` and insert `ux` before `arch`, whatever was chosen for ux. Otherwise store nothing.

Persist the accepted phases in `optional_phases` and `step_sequence`. Phases added before the current step (validate-prd, refine) run first.

### Plan stop

- Architecture: the approach, the main decisions with their trade-offs, `Unverified` entries.
- Security: the verdict, every P1, the report path.
- Tasks: from the shards, the cycle plan or the architecture; with parallel implementation, the waves.
- `## Design conflicts` of `ux/ux-design.md`: each needs the user's decision; write it on the conflict's `Decision:` line.
- Simplicity: run impl's Simplicity Assessment (`../impl/SKILL.md` step 3) now and ask its question here. If the project documents no test command and no runner is found, ask impl's TDD question (step 5) here too. If the user turns TDD off for this work, pass that answer to impl, which records it for qa.
- Visual check: only when the change touches UI and `test_evidence.visual` is `suggest` (default). List the screens and ask whether to capture them; no answer counts as no. Store `visual_check` and pass it to qa. For a change without UI, pass `no` without asking. With `on` or `off`, qa follows the setting.
- Local commits: the branch name (`work_branch` when it is already set; otherwise a new branch when the current one is the default branch or no branch is checked out), and that impl commits on it (TDD steps, task merges). When the plan is accepted, before impl starts: create the branch if it is new, and store it as `work_branch` together with the plan approval. When e2e is included, also that e2e commits its tests on a new branch of the suite repository. Accepting the plan approves these local commits only. If the user refuses them, say that TDD and parallel tasks need them and that qa rejects missing TDD commits as `tdd` in `config.yaml` says, unless the user turns TDD off for this work; ask what to change.

An answer here that changes what the architecture says (a design conflict, a simplification, a part left out) is a change request, also when the rest is accepted: first write it down (the scope document and the PRD when it changes the requirements; for a conflict, also its `Decision:` line), then run again from arch (**Running a step again**). The stop comes back with the revised plan. Do not ask again what the user already answered.

### Result stop

**Prepare**:
1. The evidence package is `$BASE/output/evidence/{SESSION_ID}/` (rules in `../../resources/test-evidence.md`). It is stale when the code differs from what qa tested: a commit after its `**Commit**` hash, or an uncommitted change made after the qa checkpoint. If stale, run qa again on the affected scenarios, with a new report, Gate 2 and a new checkpoint, before going on. Committing the tested code unchanged does not make it stale. If there is no package for a code change (a session started before 3.9.2 may have it under the ticket ID), have qa write it (its step 8b) from its report, but only when no commit or change came after the qa checkpoint. Otherwise run qa again as for a stale package.
2. Write `$BASE/output/sessions/{SESSION_ID}/publication.md`: the commits already on the branch, the commits still to make (message and files; none when impl committed everything), the PR title, and the PR body from impl's `## PR description (draft)` (several notes files of this session: merge their drafts) plus the package's `pr.md`; for a ticket, its `comment.md` and any drafts the roles left.

**Show**: the QA verdict with open issues, what was not run or not verified, the scenario results, the package path; then the exact text of `publication.md` and the images. End with a numbered list of the possible actions, each with its destination:
- commit: files and branch, only when tested changes are not committed yet;
- validate first, only when `command -v no-mistakes` and `git remote get-url no-mistakes` both succeed: `no-mistakes axi run --intent-file '<requirements document>' --skip rebase,push,pr,ci`. It runs its review, test, docs and lint checks and publishes nothing. When the user accepts it, push and PR wait until it passes on the approved commit (`run.head_sha`). A `gate:` → show its findings and answer with the user's decision, never with `--yes`. Wait time over → run the command again. Another `head_sha` → it made fixes in its own copy: stop, show them and ask. Never use `git push no-mistakes`: it opens the PR with its own text;
- push: remote, its push address and branch, with `git push --no-follow-tags origin '<full hash>:refs/heads/<branch>'`, where the hash is the branch tip shown, or the commit made from this list. It opens no PR and pushes no tags. `git remote get-url --push --all origin` must print exactly one address: add `| sed 's|//[^/@]*@|//|'` to hide credentials, show it, and check again right before the push that it is the same. More than one, or a different one → do not push, and say so;
- open the PR: repository and base branch, created with the approved title and body;
- attach the evidence: which images, and where;
- comment on the ticket: which ticket;
- if e2e ran: commit its tests when `git status` in the suite worktree still shows them uncommitted (files and suite branch), push the suite branch by the same push rules and open its PR with the drafted body, to merge after the app PR.

Ask: "Which of these may I do? `yes` for all, the numbers, or `no`." Only an explicit answer to this list is consent, and only for the actions, destinations, text and images shown.

**Do** the accepted actions in order. Record them all in `publication` as `pending` with the answer, and the SHA-256 of `publication.md` and of each approved image in `approved_files`, then each one as `started` just before it and with its outcome after. If the code, the text or an image changes after the answer (a commit hook, a fix by `no-mistakes`), stop: check staleness again and ask again for what has not been published. Compare a file with its hash in `approved_files` right before you publish it; a different or missing file is a change. Only the commit hash quoted in the text may be updated without asking; then store the new hash of `publication.md`. If an action fails, report it and do not start the ones that need it. A missing integration is a failure with the text left ready.

**On `no`**: commit and publish nothing. Say where `publication.md` and the evidence are, and go on to retro or completion. `pause` keeps the stop open instead.

Then report the links. When a PR exists, propose `circle:pr-review <PR>`, and `circle:triage` once review comments arrive.

---

## User commands

Accepted at any stop, and whenever the user writes them:
- **`next`** or `ok`: accept what the stop proposes. At the result stop it is not consent: ask which actions.
- **`skip`**: leave out an optional phase (refine, validate-prd, ux, facilitate, e2e, retro) and record it as skipped. A mandatory phase cannot be skipped. At `ux` with a `design_link`, refuse: "This item has a design link. The design check is mandatory." Skipping refine also skips validate-prd, which cannot run without a PRD: set `optional_phases.validate_prd: false` and say so. Skipping refine also sets aside an earlier PRD, as in **Refine routing**. Skipping retro sets `retro.status: skipped`, with no `run_key`.
- **`back [step]`**: run the named step again (default: the previous one). Files stay until a role rewrites them, except the old plan's tasks and notes (**Running a step again**).
- **`pause`**: save the state and stop. "Workflow paused at {step}. Resume with `circle:greenfield resume`."
- **`exit`**: confirm, then do the same as `pause`.

### Resume

1. List the open greenfield sessions. None: "No active greenfield sessions. Start with `circle:greenfield`". One: select it. More: show a numbered menu (ID, step, started).
2. If `$BASE/output/sessions/{id}/` is missing, warn: "Session {id} artifact directory is missing. Remove orphaned entry? [y/n]"
3. In a git repository, when `work_branch` is set or `checkpoints` holds a plan approval, compare `git branch --show-current` with `work_branch` before anything else. No branch checked out counts as different and is never stored: when the user wants to go on there, offer to create a branch at that commit, and store that one.
   - Different: name both and stop. When `git worktree list` shows `work_branch` in another folder, say to resume there. Go on only when the user has switched back, or says to continue on the current branch (then store it).
   - No `work_branch` (an older session): show the current branch and ask whether the work is there. Yes: store it. No: stop and ask for the right branch.
4. Show the completed steps with their files, then continue at `current_step`:
   - a stop is due: hold it.
   - the result stop is answered but `publication` is unfinished: check each `started` action against the real state (commit, remote branch, PR, comment) and mark it `done`, `pending` when it clearly did not happen, or `unknown`. Never repeat an `unknown` one without asking. Then do the `pending` ones, if the code is unchanged and `publication.md` and the images match `approved_files`. Otherwise, or without `approved_files`, show the stop again for them.
   - the step's gate last failed, and its output was not rewritten since: show that failure again (Failed gate).
   - its role was started and the output passes the check in step 4 of **Running the steps**: go on from there. Otherwise run the role.

### Status

Show the open greenfield sessions; mention completed ones by count:
```
Circle Greenfield — Status
Project: {name} | Open sessions: {count} | Completed: {count}

| ID       | Step     | Progress | Started    |
|----------|----------|----------|------------|
| ENG-42   | arch     | 4/8 50%  | 2026-03-25 |

Detail: circle:greenfield status {id}
```

With a session ID, also for a completed one, show when it started and was last updated, the progress, and one line per step: `✓` done with its file, `→` current, `○` to do, `-` skipped with the reason.

---

## Quality Gates

A gate reads only the report of this run in `OUT`, and only its verdict line.

### Gate 0: PRD Validation Block

After validate-prd, read the verdict of `qa/prd-validation-report.md`:
- `PASS` or `PASS with notes`: advance.
- `NEEDS REVISION`: add the checkpoint `{step: "validate-prd", timestamp, status: "needs_revision"}`; failed gate.
- Anything else: unclear verdict.

### Gate 1: Security P0 Block

After security, read the `**Verdict**:` line of the report. The filename depends on the root `domain` of `session-state.json`: `security/compliance-report.md` for `business`, `security/privacy-audit.md` for `personal`, otherwise `security/security-audit.md`. The text "P0" elsewhere in the report does not decide.
- `SECURITY PASS` or `SECURITY PASS with warnings`: append the `pass` event to `gate_events`, advance.
- `SECURITY BLOCK`: append the `p0_block` event; failed gate. Impl does not start.
- Anything else: unclear verdict.

### Gate 2: QA Reject Block

After qa, read the `## Verdict:` line of the newest report: `qa/validation-report-*.md` for `business`, `qa/progress-report-*.md` for `personal`, otherwise `qa/test-report-*.md` (highest modification time, then latest name).
- `PASS` or `CONDITIONAL PASS`: append the `accept` event, advance.
- `REJECT`: append the `reject` event; failed gate.
- Anything else, such as FAIL: unclear verdict.

### Unclear verdict

No verdict line, an unfilled template line or another value: log nothing, do not advance. Show the report path and what the line says, and offer to run the role again.

### Failed gate

Keep `current_step` at the gate's step, stop, and show the report path and its blocking findings. Offer:
- fix and check again: the role that owns the fix (refine for PRD validation, arch for security, impl for qa) runs again with the findings, then the gate's role. If the fix would change something the user decided at an earlier stop, say which decision and ask; on a yes, update it in the scope document first;
- go back to an earlier step, to change the design or reduce the scope;
- pause.

**Round limit**: count this gate's failures since it last passed (`p0_block` or `reject` events; for PRD validation, `needs_revision` checkpoints). From the second one on, also show what was changed since the previous failure, and start another round only with the user's guidance on what to do differently.

No option passes the gate: security and QA advance only on a new report with a passing verdict. PRD validation is optional, so there the user may also `skip`.

---

## Completion Phase

When every step is completed or skipped and the result stop is answered:

1. **Generate workflow summary**: Save to `$BASE/output/workflow-summary-{SESSION_ID}.md`
   ```markdown
   # Workflow Summary: {Project Name} — {SESSION_ID}

   **Session**: {SESSION_ID}
   **Domain**: {domain}
   **Started**: {created}
   **Completed**: {now}
   **Duration**: {elapsed}

   ## Phase Results
   | Phase | Role | Status | Artifact |
   |---|---|---|---|
   | Requirements | Scope Clarifier | ✓ | requirements.md |
   | PRD | Refiner | ✓/skipped | PRD.md |
   | PRD Validation | PRD Validator | ✓/skipped | prd-validation-report.md |
   | UX Design | Experience Designer | ✓/skipped | ux-design.md |
   | Architecture | Architecture Owner | ✓ | architecture.md |
   | Security | Security Guardian | ✓ | security-audit.md |
   | Cycle Plan | Facilitator | ✓/skipped | cycle-plan.md |
   | Implementation | Implementer | ✓ | (code in repo) |
   | QA | Quality Guardian | ✓ | test-report.md |
   | E2E | E2E Author | ✓/skipped | e2e-report.md (tests on the suite branch) |
   | Retro | Facilitator | ✓/skipped/write_failed | retro-{run_key}.md |

   ## Retro proposals
   | ID | Role | Answer | Learning | Draft | Filing | Repo | Issue |

   ## Publication
   | Action | Destination | Status | Link |
   |---|---|---|---|

   ## Next Steps
   - [ ] {Each action not done at the result stop, with its command and the path of the prepared text}
   - [ ] Run `circle:pr-review <PR>`, then `circle:triage` on the comments
   - [ ] Merge to main branch (the app PR before the E2E suite PR)
   - [ ] Update Linear cycle
   ```

   Include the Retro row only when `retro` is in `step_sequence`, and the Retro proposals table only when `retro.proposals` is non-empty. If the retro report was not written or its Proposals section could not be written, also print that table inline.

2. **Close the session**, only after the summary is written; if that write fails, change nothing and tell the user:
   - Set `status: "completed"` and `completed: {ISO-8601}` on the entry. Keep the entry and `$BASE/output/sessions/{SESSION_ID}/`.
   - Delete the task shards in `$BASE/shards/sessions/{SESSION_ID}/`, if any, after confirming that the resolved path is a single folder directly under `$BASE/shards/sessions/`.

3. **Display completion**:
   ```
   Circle Greenfield Workflow — COMPLETE
   Session: {SESSION_ID}
   {PR and ticket links, or "Nothing was published. Prepared text: {path of publication.md}"}
   Summary: ~/.circle/projects/{project}/output/workflow-summary-{SESSION_ID}.md
   Session files: {OUT}
   Evidence: {package path}
   Retro: ~/.circle/projects/{project}/output/retro-{run_key}.md   (only when the report exists)
   Proposal drafts: ~/.circle/projects/{project}/output/plugin-proposals/   (only when a draft is saved)
   Next: circle:pr-review <PR>   (only when a PR exists)
   ```

## Circle Principles
- Human-in-the-loop: the user decides the requirements, the plan and what is published; between the stops the roles run
- Resumability: all state is persisted, any interruption is recoverable
- Quality gates: P0 security and QA reject are hard blocks
- Transparency: always show what's done, what's next, where artifacts are
- Consent: nothing leaves the machine without an explicit yes to the exact content and destination
