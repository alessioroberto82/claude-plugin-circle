# Session fields

Fields of the session entry in `$BASE/output/session-state.json`, beyond those created in `setup.md`.

They are created when first needed; an older session without them needs no migration.

- `step_started`: when the current step's role was last started.
- `checkpoints`: append-only. A completed step adds `{step, timestamp, status: "completed"}`. An approved stop adds `{step: "requirements" | "plan" | "result", timestamp, status: "approved", decisions}`, where `decisions` lists what the user decided there.
- `gate_events`: written by Gate 1 and Gate 2; format under Quality Gates in `SKILL.md`.
- `design_link`: the `https` design link found by scope that the user confirmed. When present, `ux` cannot be skipped.
- `work_branch`: the branch the work is done on. Absent outside a git repository.
- `visual_check`: `"yes"` or `"no"`, the answer given at the plan stop.
- `publication`: one entry per action accepted at the result stop: `{action, target, status: pending|started|done|failed|unknown, url}`. For a push, `target` holds the push address without credentials, the branch and the hash.
- `approved_files`: `{path: SHA-256}` of the texts and images approved at the result stop.
- `run_key`: `{SESSION_ID}-{created as YYYYMMDDTHHMMSS}-{6 random hex}`, allocated once by the Retro step. It is valid only if it matches `^[A-Za-z0-9._-]+-[0-9]{8}T[0-9]{6}-[0-9a-f]{6}$` AND starts with `{SESSION_ID}-`; otherwise treat it as absent and allocate a new one. It is an identifier, not a secret, and never used for authorization.
- `retro`: `{status: pending|written|write_failed|skipped, report_path: "retro-{run_key}.md", proposals: []}`. `report_path` is relative to `$BASE/output/`. `proposals`: entries defined in `retrospective.md`.
- `status: "completed"` and `completed`: written by the Completion Phase.
