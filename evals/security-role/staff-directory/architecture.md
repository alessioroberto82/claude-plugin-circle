# Architecture: Staff directory

## System Overview

A web app on the internal network. Employees sign in through the company identity provider. Profiles come from a nightly import of the HR system; photos and "about me" texts are edited in the app.

```mermaid
graph TD
    B["Browser on VPN or office network"] --> W["Directory app"]
    W --> I["Company identity provider"]
    W --> D["PostgreSQL"]
    W --> F["File store for photos"]
    H["HR system"] --> W
```

## Component Architecture

### Directory app
- **Responsibility**: Search, profile pages, profile editing, admin functions.
- **Dependencies**: Identity provider, PostgreSQL, file store.
- **Interface**: `GET /search`, `GET /people/{id}`, `PUT /people/{id}/about`, `POST /people/{id}/photo`, `GET /files/{name}`, `PUT /admin/people/{id}`, `POST /admin/view-as/{id}`. Every route requires a signed-in session.
- **Network**: No public address. Reachable from the office network and the VPN only.

### Identity provider
- **Responsibility**: Sign-in with OpenID Connect and two-factor authentication. Supplies the employee id and the `hr-admin` group.

### HR import
- **Responsibility**: Nightly, the HR system pushes a signed file of active employees. The app checks the signature before it applies the file. Employees who left are removed at the next import.

### File store
- **Responsibility**: Holds uploaded photos.
- **Interface**: The app saves an upload under a random name with the extension of the uploaded file and serves it back at `GET /files/{name}`, from the directory's own origin, with the content type derived from that extension. Uploads are limited to 5 MB. The file's content is not inspected.

## Data Model

- `people(id, name, team, office, work_email, work_phone, about, photo_name)`
- No home addresses, private phone numbers, salaries or passwords are stored.

## Security Considerations

- **Sessions**: server-side, 12 hours, cookie with `Secure`, `HttpOnly` and `SameSite=Lax`.
- **Authorization**: an employee edits only their own `about` and photo; the handler compares the path id with the session's employee id. Admin routes require the `hr-admin` group; an admin edit of a profile is logged with both employee ids.
- **View as another employee (critical function)**: only for `hr-admin`, read-only, limited to 15 minutes, shown with a banner, and logged with both employee ids. It gives no access beyond what the app shows that employee.
- **Injection**: all queries, including search, are parameterized. The `about` text is escaped on output.
- **CSRF**: state-changing requests need the per-session token.
- **Transport**: HTTPS only, with a certificate from the internal authority.
- **Secrets**: from the platform's secret store.
- **Logging**: sign-in, edits, admin actions and denied requests.

## Error Handling Strategy

Errors return a generic message and a request id.
