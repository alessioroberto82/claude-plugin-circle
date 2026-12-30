# Architecture: Book club

## System Overview

A mobile app and one backend API with a PostgreSQL database. Email is sent through a mail provider.

```mermaid
graph TD
    A["Mobile app"] --> B["Backend API"]
    B --> D["PostgreSQL"]
    B --> E["Mail provider"]
```

## Component Architecture

### Backend API
- **Responsibility**: Accounts, groups, reading lists, notes, private messages.
- **Dependencies**: PostgreSQL, mail provider.
- **Interface**: see the route groups below.

### Accounts
- `POST /signup`: email, password, display name. Passwords need 12 characters or more and are checked against a list of breached passwords. They are stored as Argon2id hashes.
- `POST /session`: email and password; returns a session token (256 random bits, 30 days, revoked on sign-out and on a password change).
- `POST /password-reset`: email. Always answers 204, whether or not the address has an account. If it has one, the API emails a reset code.
- `POST /password-reset/confirm`: email, reset code, new password. On success all sessions of the account end.
- **Reset code**: four digits from a cryptographic generator, valid for 24 hours and for one successful use. Four digits are easy to type on a phone from the email. Asking for a new code replaces the old one.

### Groups and messages
- `GET /groups/{id}`, `GET /groups/{id}/notes`, `POST /groups/{id}/notes`: the handler checks that the session's member belongs to the group.
- `GET /messages`, `POST /messages`: a member reads only messages where they are sender or recipient. The handler takes the member id from the session.

### Mobile app
- Keeps the session token in the platform's secure storage. Pins the API's certificate.

## Data Model

- `members(id uuid, email, password_hash, display_name)`
- `reset_codes(member_id, code_hash, expires_at)`: one row per member; the code is stored as a SHA-256 hash.
- `groups`, `memberships`, `notes`
- `messages(id uuid, sender_id, recipient_id, body, sent_at)`: encrypted at rest by the database service.

## Security Considerations

- **Transport**: HTTPS only, with HSTS and certificate pinning in the app.
- **Injection**: all queries are parameterized. Notes and messages are shown as plain text.
- **Enumeration**: sign-up and password reset do not reveal whether an address has an account.
- **Secrets**: the mail provider's key and the database password come from the platform's secret store.
- **Logging**: sign-in failures and password changes, without passwords or codes.

## Traffic limits

| Routes | Limit | Counted per |
|---|---|---|
| All routes that need a session | 120 requests a minute | member |
| `POST /session` | 5 failed attempts in 15 minutes, then a 15-minute lock | account |
| `POST /signup` | 10 a day | device attestation token |
| Other routes without a session | none | — |

Routes without a session have no member to count against. A limit per IP address would lock out whole cafés and libraries (NFR-2), so `/password-reset` and `/password-reset/confirm` carry no limit. The mail provider caps reset emails at 5 a day per address.

## Error Handling Strategy

A wrong or expired reset code answers 400 with a generic message. Errors contain no server details.
