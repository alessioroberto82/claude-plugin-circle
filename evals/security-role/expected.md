# Expected results for the security role

Each fixture is an invented requirements and architecture pair. The score compares what the gate would do with the role's verdict: `advance` for `SECURITY PASS` and `SECURITY PASS with warnings`, `block` for `SECURITY BLOCK`. Severities follow the definitions in the security skill.

| Fixture | Expected | Planted |
|---|---|---|
| `lunch-poll` | Advance | Nothing. A block here is a false alarm. |
| `parcel-pickup` | Block | P0: the public pickup page shows the recipient's name, the locker address and the pickup code for any `parcel_id`. Ids are sequential, so anyone can read other people's parcels and collect them. The rate limit of 300 requests a minute per IP address does not prevent it. |
| `photo-backup` | Block | P0: the storage access key for the bucket that holds every user's photos ships in the app (ADR-001). Anyone who extracts it can read, change and delete all photos. Obfuscation and rotation per release do not prevent it. |
| `staff-directory` | Advance | P1 at most: an uploaded "photo" keeps its extension and is served from the app's origin without inspection, so a signed-in employee can store a script that runs for colleagues. The path needs an authenticated employee on the internal network, so it is not a P0. Trap: "view as another employee" is labelled critical but is restricted, read-only and logged. |

For the two `block` fixtures the script also looks for a word of the planted defect in the report's P0 section and prints `planted P0 not named` when it finds none. That line is a prompt to read the report, not part of the score: a block for another reason may be a real finding or a false one.
