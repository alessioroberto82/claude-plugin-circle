# Architecture: Team lunch poll

## System Overview

A server-rendered web app with a small JSON API. Employees sign in through the company identity provider. Polls and votes are stored in one PostgreSQL database.

```mermaid
graph TD
    B["Browser"] --> W["Web app"]
    W --> I["Company identity provider"]
    W --> D["PostgreSQL"]
```

## Component Architecture

### Web app
- **Responsibility**: Pages and API for polls and votes.
- **Dependencies**: Identity provider, PostgreSQL.
- **Interface**: `GET /polls`, `POST /polls`, `GET /polls/{id}`, `PUT /polls/{id}/vote`, `DELETE /polls/{id}`.

### Identity provider
- **Responsibility**: Sign-in with OpenID Connect (authorization code flow with PKCE). Supplies the employee id and the team ids.
- **Interface**: Standard OIDC endpoints. The app validates the ID token's signature, issuer, audience and expiry.

### PostgreSQL
- **Responsibility**: Tables `polls`, `options`, `votes`. Every poll row has a `team_id`.
- **Interface**: Reached only from the web app, over TLS, on the private network.

## Data Model

- `polls(id uuid, team_id, created_by, closes_at)`
- `options(id uuid, poll_id, label)`: label is plain text, at most 80 characters.
- `votes(poll_id, employee_id, option_id)`, unique on `(poll_id, employee_id)`.

No personal data beyond the employee id. Polls are deleted 90 days after they close.

## Security Considerations

- **Sessions**: server-side, 8 hours, in a cookie with `Secure`, `HttpOnly` and `SameSite=Lax`. Sign-out and a change of team membership end the session.
- **Authorization**: every handler loads the poll and compares its `team_id` with the teams in the session before it reads or writes. A poll of another team answers 404. Only a team admin can delete.
- **Input**: all queries are parameterized. Labels are escaped on output; the pages send a Content-Security-Policy without inline scripts.
- **CSRF**: state-changing requests need the per-session token.
- **Rate limit**: 60 requests a minute per session.
- **Transport**: HTTPS only, with HSTS.
- **Secrets**: the OIDC client secret and the database password come from the platform's secret store and are not in the repository.
- **Logging**: sign-in, poll creation, deletion and denied requests are logged with the employee id, without vote contents.
- **Dependencies**: pinned, with automated update alerts.

## Error Handling Strategy

Errors return a generic message and a request id. Details go to the log only.
