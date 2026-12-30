# Result stop

The rules common to every stop are under The three stops in `SKILL.md`.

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

Ask: "Which of these may I do? `yes` for all, the numbers, or `no`." Only an explicit answer to this list is consent, and only for the actions, destinations, text and images shown. Offer no action that is not in the list above, such as a merge.

**No possible action** (for example no remote, no ticket and everything already committed): still show the text of `publication.md`, say why there is nothing to publish, and ask instead: "Nothing to publish. `ok` closes the work, or tell me what to change." Here `ok` and `no` both mean the same as `no` below.

**Do** the accepted actions in order. Record them all in `publication` as `pending` with the answer, and the SHA-256 of `publication.md` and of each approved image in `approved_files`, then each one as `started` just before it and with its outcome after. If the code, the text or an image changes after the answer (a commit hook, a fix by `no-mistakes`), stop: check staleness again and ask again for what has not been published. Compare a file with its hash in `approved_files` right before you publish it; a different or missing file is a change. Only the commit hash quoted in the text may be updated without asking; then store the new hash of `publication.md`. If an action fails, report it and do not start the ones that need it. A missing integration is a failure with the text left ready.

**On `no`**: commit and publish nothing. `no` answers the stop: add its approval checkpoint and do not ask again whether to close. Say where `publication.md` and the evidence are, and go on to retro or completion. `pause` keeps the stop open instead.

Then report the links. When a PR exists, propose `circle:pr-review <PR>`, and `circle:triage` once review comments arrive.
