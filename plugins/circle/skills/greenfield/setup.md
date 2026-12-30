# Setup of a new session

## Domain Detection

Detect the project domain by analyzing files in the current directory:
- **software**: if common project markers exist (e.g., `package.json`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `*.xcodeproj`, `Makefile`, `CMakeLists.txt`, `Gemfile`, `build.gradle`)
- **business**: if `business-plan.md`, `market-analysis.md`, or `strategy.md` exists
- **personal**: if `goals.md`, `journal.md`, or `habits/` folder exists
- **general**: default if no domain indicator found

## Setup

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
