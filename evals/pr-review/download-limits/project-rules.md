# Depot file service

- An exported function that does I/O must take a `context.Context` first, pass it down, and wrap returned errors with `%w`. HTTP handlers use the request's context instead of a parameter.
- No `panic` outside `main`.
- Shared maps and the values in them are guarded by a mutex.
- Downloads never leave the configured root directory.
