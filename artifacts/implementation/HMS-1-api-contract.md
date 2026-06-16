# HMS-1 API Contract

## Base Path
- `/api/v1`

## Authentication
- Bearer JWT required for all patient endpoints.
- Required claims: `sub`, `role`.

## Headers
- Optional request header: `X-Correlation-Id`
- Response header: `X-Correlation-Id`

## Endpoints

### `POST /api/v1/patients`
- Auth: `patient:create`
- Request body fields:
  - `patient_id`, `first_name`, `last_name`, `date_of_birth`, `gender`
  - optional contact and note fields
- Success: `201 Created`
- Errors: `400`, `401`, `403`, `409`, `500`

### `PUT /api/v1/patients/{patient_id}`
- Auth: `patient:update`
- Immutable fields rejected if present in mutation payload.
- Success: `200 OK`
- Errors: `400`, `401`, `403`, `404`, `409`, `500`

### `GET /api/v1/patients/{patient_id}`
- Auth: `patient:read`
- Success payload is filtered according to role-based PHI policy.
- Success: `200 OK`
- Errors: `401`, `403`, `404`

## Error Model
```json
{
  "detail": "Human-readable error message",
  "correlation_id": "uuid-or-client-supplied-value"
}
```

## Traceability
- FR-1 through FR-6
- NFR-1 through NFR-3