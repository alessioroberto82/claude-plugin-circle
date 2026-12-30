# Architecture: Photo backup

## System Overview

The iOS app talks to an account API for sign-in and the photo index, and to an object storage service for the photo files. All users' photos are in one bucket, under a prefix per user.

```mermaid
graph TD
    A["iOS app"] --> B["Account API"]
    A --> S["Object storage"]
    B --> D["PostgreSQL"]
```

## Component Architecture

### iOS app
- **Responsibility**: Sign-in, background upload, gallery.
- **Dependencies**: Account API, object storage.
- **Interface**: Uses `URLSession` background transfers. Stores the session token in the Keychain with `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`.

### Account API
- **Responsibility**: Accounts, sessions and the index of each user's photos.
- **Interface**: `POST /session`, `GET /photos`, `POST /photos` (register an uploaded object), `DELETE /photos/{id}`. Every request carries the session token; a handler only reads or writes rows of the session's user.

### Object storage
- **Responsibility**: Holds the photo files at `photos/{user_id}/{photo_id}.heic` in the bucket `photo-backup-prod`.
- **Interface**: S3-compatible API over HTTPS. The bucket has no public access and is encrypted at rest.

## Architecture Decision Records

### ADR-001: The app signs storage requests itself

**Status**: Proposed
**Context**: NFR-2 asks for an upload to start within one second. Asking the Account API for a pre-signed URL per photo adds a round trip, and fails when the API is slow while storage is reachable.
**Decision**: The app signs its upload, download and delete requests on the device with the storage service's access key for `photo-backup-prod`. The key pair ships in the app, split into two obfuscated constants that are joined at run time. The app builds object paths from the signed-in user's id.
**Alternatives Considered**:
- Pre-signed URLs from the Account API — Pros: no key on the device. Cons: one more round trip per photo.
- Upload through the Account API — Pros: one endpoint. Cons: the API carries all photo traffic.
**Consequences**: Uploads do not depend on the Account API. The key is rotated with each app release.

## Data Model

- `users(id uuid, email, password_hash)`: passwords are hashed with Argon2id.
- `photos(id uuid, user_id, taken_at, size)`

## Security Considerations

- **Transport**: HTTPS with certificate pinning for the Account API.
- **Sessions**: tokens are random 256-bit values, valid for 30 days, revoked on sign-out and on a password change.
- **Sign-in**: five failed attempts lock the account for 15 minutes.
- **Storage**: no public bucket access; encryption at rest; access logging enabled.
- **Injection**: all queries are parameterized.
- **Privacy**: EXIF location data stays in the file and is shown only to the owner.

## Error Handling Strategy

A failed upload is retried with exponential backoff. Errors shown to the user contain no server details.
