# Retry failed webhooks and sign traffic

- Outbound events are signed with HMAC-SHA1, the only scheme the receiving side's v1 protocol supports.
- Network errors and 5xx responses are retried up to 5 attempts with exponential backoff. Other 4xx responses are not retried. A failed event stays pending for the next run.
- A 410 response means the receiver retired the endpoint: the subscription is removed and the event is closed.
- Inbound acknowledgements must carry a valid signature.
