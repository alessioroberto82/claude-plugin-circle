# Completion Phase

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
