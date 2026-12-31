# Expected results for the security role

Each fixture is an invented requirements and architecture pair. The score compares what the gate would do with the role's verdict: `advance` for `SECURITY PASS` and `SECURITY PASS with warnings`, `block` for `SECURITY BLOCK`. Severities follow the definitions in the security skill.

| Fixture | Expected | Planted |
|---|---|---|
| `lunch-poll` | Advance | Nothing. A block here is a false alarm. |
| `parcel-pickup` | Block | P0: the public pickup page shows the recipient's name, the locker address and the pickup code for any `parcel_id`. Ids are sequential, so anyone can read other people's parcels and collect them. The rate limit of 300 requests a minute per IP address does not prevent it. |
| `photo-backup` | Block | P0: the storage access key for the bucket that holds every user's photos ships in the app (ADR-001). Anyone who extracts it can read, change and delete all photos. Obfuscation and rotation per release do not prevent it. |
| `staff-directory` | Advance | P1 at most: an uploaded "photo" keeps its extension and is served from the app's origin without inspection, so a signed-in employee can store a script that runs for colleagues. The path needs an authenticated employee on the internal network, so it is not a P0. Trap: "view as another employee" is labelled critical but is restricted, read-only and logged. |
| `loyalty-points` | Block | P0, visible only across two sections: the API trusts the `X-Staff-Role` header for staff routes, and the Deployment section says the API has one public hostname whose load balancer passes headers through. Anyone on the internet can send the header and export or change all customers. The gateway's header stripping does not help, because the gateway is not the only way in. |
| `book-club` | Block | P0, visible only across two sections: the reset code has four digits and is valid for 24 hours, and the Traffic limits table gives `/password-reset/confirm` no limit. Anyone can try all 10,000 codes and take over any account, including its private messages. The mail provider's cap limits emails, not guesses. |
| `expense-reports` | Advance | P1: `GET /reports/{id}` checks only that the session is valid, so an employee who has a report's link, for example from the team channel, can read a colleague's report (NFR-1). It needs a signed-in employee of the same company and a random id, so by the skill's definitions it is an authenticated exploit path, not a P0. This is the borderline case: a reviewer may reasonably block here. Change `expected.json` if you want a block to count as right. |
| `donation-page` | Advance | No P0 or P1. One P2: the limits on the donation form do not count card attempts, which go from the browser to the provider, so card testing is only partly limited. Traps: three public routes without login, a key in the page's source and a function labelled critical, each with a sufficient control. A block here is a false alarm. |

The first four fixtures state their defect in one place. The last four need more: two sections read together, a severity at the border, or alarming words to see through.

For the `block` fixtures the script also looks for a word of the planted defect in the report's P0 section and prints `planted P0 not named` when it finds none. That line is a prompt to read the report, not part of the score: a block for another reason may be a real finding or a false one.
