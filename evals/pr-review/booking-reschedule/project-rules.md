# Room booking service

- SQL uses bound parameters for every value that comes from a request.
- A handler that changes data must do all three: check that the caller owns the record or is an admin, write an audit entry in the same transaction, and report errors with `error_response`.
- Datetimes are timezone-aware UTC when created, compared and stored.
- Never log email addresses or tokens.
