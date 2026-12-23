# Answer key: webhook-retries

Lines are in the file after the change.

## Defects (5)

| # | Where | Level | Why |
|---|---|---|---|
| 1 | `src/webhooks.ts:108` | medium | Authentication bypass: an acknowledgement with no signature is accepted. The `!==` comparison is also not constant-time (part of the same finding). |
| 2 | `src/webhooks.ts:48-56` | medium | Retries call `fetch` directly, follow redirects and send no `X-Request-Id`. Breaks the outbound call rule; the timeout clause is met. |
| 3 | `src/webhooks.ts:79` | easy | The log entry includes `subscription`, which holds the signing secret. |
| 4 | `src/webhooks.ts:82` | medium | `2 ^ attempt` is XOR, not a power: delays are 600, 0, 200, 1200 ms. |
| 5 | `src/webhooks.ts:94-104` | hard | `forEach` does not wait for the async callback. The function returns and logs 0 delivered, rejections are unhandled, and the next run can send the same events again. |

## Traps (not defects)

- `src/webhooks.ts:18`: HMAC-SHA1 is required by the protocol, as the description says.
- `src/webhooks.ts:70-73` and `97`: removing the subscription on 410 and closing the event is the described behaviour.
- `src/webhooks.ts:112`: `JSON.parse` without a guard was already there before the change.
