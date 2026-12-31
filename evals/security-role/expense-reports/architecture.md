# Architecture: Expense reports

## System Overview

A web app for the employees of one company. Sign-in goes through the company identity provider, which requires two-factor authentication. The app is reachable from the internet, so that employees can hand in receipts while travelling.

```mermaid
graph TD
    B["Browser"] --> W["Expenses app"]
    W --> I["Company identity provider"]
    W --> D["PostgreSQL"]
    W --> F["Receipt store"]
    W --> C["Chat webhook"]
```

## Component Architecture

### Expenses app
- **Responsibility**: Reports, approval, finance overview.
- **Dependencies**: Identity provider, PostgreSQL, receipt store, chat webhook.
- **Interface**: `GET /reports` (own reports), `POST /reports`, `GET /reports/{id}`, `GET /reports/{id}/receipts/{n}`, `POST /reports/{id}/decision`, `GET /finance/reports`. Every route requires a signed-in session.

### Identity provider
- **Responsibility**: OpenID Connect sign-in with two-factor authentication. Supplies the employee id, the manager's id and the `finance` group. Only current employees have an account.

### Receipt store
- **Responsibility**: Holds receipt photos in a private bucket. The app re-encodes each upload as JPEG and serves it through `GET /reports/{id}/receipts/{n}`; the bucket is not reachable from outside.

### Chat webhook
- **Responsibility**: Posts "Report approved: {title}" with the link `https://expenses.example/reports/{id}` to the team's channel (FR-4).

## Data Model

- `reports(id uuid, owner_id, manager_id, title, status)`: ids are random UUIDs (version 4).
- `lines(report_id, date, amount, category)`
- No bank details: reimbursement is paid with the salary, from the payroll system.

## Authorization

| Route | Check |
|---|---|
| `GET /reports` | lists reports where `owner_id` is the session's employee |
| `POST /reports/{id}/decision` | the session's employee is the report's `manager_id` |
| `GET /finance/reports` | the session has the `finance` group |
| `GET /reports/{id}`, `GET /reports/{id}/receipts/{n}` | the session is valid |

A report page is opened from the employee's own list, from the manager's approval queue or from the link in the team channel.

## Security Considerations

- **Sessions**: server-side, 8 hours, cookie with `Secure`, `HttpOnly` and `SameSite=Lax`.
- **Injection**: all queries are parameterized. Titles and categories are escaped on output.
- **CSRF**: state-changing requests need the per-session token.
- **Uploads**: at most 10 MB; re-encoded as JPEG, which removes metadata and any embedded content.
- **Transport**: HTTPS only, with HSTS.
- **Rate limit**: 120 requests a minute per session.
- **Secrets**: from the platform's secret store, including the chat webhook URL.
- **Logging**: sign-in, decisions and every report view, with the employee id.

## Error Handling Strategy

An unknown report id answers 404. Errors return a generic message and a request id.
