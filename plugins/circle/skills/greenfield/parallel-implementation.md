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

1. Display the wave plan to the user:
   ```
   Parallel implementation plan:
   Wave 1 (parallel, max {max_agents}): TASK-001, TASK-002, TASK-003
   Wave 2 (after wave 1): TASK-004
   Proceed? [y/n]
   ```

2. For each wave:
   a. Launch `min(wave_size, parallel.max_agents)` delegates in one wave:
      - Request worktree isolation through the host's supported mechanism
      - Each with prompt: `circle:impl TASK-xxx`
      - Each uses the current host session configuration.
   b. Wait for all agents in the wave to complete
   c. For each completed agent, merge into the feature branch:
      ```
      git merge <worktree-branch> --no-ff -m "merge: TASK-xxx implementation"
      ```
   d. If merge succeeds: log in session-state checkpoints, clean up worktree
   e. If merge conflicts: **pause workflow**, display conflict details:
      ```
      MERGE CONFLICT — TASK-xxx
      Conflicting files:
        - {file1}
        - {file2}

      Resolve conflicts manually, then type 'next' to continue merging.
      ```
   f. After all merges in wave complete, advance to next wave

3. After all waves complete: advance to QA step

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
| Agent failure | Log failure, continue other agents in wave, report at wave end |
| All agents in wave fail | Pause workflow, suggest manual intervention |

---

