# Webhook dispatcher

- Every outbound HTTP call goes through `httpClient`, and each call sets a timeout, sets `redirect: "manual"` and sends an `X-Request-Id` header.
- Secrets never appear in logs or error messages.
- Exported functions declare their return type.
- Metrics must never make a delivery fail.
