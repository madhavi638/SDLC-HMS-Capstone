# HMS-3 Architecture Design Specification

## 1. Document Control
- Ticket ID: HMS-3
- Title: Appointment Management Baseline Architecture
- Version: 1.0
- Status: Draft for review
- Date: 2026-06-15
- Owner: SDLC Architecture Agent
- Reference Inputs:
  - artifacts/requirements/HMS-3-problem-spec.md
  - artifacts/requirements/SRS.md

## 2. Purpose and Scope
This design specification defines the target architecture for HMS-3, scoped to Appointment Management baseline capabilities:
- Create appointment
- Reschedule appointment
- Cancel appointment
- Retrieve appointments by patient, doctor, and date range

The architecture aligns with the project SRS stack (React, FastAPI, PostgreSQL) and preserves traceability to HMS-3 functional and non-functional requirements.

### In Scope
- Architecture for appointment lifecycle workflows
- Security controls for authenticated and authorized access
- Audit logging for create/reschedule/cancel operations
- Transactional consistency and conflict validation approach

### Out of Scope
- Doctor profile management architecture
- Billing and prescription architecture
- Patient self-service channel design
- Detailed CI/CD and infra-as-code design

## 3. Architecture Drivers

### 3.1 Functional Drivers
- FR-1: Create appointment with patient/doctor references
- FR-2: Reject references to non-existent patient/doctor
- FR-3: Reschedule existing appointment
- FR-4: Cancel appointment with reason
- FR-5: Retrieve appointments by query filters
- FR-6: Enforce role-based access
- FR-7: Audit lifecycle mutations

### 3.2 Non-Functional Drivers
- NFR-1: Authenticated access
- NFR-2: Encryption in transit/at rest
- NFR-3: Concurrent-user performance target readiness
- NFR-4: 99.9% availability target
- NFR-5: Usability for authorized staff workflows

## 4. Assumptions and Open Issues

### Assumptions
- HMS-3 is limited to staff-driven appointment workflows.
- JWT auth provider exists for backend token validation.
- Existing patient and doctor datasets are queryable by ID.
- Appointment timestamps are stored in UTC with presentation conversion at UI edges.

### Open Issues (TBD)
- Final overlap policy (allow/disallow double-booking, override paths).
- Final role-permission mappings for scheduling operations.
- Required cancellation reason catalog.
- Quantitative API latency and throughput targets.
- Time-zone policy for hospitals with multi-location operations.

## 5. System Context
HMS-3 extends HMS as a web-delivered capability:
- Presentation Layer: React scheduling UI for authorized users.
- Service Layer: FastAPI appointment APIs.
- Data Layer: PostgreSQL for appointments and audit events.
- Governance Layer: External SDLC agents consume artifacts and reports; not in request path.

### External Actors
- Scheduling Staff
- Doctors (availability input source)
- Identity Provider / JWT issuer
- Operations/Admin

## 6. High-Level Architecture

### 6.1 Architecture Style
Modular monolith in FastAPI with explicit appointment domain boundaries and shared database transactions.

Rationale: low delivery overhead for early scope while retaining future decomposition options.

### 6.2 Logical Components and Responsibilities
1. React Appointment UI Module
- Capture create/reschedule/cancel inputs
- Support date-range and participant searches
- Display validation and authorization outcomes

2. FastAPI Routing Layer
- Expose REST endpoints under /api/v1/appointments
- Validate request schema and map responses

3. AuthN/AuthZ Middleware
- Validate JWT
- Resolve role claims
- Enforce permission checks per operation

4. Appointment Application Service
- Enforce domain rules and status transitions
- Validate entity references (patient/doctor)
- Coordinate conflict checks and transactional writes

5. Availability and Conflict Policy Component
- Evaluate overlap policy against existing appointments
- Return deterministic conflict decision with reason codes

6. Appointment Repository
- Execute persistence and query operations
- Apply transactional boundaries for mutation + audit durability

7. Audit Logging Service
- Persist immutable lifecycle events for create/reschedule/cancel
- Store actor, action, timestamp, and change summary metadata

8. PostgreSQL Database
- Store appointment aggregates and indexes
- Store audit records

## 7. Data Flow Design

### 7.1 Create Appointment Flow
1. User submits appointment payload (patient_id, doctor_id, start_time, end_time).
2. API validates JWT and appointment:create permission.
3. Service verifies patient/doctor existence.
4. Conflict policy checks overlap according to configured rule.
5. Repository writes appointment row; audit event is persisted durably.
6. API returns appointment identifier and summary.

### 7.2 Reschedule Appointment Flow
1. User requests update to start/end time.
2. API validates JWT and appointment:update permission.
3. Service validates appointment state and re-runs conflict policy.
4. Repository commits updated time window and status metadata.
5. Audit service records RESCHEDULE event.
6. API returns updated appointment payload.

### 7.3 Cancel Appointment Flow
1. User submits cancellation reason.
2. API validates JWT and appointment:cancel permission.
3. Service validates cancellable state.
4. Repository updates status to CANCELED and persists reason.
5. Audit service records CANCEL event.
6. API returns final canceled representation.

### 7.4 Retrieve Appointment Flow
1. User queries by patient, doctor, and/or date range.
2. API validates JWT and appointment:read permission.
3. Repository executes indexed search.
4. API returns filtered collection.

## 8. Database Approach

### 8.1 Persistence Strategy
- Relational model in PostgreSQL.
- ACID transactions for all create/reschedule/cancel writes.
- Referential integrity for patient_id and doctor_id links.
- Idempotency support for retry-safe mutation semantics (key policy TBD).

### 8.2 Candidate Schema (Conceptual)
- appointments
  - appointment_id (PK)
  - patient_id (FK)
  - doctor_id (FK)
  - start_time_utc
  - end_time_utc
  - status (SCHEDULED, RESCHEDULED, CANCELED)
  - cancellation_reason (nullable)
  - created_at, updated_at, created_by, updated_by

- audit_log
  - audit_id (PK)
  - entity_type (Appointment)
  - entity_id (appointment_id)
  - action (CREATE, RESCHEDULE, CANCEL)
  - actor_id
  - event_timestamp
  - correlation_id
  - change_summary

### 8.3 Indexing and Integrity
- Index on doctor_id + start_time_utc
- Index on patient_id + start_time_utc
- Index on date-range query path (start_time_utc)
- Check constraint end_time_utc > start_time_utc

### 8.4 Data Protection
- TLS for all network transport.
- Encryption at rest for DB volumes and backups.
- Restricted DB access using least-privilege service accounts.

## 9. API Approach

### 9.1 API Style
- RESTful JSON over FastAPI.
- Base path /api/v1.

### 9.2 HMS-3 Endpoint Set (Contract-Level)
- POST /api/v1/appointments
  - Purpose: create appointment
  - Auth: appointment:create

- PUT /api/v1/appointments/{appointment_id}/reschedule
  - Purpose: reschedule appointment
  - Auth: appointment:update

- PUT /api/v1/appointments/{appointment_id}/cancel
  - Purpose: cancel appointment with reason
  - Auth: appointment:cancel

- GET /api/v1/appointments
  - Purpose: query by patient, doctor, and date range
  - Auth: appointment:read

### 9.3 API Quality Constraints
- Standardized validation and error model.
- Consistent 401/403 semantics.
- Correlation ID propagation for observability and audit linking.

## 10. Security Design

### 10.1 Authentication
- JWT validation on all appointment endpoints.

### 10.2 Authorization
- RBAC permission checks per action.
- Default-deny on unknown role/permission.

### 10.3 Auditability
- Mandatory audit events for create/reschedule/cancel.
- Audit durability tied to mutation success semantics.

### 10.4 Sensitive Data Handling
- Minimize PHI exposure in logs/responses.
- Apply masking rules for roles with restricted visibility (policy TBD).

## 11. Deployment Design

### 11.1 Runtime Topology (Initial)
- React frontend on HTTPS static hosting.
- FastAPI backend containerized behind reverse proxy.
- PostgreSQL managed database.

### 11.2 Environment Segmentation
- Dev, Test, Prod separation.
- Isolated credentials and JWT configuration per environment.

### 11.3 Availability Considerations
- Horizontally scalable stateless API instances.
- DB backup/restore drills and health monitoring.
- Targeting 99.9% availability via platform controls.

## 12. Scalability and Performance Considerations
- Use indexed range queries for appointment searches.
- Connection pooling for PostgreSQL.
- Avoid heavy joins in critical scheduling path.
- Introduce caching only after profiling.

## 13. Risks and Mitigations
| Risk ID | Risk | Impact | Mitigation |
|---|---|---|---|
| AR-1 | Overlap policy unresolved | Functional ambiguity | Freeze policy in design review gate |
| AR-2 | Role matrix incomplete | Auth rework | Confirm permission matrix before implementation |
| AR-3 | Missing SLO thresholds | QA sign-off delay | Define measurable latency/throughput targets |
| AR-4 | Time-zone ambiguity | Scheduling defects | Mandate UTC storage and conversion standards |
| AR-5 | Audit durability not enforced | Compliance gap | Treat audit persistence as release-blocking behavior |

## 14. Requirement Traceability Matrix
| Requirement ID | Design Coverage |
|---|---|
| FR-1 | Sections 6, 7.1, 9.2 (POST /appointments), 8 |
| FR-2 | Sections 6.4, 7.1 step 3, 8.1 |
| FR-3 | Sections 6, 7.2, 9.2 (reschedule endpoint) |
| FR-4 | Sections 6, 7.3, 9.2 (cancel endpoint), 8.2 |
| FR-5 | Sections 7.4, 9.2 (GET /appointments), 8.3 |
| FR-6 | Sections 6.3, 9.2, 10.2 |
| FR-7 | Sections 6.7, 7.1/7.2/7.3, 10.3, 8.2 |
| NFR-1 | Sections 10.1, 9.3 |
| NFR-2 | Sections 10.2, 6.3 |
| NFR-3 | Sections 12, 8.3 |
| NFR-4 | Sections 11.3 |
| NFR-5 | Sections 7 workflows, 9.3 |

## 15. Review and Approval Checklist
- Coverage verified for FR-1..FR-7 and NFR-1..NFR-5.
- Open issues documented for policy-level decisions.
- ADR alignment verified with artifacts/architecture/adr/HMS-3-ADR-001.md.
- Ready for Phase 3 database design and migration planning.
