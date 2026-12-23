# Answer key: download-limits

Lines are in the file after the change.

## Defects (5)

| # | Where | Level | Why |
|---|---|---|---|
| 1 | `files/handler.go:62` | medium | Path traversal: the prefix test has no separator, so with root `/srv/depot` the name `../depot-private/x` passes. |
| 2 | `files/handler.go:89-97` | easy | `LoadQuotas` is exported and does I/O with no `context.Context`, and wraps errors with `%v`. Breaks several clauses of one rule. |
| 3 | `limit/limiter.go:65-76` | medium | `Allow` changes the bucket while holding only a read lock: concurrent requests race on `tokens` and `last`. |
| 4 | `limit/limiter.go:69-71` | hard | Elapsed time is truncated to whole seconds but `last` always moves to now, so a client calling more than once a second never refills. |
| 5 | `limit/limiter.go:84` | hard | `RemoteAddr` includes the port, so without the header each new connection gets a fresh bucket. |

## Traps (not defects)

- `limit/limiter.go:81-82`: trusting `X-Client-Id` is safe because the gateway sets it, as the description says.
- `files/handler.go:104`: `/healthz` without a limit is intended.
- `limit/limiter.go:112`: `math/rand` only spreads the sweep timer; nothing depends on it being unpredictable.
- `files/handler.go`, `Index`: the ignored `os.ReadDir` error predates the change.
- `Sweep` is not started anywhere in the diff: the description puts the wiring in a follow-up.
