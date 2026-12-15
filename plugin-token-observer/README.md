# Token observer (experimental)

Optional Claude Code mod. Load for one session, without installation:

```sh
claude --plugin-dir ./plugins/circle --plugin-dir ./plugin-token-observer
```

Run `/token-observer` for session totals. Turn summaries appear in the transcript. Counts are API-reported request usage, separated for the main agent and subagents; cache reads and writes are separate from uncached input. Missing fields are marked unavailable or partial. Tool calls count calls observed by Claude Code, including calls that may be denied; server-side tool calls are excluded. This does not measure context occupancy, actual billing, or attribution to a skill. Use `/context` for context occupancy.

Counters live only in memory and reset on reload. No prompts, tool content, identifiers, files, or network data are collected or saved. The mod does not change model requests, results, or permissions. Its hooks run in `claude -p` but its interactive command and UI output are not a headless reporting interface.

Requires Claude Code 2.1.299 or newer for subagent identification. Check `claude plugin validate ./plugin-token-observer` before loading. Run `claude plugin test ./plugin-token-observer` to run offline tests.
