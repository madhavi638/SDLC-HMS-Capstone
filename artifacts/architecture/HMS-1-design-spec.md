# HMS-1 Architecture Design Specification

## Document Control
- Ticket ID: HMS-1
- Phase: 2 (Architecture)
- Input Artifact: artifacts/requirements/HMS-1-problem-spec.md
- Source Constraints: artifacts/requirements/SRS.md
- Status: Draft for Approval

## 1. Scope
This design covers HMS-1 Patient Management baseline only:
- Create patient record
- Update patient record
- View patient record by identifier

Out of scope: doctor, appointments, billing, prescriptions, and admin analytics.

## 2. Requirements Traceability
| Requirement | Architectural Response |
|---|---|
| FR-1 Create patient | FastAPI endpoint POST /api/v1/patients with validation and persistence |
| FR-2 Unique identifier | Database primary key with generated UUID and unique index |
| FR-3 Update patient | FastAPI endpoint PUT /api/v1/patients/{patient_id} |
| FR-4 View patient | FastAPI endpoint GET /api/v1/patients/{patient_id} |
| FR-5 Unauthorized access denied | JWT authentication and role-based authorization middleware |
| FR-6 Audit create/update | Audit trail table and service hooks on create/update actions |
| NFR-1, NFR-2 | AuthN/AuthZ enforced at API boundary |
| NFR-3 | TLS in transit, encrypted storage policy at platform level |
| NFR-4 | Stateless API deployment with health checks and scaling |
| NFR-6 | Indexed lookups and bounded request/response payloads |

## 3. Logical Architecture
The HMS-1 slice follows the project layered model:
- Presentation layer: React UI forms and patient detail view.
- Service layer: FastAPI patient service with auth and validation.
- Data layer: PostgreSQL patient and audit tables.
- Governance layer: SDLC agents and artifact gates outside runtime path.

## 4. Component Design
### 4.1 Frontend Component
- PatientForm: create/update form with required field validation.
- PatientDetails: read-only patient profile view.
- AuthGuard: blocks unauthorized routes and actions.

### 4.2 Backend Component
- Router: patients router in versioned API namespace.
- Service: patient business rules and data mapping.
- Repository: persistence abstraction for patient and audit records.
- Security: JWT verification and role checks for create/update/view.

### 4.3 Database Component
- patients table for core patient profile.
- patient_audit_log table for create/update audit events.
- Indexes on patient_id and commonly queried attributes.

## 5. API Contract (Initial)
### POST /api/v1/patients
- Purpose: Create patient record.
- Auth: Required role in allowed patient-write roles.
- Request (example):
  - first_name
  - last_name
  - date_of_birth
  - gender
  - phone
  - email
  - address
- Response: 201 with patient_id and created fields.

### PUT /api/v1/patients/{patient_id}
- Purpose: Update existing patient record.
- Auth: Required role in allowed patient-write roles.
- Response: 200 with updated fields.

### GET /api/v1/patients/{patient_id}
- Purpose: Retrieve patient record.
- Auth: Required role in allowed patient-read roles.
- Response: 200 with patient profile.

## 6. Data Model (Conceptual)
### Patient
- patient_id: UUID (PK)
- first_name: string
- last_name: string
- date_of_birth: date
- gender: string
- phone: string
- email: string
- address: string
- created_at: timestamp
- updated_at: timestamp

### PatientAuditLog
- audit_id: UUID (PK)
- patient_id: UUID (FK -> Patient.patient_id)
- action: enum(CREATE, UPDATE)
- actor_id: string
- actor_role: string
- changed_fields: jsonb
- occurred_at: timestamp

## 7. Security and Compliance Design
- JWT token validation at request boundary.
- Role-based authorization policy for read and write actions.
- Minimize sensitive fields in logs and API error payloads.
- Audit logs include actor and timestamp for create/update.
- Encryption in transit via TLS and at-rest encryption handled by deployment platform policy.

## 8. Reliability and Performance Design
- Stateless backend service to support horizontal scaling.
- Database indexes for patient_id and lookup fields.
- Timeouts and structured error handling at API boundary.
- Health endpoints for deployment monitoring.

## 9. Validation Strategy
- Unit tests for patient service and authorization checks.
- API integration tests for POST/PUT/GET workflows.
- Negative tests for unauthorized access.
- Data integrity tests for unique IDs and audit records.

## 10. Risks and Mitigations
- Missing mandatory field policy from business: keep schema extensible and mark configurable validations.
- Missing quantitative performance target: prepare baseline load test harness and finalize threshold later.
- Role matrix not finalized: centralize role policy configuration.

## 11. Open Decisions
- Final mandatory patient attributes and immutability rules.
- Authoritative role matrix for patient read/write.
- Audit retention duration and compliance review cadence.

## 12. Deliverables Produced in Phase 2
- artifacts/architecture/HMS-1-design-spec.md
- artifacts/architecture/adr/HMS-1-ADR-001.md
