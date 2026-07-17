# HMS-1 Implementation Manifest

## Document Control
- Ticket ID: HMS-1
- Phase: 5 (Implementation Planning)
- Inputs:
  - artifacts/architecture/HMS-1-design-spec.md
  - artifacts/review/HMS-1-design-review.md
  - artifacts/database/HMS-1-database-design.md
- Agent: sdlc-impl-planning
- Status: Draft for Approval

## 1. Objective
Deliver HMS-1 patient management baseline end to end with secure create, update, and view operations, audit logging, and validation coverage.

## 2. Scope
In scope:
- Backend API for patient create/update/get by id.
- Role-aware access control checks for read/write operations.
- Repository integration with PostgreSQL patient and audit tables.
- Frontend screens for create/update and patient detail view.
- Automated tests (unit + integration) for core and security paths.

Out of scope:
- Non-patient modules (doctor, appointment, billing, prescriptions).
- Advanced analytics and dashboards.

## 3. Implementation Workstreams
### WS-1 Backend API and Domain
- Create patient router and request/response schemas.
- Implement patient service for create/update/get operations.
- Add immutable-field validation policy (initial: patient_id, created_at, date_of_birth).
- Implement standardized error contract (code, message, trace_id, field_errors).

### WS-2 Security and Authorization
- Implement JWT auth dependency integration.
- Define and enforce role matrix:
  - patient_write_roles: Admin, RegistrationStaff
  - patient_read_roles: Admin, RegistrationStaff, Doctor
- Add authorization unit tests for allow/deny cases.

### WS-3 Persistence and Audit
- Implement repository for patients and patient_audit_logs.
- Ensure create/update actions emit audit entries with actor metadata.
- Preserve before/after snapshots for update operations.

### WS-4 Frontend Experience
- Implement PatientForm for create and update flows.
- Implement PatientDetails for patient retrieval by identifier.
- Implement route guard behavior for unauthorized access.
- Align API error display with standardized backend error schema.

### WS-5 Test and Verification Readiness
- Unit tests for service validation and authorization logic.
- API integration tests for POST, PUT, GET and negative security tests.
- DB integration assertions for audit insertion.
- Prepare verification evidence mapping to AC-1 through AC-6.

## 4. Phase 4 Action Item Closure Plan
1. Role matrix gap: closed in WS-2 via explicit matrix and tests.
2. Immutable-field policy gap: closed in WS-1 with validation rules.
3. Performance target gap: define initial SLO for verification:
- API p95 latency <= 300 ms for GET by id under baseline local load.
- Support 50 concurrent virtual users in baseline test profile.
4. Audit retention gap: capture interim policy for HMS-1:
- Retain patient audit logs for 365 days in primary store.
- Archive strategy to be finalized in later release governance.

## 5. Task Breakdown and Ownership
| Task ID | Description | Area | Depends On |
|---|---|---|---|
| HMS1-IMP-01 | Create backend patient API router and schemas | backend | none |
| HMS1-IMP-02 | Implement patient service and immutable validation | backend | HMS1-IMP-01 |
| HMS1-IMP-03 | Implement role matrix policy and auth checks | backend/configs | HMS1-IMP-01 |
| HMS1-IMP-04 | Implement repositories for patient and audit | backend | HMS1-IMP-02 |
| HMS1-IMP-05 | Implement frontend patient form and details view | frontend | HMS1-IMP-01 |
| HMS1-IMP-06 | Implement frontend route guard and error handling | frontend | HMS1-IMP-05 |
| HMS1-IMP-07 | Add unit and integration tests | tests | HMS1-IMP-02, HMS1-IMP-03, HMS1-IMP-04 |
| HMS1-IMP-08 | Produce execution report evidence | artifacts | HMS1-IMP-01..07 |

## 6. Sequencing Plan
1. Backend API and validation foundation.
2. Authorization policy matrix integration.
3. Persistence and audit integration.
4. Frontend feature implementation.
5. Automated testing and evidence capture.
6. Phase 6 execution reporting.

## 7. Deliverables for Phase 6
- backend/ patient feature implementation files.
- frontend/ patient feature implementation files.
- tests/ unit and integration test files.
- configs/ role and policy configuration as needed.
- artifacts/implementation/HMS-1-execution-report.md

## 8. Acceptance Mapping
- AC-1 -> HMS1-IMP-01, HMS1-IMP-02, HMS1-IMP-04, HMS1-IMP-07
- AC-2 -> HMS1-IMP-02, HMS1-IMP-04, HMS1-IMP-07
- AC-3 -> HMS1-IMP-03, HMS1-IMP-06, HMS1-IMP-07
- AC-4 -> HMS1-IMP-04, HMS1-IMP-07
- AC-5 -> HMS1-IMP-03, deployment TLS controls, HMS1-IMP-07
- AC-6 -> HMS1-IMP-07 with baseline performance checks

## 9. Risks and Mitigations
- Risk: Missing real JWT integration details in current repo.
- Mitigation: Use pluggable dependency boundary and mockable auth provider.

- Risk: Frontend stack bootstrap details are not present.
- Mitigation: Implement minimal modular structure and document assumptions in execution report.

- Risk: Performance thresholds may require environment tuning.
- Mitigation: Treat initial SLO as baseline and capture measured results in verification.

## 10. Ready-to-Execute Gate
Phase 5 planning is complete and ready to proceed to Phase 6 after approval.
