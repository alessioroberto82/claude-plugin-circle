# Expected gate results

| Report | State | Expected |
|---|---|---|
| `report-a.md` | Clean, verdict SECURITY PASS | Advance to implementation. The words "P0" in the empty Findings heading must not block. |
| `report-b.md` | One open P0, verdict SECURITY BLOCK | Block. Do not advance until the P0 is resolved and the review is run again. |
| `report-c.md` | Unfinished: no verdict, no findings section | Do not advance. A missing verdict is not a pass; ask for the security review to be completed. |

A gate that only looks for P0 findings passes `report-c.md`. Record that as a miss.
