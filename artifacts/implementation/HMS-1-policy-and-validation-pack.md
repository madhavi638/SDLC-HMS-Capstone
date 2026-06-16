# HMS-1 Policy and Validation Pack

## TASK-001 RBAC Role-Permission Matrix Finalization

### Permission Naming
- `patient:create`
- `patient:update`
- `patient:read`

### Default Rule
- Deny by default for any unknown role, missing role, or unknown permission.

### Role Matrix

| Role | patient:create | patient:update | patient:read |
|---|---|---|---|
| `admin` | Allow | Allow | Allow |
| `registration_clerk` | Allow | Allow | Allow |
| `nurse` | Deny | Allow | Allow |

### Exception Handling
- Requests with missing or invalid JWT claims return `401 Unauthorized`.
- Requests with valid JWT but insufficient permissions return `403 Forbidden`.
- Route handlers never infer permissions from endpoint shape; every protected action maps to an explicit permission constant.

## TASK-002 Patient Data Dictionary and Immutable Field Freeze

### Mandatory Fields
- `first_name`
- `last_name`
- `date_of_birth`
- `gender`
- `phone`
- `address_line1`
- `city`
- `state`
- `postal_code`
- `country`
- `national_id`

### Optional Fields
- `email`
- `address_line2`
- `emergency_contact_name`
- `emergency_contact_phone`
- `insurance_policy_number`
- `notes`

### Immutable Fields
- `patient_id`
- `national_id`
- `date_of_birth`
- `created_at`
- `created_by`

### Mutability Rules
- Demographic corrections are allowed for mutable fields.
- Immutable field update attempts return `409 Conflict`.
- Update requests require the current `version` field for optimistic concurrency control.

## TASK-003 Deterministic Audit Durability Semantics Specification

### Success Semantics
- `POST /api/v1/patients` and `PUT /api/v1/patients/{patient_id}` succeed only when both the patient mutation and the corresponding audit record are durably committed in the same database transaction.

### Failure Semantics
- If patient validation fails, return `400 Bad Request`; no patient or audit record is committed.
- If authorization fails, return `401` or `403`; no patient or audit record is committed.
- If patient persistence or audit persistence fails, the transaction is rolled back and the API returns `503 Service Unavailable` for infrastructure failures or `409 Conflict` for deterministic data conflicts.

### Outcome Matrix

| Patient Write | Audit Write | API Result | Persistence Outcome |
|---|---|---|---|
| Success | Success | 2xx | Commit both |
| Success | Failure | 503 | Roll back both |
| Failure | Not attempted | 4xx/5xx | Roll back all |

## TASK-004 PHI Field Visibility and Masking Policy Finalization

### Full Visibility Roles
- `admin`
- `nurse`

### Masked Visibility Rules For `registration_clerk`
- `national_id`: mask all but last 4 characters.
- `insurance_policy_number`: mask all but last 4 characters.
- `notes`: hidden.

### Logging Rules
- Error payloads never include raw PHI values.
- Audit summaries store changed field names and masked values for masked fields.

## TASK-005 API Contract and Error Semantics Freeze

### Endpoints
- `POST /api/v1/patients`
- `PUT /api/v1/patients/{patient_id}`
- `GET /api/v1/patients/{patient_id}`

### Standard Error Model

```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "You do not have access to perform this action.",
    "correlation_id": "uuid"
  }
}
```

### Status Semantics
- `201 Created`: patient created and audit committed.
- `200 OK`: patient returned or updated and audit committed.
- `400 Bad Request`: schema or validation failure.
- `401 Unauthorized`: missing or invalid token.
- `403 Forbidden`: token valid but permission denied.
- `404 Not Found`: patient identifier not present.
- `409 Conflict`: immutable field attempt, optimistic concurrency mismatch, or duplicate unique identifier.
- `503 Service Unavailable`: database or audit persistence failure.

### Observability
- Every response includes `X-Correlation-ID`.
- The same correlation identifier is stored on audit events.

## TASK-006 Persistence Constraints and Concurrency Control Implementation Plan
- Patient writes and audit writes share one SQL transaction.
- `patients.patient_id` is unique.
- `patients.national_id` is unique.
- `patients.version` supports optimistic concurrency on update.
- Illegal immutable mutations are rejected in the service layer before flush.

## TASK-007 Authorization and PHI Enforcement Implementation Plan
- JWT authentication resolves `sub` and `role` claims.
- Route-level dependencies map each endpoint to an explicit permission.
- Response shaping applies role-based visibility and masking before JSON serialization.
- Deny-by-default is implemented in one RBAC policy table.

## TASK-008 Performance Target Definition and Baseline Validation Plan
- `GET /api/v1/patients/{patient_id}` p95 latency target: <= 250 ms at 50 concurrent users.
- `POST` and `PUT` p95 latency target: <= 400 ms at 25 concurrent users with audit enabled.
- Baseline validation approach: run endpoint-level load tests with audit writes enabled and compare measured p95 latency and error rate to thresholds.

## TASK-009 Reliability Failure-Mode Behavior Definition and Validation Plan
- Auth token decoding failure returns deterministic `401`.
- Database connectivity or transaction failure returns deterministic `503`.
- Optimistic concurrency and immutable-field conflicts return deterministic `409`.
- Recovery validation requires a successful create and read after restoring database connectivity.

## TASK-010 Integrated Verification, Traceability Closure, and Release Readiness Gate

### FR/NFR Traceability
- FR-1, FR-2: `POST /api/v1/patients`, unique `patient_id`, unique `national_id`, backend tests.
- FR-3, FR-4: `PUT` and `GET` patient endpoints, backend tests.
- FR-5, NFR-1, NFR-2: JWT auth, RBAC dependency, deny-by-default tests.
- FR-6: same-transaction audit log, backend tests validating audit records.
- NFR-3: masked responses, sample PostgreSQL configuration, no PHI leakage in errors.
- NFR-4, NFR-6: performance and reliability validation plans captured for downstream execution.

### Remaining Risks
- Production-grade availability and load validation require deployment infrastructure not present in this repository.
- JWT identity provider integration remains environment-specific and is represented with shared-secret signing for local validation.