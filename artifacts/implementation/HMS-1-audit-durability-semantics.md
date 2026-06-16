# HMS-1 Audit Durability Semantics

## Request Completion Rule
- `POST /api/v1/patients` and `PUT /api/v1/patients/{patient_id}` succeed only when both patient data and the required audit record are durably committed in the same database transaction.

## Outcome Matrix

| Patient Write | Audit Write | Response | Semantics |
|---|---|---|---|
| Success | Success | `200/201` | Request completes successfully. |
| Success | Failure | `500` | Transaction rolls back; no partial success is exposed. |
| Failure | Not attempted or failed | `4xx/5xx` | Request fails; no patient mutation is committed. |

## Retry Boundary
- The server may retry only before the transaction is committed.
- Client retries are safe only for idempotent update retries after inspecting response state.

## Error Classification
- Validation/auth/authz failure: `4xx`
- Duplicate identifier: `409 Conflict`
- Missing patient: `404 Not Found`
- Audit persistence failure: `500 Internal Server Error`

## Observability
- Every request carries or receives `X-Correlation-Id`.
- Server logs include correlation id, actor id, action, and outcome without exposing full PHI.

## Traceability
- FR-6
- NFR-4