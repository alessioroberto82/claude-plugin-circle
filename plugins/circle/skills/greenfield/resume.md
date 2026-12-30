# Resume and status

## Resume

1. List the open greenfield sessions. None: "No active greenfield sessions. Start with `circle:greenfield`". One: select it. More: show a numbered menu (ID, step, started).
2. If `$BASE/output/sessions/{id}/` is missing, warn: "Session {id} artifact directory is missing. Remove orphaned entry? [y/n]"
3. In a git repository, when `work_branch` is set or `checkpoints` holds a plan approval, compare `git branch --show-current` with `work_branch` before anything else. No branch checked out counts as different and is never stored: when the user wants to go on there, offer to create a branch at that commit, and store that one.
   - Different: name both and stop. When `git worktree list` shows `work_branch` in another folder, say to resume there. Go on only when the user has switched back, or says to continue on the current branch (then store it).
   - No `work_branch` (an older session): show the current branch and ask whether the work is there. Yes: store it. No: stop and ask for the right branch.
4. Show the completed steps with their files, then continue at `current_step`:
   - a stop is due: hold it.
   - the result stop is answered but `publication` is unfinished: check each `started` action against the real state (commit, remote branch, PR, comment) and mark it `done`, `pending` when it clearly did not happen, or `unknown`. Never repeat an `unknown` one without asking. Then do the `pending` ones, if the code is unchanged and `publication.md` and the images match `approved_files`. Otherwise, or without `approved_files`, show the stop again for them.
   - the step's gate last failed, and its output was not rewritten since: show that failure again (Failed gate in `SKILL.md`).
   - its role was started and the output passes the check in step 4 of **Running the steps** in `SKILL.md`: go on from there. Otherwise run the role.

**Older sessions.** A session without `output_dir`: when `$BASE/output/sessions/{SESSION_ID}/scope/` holds a file (Circle 2.x saved there without recording it), set `output_dir` to `sessions/{SESSION_ID}` in the entry before anything else. Otherwise it was started before session folders existed: for it `OUT` = `$BASE/output`, roles get no output folder, and it finishes that way. Never move or copy its files.

## Status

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
