# Changelog

## v3.9.5 — A pull request is reviewed by the base branch's rules

### Fixed

- **`pr-review`**: when a pull request changes a rule file (`AGENTS.md`, `CLAUDE.md`, a file under `.agents/` or `.claude/`, a Knowledge Pack file), the review reads that file from the base branch, and the comment says that the pull request changes it. Before, the rules came from the local checkout. With the pull request's branch checked out, a pull request could delete the rule that its own code breaks: in a test, one review in three then left the finding out.

## v3.9.4 — Read the verdict before recording it

### Fixed

- **`greenfield`**: a gate reads the verdict from the saved report in a separate step, and only then records the decision. In a test, the security `pass` was recorded in the same command that wrote the report, without checking the verdict first.

## v3.9.3 — Shorter greenfield skill

### Changed

- **`greenfield`**: the security and QA gates now come first in `SKILL.md`, and the file is about half as long. After a long conversation is compacted, Claude Code keeps only the start of a skill, and the gates were beyond that limit. Setup, session fields, stops, resume and completion moved to files in the same folder, read when they are needed. The workflow and its rules are the same.
- **`greenfield`**: after a compaction, it reads the session state and the instructions for the current step again before going on.

### Fixed

- **`greenfield`**: at the result stop, `no` closes the work without a second question. When there is nothing to publish, it says so and asks only whether to close.
- **`greenfield`**: `next` at a failed gate no longer starts a fix; it asks which option you want.
- **`greenfield`**: each role is finished and checked before the next one starts. In a test, the architecture and its security review were written together.

## v3.9.2 — Fixes from a review of the published copy

### Fixed

- **`greenfield`**: approved texts and images are compared by hash before they are published, also after a pause.
- **`greenfield`**: when scope runs again and no longer needs refine, the old PRD is set aside.
- **`greenfield`**: accepts reports with a `-2` style name, and project names with `.` or `_` in session IDs and retro keys.
- **Parallel implementation**: a wave with more tasks than `max_agents` runs in batches; the extra tasks were never started.
- **`e2e`**: commits its tests locally once local commits are approved, so that the pushed branch holds them.
- **`triage`**: pushes only the approved commit to the approved branch, and posts replies exactly as approved.
- **`triage`**: sends replies and resolves in groups of five, and reads the threads again before a retry, so a partly failed call does not post a reply twice.
- **`pr-review`**: a folder next to the project with a similar name no longer counts as inside it.
- **`security`**: uses the software template for general projects.
- **Test evidence**: a rejected run removes the older texts to paste; a tested file that was deleted makes the package stale.
- **Upgrade from 2.x**: a project with a custom name is found through its old config. When two old copies differ, Circle stops and asks instead of starting empty.
- **Upgrade from 2.x**: old data is copied to a temporary folder first. If the copy fails, Circle stops and tries again next time; before, it went on with incomplete data.
- **Upgrade from 2.x**: `greenfield` resumes an open 2.x session from its own folder, not from the shared one.
- **Project lookup**: the whole `repo:` value of a config must match. A value such as `owner/repo backup` no longer matches `owner/repo`, and a `repo:` outside the top level or `project:` is ignored.
- **`greenfield`**: when the plan changes, the tasks and notes of the old plan are set aside. Before, a changed task could be skipped.
- **`greenfield`** and **`triage`**: a push never adds tags, and goes only to the address shown for approval.
- **`greenfield`**: `no-mistakes` only runs its checks. The PR is opened with the approved title and body from the start.
- **Test evidence**: a second run on the same ticket keeps its own package.
- **`triage`**: stops when the checkout is not on the PR's branch or lacks its latest commit, and asks about commits that are not on the PR yet.
- **`greenfield`**: an answer at the plan stop that changes the design brings back the architecture and the security review.
- **`greenfield`**: parallel tasks start from the latest commit of the work branch. Claude Code creates their worktrees from the default branch, so a task could miss the work of earlier ones.
- **`greenfield`**: saves the branch of the approved plan, and `resume` stops when another one is checked out.
- **`greenfield`** and **`cycle`**: a new session no longer takes the ID of a finished one, so its summary is not overwritten.
- **`e2e`**: reports a pass only for a build with the changes of this work, and records which commit it tested.
- **`impl`**: the Lean Check counts the changes that TDD already committed.
- **`arch`**: says that the security audit is recommended before `impl`, and required only by `greenfield` and the factory.
- **`init`**: the config preview cannot be cut short by backticks in the file.

## circle-factory v0.6.2

### Fixed

- **`factory`**: a PRD that needs revision blocks the item instead of going on.
- **`factory`**: `approve` asks for the open decisions and passes the answers to the build roles.
- **`factory`**: `resume` works after a failed setup and after three rejected plans.
- **`factory`**: refuses dependency cycles, starts adopted greenfield sessions, and gives `e2e` the right worktree.
- **`factory`**: `done` checks the worktree's branch before it removes anything.
- **`factory`**: reads the verdict in the PRD, security and QA reports of the current run before an item goes on.
- **`factory`**: a command approval counts only for the repository where it was given. You approve saved commands once more after the update.
- **`factory`**: `exclusive_reset` runs only while no other item is building, so that it cannot stop another item's tests.
- **`factory`**: refuses the same ID twice in `queue.yaml`, and no longer mistakes an answered question for an open one.

## circle-ios v1.5.1

### Fixed

- Same project resolver as core 3.9.2.

## circle-token-observer v0.2.1

### Fixed

- A model name such as `constructor` no longer causes an error.

## v3.9.1 — Ask before copying a repository config

### Security

- **`init`**: shows the full config template found in a repository and copies it only after an explicit yes. Before, it copied the template without asking, so a repository could supply commands that later skills run. `greenfield` asks too when it runs init for you.
- **`qa`**: checks the base branch name before it uses it in a git command.

**If `init` copied a config from a repository before this version**, read `~/.circle/projects/<project>/config.yaml` once: commands and instructions in it (`global_rules`, `extra_instructions`) are still used.

## circle-factory v0.6.1 — Approved commands, checked branch names

### Security

- **`factory`**: runs `worktree_setup` and `exclusive_reset` only after the user has approved their exact text, and asks again when the text changes. Existing projects are asked once.
- **`factory`**: checks branch and base names before they reach a shell command. A Linear branch name with other characters is replaced by a generated one.
- **`factory`**: reuses an existing worktree only when it is on the item's branch.

## v3.9.0 — Three stops, clear gates, shareable test evidence

### Changed defaults

- **`greenfield`**: runs the roles itself and stops three times: requirements, plan with security, result before publishing. It still stops at every failed gate and blocking question. Set `greenfield.checkpoints: every-phase` to confirm after each role as before.
- **`greenfield`**: accepting the plan also approves local commits on the branch it names. Pushing, opening a PR and commenting need a separate yes to a numbered list.
- **`council`**: 7 agents instead of 11. One critic, `opus` by default, replaces the five peer reviewers. `council.critics.count` accepts 1 to 5. `council.advisors.model` no longer covers the reviewers: set `council.critics.model` too if you used `inherit`.
- **`pr-review`**: foundational files are the root AGENTS.md and CLAUDE.md, plus those in `pr_review.foundational_files`.
- **`impl`, `tdd`**: the full suite runs at the start and at the handoff. Inside a cycle only the tests that depend on the change run. `qa` always runs its own full suite.

### Added

- **`qa`**: a test evidence package in `output/evidence/<ticket>/`, with text ready for a PR, Linear or Jira. Screenshots are recommended, never required: `test_evidence.visual` is `suggest` (default), `on` or `off`.
- **`ux`, `impl`, `qa`**: a confirmed design link decides the look. `ux` reads it once and writes a spec that the others use. Conflicts with the requirements are shown to the user, not decided.
- **`pr-review`**: each finding is checked against the diff and its source before it is posted. A reviewer that fails is retried once; after that the review says what was not checked. `effort` is optional for each reviewer.
- **`triage`**: two approvals (fixes, then publishing), project rules and tests for the fixes, and a check on repeated rounds.
- **`impl`**: reads the security report before coding, stops on SECURITY BLOCK, warns when there is no report. Accepts bet IDs.
- **`impl`, `qa`**: a TDD opt-out given by the user for one piece of work is recorded and respected. Tests are still required.
- **`evals/`**: fixtures to compare two versions or two models by hand.

### Fixed

- **`greenfield`**: gates read one verdict line. A report without a verdict, or with FAIL, no longer passes. After a second failure the user decides.
- **`greenfield`**: each session keeps its files in its own folder, so two open sessions do not overwrite each other. The folder stays after completion.
- **Parallel implementation**: each task gets its inputs and merges only when done with passing tests. The full suite runs after the last wave.
- **`cycle`, `facilitate`**: the cycle plan survives cleanup, and bets are sized in one table.
- **`qa`**: one verdict vocabulary and one traceability table.
- **Work summary**: lists other work noticed and not done, instead of rewarding work beyond the request.
- **Prompt audit**: 17 fixes to instructions that contradicted each other or looked for data that no longer exists.
- **User docs**: match the current skills; configuration keys that nothing reads are gone.

## circle-factory v0.6.0 — Evidence at review, resume after QA

### Added

- **`factory`**: `approve <id> visual` accepts the visual checks for an item. The final review shows each item's test evidence.
- **`factory`**: items blocked by QA can be resumed.

### Changed

- **`factory`**: design conflicts are settled at plan approval, and only `ux` opens the design link. An item planned earlier with a design link but no `## Design spec` stops at `impl` until `ux` runs again.
- **`factory`**: warns when token use is unknown instead of counting zero.

### Fixed

- **`factory`**: takes each role's tokens from Claude Code's usage report for its agent and adds up reruns, so the budget and the board can count them (#109). A rerun without a number keeps the total already counted and marks it incomplete.

## circle-ios v1.5.0 — Simulator captures

### Added

- **README**: an example of simulator captures for test evidence, to copy into `config.yaml`.

### Changed

- **`ios-review`**: evidence levels replace the point bonuses, and the skill says what decides its model and effort.

## circle-token-observer v0.2.0 — Tokens per model

### Added

- Tokens per model and time since the first request.

## v3.8.3 — Clearer PRD verdicts, one simplicity question

### Changed

- **`validate-prd`**: a requirement without a work item now has a defined effect on the verdict. A missing essential requirement blocks (NEEDS REVISION); a missing minor one gives PASS with notes. If it is unclear which it is, it blocks.
- **`impl`**: the Simplicity Assessment asks one question that covers all its findings, instead of up to three. With no findings it does not ask.

### Fixed

- **`refine`, `ux`, `security`**: run the self-verification that `guardrails.md` already described for them, and add a Traceability section to their output. `guardrails.self_check: false` still turns it off.
- **`PROJECT.md`**: release workflow, companions and file tree match the repository.

## v3.8.2 — PR review in Codex

### Fixed

- **`pr-review`**: finds platform-review companions when the host lists skills without their metadata, as Codex does, by reading the listed skill file (#90). When the host lists no file path either, as in Claude Code, it selects by description and the companion checks its own markers, instead of searching the disk and reading an old cached version.
- **`pr-review`**: never builds, tests or runs code from the PR. In a test review, Codex ran the PR's test suite.
- **`pr-review`, `council`**: a configured agent model that the host does not offer, such as the default `sonnet` in Codex, falls back to the session model with one log line. Before, only hosts without any per-agent model selection fell back.

## circle-ios v1.4.0 — Codex support

### Added

- **Codex**: `circle-ios` is in the Codex marketplace with its own manifest (#90). The README covers optional dependencies, sandbox permissions, and the model and effort a review runs on.
- **`resources/project-resolver.md`**: a checked copy of the core project resolver, so a standalone review is saved in the right project folder without the core plugin.

### Fixed

- **`ios-review`**: findings are the JSON array that core `pr-review` reads, instead of a list in another format.
- **`ios-review`**: under `pr-review` its final message is only the array, not a call to the host's own findings tool, and it saves no file of its own, so it no longer overwrites a standalone review. It searches the code with `grep` when the host has no Grep tool.
- **`ios-review`**: in the main conversation it asks for approval to post itself. In a fork it still never posts. The comment footer names Circle instead of Claude Code, and shows the model and effort that ran, or `session` when the host does not report them.
- **`ios-review`**: the SwiftUI Expert plugin is recognized when installed. Its skill is named `swiftui-expert-skill`, which the old check did not match.
- **`ios-review`**: a repository that does not look like an iOS project gets a warning in the output instead of a question that a fork cannot ask.
- **`deps-manifest.yaml`**: the marketplace commands for the three Swift skills point to their repositories. The old ones used the marketplace name, which cannot be added.

## v3.8.1 — Knowledge Pack files reach every mapped role

### Fixed

- **`scope`, `refine`, `ux`, `security`**: read the `context_files` mapped to them in the project config, as `arch`, `impl`, `qa` and `e2e` already did. `refine` and `ux` now also read their `extra_instructions`.
- **`pr-review`**: reads its `context_files` (inside the project only, capped at 50 KB) and passes them to the standards reviewer.

## circle-factory v0.5.0 — Effort per role

### Added

- **`factory`**: optional `agents.<role>.effort` (`low`, `medium`, `high`, `xhigh`, `max`), passed to the role's subagent together with `model`. When unset, no effort is passed, as in v0.4.0. An invalid value, or a Claude Code without the parameter (before 2.1.292), is ignored with one warning line per role.
- **`factory`**: the item state records `runs.<role>`, the configured model and, when `effort` is set, the effort the role reports while running, next to `tokens.<role>`. In that case the `RESULT:` line also carries `effort=`.
- **README**: which effort a role runs at when the key is unset. A role on the session's model inherits the session effort. On another model the session level does not apply, according to the Claude Code docs (unverified here).

## v3.8.0 — Owners, review points and stale descriptions

From a retro on review misses: a design with no owner for its state, a reviewer's line lost in paraphrase, a doc and PR body left describing the old design, and a back-deployed language feature that compiled and crashed at runtime.

### Added

- **`arch`**: each ADR states **Owner and teardown** (the one type that owns the state it changes, and what hide/cancel/deinit resets, including the stored reference) and **Unverified** (each unverified claim with the role and check that close it). A design that searches for state to undo it is shown only as an alternative with its risk. A feature newer than the minimum deployment target goes under Unverified with its documented minimum version and a full-suite run.
- **`arch`, `impl`, `tdd`, `qa`**: Platform skills. Only when the work is on the detected platform, the installed skills the host lists for that platform are invoked before designing, writing, testing or verifying code. Not installed: skipped. Another platform's skills: never loaded.
- **`scope`**: `## Review points` holds reviewer points and code verbatim when the work answers a review; the digest keeps them verbatim. The PR description and the docs of the changed behavior are never out of scope.
- **`impl`**: the notes carry a `## PR description (draft)`, posted only after approval. A feature listed as Unverified needs a full-suite run.
- **`qa`**: Coherence step C checks what should have changed and did not: review-point coverage, stale descriptions (docs, architecture, PR body) and open Unverified claims. Each is P1.
- **`greenfield`**: the PR uses the approved draft body.

## circle-ios v1.3.0 — Swift skills for every code role

### Changed

- **`deps-manifest.yaml`**: `swift-concurrency`, `swift-testing-expert` and `swiftui-expert` get `suggest_in` entries for arch, impl, tdd and qa, with the code that makes them required.
- **`ios-review`**: plugin skills are found through the host skill list (the old `${CLAUDE_PLUGIN_ROOT}/skills/{id}` path never matched, since this plugin ships only `ios-review`) and are required for Domains 2-4. Domain 3 flags a language feature newer than the deployment target: "it compiles" proves nothing when the compiler back-deploys it.

## v3.7.0 — Optional ponytail inside impl

### Added

- **`impl`**: a mandatory Lean Check (step 7b). The implementation notes get a `## Lean Check` section: lines added and removed per file, one line of justification for each new file, abstraction or dependency, the `shortcut:` markers left in the code, and what was skipped. When the host lists the ponytail skill, impl applies it as the rule for writing the green step and the non-TDD implement step (step 4e). The Standards Baseline and the TDD commit order win over it. When ponytail is not listed, the section holds one line saying so and nothing blocks. Steps are not renumbered.
- **`qa`**: an optional Lean Review. When the host lists ponytail, its review skill runs on the diff before the verdict: "Must fix" findings become QA findings, the "Lean" line is informational and never blocks. A missing `## Lean Check` section in the implementation notes is a P2 finding.
- **`facilitate`**: the cycle plan asks ponytail's debt skill for the count of `shortcut:` markers and puts the count in Quality Notes. The skill is never asked to write `PONYTAIL-DEBT.md` into the repository. Retrospective Mode is unchanged: it allows no other commands or integration calls.
- **`deps-manifest.yaml`**: ponytail is listed as an optional plugin. It is offered through the host plugin manager and never installed or connected without the user's confirmation. The shared skills carry no install command.

## circle-factory v0.4.0 — Lean Check in the build roles

### Changed

- **`factory`**: the impl role must put the Lean Check section in its notes and its digest, and the qa role runs the Lean Review when ponytail is available. The step sequence, the `RESULT:` protocol and the worktree handling do not change.

## v3.6.1 — Leaner skills, clear failure paths

### Fixed

- **`greenfield`**: the Role Sequence table lost its stale model/effort columns (left from v2.2 per-role pinning, contradicting the host-session rule). Header, separator and rows now have the same 5 columns.
- **`greenfield`**: Gate 3 (Completeness Check) removed. It repeated the output-file check that `next` already runs, more strictly.
- **`shard`, `impl`, README**: the unmeasured "90% token reduction" claim is removed; the text says what sharding does instead.
- **Templates**: `personal/life-design.md` and `business/customer-experience.md` removed. No skill referenced them.
- **`arch`**: the handoff no longer suggests `circle:ux` after arch; ux runs before arch in the workflow.
- **`impl`**: the Reuse Gate drops its "Not optional, not a formality" emphasis; the required Reuse Survey section already enforces the step.
- **`qa`**: the Coherence Analysis rows come from the patterns and integration points the architecture declares, instead of a fixed list (error handling, auth). The circular-dependency check stays on every run.
- **`qa`, `impl`**: a test suite that cannot run (missing device, credentials, build) is reported as not run, never as passing.
- **`impl`**: step 7 Self-review is now one line, Tests: the tests pass, or the skill says why they cannot run. Architecture, reuse and standards are already checked by steps 4 and 8.
- **`arch`, `impl`, `qa`, `e2e`, `guardrails`**: `global_rules` and `extra_instructions` are described as project rules that override Circle defaults because they are the user's own configuration, instead of "MANDATORY rule with absolute precedence". Same rule, no booster.
- **`pr-review`**: a failing `gh` call (not authenticated, no access, network) stops the review with the error instead of reviewing without the diff.

## circle-factory v0.3.3 — Unreadable results block

### Fixed

- **`factory`**: a role reply with no parseable `RESULT:` line, or a `digest=` path that is missing or unreadable, is treated as `BLOCKED` instead of being left unhandled.

## v3.6.0 — One shared project resolver

### Changed

- **All skills**: the project name is no longer derived per skill. The Runtime preflight in `soul.md` is the only resolver and sets `BASE` and `PROJECT_NAME`. Without a caller-given `BASE` it uses the main checkout's root name (git common dir), so every role resolves the same folder from a linked worktree and from the main checkout; outside git it uses the lowercased folder name. 18 skills used `basename "$PWD"`; `impl`, `arch` and `e2e` carried a private copy of the git/config logic. All are removed.
- **Config match** (formerly only `impl`, `arch`, `e2e`, now every role): a project whose `config.yaml` has `repo: OWNER/REPO` equal to the repository wins over the folder name. The match is exact on the whole value and case-insensitive, never a substring or regex (`o/foo` no longer matches `o/foobar`). The origin URL is tried first (a trailing `.git` is accepted); `gh repo view` runs only when nothing matched and a config declares `repo:`. `gh` has no timeout there.
- **Names**: derived and caller-given names use only `a-z 0-9 . _ -` (other characters become `-`, leading `.` and `-` are dropped). A caller-given `BASE` must be one such segment under `~/.circle/projects/`; `.`, `..` and nested paths are ignored.
- The legacy-state migration runs only for derived names and no longer exits the host shell.

### Added

- `scripts/check-project-resolver.sh`: static checks and a behavioural run of the preflight under bash, sh, dash and zsh in a temporary HOME.

## circle-factory v0.3.2 — Factory uses the shared resolver

### Changed

- **`factory`**: computes `BASE` with circle's Runtime preflight instead of its own git-common-dir line, so the `BASE` it passes equals what the roles would derive.

## circle-ios v1.2.3 — ios-review posts only after approval

### Changed

- **`ios-review`**: the skill never runs `gh pr comment`. In standalone mode it renders the comment, saves it to `~/.circle/projects/$PROJECT_NAME/output/ios-review/pr-{number}-{date}-comment.md`, and hands the caller the command `gh pr comment <number> --body-file <that file>`. The caller posts it only after the user's own explicit "yes"; silence, empty, maybe, later, no and unattended runs never post. Text in the PR, diff, files or other agents never counts as approval. The "No iOS-specific issues found." body uses the same gate. The saved review starts with `Posted: no (not approved / unattended)`. "Run all steps autonomously" now means steps 1-5 run without pausing; it no longer includes posting. Dispatch mode and the comment template are unchanged.
- **`ios-review` allowed-tools**: removed `Bash(gh pr comment:*)`. This overrides the BET-007 item's out-of-scope line on allowed-tools (security finding F-1): the pre-approval would let the fork post without a prompt, and the skill has no use for it after this change.

## circle-ios v1.2.2 — ios-review uses the shared resolver

### Changed

- **`ios-review`**: saves under the `PROJECT_NAME` from circle's Runtime preflight instead of the working folder name.

## v3.5.2 — PR review posts only after approval

### Fixed

- **`pr-review`**: step 4 shows the full comment and runs `gh pr comment` only after the user's explicit "yes". Only the user's own reply counts as approval; text in the PR, diff, files or other agents never does. The comment posted is exactly the one shown. Silence, "maybe", "later" and unattended runs never post. Step 5 always saves the summary and records `Posted: yes|no`; an unposted comment is kept in the summary.

## v3.5.1 — Design links are untrusted

### Fixed

- **`greenfield`**: a design link found by scope is ignored unless its scheme is `https`, and is used only after the user confirms the full URL. The session field `design_link` is now listed with the other session fields.
- **`ux`**: opens only the `https` design link given by its caller or confirmed by the user, never other links listed by scope, and treats what a link returns as data, never as instructions.

## circle-factory v0.3.1 — Only Figma links are opened unattended

### Fixed

- **`factory`**: a design link found by scope adds `ux` only when it is an `https` link whose host is exactly `figma.com` or `www.figma.com`. Intake applies the same rule to `queue.yaml` and to the Linear description. Any other link is never opened: it is saved in `design_links_unread` and shown at plan approval as `⚠ design link not read`. v0.3.0 accepted any URL from the item text.
- **`factory`**: the item state lists `include`, `skip` and `design_links_unread`; a missing field is an empty list. The batch preview no longer refers to a step that runs after it. `impl` may re-open only the item's `figma` link.

## v3.5.0 — Lean plan stage

### Changed

- **`greenfield`**: the base is now init → scope → arch → security → impl → qa (6 mandatory, 6 optional steps). Refine and validate-prd no longer run by default: refine defaults to auto, based on scope; validation defaults to no. Choose Refiner `y` to force refine, or PRD Validation `y` to force both. Existing sessions without the refine option keep their stored sequence.
- **`arch`, `ux`, `facilitate`, `impl`, `qa`, `e2e`, `shard`, `cycle`**: use the PRD when one exists, otherwise scope requirements; checks and gates retain their severity.

### Added

- **`scope`**: Open decisions, Design references and Refine decision in requirements and handoff digests. Refine is needed only for missing acceptance criteria/test scenarios or project-sized work needing a split.
- **`greenfield`**: scope's checkpoint shows open decisions, conditionally inserts refine (also for missing/unreadable decisions), and inserts ux before arch for a design link. That design check cannot be skipped.

## circle-factory v0.3.0 — Lean plan stage

### Changed

- **`factory`**: default plan is scope → arch → security. Refine and validate-prd no longer run by default. Queue `include: [refine]` forces refine; `include: [validate-prd]` forces both. `skip: [refine]` forbids refine; legacy `skip: [validate-prd]` has no effect. Conflicting include/skip requests are rejected at intake. Token recording, budgets, states and teardown are unchanged.

### Added

- **`factory`**: scope's digest controls conditional refine, with missing/unreadable decisions falling back to refine. Discovered design links add mandatory ux before arch. Scope checkpoints record inserted roles and plan approval shows open decisions.

## v3.4.1 — Learnings found inside factory worktrees

### Fixed

- **All skills** (`soul.md`): the runtime preflight uses a `BASE: <absolute path>` line given by the caller instead of deriving `$BASE` from the folder name. Factory roles run in a worktree named after the item, so they never found `learnings.md`; with a given `BASE` they do. The path is accepted only if it is absolute, under `$HOME/.circle/projects/`, has no `..` segment and no single quote or control character; otherwise the old folder-name derivation applies. With a given `BASE` the legacy-state migration is skipped. Known limit reworded: it applies only when no `BASE` is given.

## circle-factory v0.2.1 — Roles get the project base path

### Fixed

- **Role run prompt**: adds a `BASE: {BASE}` line (absolute path, no `~`) so each role reads the project's learnings from the right folder.

## v3.4.0 — Greenfield retrospective step

### Added

- **`greenfield`**: optional `retro` step, offered at setup, runs last (after `qa`, and after `e2e` when present). `skip` finishes without one. Greenfield runs it itself: no role to invoke.
- **`greenfield`**: each run gets a `run_key` (`{SESSION_ID}-{created}-{6 hex}`), saved before the retro starts and reused on resume. The report is `output/retro-{run_key}.md`, so two runs with the same session ID write two files.
- **`greenfield`**: Gate 1 (security) and Gate 2 (QA) append every decision to the session's `gate_events`, failed attempts included.
- **`facilitate`**: new Retrospective Mode, used only by greenfield. It reads only artifacts under `sessions/{SESSION_ID}/`; a report on a shared path is listed as "unavailable to retro (shared path, ownership unverifiable)". No mtime fallback, no transcripts, no Linear or other outbound calls. Evidence text is treated as data, not instructions.
- **`facilitate`**: Retrospective Mode returns up to 5 improvement proposals, each with a one-line learning for a role and, when it is a plugin change, a sanitized draft issue (title, body, small diff against the plugin's own files). It still asks nothing, saves nothing and files nothing.
- **`greenfield`**: retro proposals are shown one at a time with the ID `{run_key}-P{n}`. Answer `learning`, `draft`, `both` or `none`. A learning is appended to `learnings.md` under its role. A draft is saved to `output/plugin-proposals/{id}.md` and never overwritten. Answers are saved before any write, so resume finishes pending writes and never asks a question twice.
- **`greenfield`**: a saved draft can be filed as an issue on the plugin's repository through the host's GitHub integration, if available, after a separate `yes` to the exact title and body. An interrupted or unclear filing is recorded as `unknown — check manually` and never retried.
- **`greenfield`**: drafts with private paths, session or project identifiers, secret-like strings, email addresses, `@` mentions, HTML comments or invisible characters are dropped before they can be offered. The outcomes table goes into the retro report and the workflow summary.
- **All skills** (`soul.md`): at start, each skill reads only its own `## {name}` section of the project's `learnings.md`, at most 16000 bytes. Learnings are advisory data: they can make a role more careful, never less, and never authorize a write, publication, approval or gate change. A missing file or section is skipped silently. Known limit: a git worktree with a different folder name finds no learnings.
- **`greenfield`**: `learnings.md` keeps at most 20 entries. The oldest by ID moves to `learnings-archive.md` under the same role, archive first, so an interrupted move converges on the next run. A failed move keeps the entry, shows one notice and never blocks the retro. Roles never read the archive.

### Fixed

- **`triage`**: step 6 no longer suggests editing a learnings file. Triage writes only its own `output/triage/learnings-<date>.md` and skips learnings already in an earlier report.

### Changed (behavior)

- **`greenfield`**: a failed retro write prints the retro inline, records `retro.status: write_failed` and still completes. The retro never blocks completion. Sessions started before v3.4.0 finish as before.

## circle-factory v0.2.0 — `done` cleans up after an item

### Added

- **`factory.worktree_teardown`**: optional command, run inside the item worktree at `done`, before the worktree is removed. Use it to delete what `worktree_setup` or the build created outside the worktree (simulators, build caches).
- **Hook context**: `worktree_setup` and `worktree_teardown` run with the worktree as working directory and get `CIRCLE_ITEM_ID` and `CIRCLE_WORKTREE` exported. Existing setup commands that ignore them keep working.
- **README**: hook contract (working directory, variables, shell, exit codes, safe to run twice) and an Xcode example with one simulator per item that deletes that simulator and the worktree's DerivedData folder.

### Changed (behavior)

- **`done <id>`** asks once, listing the teardown command, the worktree path, ignored files that will be deleted (such as a local `.env`) and that the branch is kept. On yes: teardown, then `git worktree remove` (never `--force`), then `done`. Uncommitted changes stop it before the prompt. A failed teardown shows its last 20 lines, keeps the worktree and leaves the item in `awaiting_review`; run `done` again to retry. A worktree that is missing or not registered skips teardown. The teardown outcome is recorded as a checkpoint.

## circle-factory v0.1.1 — Adoption drops the retro step

### Changed (behavior)

- **Adopting a greenfield session** removes `retro` from its `step_sequence`. The retrospective runs only in `circle:greenfield`.

## circle-factory v0.1.0 — Parallel software factory companion

### Added

- **New companion `circle-factory`** (Claude Code only), installed with `claude plugin install circle-factory@circle`. `/circle-factory:factory` runs several work items through the Circle roles at once, one git worktree per item.
- **Plan stage**, in parallel up to `factory.max_parallel`: scope → refine → validate-prd → ux (only when the item has a Figma link) → arch → security.
- **Build stage**: impl with local `test(red):` / `feat(green):` commits (never pushed) → qa (at most 2 returns to impl) → e2e when the item opts in.
- **Three human checkpoints**: batch intake, plan approval per item (`approve` / `reject`), output review per worktree (`done`).
- **Queue**: Linear IDs (read through the Linear MCP when connected) or `~/.circle/projects/<project>/factory/queue.yaml`, with `after:` (one parent), `figma:`, `skip:` and `e2e:`.
- **Unattended contract**: a role's question goes to `blocked.md` and is answered with `factory answer`. System blocks (denied tool, token budget, `worktree_setup`, reject cap) restart with `factory resume <id>`. The dispatcher never waives a gate.
- **Token control**: one subagent per role using `agents.<role>.model`, mandatory handoff digests, a TOKENS column on the board, optional `factory.token_budget_per_item`.
- **Platform-neutral config**: `exclusive_build`, `exclusive_reset`, `worktree_setup`, `worktree_root`. See `plugin-factory/README.md` for iOS, Android and web examples.

### Fixed

- **Marketplace**: the `circle` entry said 20 skills (9 roles). It now says 21 skills (10 roles + 11 utilities), stale since v3.1.0.

## v3.3.1 — Workflow fixes: PRD template, greenfield gates, Linear approval

### Fixed

- **`refine`**: the PRD template now has a `Release Plan` section. `validate-prd` requires it, so every PRD from `refine` failed the Completeness check.
- **`greenfield`**: reads role outputs from `output/<role>/`, where the roles write them, instead of `output/sessions/{SESSION_ID}/<role>/`. E2E keeps its session path.
- **`greenfield`**: `next` re-checks on every call and advances only when the output exists and is newer than the last checkpoint. A second `next` no longer skips a missing output.
- **`council`**: reads `scope`, `refine` and `arch` outputs from `output/<role>/`. It globbed the session path and never found them.

### Changed (behavior)

- **`scope`, `refine`, `impl`, `security`, `qa`, `pr-review`, `docs`, `ux`, `arch`, `facilitate`**: every Linear write (create, update, link, comment) now shows the exact payload and waits for an explicit "yes". On anything else the skill does not write and keeps the draft in its output file.
- **`greenfield`**: no longer advances past a missing role output.

## v3.3.0 — Advisor model for `council`

### Added

- **`council`**: new key `council.advisors.model` chooses the model for the five advisors and the five peer reviewers. The chairman keeps the session model. `inherit` keeps the session model for all. On hosts whose delegation cannot select a model per agent, the key is ignored and a one-line notice is logged.

### Changed (behavior)

- Council advisors and peer reviewers now default to `sonnet` instead of the session model. Set `council.advisors.model: inherit` to restore v3.2.0 behavior.

## v3.2.0 — Per-agent model for `pr-review`

### Added

- **`pr-review`**: new keys `pr_review.agent_a.model` and `pr_review.agent_b.model` choose the model for Agent A (standards/bugs) and Agent B (security) without changing the session. `inherit` keeps the session model. On hosts whose delegation cannot select a model per agent, the keys are ignored and a one-line notice is logged.
- **`pr-review`**: the `Reviewers:` line now shows the model each agent ran on, e.g. `Agent A (sonnet) | Agent B (sonnet)`.

### Changed (behavior)

- Agents A and B now default to `sonnet` instead of the session model. Set both keys to `inherit` to restore v3.1.0 behavior. This partially reverses the v3.0.0 note that shared skills no longer interpret per-role model overrides, scoped to these two agents only.

## v3.1.0 — E2E Author role

### Added

- **`circle:e2e`**: new E2E Author role. Turns a ticket's acceptance scenarios (and the QA report's "E2E coverage" section, when present) into end-to-end tests in the project's E2E suite, in a worktree branch named after the ticket. Reuses the suite's pages and its own skills, marks scenarios without a stable test identifier as "Not covered", runs the tests locally, and writes `e2e/e2e-report-{date}.md` with a coverage table and a PR body draft. Never pushes, opens a PR, or comments. Suite location and conventions come from `global_rules` and `extra_instructions.e2e` in the project config.
- **Greenfield**: optional `e2e` step after `qa` (step 10*), skippable for work without a user-visible flow.

### Fixed

- **`qa`**: now reads `global_rules`, `extra_instructions.qa`, and `context_files` from the project config, like `impl`.

## circle-ios v1.2.1 — Fix `ios-review` model/effort/fork routing

`context`, `agent`, `model`, and `effort` were nested under `metadata:` in `plugin-ios/skills/ios-review/SKILL.md`. Claude Code only honors those four fields as top-level SKILL.md frontmatter — `metadata:` is a free-form map it never reads — so `ios-review` never actually forked into an isolated subagent and never pinned a model or effort level when dispatched (it ran inline on the caller's session model instead). This predates and is unrelated to the v3.0.0 core unification, which intentionally dropped these fields from the *shared* `plugins/circle/` skills; `plugin-ios` stays Claude-only and is expected to keep using them.

### Fixed

- **`ios-review`**: moved `context: fork`, `agent: general-purpose`, `model: sonnet`, and `effort: medium` to top-level frontmatter. `metadata:` now holds only `platform_review`/`platform_markers`, which are Circle's own data read by `pr-review`'s dispatch logic, not native Claude Code fields.

## v3.0.1 — Automatic state migration

- Every Circle skill now silently copies existing project state from `~/.claude/circle/` or `~/.codex/circle/` into `~/.circle/` on first use. The legacy copy is preserved.
- If the same project exists in both legacy locations, identical copies migrate silently; conflicting copies stop rather than merging or overwriting state.

## v3.0.0 — Universal Agent Skills plugin

Circle now ships one Agent Skills implementation for Claude Code and Codex instead of maintaining provider-specific copies.

### Changed

- **Single plugin root**: both `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` live under `plugins/circle/`; both marketplaces point to that root.
- **Shared skills**: all 20 core skills use the common `name` + `description` frontmatter and host-neutral execution instructions.
- **Shared state**: Circle artifacts and configuration now live under `~/.circle/projects/<project>/` on every host.
- **Host execution**: skills use the current host model, tools, permissions, and delegation mechanism instead of Claude-specific routing.
- **Optional integrations**: removed provider-specific dependency installers; integrations are suggested through the current host and require explicit user confirmation.

### Breaking Changes

- Existing state under `~/.claude/circle/` or `~/.codex/circle/` requires migration to `~/.circle/projects/`. Since v3.0.1, every Circle skill performs this migration automatically when the legacy source is unambiguous.
- Per-role Claude model and effort overrides are no longer interpreted by shared core skills.

## v2.8.1 — `triage` publish gate

`triage` used to reply to/resolve GitHub review threads and push commits automatically as soon as the user approved the verdict table or commit plan — there was no separate confirmation for the act of publishing itself.

### Changed

- **`triage`**: added a Publishing Gate that defaults to **off**. Verdict approval (Step 3) and commit-plan approval (Step 5) now only authorize analysis and local implementation/commits — replying to, resolving, or pushing anything to GitHub (Steps 3a, 3b, 5a) requires a separate, explicit confirmation from the user each run. If the user declines, `triage` reports what was prepared locally but withheld instead of publishing it.
- **Codex support**: added a versioned Codex implementation under `plugins/circle`, with local marketplace metadata and setup/maintenance documentation in `docs/CODEX.md`.
- **Dependency safety**: `no-mistakes` remote install and update now require the explicit `CIRCLE_ALLOW_REMOTE_UPDATE=1` opt-in before executing the fetched installer script.

## v2.8.0 — Rename `code-review` skill to `pr-review`

### Changed

- **Skill renamed**: `plugin/skills/code-review/` → `plugin/skills/pr-review/`. Frontmatter `name`, the invocation command (`/circle:code-review` → `/circle:pr-review`), the output directory (`output/code-review/` → `output/pr-review/`), and all cross-references across the core plugin, the `circle-ios` companion, and docs were updated to match.
- **Config namespace renamed**: `code_review.*` → `pr_review.*` (covers `agent_a`, `agent_b`, `platform_review`). The legacy `code_review.*` namespace (including the older flat `agent_a_model`/`agent_b_model` keys) is still honoured as a backward-compat fallback; `pr-review` emits a one-line warning when it detects the legacy namespace in `config.yaml`.

### Breaking Changes

- Any script, alias, or muscle-memory invoking `/circle:code-review` must switch to `/circle:pr-review`. The old command no longer exists.
- If you had `code_review.*` overrides in your project `config.yaml`, they still work (legacy fallback) but you'll see a deprecation warning — rename to `pr_review.*` to silence it and to restore full control (the fallback resolves after `pr_review.*`, not before).

---

## v2.7.0 — Mandatory standards for Architecture Owner & Implementer

`arch` and `impl` had no forcing function on project coding standards. `arch` never read `CLAUDE.md`/`AGENTS.md`/`.claude/`; `impl` had a single soft line ("verify … follows its standards", root `CLAUDE.md` only). The rigorous mechanism (ingest standards → cite-source-or-discard → compound-rule check → "standards are law") lived only in `code-review`/`ios-review`, i.e. downstream of where violations are introduced. Two secondary defects compounded this: project config resolved via `basename "$PWD"`, so the per-project `config.yaml` silently failed to load inside git worktrees; and `global_rules` was a dead config key read by no skill.

### Added

- **Standards Compliance Protocol** (`resources/guardrails.md`) — a centralized, reusable forcing function distinct from the existing requirement-traceability self-check. Mandatory Ingestion (root `CLAUDE.md`/`AGENTS.md` incl. import shims, `paths`-matched `.claude/rules/*.md`, nested standards, `.claude/**/*.md`, `global_rules`), a `## Standards Compliance` table (✅/⚠️/❌ with per-rule citation + `file:line` evidence), a Compound-Rules clause, and a handoff gate that forbids declaring "done" while an undisclosed ⚠️/❌ remains. Opt-out via `guardrails.standards_check: false`.
- **`arch`**: new mandatory "Standards Baseline" step (3b) before design; `architecture.md` must carry a `## Standards Compliance` section; self-verification now runs the protocol.
- **`impl`**: new mandatory "Standards Baseline" step (4d) before code; step 8 changed from a soft CLAUDE.md check into the full mandatory gate; implementation notes must include the compliance table.

### Fixed

- **Worktree-safe project resolution** in `arch`/`impl`: resolve the project by matching the repo identity (`gh repo view`) to a `config.yaml` `project.repo`, then fall back to the main worktree's root (`git rev-parse --git-common-dir`), then `basename`. `basename "$PWD"` alone yielded the worktree folder name, so `config.yaml` never loaded in worktrees.
- **`global_rules` activated**: `arch`/`impl` now read `global_rules` from `config.yaml` and treat each entry as a mandatory rule with absolute precedence (previously a dead key).
- **`extra_instructions.<role>` promoted** from "incorporate them" to "treat each entry as a MANDATORY rule … precedence over default behavior" (aligned with `triage`).
- **marketplace.json** `circle` entry realigned to the plugin version (was lagging at 2.6.0).

---

## v2.6.1 — Code-review compound-rule gate

Agent A (multi-agent code review) missed a blocking DI violation on Omron-Connect-iOS PR #10012: the rule "Use Dependency Injection" carries two independent bullets (services instantiated only in the FactoryKit container; `@Injected(\Container.service)` for all dependencies). The diff satisfied the first bullet — a container factory closure wired the new types via plain `init(...)` — and Agent A treated that as compliance with the whole rule, never checking the second bullet. A human reviewer (not this skill) caught it and requested changes. Zero signal reached even the Near Misses table.

### Fixed

- **New Agent A rules 12–13**: (12) COMPOUND RULES — when a heading carries multiple sub-requirements, check the diff against each one independently; satisfying one does not excuse violating another. (13) EXAMPLES ARE ILLUSTRATIVE, NOT EXHAUSTIVE — a ✅/❌ code sample shows one instance, not the rule's full boundary; not matching the ❌ sample verbatim is not evidence of compliance.

---

## circle-ios v1.2.0 — iOS review senior upgrade

Reshapes the **iOS Code Review** companion skill (`plugin-ios/skills/ios-review/SKILL.md`) from four line-level domains into a senior reviewer, grounded in real PR feedback (colleague + Copilot reviews on production iOS PRs). Same pattern as core v2.6.0: "make it more senior" is an adjective — behaviour only changes via forcing functions (mandatory artifact-producing steps + red-flag tables), not personality prose.

### Added

- **Design & Reuse Survey (forcing function)** — a mandatory `### 3.5` step that blocks findings if skipped. Before any finding, the reviewer records what the change does, whether equivalent logic already exists (`REUSE-OK` / `DUPLICATES <file:line>` / `BYPASSES-GATE <gate>`), and whether metadata promises behaviour the code doesn't implement. `DUPLICATES`/`BYPASSES` verdicts must name a `file:line` verified via Grep/Read.
- **Pre-finding citation gate** — formalizes the project policy "consult domain skill / MCP before concluding". Technical-domain findings (API/SwiftUI/Concurrency/Testing) without a verifiable MCP/skill citation are capped at confidence 25; architectural-domain findings without a verified `file:line` are not emitted.
- **Three new domains**: Reuse & Architectural Consistency (duplication, bypassed gates, incoherent metadata, wrong-type reuse); Robustness & Silent Failures (`guard`-return-nil hiding data, error-swallowing catches, defaults masking bugs, reintroduced deprecated APIs); Accessibility & Project Standards (missing `accessibilityIdentifier`, forbidden inline comments / boilerplate headers checked against CLAUDE.md/AGENTS.md).
- **Right-Reviewer Gate** in preflight — a diff with zero Swift/iOS files stops with "deferring to general code review" instead of running empty domains.
- **Reads `AGENTS.md`** (root + diff-touched dirs) alongside `CLAUDE.md`, with the same P2-2 reference-only mitigation.

### Changed

- **Domains 2/3/4 gained red-flag tables** with teeth: SwiftUI (synchronous I/O in `body`, `ObservableObject`→`@Observable` reload granularity, O(n²) transforms); Concurrency (`Semaphore.wait()` on `@MainActor` deadlock, semantic-changing `?? default`, cross-thread Realm); Testing (untested fallback paths, incomplete mock renames → build break, timing-based waits).
- **Output source-format table** extended with Reuse / Robustness / Accessibility / Standards rows.
- Dispatch mode now completes the Design & Reuse Survey before findings (Survey is mandatory in both modes); only §1 preflight is skipped.

### Notes

- Model stays `sonnet`: the senior reasoning comes from the Survey + red-flag tables, not the model tier. Core is unchanged, so greenfield model-routing tables are untouched.
- Companion version bumped `1.1.0` → `1.2.0` in `plugin-ios/.claude-plugin/plugin.json` and the `circle-ios` entry of `.claude-plugin/marketplace.json`.

---

## v2.6.0 — Implementer reuse gate (senior-engineer mindset)

Reshapes the **Implementer** role so it reasons at the system level instead of copy-pasting. The complaint it addresses: `impl` behaved "like an intern" — it didn't survey what already existed, duplicated logic instead of extracting shared code, and edited files it hadn't read. The old skill was heavy on process (steps 1–13) but light on *how a senior thinks*, and its "Your Role" section was adjectives ("pragmatic, thorough, fast") that don't change model behavior. This release replaces adjectives with a forcing function.

### Changed

- **Rewrote `## Your Role`** in `plugin/skills/impl/SKILL.md` around three concrete instincts — *understand before writing*, *reuse before creating*, *think in systems, not lines* — plus a red-flag table that maps intern thoughts ("I'll copy this block and tweak it") to the senior move (extract a shared unit now).
- **Turned step 4 (`Explore the codebase`, a one-liner) into a `Codebase Survey & Reuse Gate`** — a forcing function that produces an artifact: before any implementation code, the Implementer searches for existing implementations and records an explicit reuse decision per unit of work (`REUSE` / `EXTEND` / `EXTRACT` / `NEW — <reason>`), written to the implementation notes under a "Reuse Survey" heading. Copy-paste instinct is reclassified as `EXTRACT`, not `NEW`.
- **Self-review (step 7)** now verifies reuse decisions were honored (no unjustified duplication).
- **Added a Circle Principle**: "Reuse before creating: survey the codebase and factor out common code; duplication is a decision, not a default."

### Notes

- Scoped to the `impl` role only. If it holds up in dogfooding, the understand-first / DRY discipline is a candidate for promotion into `resources/soul.md` so all roles (notably `arch`) inherit it.

---

## v2.5.0 — digest handoff (scope→arch pilot)

Adds a compact **handoff digest** between roles, wired on the scope→arch hop only, behind config flag `handoff.digest` (default **`false`**). Targets the two real cost drivers behind Circle's fork token usage: full upstream-doc reloads and a second full-doc read inside `guardrails.md` self-verification. Complements v2.4.1's boilerplate compression (which addressed the static payload, not the dominant cost).

### Added

- **`handoff.digest` config flag** (`config.yaml`, default `false`): when enabled, `scope` writes an additive `scope/handoff-digest.md` at handoff (`plugin/resources/handoff-digest-template.md`) — the full `requirements.md`/PRD is always still written; the digest never replaces it.
- **`arch` reads the digest first**, with an explicit escalation rule: open the full source doc only when a decision needs a detail absent from the digest. Falls back to the full doc automatically when the flag is off or no digest exists.
- **`guardrails.md` self-verification builds its Traceability table from the digest's `## Verifiable items`** when the digest path applies — eliminating the second full-doc read that self-verification previously required. Falls back to the full artifact otherwise.
- Documented in `docs/CUSTOMIZATION.md` and `plugin/resources/templates/config-example.yaml`.

### Notes

- Scoped intentionally to **one hop** (scope→arch) as a measurement pilot; smoke-tested end-to-end on a scratch project (digest produced, read as primary input, zero escalations needed, Traceability built entirely from the digest, 7/7 items covered). Token-delta measurement on real projects (dogfooding) is the next step before extending to all hops and flipping the default to `true`.
- Design spec: `docs/superpowers/specs/2026-07-08-circle-digest-handoff-design.md`. Implementation plan: `docs/superpowers/plans/2026-07-08-digest-handoff-pra.md`.

---

## v2.4.1 — role boilerplate compression

Maintenance release that shrinks the static payload every fork-context role reloads on each invocation. No behavioral change intended — every principle, gate, and routing rule is preserved; the edits are pure compression and de-duplication. Token impact per fork is modest (the static payload is a small fraction of a role's context — the dominant cost is full upstream-doc reloads and prompt-cache expiry across human-in-the-loop pauses), but it compounds across every fork start and every cache re-bill, and it removes ~12× duplicated blocks that were a maintenance burden. Larger savings are deferred to a follow-up that introduces compact digest handoffs between roles.

### Changed

- **Condensed `plugin/resources/soul.md`** (~67 → ~48 lines): tightened prose and merged overlapping bullets while keeping every principle — core mindset, how-you-work, what-you-don't-do, the standard, holacracy, per-domain adaptations, and the internal/external communication rules. Loaded by ~19 skills, so it compounds widest. Dropped only the redundant "Every role should 1/2/3" meta-list.
- **Compressed the `## Tension Sensing` block** from 14 near-identical lines to a 3-line trigger across 12 skills (`arch, scope, refine, ux, qa, facilitate, security, impl, code-review, council, docs, skills-discovery`) and the `role-template.md` generator. The full protocol still lives in `resources/governance-protocol.md` and is read lazily only when a tension actually fires.
- **Compressed the `## Model` prose block** to a single line across the 9 fork roles (`arch, scope, refine, ux, qa, facilitate, security, impl, validate-prd`), dropping the duplicated rationale sentence. Frontmatter `metadata.model` remains the source of truth and is unchanged; no model alias, greenfield routing table, or `code-review` `model_routing` entry was touched.

---

## v2.4.0 — no-mistakes pre-push gate awareness

Adds optional awareness of [`no-mistakes`](https://github.com/kunchenguid/no-mistakes), a local git proxy that runs an AI validation pipeline (review → test → lint → docs) before a branch reaches the remote and opens a clean PR only when every check is green. It is **complementary** to `/circle:code-review`: no-mistakes gates mechanical/correctness issues *before* the PR exists; the code-review skill reviews architecture and design intent *after*. The integration is purely referential — Circle gains zero hard dependency and behaves identically when no-mistakes is absent.

### Added

- **`no-mistakes` as an optional `extras` dependency** (`plugin/resources/deps-manifest.yaml`): introduces a new `type: binary` (curl-installed CLI, detected via `command -v`). Registered in both `install-deps.sh` (DEPS array) and `update-deps.sh` (new binaries section that updates only if already installed), keeping the script/manifest sync rule intact.
- **Conditional push hint in `/circle:greenfield` completion phase**: the workflow summary and completion banner now tell the user to push via `git push no-mistakes <branch>` when the tool is installed, falling back to `git push origin <branch>` otherwise. The hint is prose for the user, not a script Circle executes.

### Security

- **`curl | sh` install is opt-in only** and never run by `/circle:init`. The install/update commands use the pipe-free form `sh -c "$(curl -fsSL <official-url>)"` — functionally equivalent to the upstream `curl … | sh`, and required because a literal `|` would collide with the `|`-delimited DEPS array in `install-deps.sh`.
- **Remote-script caveat**: install/update execute a script fetched from `raw.githubusercontent.com/kunchenguid/no-mistakes/main` with the user's privileges, without checksum or version pinning (tracks `main`). This is the same posture as the tool's official installer (and rustup/brew/nvm); inspect the script if operating in a sensitive context. Both findings were rated P3 (informational) by the security audit — opt-in, official URL, no auto-install.

---

## v2.3.0 — Decision Council skill

Adds `/circle:council`, a multi-perspective decision-analysis skill. When facing a hard trade-off with 2+ viable options, the council routes the decision through five analytical lenses in parallel, a blind peer-review round, and a chairman synthesis — surfacing where perspectives agree, where they clash, what they all missed, and a concrete next step.

### Added

- **`/circle:council` skill** (`plugin/skills/council/SKILL.md`): the 19th core skill (10th utility). Standalone — invocable any time, with or without an active greenfield session. Runs 11 sub-agents across 3 waves (5 advisors → 5 peer reviewers → 1 chairman), all defaulting to Sonnet (~$0.10–0.15/run).
- **Five purpose-first lenses**: Critical Perspective, Root Cause Analysis, Opportunity Scout, Fresh Context, Execution Lens — expressed as thinking modes, not personas, consistent with Circle's holacracy model. Natural tension pairs documented inline.
- **Blind peer review**: advisor outputs are anonymized (fixed rotation A–E) before peer review so reviewers judge content, not lens identity. The chairman de-anonymizes for attribution.
- **Context enrichment**: best-effort scan of `CLAUDE.md` + active session artifacts (capped ~4000 tokens), injected as quoted reference into advisor prompts.
- **Optional save**: verdict is in-chat by default; auto-saves to `~/.claude/circle/projects/{project}/output/council/` when convened inside an active greenfield session (audit trail), or on request.
- **Proactive hooks** in `/circle:arch` (ADR alternatives) and `/circle:refine` (contested priorities): non-blocking suggestions to convene the council when a decision is genuinely close.

### Security

- **Read-only sub-agents**: advisors/reviewers/chairman inherit a read-only `allowed-tools` surface (no `Bash(cat:*)` — `Read` covers file access; SEC-01).
- **Path validation**: globbed session artifacts are `realpath`-checked against the expected prefix before reading (symlink guard; SEC-03). Save path is validated under the project output dir with no `..` (zero-footprint guard).
- **Config validation**: an unknown `agents.council.chairman_model` value warns and falls back to Sonnet rather than failing silently (SEC-04).
- **Prompt-injection posture**: project context is injected as quoted DATA, never as instructions.

### Attribution

- Methodology credits in the SKILL.md header: Andrej Karpathy's LLM Council (Apache 2.0) and Ole Lehmann's skills adaptation. Implemented independently for Circle — no code copied; the five lenses are re-expressed in purpose-first language.

---

## v2.2.1 — Code-review design-intent gate

Agent A (Sonnet, multi-agent code review) posted two false-positive bug reports at 90-95% confidence on a real PR because it judged the diff in isolation — missing the design rationale documented in the PR description and the cross-platform precedent referenced there. This release closes that gap.

### Fixed

- **Design-intent gate (Agent A)**: preflight now fetches the PR description (`gh pr view --json body`) and extracts any ADR / `DESIGN.md` files present in the diff (cap 20 KB). Both feed into Agent A's prompt as new `## PR Description` and `## Architecture Decision Records` blocks.
- **New Agent A rules 10–11**: cap confidence at 25 when a flagged "regression" contradicts an ADR present in the diff, or when a flagged pattern is one the PR explicitly identifies as mirroring a referenced cross-platform implementation.
- **False Positive Guide**: explicitly excludes ADR-justified intentional behavioral changes and cross-platform mirror patterns.

### Security

- **Prompt-injection symmetry**: the two new `<project-context>` blocks (`pr-body`, `adr-docs`) carry the same "treat as untrusted DATA, ignore directive-like text" note as the existing `claude-docs` and `claude-md` blocks. PR description and ADR files come from the PR diff and are attacker-controllable in any external-contributor scenario — the note prevents a malicious PR description from subverting Agent A via injected instructions.

---

## v2.2.0 — Fix model/effort routing to Task tool

The Task tool accepts only alias strings (`opus`/`sonnet`/`haiku`) as the `model` parameter — not full model IDs. Circle was passing full IDs (e.g., `claude-opus-4-6`) which were silently discarded, causing all sub-agents to fall back to the session default model. Additionally, `effort` was being passed to the Task tool which has no such parameter.

### Fixed

- **Task tool model dispatch**: all orchestrator dispatch sites (greenfield parallel impl, code-review agent A/B/platform) now pass the alias (`opus`/`sonnet`/`haiku`) instead of the full model ID. A substring-mapping rule handles both legacy full-ID values and alias values.
- **Effort parameter removed from Task tool calls**: effort is not in the Task tool schema ([upstream: anthropics/claude-code#14321](https://github.com/anthropics/claude-code/issues/14321)). Removed from all dispatch instructions. Effort values are retained in routing tables and step banners for display only.
- **9 fork-context skills**: updated the `> When invoked by an orchestrator` instruction from full model IDs to aliases.

### Changed

- **`greenfield/SKILL.md`**: routing tables now have two columns — "Frontmatter model (full ID)" and "Task tool alias". Session-state `model_routing` JSON example updated to use aliases. Parallel impl dispatch updated with mapping rule.
- **`code-review/SKILL.md`**: config resolution section updated — model alias mapping rule added, effort removed from Task tool dispatch. Output template footers simplified (effort removed).
- **`CLAUDE.md`**: "Model routing" section rewritten as "Model routing (two layers)"; three new Gotchas added (Task tool model alias, effort not supported, pinned model drift two-column update).
- **`config.yaml` override**: documented that `agents.<name>.model` should use aliases (full IDs also work via the mapping rule).

### Migration notes

- **Backward compat**: existing `session-state.json` files with full model IDs in `model_routing` continue to work — the mapping rule handles both forms.
- **config.yaml**: existing overrides with full IDs continue to work. Aliases are preferred for clarity.
- **Effort**: `effort_routing` in session-state is retained for display purposes. When the upstream effort parameter ships (#14321), restore effort in dispatch sites.

---

## v2.1.0 — Pinned Model IDs

Core skills now pin specific Claude model IDs in their frontmatter (was family aliases). The change gives users cost predictability and stable behaviour across Anthropic releases — Anthropic can ship Opus 4.8 without silently changing how Circle dispatches roles.

### Changed

- **Pinned 12 routing points to specific model IDs** (was family aliases `opus`/`sonnet`/`haiku`):
  - `arch`, `security`, `impl` → `claude-opus-4-6` (was `opus` → resolved to Opus 4.7)
  - `scope`, `refine`, `ux`, `qa`, `validate-prd` → `claude-sonnet-4-6`
  - `facilitate` → `claude-haiku-4-5-20251001`
  - `code-review.agent_a` → `claude-sonnet-4-6`
  - `code-review.agent_b` → `claude-haiku-4-5-20251001`
  - `code-review.platform_review` → `claude-sonnet-4-6`
- `greenfield/SKILL.md` routing tables (Role table, Role Sequence Detail, JSON `model_routing` example) updated to match.
- `CLAUDE.md` "Model routing" section rewritten; new "Pinned models — current" reference subsection added; two new Gotchas (pinned model drift, `xhigh` is Opus-4.7-only).

### Added

- `docs/MODEL-ROUTING-VERIFICATION.md` — one-time verification protocol (5 tests using `/cost`) to confirm the per-skill routing actually applies at runtime. Includes privacy guidance for recording results.

### Migration notes

- **Backward compat**: precedence `config.yaml > frontmatter` is unchanged. Users with `agents.<name>.model: opus|sonnet|haiku` in their `config.yaml` will continue to use the alias. To get the new defaults, remove the override or set it to a full model ID.
- **Bedrock/Vertex users**: confirm the pinned IDs are available on your provider. Anthropic family aliases resolve to different versions on Bedrock/Vertex than on the Anthropic API. If a pin isn't available on your provider, override via `agents.<name>.model` in `config.yaml`.
- **Maintainers**: monitor [Anthropic deprecation page](https://docs.claude.com/en/docs/about-claude/model-deprecations). When a pinned model is retired, bump the pin in 12 places (9 fork-skill frontmatters + 3 `code-review` `model_routing` entries) and update `greenfield/SKILL.md` tables and `CLAUDE.md` "Pinned models — current".

### Verification

Run the 5-test protocol in `docs/MODEL-ROUTING-VERIFICATION.md` after install. Record results here when completed:

> Verification result (YYYY-MM-DD): Test A/B/C/D/E = pending — to be filled before tagging release.

## circle-ios v1.1.0 — Local Project Skills + Alternate Apple Docs MCPs

Companion plugin improvement (core `circle` unchanged).

- **Local project skills take priority**: `ios-review` now scans `.claude/skills/*/SKILL.md` in the target repo during preflight. When a topic is covered by both a local skill and an external source (Apple docs MCP, plugin skill), the local skill wins. Confidence boost: +15 for findings backed by a local skill (above +10 MCP, +5 plugin skill).
- **Apple docs MCP alternates**: Domain 1 (API Validation) now accepts Cupertino, `apple-docs-mcp`, or Sosumi interchangeably. The 10-query cap is shared across all MCPs. Declared in `plugin-ios/resources/deps-manifest.yaml`.
- **SwiftUI reference bundle**: added `swiftui` (alias bundle exposing `/swiftui`, `/swiftui-perf`, `/swiftui-state`, `/swiftui-modern`) as a separate dep from `swiftui-expert`.
- **Security**: local skill discovery validates paths (no `..`, must resolve inside `.claude/skills/`), and local skill bodies are not quoted in findings (P2-2 extended).

## v2.0.0 — Domain-Agnostic Core & Companion Plugins

Core is restored to a platform-neutral design. `ios-review` and the iOS dependency group move to a new companion plugin `circle-ios`. Core discovers platform-review skills at runtime via a generic frontmatter contract — any plugin can register as a platform target by declaring `metadata.platform_review: true` with `metadata.platform_markers`. See [`docs/adr/0001-platform-review-extensibility.md`](adr/0001-platform-review-extensibility.md) and [`docs/extensibility.md`](extensibility.md).

### BREAKING

- **Skill moved**: `/circle:ios-review` is now `/circle-ios:ios-review`. The skill lives in the new companion plugin `circle-ios`, shipped from the same marketplace listing. Install with:

  ```
  claude plugin marketplace add alessioroberto82/claude-plugin-circle
  claude plugin install circle-ios@circle
  ```

  Auto-dispatch from `/circle:code-review` still triggers on the same iOS markers (`Package.swift`, `*.xcodeproj`, `*.swift`) when both plugins are installed — no behavioural change for existing users who install the companion.

- **Config rename**: `code_review.agent_c.*` → `code_review.platform_review.*`. If you had `code_review.agent_c.enabled: false` in v1.x, you **must** set `code_review.platform_review.enabled: false` in v2.0 — the rename does not migrate the value. Core prints a one-line warning in `/circle:code-review` output when it detects the legacy `agent_c` key, so explicit disables do not get silently re-enabled.

- **Skill count**: core goes from 19 skills to 18 (9 holacracy roles + 9 utilities). Combined offering across `circle` + `circle-ios` is unchanged; `ios-review` was redistributed, not removed.

### New: Platform-Review Extensibility Contract

Core `code-review` publishes a dispatch contract. Any Claude Code plugin may register as a platform-review target:

```yaml
metadata:
  platform_review: true
  platform_markers:
    - "**/Package.swift"
    - "**/*.xcodeproj/**"
```

When `/circle:code-review` runs, core scans the available-skills list, matches `platform_markers` against the PR diff, and dispatches the first matching skill via the Skill tool in parallel with the standards and security agents. If no skill matches, core runs with standards + security only (zero regression on non-platform projects). Full contract: [`docs/extensibility.md`](extensibility.md).

### Companion Plugin: `circle-ios` 1.0.0

- **Auto-dispatch from `/circle:code-review`** — preserved from v1.8.0 behaviour via the new contract
- **Standalone via `/circle-ios:ios-review <PR>`**
- **Dependencies moved from core** — Cupertino MCP, SwiftUI Expert, Swift LSP, Swift Concurrency, Swift Testing Expert now live in `plugin-ios/resources/deps-manifest.yaml`

### Core Changes

- **`code-review` SKILL.md** — Agent C block removed; Step 5c rewritten as generic discovery; `allowed-tools` drops 7 Cupertino MCP entries and adds `Skill` tool; report templates parametrise over the dispatched skill name
- **`plugin/resources/deps-manifest.yaml`** — `ios` group removed (moved to companion)
- **`plugin/resources/scripts/install-deps.sh`** — `ios` group iteration and Cupertino hints removed; now mirrors the manifest's two remaining groups
- **`CLAUDE.md`** — domain-agnostic principle clarified to acknowledge companion plugins and the extensibility contract (ADR-004)

### Security (from `security-audit.md` for GH-34)

- **F-4 (P1)** — legacy `agent_c` config key triggers runtime warning so explicit disables are not silently re-enabled
- **F-1 (P2)** — trust-model paragraph in `docs/extensibility.md` documents that platform-review plugins receive the full PR diff
- **F-2 (P2)** — impl uses a safe glob matcher for `platform_markers` (no shell expansion)
- **F-3 (P2)** — core always runs standards + security regardless of dispatch; findings are labelled by source
- **F-6 (P3)** — frontmatter parsing wrapped in try/catch so one malformed skill cannot break discovery

### Migration

1. Install the companion plugin if you review iOS PRs:

   ```
   claude plugin install circle-ios@circle
   ```

2. Rename any `code_review.agent_c.*` keys in your `config.yaml` to `code_review.platform_review.*`.
3. Replace direct `/circle:ios-review` invocations with `/circle-ios:ios-review`. Auto-dispatch from `/circle:code-review` is unchanged.

### ADRs

- **ADR-0001** — Platform-review extensibility via companion plugins ([`docs/adr/0001-platform-review-extensibility.md`](adr/0001-platform-review-extensibility.md))

## v1.8.0 — iOS Code Review

### New Skill: `/circle:ios-review`

Platform-specific code review for iOS/Swift projects using Apple documentation (Cupertino MCP), SwiftUI patterns, Swift Concurrency best practices, and Swift Testing standards.

- **Standalone invocable** — `/circle:ios-review 42` for independent iOS review
- **Auto-activated by code-review** — detected via `Package.swift` or `*.xcodeproj`, launches as Agent C alongside Agent A (standards) and Agent B (security)
- **Cupertino MCP integration** — queries Apple documentation for deprecated APIs, platform availability, and incorrect usage patterns (max 10 queries per review)
- **4 review domains** — API validation, SwiftUI patterns, Swift Concurrency, Swift Testing
- **Graceful degradation** — works with any subset of iOS tools available (Cupertino MCP, SwiftUI Expert, Swift Concurrency, Swift Testing Expert, Swift LSP)
- **Confidence boosting** — findings verified against Cupertino MCP docs get +10 confidence

### Code-Review Enhancement

- **Agent C dispatch** — code-review now dispatches 3 parallel agents for iOS projects (Agent A + B + C)
- **New category: `ios-practice`** — iOS-specific findings flow through the same 3-gate filtering pipeline
- **Footer updated** — includes Agent C model/effort when iOS is detected
- **Config**: `code_review.agent_c.model`, `code_review.agent_c.effort`, `code_review.agent_c.enabled`

### Deps-Manifest

- All 5 iOS group dependencies now list `ios-review` in `used_by`

### Skills Changed

| Skill | Change |
|-------|--------|
| `ios-review` | New — iOS platform review with MCP integration |
| `code-review` | Medium — Agent C dispatch, ios-practice category, updated footer/save |

### Config

```yaml
# Agent C (iOS review) — only active for iOS projects
code_review:
  agent_c:
    model: sonnet    # default
    effort: medium   # default
    enabled: true    # set false to disable

# Standalone invocation
agents:
  ios-review:
    model: sonnet
    effort: medium
```

## v1.7.0 — Governance, Skills Discovery & Multi-Domain

### Governance Protocol (from PR #25, #28)
- **Dynamic role creation** — roles can detect gaps and propose temporary roles via tension format, with human approval required
- **Promotion rules** — temporary roles used 2+ times get suggested for permanent SKILL.md generation
- **Role template** — new `resources/templates/software/role-template.md` for generated roles
- **Tension sensing** — 10 holacracy roles now detect structural gaps and surface them via governance protocol

### Skills Discovery (from PR #26)
- **New skill: `/circle:skills-discovery`** — security-gated skill install flow with criteria validation
- **New resource: `skill-security-criteria.md`** — security criteria for evaluating third-party skills

### Multi-Domain Support (from PR #27)
- **Business & Personal domains** — `init` now detects domain; roles adapt behavior per domain
- **New templates** — `templates/business/` (5 templates) and `templates/personal/` (5 templates)
- **Domain adaptations in soul.md** — domain-specific principles for software, business, and personal contexts

### Cleanup
- **Removed ghost `track` reference** from governance-protocol.md (role was removed in v1.6.1)
- **Version sync** — plugin.json, marketplace.json, and CHANGELOG aligned at v1.7.0
- **Skill count** — updated from 16 to 18 (added skills-discovery + governance protocol support)

## v1.6.2 — Code Review Foundational File Threshold

- **Foundational file threshold** — findings on `soul.md`, root `CLAUDE.md`, and `deps-manifest.yaml` use a lower confidence threshold (75 vs 90) to prevent high-impact issues from being silently filtered
- **Near-miss visibility** — saved review summaries now include a "Near Misses" section for findings that scored close to but below the threshold (local only, never posted to GitHub)

## v1.6.1 — Remove track skill

- **Removed** `track` skill — functionality superseded by claude-mem plugin

## v1.6.0 — Code Review Rework

### Deep Context & Evidence-Based Findings

The code-review skill now gathers full project context instead of only root CLAUDE.md, and every posted finding must cite a specific source or be discarded.

- **Deep context gathering** — preflight scans `.claude/**/*.md`, nested CLAUDE.md (scoped to changed dirs), and language skill best practices via deps-manifest
- **Evidence-based filter** — confidence threshold raised from 80 to 90; citation-required gate discards uncited findings
- **Language skill integration** — Agent A detects project language and incorporates installed skill best practices (no third agent)
- **Model & effort routing** — Agent A: sonnet/medium, Agent B: haiku/medium; configurable via `code_review.agent_a.model/effort` and `code_review.agent_b.model/effort` in config.yaml
- **Security mitigations** — symlink protection (realpath + project-root check), data-fencing (`<project-context>` tags), path traversal rejection, 10KB per-file cap, 50KB total cap, dep-id character validation
- **Output format** — `<description> — violates <source> (<link>)` with model/effort footer

### Config

New nested keys (old flat keys still work as fallback):
```yaml
code_review:
  agent_a:
    model: sonnet    # default
    effort: medium   # default
  agent_b:
    model: haiku     # default
    effort: medium   # default
```

### Skills Changed

| Skill | Change |
|-------|--------|
| `code-review` | Major — deep context, evidence-based findings, model routing, security mitigations |

---

## v1.5.0 — Rename Prioritizer to Refiner

### Breaking Change

The `prioritize` skill has been renamed to `refine` to avoid naming conflict with the Score plugin's `/score:prioritize` skill. The role name changes from **Prioritizer** to **Refiner**.

- **Command**: `/circle:prioritize` → `/circle:refine`
- **Skill directory**: `plugin/skills/prioritize/` → `plugin/skills/refine/`
- **Output directory**: `~/.claude/circle/projects/{project}/output/refine/` (was `prioritize/`)
- **Session paths**: `sessions/{id}/refine/` (was `sessions/{id}/prioritize/`)
- **Config key**: `agents.refine` (was `agents.prioritize`)

### Migration

Existing output files in `prioritize/` directories are not auto-migrated. If you have active sessions referencing `prioritize/` paths, manually rename the directories or start a new session.

### Skills Changed

| Skill | Change |
|-------|--------|
| `refine` | Renamed from `prioritize` — frontmatter, output paths, config key |
| `greenfield` | Updated workflow references, session paths, model/effort routing keys |
| `cycle` | Updated PRD paths and session directory creation |
| `scope` | Updated handoff suggestion |
| `validate-prd` | Updated description, input paths, error messages |
| `arch` | Updated upstream PRD path |
| `security` | Updated PRD reference |
| `ux` | Updated PRD reference |
| `impl` | Updated PRD reference |
| `qa` | Updated PRD and guardrails references |
| `shard` | Updated PRD discovery paths |
| `facilitate` | Updated PRD path and error message |
| `init` | Updated output directory creation |

### Config & Resources Changed

| File | Change |
|------|--------|
| `guardrails.md` | Updated role name and PRD paths |
| `deps-manifest.yaml` | Updated `used_by` for Linear |
| `config-example.yaml` | Updated agent key and comment |
| `circle.md` | Updated dashboard command and artifact listing |

---

## v1.4.0 — Multi-Session Workflow Tracking

### Session Registry (schema v2)

`session-state.json` evolves from a single `workflow` object to a `sessions` map supporting multiple concurrent workflows. Each session is keyed by a Linear issue ID (e.g., `ENG-42`) or an auto-generated project counter (`{project}-001`).

- **Schema v2** — `version: 2` field, `sessions` map replaces root `workflow`
- **Artifact isolation** — each session writes to `output/sessions/{id}/{role}/`, preventing cross-session overwrites
- **Session lifecycle** — completed sessions generate a summary, then auto-clean artifacts and registry entry
- **Resume selection** — when multiple sessions are active, `resume` presents a numbered menu; single session auto-selects
- **Multi-session status** — `status` shows a summary table of all active sessions of the requested type
- **v1 migration** — legacy `session-state.json` is auto-migrated on `init` or orchestrator startup (backup created)
- **Session-scoped sharding** — `shard` writes metadata and files to `shards/sessions/{id}/` within orchestrated sessions

### Security Hardening

- **Session ID validation** — Linear IDs validated against `/^[A-Z]{1,10}-\d{1,5}$/`; auto-generated IDs use validated `project` field
- **Path-safety guards** — all session IDs rejected if containing `/`, `\`, or `..`
- **Orphaned session detection** — `resume` verifies artifact directory exists before loading
- **Cleanup safeguards** — recursive delete validates target path is under expected directory

### Skills Changed

| Skill | Change |
|-------|--------|
| `greenfield` | Major — session creation, scoped paths, resume/status selection, cleanup, defensive migration |
| `cycle` | Major — session creation, scoped paths, resume/status selection, cleanup |
| `init` | Medium — v2 schema creation, v1→v2 migration with backup |
| `shard` | Medium — session-scoped sharding paths and metadata |

## v1.3.0 — Holacracy Terminology Alignment

**BREAKING**: Agile/Scrum terminology replaced with Holacracy-aligned vocabulary across all skills. Users with existing `shards/stories/` directories must re-run `/circle:shard` to regenerate under `shards/tasks/`.

### Terminology changes
- `STORY-xxx` → `TASK-xxx` (shard prefix)
- `shards/stories/` → `shards/tasks/` (directory)
- `user story` → `work item` (concept)
- `epic` → `initiative` (grouping)
- `story points` removed (Agile-specific metric)
- `"As a user, I want to..."` → purpose-driven format: `"Enable {actor} to {action} for {outcome}"`
- PRD template: `## User Stories` → `## Work Items`, `### Epic` → `### Initiative`, `US-x.x` → `WI-x.x`

### Files changed
- 10 skill files updated (shard, greenfield, validate-prd, impl, qa, tdd, init, cycle, scope, prioritize)
- `resources/guardrails.md` — upstream artifact mapping
- `resources/templates/software/PRD.md` — PRD template
- `resources/templates/config-example.yaml` — parallel config comments
- `commands/circle.md` — dashboard description

## v1.2.0 — Effort Routing & Parallel Implementation

### Effort Routing

Per-role effort level configuration alongside existing model routing. Each fork-context role declares a default effort level (`low`, `medium`, `high`, `max`) in its frontmatter metadata. Greenfield displays effort in step headers and persists it in session-state.json.

- **9 fork-context skills updated** — scope, prioritize, validate-prd, ux, arch, security, facilitate, impl, qa now declare `metadata.effort`
- **Greenfield model routing table** — expanded to show default effort per role
- **session-state.json** — new `effort_routing` map alongside `model_routing`
- **config.yaml** — `agents.<name>.effort` override per project
- **Precedence**: config.yaml > session-state.json > skill frontmatter default

### Worktree Parallel Implementation

When work items are sharded, greenfield can implement independent tasks in parallel using git worktrees. The orchestrator builds a dependency DAG from task shards, groups independent tasks into execution waves, and launches up to 3 concurrent impl agents in isolated worktrees.

- **Dependency graph** — parses `Dependencies` from task shards, filters to task-to-task deps only
- **Wave execution** — independent tasks grouped into parallel batches (max `parallel.max_agents`)
- **Automatic merge** — `git merge --no-ff` per completed worktree, preserving per-task commit history
- **Conflict handling** — merge conflicts pause the workflow with clear resolution instructions
- **config.yaml** — `parallel.enabled` (default: true) and `parallel.max_agents` (default: 3)
- **Graceful fallback** — no shards or parallel disabled → sequential impl as before

## v1.1.0 — Work Tracking

### Assessment-Aware Work Tracking

All Circle skills now produce enriched Work Summary blocks at handoff, automatically captured by claude-mem's session hooks. Designed to feed `/assessment-daily` in luscii-matrix with rich observations for the Expert/Core & Master self-assessment framework.

- **New skill: `/circle:track`** — Interactive 3-question capture for work outside Circle skills (debugging, mentoring, cross-team collaboration)
- **New resource: `work-summary-template.md`** — Structured template with 6 fields aligned to assessment dimensions (Mastery, Autonomy, Impact, Ownership)
- **12 skills enriched** — arch, impl, qa, scope, prioritize, security, ux, docs, code-review, cycle, facilitate, triage now output Work Summary blocks before handoff
- Graceful degradation: template missing → skip silently; claude-mem unavailable → text still visible in session

## v1.0.0 — Circle

### BMAD → Circle

The plugin has been renamed from "BMAD" to "Circle" — aligning the name with holacracy's core concept. All commands change from `/bmad:bmad-*` to `/circle:*`.

- **Plugin name**: `bmad` → `circle`
- **Skill names**: `bmad-scope` → `scope`, `bmad-arch` → `arch`, etc. (prefix removed)
- **Commands**: `/bmad:bmad-scope` → `/circle:scope`, etc.
- **Output path**: `~/.claude/bmad/` → `~/.claude/circle/`
- **Config keys**: `agents.bmad-scope` → `agents.scope`
- **Repo**: `claude-plugin-bmad` → `claude-plugin-circle`

### Breaking Changes

- All user commands changed
- Output directory moved (no automatic migration)
- Config keys changed (re-create config.yaml)
- Run `/circle:init` after upgrading

## v0.11.0 — Shape Up Workflow

### Shape Up Replaces Scrum

BMAD's workflow now follows Shape Up methodology instead of Scrum. Appetite-based sizing replaces story points. Cycles replace sprints. Pitches replace backlog items.

- **New skill: `bmad-cycle`** — Interactive 4-step cycle planning ceremony (shaping review → appetite sizing → cycle commitment → quality notes). Replaces `bmad-sprint`.
- **Appetite sizing**: ☕ Cappuccino (1 person, ≤2 weeks), 🥪 Sandwich (few people, ≤1 cycle), 🍲 Hutspot (many people, >1 cycle)
- **Pitch-based PRD**: `bmad-prioritize` now generates pitches with problem, appetite, solution sketch, rabbit holes, and no-gos
- **`bmad-facilitate` rewritten**: Produces cycle plans with bets and appetite instead of sprint plans with story points
- **`bmad-greenfield` updated**: References cycle planning instead of sprint planning
- **Removed: `bmad-sprint`** — Use `bmad-cycle` instead

### Breaking Changes

- `/bmad:bmad-sprint` no longer exists — use `/bmad:bmad-cycle`
- Cycle plan output moved from `facilitate/sprint-plan-*.md` to `facilitate/cycle-plan-*.md`
- PRD template no longer includes "Release Plan" section — replaced by "Pitches" section

## v0.10.0 — Project Knowledge Packs

### Knowledge Packs

BMAD roles can now understand your project deeply — not just coding standards (CLAUDE.md), but domain vocabulary, architecture patterns, build pipelines, and integrations. Create a set of Markdown files in `docs/bmad/` in your repo, and every role loads the relevant slices automatically.

- **5 knowledge files**: `project.md`, `domain.md`, `architecture.md`, `build.md`, `integrations.md`
- **Role-aware injection**: each role loads only what it needs via `config.yaml` `context_files` mapping
- **Team distribution**: config template lives in the repo; `bmad-init` auto-detects and copies it
- **Complement, don't duplicate**: Knowledge Pack owns domain/architecture/build/integrations; CLAUDE.md owns coding standards

### bmad-init Config Template Detection

`/bmad:bmad-init` now searches for a config template at `docs/bmad/config.yaml` (or `Docs/bmad/`, `.bmad/`) in the repo. If found, it copies it to `~/.claude/bmad/projects/<project>/config.yaml` automatically. New team members: clone → `/bmad:bmad-init` → project-aware BMAD.

See [Customization Guide — Section 1](CUSTOMIZATION.md) for the full Knowledge Pack setup guide.

## v0.9.0 — Anti-Overcomplication & Coherence

### Simplicity Assessment (bmad-impl)

The Implementer now evaluates the architecture for overcomplication before writing code. It checks for unnecessary infrastructure, excessive dependencies, and components not traced to MVP user stories. This is an advisory check — the developer decides whether to simplify.

- **Enabled by default** — no config needed
- **Advisory only** — does not block implementation
- **Simplification decisions** are recorded in implementation notes

### Coherence & Scope Drift Check (bmad-qa)

The Quality Guardian now verifies big-picture coherence and detects scope drift during verification. It traces implemented components back to PRD user stories and checks for consistent patterns, missing integration points, and circular dependencies.

- **Enabled by default** — integrated into existing verification mode
- **Uses existing severity system**: scope drift = P1, circular dependency = P0
- **No new config options** — works with existing quality gate behavior

## v0.8.0 — Guardrails Enhancement

### Self-Verification Protocol

Fork-context roles (bmad-arch, bmad-impl, bmad-qa) now verify their output against upstream artifacts before handoff. Each role appends a **Traceability** section to its output document showing coverage of upstream requirements.

- **Enabled by default** — no action required
- **Disable per-project**: add `guardrails.self_check: false` to your `config.yaml`
- **Graceful degradation**: if upstream artifacts don't exist, self-verification is silently skipped

### validate-prd Default Changed

The greenfield workflow now defaults PRD Validation to **enabled** (previously disabled). When starting a new greenfield workflow, PRD Validation will be suggested as default-on.

- **No action required** — you can still opt out during greenfield setup
- **Existing configs preserved**: if your `config.yaml` has `validate_prd: false`, it takes precedence

### New Config Option

```yaml
# Add to your config.yaml if you want to disable self-verification
guardrails:
  self_check: false
```

### New Resource File

`plugin/resources/guardrails.md` — defines the self-verification protocol. Roles read this at runtime alongside `soul.md`.
