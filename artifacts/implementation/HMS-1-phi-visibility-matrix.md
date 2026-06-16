# HMS-1 PHI Visibility And Masking Policy

## Response Visibility Matrix

| Field | registration_clerk | nurse | admin |
|---|---|---|---|
| `patient_id` | Full | Full | Full |
| `first_name` | Full | Full | Masked to initial |
| `last_name` | Full | Full | Masked to initial |
| `date_of_birth` | Full | Full | Year only |
| `gender` | Full | Full | Full |
| `phone` | Full | Full | Last 4 digits only |
| `email` | Full | Full | Masked local part |
| `address` | Full | Full | Hidden |
| `emergency_contact_name` | Full | Full | Hidden |
| `emergency_contact_phone` | Full | Full | Hidden |
| `clinical_notes` | Hidden | Full | Hidden |

## Logging And Error Payload Rules
- API error payloads do not echo submitted PHI.
- Audit events store change summaries, not full record snapshots.
- Application logs use patient identifier and correlation id and must not print address, email, phone, or clinical notes.

## Traceability
- FR-4
- FR-5
- NFR-3