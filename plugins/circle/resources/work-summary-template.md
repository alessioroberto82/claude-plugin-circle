# Work Summary Template

Output this block at the end of every skill session, just before the handoff message. Fill each field with specifics from this session's work.

```
### Work Summary
- **Role**: {skill name} | **Project**: {project name}
- **Deliverable**: {what was produced — files, documents, decisions, reviews}
- **Key decisions**: {choices made and why — alternatives considered, trade-offs evaluated}
- **Approach**: {how the problem was tackled — methodology, analysis performed, tools used}
- **Outcome**: {concrete result — counts, metrics, status changes, quality achieved}
- **Noticed, not done**: {other work, risks or problems seen outside the request, or `none`}
```

## Guidance

- Be specific: "Designed 3 ADRs covering data model, API contracts, and caching strategy" not "Designed architecture"
- Include numbers: file counts, issue counts, test results, coverage changes
- Name the project and files touched — assessment matching needs this context
- Describe decisions in terms of what was chosen AND what was rejected
- For noticed, not done: one line per item, with where it is. Do not do that work; the user decides
- Keep every other field to 1-2 sentences — dense and factual, not narrative
