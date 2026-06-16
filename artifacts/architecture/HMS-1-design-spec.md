# HMS-1 Architecture Design Specification

## 1. Document Control
- Ticket ID: HMS-1
- Title: Patient Management Baseline Architecture
- Version: 1.0
- Status: Draft for review
- Date: 2026-06-15
- Owner: SDLC Architecture Agent
- Reference Inputs:
  - `artifacts/requirements/HMS-1-problem-spec.md`
  - `artifacts/requirements/SRS.md`

## 2. Purpose and Scope
This design specification defines the target architecture for HMS-1, scoped to Patient Management baseline capabilities:
- Create patient record
- Update patient record
- View patient record

The architecture is aligned with the project SRS technology stack (React, FastAPI, PostgreSQL) and includes traceability to HMS-1 functional and non-functional requirements.

### In Scope
- Architecture for patient create/update/view workflows
- Security controls for authenticated and authorized access
- Auditable change logging for patient create/update actions
- Initial deployment and scalability approach for first delivery

### Out of Scope
- Doctor, appointment, billing, prescription, and analytics module architectures
- Detailed UI screen-level design
- Detailed CI/CD pipeline implementation

## 3. Architecture Drivers

### 3.1 Functional Drivers
- FR-1: Create patient record
- FR-2: Unique patient identifier
- FR-3: Update patient record
- FR-4: Retrieve/view patient record by identifier
- FR-5: Prevent unauthorized access
- FR-6: Log create/update actions

### 3.2 Non-Functional Drivers
- NFR-1: Authenticated access
- NFR-2: Role-based authorization
- NFR-3: Encryption in transit and at rest
- NFR-4: 99.9% availability target
- NFR-5: Staff usability expectations
- NFR-6: Concurrent usage support

## 4. Assumptions and Open Issues

### Assumptions
- HMS-1 is the first delivery increment focused on Patient Management baseline only.
- JWT authentication service is available or will be delivered as part of backend platform baseline.
- Hospital staff roles relevant to HMS-1 include at least Registration Clerk, Nurse, and Admin (exact list TBD).
- PostgreSQL will be managed in an environment that supports backup and high availability.

### Open Issues (TBD)
- Final role-permission matrix for create/update/view actions.
- Mandatory patient attributes and immutable fields.
- Audit log retention duration and compliance policy details.
- Quantitative performance targets for concurrent user load.
- PHI masking/redaction rules for non-clinical users.

## 5. System Context
HMS-1 is delivered as a web application slice in the broader HMS platform:
- Presentation Layer: React web client for authorized hospital staff.
- Service Layer: FastAPI service exposing patient management APIs.
- Data Layer: PostgreSQL for transactional data and audit records.
- Governance Layer: AI governance agents remain external to runtime execution path and consume artifacts/APIs for SDLC governance.

### External Actors
- Authorized Staff User
- Identity Provider / Auth Service (JWT issuer)
- Operations/Admin User (for support, logs, monitoring)

## 6. High-Level Architecture

### 6.1 Architecture Style
HMS-1 uses a modular monolith architecture:
- Single deployable backend service (FastAPI)
- Internal module boundaries to isolate domains and reduce coupling
- Shared transactional PostgreSQL database with schema boundaries

Rationale: fastest path for first delivery while preserving migration path to future service decomposition.

### 6.2 Logical Components and Responsibilities
1. React Patient UI Module
- Capture patient create/update input
- Trigger patient lookup/view workflows
- Present validation and authorization feedback

2. API Gateway Layer (FastAPI routing layer)
- Expose REST endpoints under `/api/v1/patients`
- Perform request validation and response shaping

3. AuthN/AuthZ Middleware
- Validate JWT on protected endpoints
- Resolve user identity and roles
- Enforce route-level RBAC policies

4. Patient Application Service
- Coordinate patient business use-cases
- Enforce business invariants (identifier uniqueness, update constraints)
- Trigger domain events for audit logging

5. Patient Repository/Data Access
- Perform transactional CRUD operations for patient records
- Encapsulate SQL/ORM operations and persistence concerns

6. Audit Logging Service
- Persist append-only audit records for create/update operations
- Capture actor, action, timestamp, entity id, and change summary

7. PostgreSQL Database
- Store patient master data
- Store user-role mapping (if local) or authorization cache
- Store immutable audit event records

## 7. Data Flow Design

### 7.1 Create Patient Flow
1. User submits patient form in React UI.
2. FastAPI validates JWT and RBAC permission for create action.
3. Patient Application Service validates required fields and uniqueness constraints.
4. Repository writes patient record in PostgreSQL transaction.
5. Audit Logging Service writes create event in same logical transaction boundary (or immediate guaranteed follow-up within same request).
6. API returns created patient identifier and summary payload.

### 7.2 Update Patient Flow
1. User requests update for an existing patient.
2. FastAPI validates JWT and update permission.
3. Service fetches current record, validates mutability rules, and applies updates.
4. Repository commits updated patient data.
5. Audit Logging Service records update action with before/after change summary metadata.
6. API returns updated patient payload.

### 7.3 View Patient Flow
1. User searches by patient identifier.
2. FastAPI validates JWT and view permission.
3. Service queries repository for patient record.
4. API returns patient data according to role-based field visibility rules (TBD).

## 8. Database Approach

### 8.1 Persistence Strategy
- Primary relational store: PostgreSQL
- Transaction model: ACID transactions for patient create/update
- Data integrity:
  - Primary key and unique constraints on patient identifier
  - Check constraints for key domain fields where applicable
  - Optional optimistic locking/version field for concurrent update protection

### 8.2 Candidate Schema (Conceptual)
- `patients`
  - `patient_id` (unique business identifier)
  - demographic and contact fields (final mandatory set TBD)
  - `created_at`, `updated_at`, `created_by`, `updated_by`

- `audit_log`
  - `audit_id` (PK)
  - `entity_type` (Patient)
  - `entity_id` (`patient_id`)
  - `action` (CREATE/UPDATE)
  - `actor_id`
  - `event_timestamp`
  - `change_summary` (structured JSON/text)

### 8.3 Data Protection
- TLS for all application-database and client-application communication paths.
- Encryption at rest enabled for PostgreSQL storage volumes and backups.
- Restrict direct database access to service accounts and operations-only controls.

## 9. API Approach

### 9.1 API Style
- RESTful JSON APIs via FastAPI
- Versioned base path: `/api/v1`

### 9.2 HMS-1 Endpoint Set (Contract-Level)
- `POST /api/v1/patients`
  - Purpose: create patient
  - Auth: role with `patient:create`

- `PUT /api/v1/patients/{patient_id}`
  - Purpose: update patient
  - Auth: role with `patient:update`

- `GET /api/v1/patients/{patient_id}`
  - Purpose: retrieve patient
  - Auth: role with `patient:read`

### 9.3 API Quality Constraints
- Request validation errors return standard structured error responses.
- Authorization failures return consistent 401/403 semantics.
- Correlation ID propagated in request/response for tracing and audit alignment.

## 10. Security Design

### 10.1 Authentication
- JWT-based authentication as specified in SRS.
- Token validation at backend middleware for all protected endpoints.

### 10.2 Authorization
- RBAC policy checks for each patient endpoint operation.
- Default deny behavior for missing/invalid permissions.

### 10.3 Auditability
- Mandatory audit events for patient create and update actions.
- Audit records include actor identity and timestamp to satisfy FR-6.

### 10.4 Sensitive Data Handling
- Encrypt data in transit (TLS).
- Encrypt data at rest in PostgreSQL and backups.
- Minimize sensitive data exposure in logs and error payloads.

## 11. Deployment Design

### 11.1 Runtime Topology (Initial)
- React frontend deployed as static web app behind HTTPS.
- FastAPI backend deployed as containerized service.
- PostgreSQL deployed as managed database service.
- Reverse proxy/load balancer fronts API service.

### 11.2 Environment Segmentation
- Separate environments: Dev, Test, Prod.
- Environment-specific secrets management for JWT signing config, DB credentials, and encryption keys.

### 11.3 Availability Considerations
- Stateless API instances support horizontal scaling.
- Database backups and restore procedures required for reliability target.
- Health checks and basic monitoring required for uptime management.

## 12. Scalability and Performance Considerations
- Scale API tier horizontally based on request load.
- Add indexes for patient identifier and commonly searched fields.
- Use connection pooling for PostgreSQL.
- Reserve option for read replicas when read-heavy usage emerges.
- Introduce caching only after profiling; avoid premature complexity in HMS-1.

## 13. Risks and Mitigations
| Risk ID | Risk | Impact | Mitigation |
|---|---|---|---|
| AR-1 | Role definitions remain TBD | Authorization rework | Finalize role matrix before implementation sprint starts |
| AR-2 | Mandatory data fields unresolved | API/schema churn | Freeze patient data dictionary in design review |
| AR-3 | Audit policy not finalized | Compliance gaps | Define retention and review policy before production |
| AR-4 | Unknown load targets | Performance uncertainty | Set measurable NFR target and execute baseline load tests |
| AR-5 | Single database instance as bottleneck | Reliability/performance risk | Use managed HA options and backup drills |

## 14. Requirement Traceability Matrix
| Requirement ID | Design Coverage |
|---|---|
| FR-1 | Sections 6, 7.1, 9.2 (`POST /patients`), 8 |
| FR-2 | Sections 6.4, 8.1 (unique constraints), 8.2 |
| FR-3 | Sections 6, 7.2, 9.2 (`PUT /patients/{patient_id}`), 8 |
| FR-4 | Sections 6, 7.3, 9.2 (`GET /patients/{patient_id}`) |
| FR-5 | Sections 6.3, 9.2 (auth per endpoint), 10.1, 10.2 |
| FR-6 | Sections 6.6, 7.1, 7.2, 10.3, 8.2 (`audit_log`) |
| NFR-1 | Sections 10.1, 9.3 |
| NFR-2 | Sections 10.2, 6.3 |
| NFR-3 | Sections 8.3, 10.4 |
| NFR-4 | Sections 11.3, 12 |
| NFR-5 | Sections 6.1, 7 (workflow simplicity), 9.3 |
| NFR-6 | Sections 12, 11.1 |

## 15. Review and Approval Checklist
- Requirement coverage confirmed for FR-1..FR-6 and NFR-1..NFR-6.
- Open issues captured and assigned owners (TBD).
- ADR alignment verified with `artifacts/architecture/adr/HMS-1-ADR-001.md`.
- Ready for design review and implementation planning handoff.
