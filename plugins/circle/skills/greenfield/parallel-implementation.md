## Parallel Implementation

When shards exist and the impl step is reached, the orchestrator can launch independent tasks in parallel using git worktrees.

### Activation Conditions

Parallel impl activates only when ALL of these are true:
1. `shards/sessions/{SESSION_ID}/tasks/` directory exists with ≥2 task files
2. `parallel.enabled` is not `false` in config.yaml (default: true)
3. The current host supports isolated worktree delegation

When either condition fails, fall back to sequential impl (current behavior, no warning).

### Dependency Graph

1. Read all files in `$BASE/shards/sessions/{SESSION_ID}/tasks/`
2. Parse the `**Dependencies**:` field from each task shard
3. Filter to **task-to-task dependencies only** (ADR/FR references are informational, not blocking)
4. Build a DAG of task dependencies
5. Group tasks into execution waves:
   - **Wave 1**: tasks with zero unresolved task dependencies
   - **Wave 2**: tasks whose deps are all in wave 1
   - ...and so on
6. Tasks without a Dependencies field are treated as independent (wave 1)

### Execution Protocol

1. Show the waves at the plan stop, before asking for approval:
   ```
   Parallel implementation plan:
   Wave 1 (parallel, {max_agents} at a time): TASK-001, TASK-002, TASK-003
   Wave 2 (after wave 1): TASK-004
   ```
   The user's approval there covers the waves and their merges. Do not ask again.

2. Split each wave into batches of at most `parallel.max_agents` tasks and run steps a to f for one batch at a time. Start the next batch only when every task of the current one is merged, from the updated feature branch. For each batch:
   a. In the feature checkout, read `git rev-parse HEAD` (`{TIP}`) and `git rev-parse --show-toplevel` (`{CHECKOUT}`). Launch one delegate per task and record its `{TIP}` in the wave's `start_commits`; a relaunch in a new worktree gets the new values, one in the same worktree keeps the recorded commit:
      - Request worktree isolation through the host's supported mechanism
      - Each uses the current host session configuration
      - Each gets this prompt, with absolute paths and every placeholder filled:
        ```text
        circle:impl TASK-xxx
        BASE: {BASE}
        Session: {SESSION_ID}
        Output folder: {OUT}   (leave this line out for a session without `output_dir`)
        Task shard: {exact path of the TASK-xxx file in BASE/shards/sessions/{SESSION_ID}/tasks/}
        Architecture: {OUT}/arch/architecture.md
        Security report: {OUT}/{file from Gate 1}
        Write the notes to: {OUT}/impl/implementation-notes-TASK-xxx-{date}.md
        Simplicity Assessment, already answered by the user: {answer, or "no findings"}
        Other decisions of the plan stop that concern this task: {decisions, or "none"}

        {Relaunch in the same worktree: replace this block, up to the empty line, with:
        "Your worktree: {path}. Work there. `git rev-parse --show-toplevel` must print it;
        otherwise change nothing and report BLOCKED."}
        Start commit: {TIP}
        A new worktree can start from the default branch, without the earlier tasks. So first:
        1. `git rev-parse --show-toplevel` must not print {CHECKOUT}. If it does, you have no
           worktree of your own: change nothing, report BLOCKED no separate worktree.
        2. Run `git reset --keep {TIP}`; `git rev-parse HEAD` must then print {TIP}. If not, report
           BLOCKED wrong start commit.

        Work only in your worktree and commit there. Do not push, open a PR or write to
        external services. No user is present: when you would ask something, do not guess;
        stop and report BLOCKED with the question.

        Final line, exactly one of:
          RESULT: DONE tests=<command: n passed, n failed>
          RESULT: BLOCKED <question or reason> tests=<command: n passed, n failed | not run>
        ```
   b. Wait for all agents in the batch to complete
   c. Merge into the feature branch only the tasks that report `DONE` with tests run and none failed:
      ```
      git merge-base --is-ancestor {TIP} <worktree-branch> && git merge <worktree-branch> --no-ff -m "merge: TASK-xxx implementation"
      ```
      `{TIP}` is the task's recorded start commit. When the first command fails, the task has a wrong start commit: do not merge it. No recorded commit (a run started before 3.9.2): run only the merge.
   d. If merge succeeds: log in session-state checkpoints, clean up worktree
   e. If merge conflicts: **pause workflow**, display conflict details:
      ```
      MERGE CONFLICT — TASK-xxx
      Conflicting files:
        - {file1}
        - {file2}

      Resolve them, or tell me how to, then type 'next' to continue merging.
      ```
   f. If a task was not merged (`BLOCKED`, tests failed or not run, or no readable `RESULT:` line): stop and show the user, per task, the question or failure and the worktree. Relaunch the task with the user's answer added to its prompt, in the same worktree when the host allows it, and continue from step b; or the user finishes and merges it by hand. Two causes need no answer:
      - Wrong start commit: relaunch the task once in a new worktree. Keep the old one and name it to the user.
      - No separate worktree: run the remaining tasks one at a time on the feature branch, in dependency order, and log each one as merged when it is done.
   g. Start the next wave only when every task in this one is merged
   h. After the last wave, run the full suite once on the feature branch, to find a regression between tasks before QA. If it fails, run impl on the feature branch to fix it, naming the failing tests; impl ends with its own full run

3. After all waves complete: impl is complete; go on with step 4 of Running the steps

### Parallel Configuration

Read from config.yaml:
```yaml
parallel:
  enabled: true       # default: true
  max_agents: 3       # default: 3, max concurrent worktree agents
```

### Session State for Parallel Execution

When parallel impl is active, add `parallel` to the session entry in `sessions[SESSION_ID]`:
```json
{
  "sessions": {
    "{SESSION_ID}": {
      "type": "greenfield",
      "parallel": {
        "enabled": true,
        "max_agents": 3,
        "waves": [
          {
            "wave": 1,
            "tasks": ["TASK-001", "TASK-002", "TASK-003"],
            "start_commits": {"TASK-001": "{TIP}", "TASK-002": "{TIP}", "TASK-003": "{TIP}"},
            "status": "completed"
          },
          {
            "wave": 2,
            "tasks": ["TASK-004"],
            "status": "pending"
          }
        ]
      }
    }
  }
}
```

### Error Handling

| Scenario | Behavior |
|----------|----------|
| Merge conflict | Pause workflow, show conflict files, wait for user resolution |
| Agent failure, `BLOCKED` or tests not passing | Do not merge it; let the other agents finish; stop at batch end and show the user |
| All agents in a batch fail | Pause workflow, suggest manual intervention |

---

