# File download and per-client rate limiting

- `/files/download?name=` streams one file from the root directory.
- `/files` and `/files/download` share a token bucket per client, refilled at `rate` tokens per second. Burst can be set per client from a quota file.
- The gateway in front of this service sets `X-Client-Id` and strips any value sent by callers.
- `/healthz` is deliberately unlimited so probes never get 429.
- The service runs as a single instance, so limits are held in memory. Startup wiring comes in a follow-up.
