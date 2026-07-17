# HMS-6 Implementation Manifest

## Document Control
- Ticket ID: HMS-6
- Phase: 5 (Implementation Planning)
- Inputs:
  - artifacts/architecture/HMS-6-design-spec.md
  - artifacts/review/HMS-6-design-review.md
  - artifacts/database/HMS-6-database-design.md
- Agent: sdlc-impl-planning
- Status: Draft for Approval

## 1. Objective
Deliver HMS-6 appointment management end to end with secure booking lifecycle operations, conflict-safe scheduling, calendar/list visibility, and reliable notification/reminder event handling.

## 2. Scope
In scope:
- Backend APIs for appointment create, reschedule, cancel, and list/calendar retrieval.
- Role-aware access control for appointment read/write operations.
- Service-layer lifecycle state machine and conflict detection.
- Repository integration with appointment, status history, and outbox tables.
- Reminder scheduler and notification outbox dispatch workflow.
- Frontend pages/components for booking and schedule visualization.
- Automated tests (unit + integration + concurrency-focused) for functional and security paths.

Out of scope:
- Billing and payment flows.
- Prescription/clinical modules.
- Doctor profile management workflows beyond lookup usage.
- External SMS/email provider integration hardening beyond stub/mock adapters.

## 3. Implementation Workstreams
### WS-1 Backend API and Domain Model
- Create appointment router and request/response schemas.
- Implement endpoints:
  - POST /api/v1/appointments
  - PATCH /api/v1/appointments/{appointment_id}/reschedule
  - PATCH /api/v1/appointments/{appointment_id}/cancel
  - GET /api/v1/appointments
- Implement lifecycle validation rules and transition guards.
- Implement standardized error contract (error_code, message, trace_id, details).

### WS-2 Authorization and Policy
- Integrate JWT auth dependency for all appointment endpoints.
- Define and enforce canonical role-action matrix:
  - appointment_write_roles: Admin, Receptionist
  - appointment_read_roles: Admin, Receptionist, Doctor, Patient
- Add policy config artifact for maintainable role mapping.
- Add authorization allow/deny tests for each endpoint.

### WS-3 Conflict Resolution and Persistence
- Implement repository methods for appointment lifecycle operations.
- Translate DB conflict errors to deterministic 409 API responses.
- Enforce room requirement policy by appointment type in service validation.
- Record state transitions in appointment_status_history.

### WS-4 Notifications and Reminder Pipeline
- Implement transactional outbox writes on book/reschedule/cancel.
- Implement reminder selection logic and idempotency key generation.
- Implement dispatcher skeleton with retry and dead-letter state transitions.
- Add observability counters/logs for outbox backlog and retry outcomes.

### WS-5 Frontend Scheduling Experience
- Build AppointmentCreateForm with validation and conflict feedback.
- Build AppointmentListView and AppointmentCalendarView with filter controls.
- Add reschedule and cancel actions with role-aware enablement.
- Standardize frontend error rendering against backend error schema.

### WS-6 Quality and Verification Readiness
- Unit tests for lifecycle transitions and policy checks.
- Integration tests for create/reschedule/cancel/list flows.
- Negative tests for unauthorized and invalid transition attempts.
- Concurrency tests for doctor-slot and room-slot double-book prevention.
- Reminder/outbox tests for idempotency and retry/dead-letter transitions.

## 4. Phase 4 Action Item Closure Plan
1. Role matrix gap: closed in WS-2 with explicit role-action policy and endpoint tests.
2. Lifecycle transition ambiguity: closed in WS-1 with published transition table and negative tests in WS-6.
3. SLA ambiguity for NFR-014/NFR-018: closed by defining initial verification thresholds:
- API p95 latency <= 400 ms for booking/list baseline workload.
- Notification event enqueue success rate >= 99.5% in integration tests.
- Reminder dispatch success rate >= 99% with retry policy enabled in controlled failure tests.
4. Room mandatory-policy ambiguity: closed in WS-3 by configurable appointment-type rule enforcement.
5. API error contract inconsistency: closed in WS-1 and WS-5 with standardized error payload and UI mapping.

## 5. Task Breakdown and Ownership
| Task ID | Description | Area | Depends On |
|---|---|---|---|
| HMS6-IMP-01 | Create appointment API router and schemas | backend | none |
| HMS6-IMP-02 | Implement appointment service lifecycle/state machine | backend | HMS6-IMP-01 |
| HMS6-IMP-03 | Implement role matrix policy config and auth checks | backend/configs | HMS6-IMP-01 |
| HMS6-IMP-04 | Implement repository layer for appointments/history/outbox | backend | HMS6-IMP-02 |
| HMS6-IMP-05 | Implement conflict translation and room policy enforcement | backend | HMS6-IMP-02, HMS6-IMP-04 |
| HMS6-IMP-06 | Implement outbox writer and reminder scheduler logic | backend | HMS6-IMP-04 |
| HMS6-IMP-07 | Build frontend booking/list/calendar and actions | frontend | HMS6-IMP-01 |
| HMS6-IMP-08 | Add frontend auth/error handling alignment | frontend | HMS6-IMP-07, HMS6-IMP-03 |
| HMS6-IMP-09 | Add unit/integration/concurrency tests | tests | HMS6-IMP-02, HMS6-IMP-03, HMS6-IMP-04, HMS6-IMP-06 |
| HMS6-IMP-10 | Produce execution report and trace evidence | artifacts | HMS6-IMP-01..09 |

## 6. Sequencing Plan
1. Backend API contracts and lifecycle foundation.
2. Authorization policy and role matrix integration.
3. Persistence integration with conflict handling.
4. Outbox/reminder pipeline implementation.
5. Frontend booking and schedule UX implementation.
6. Automated test coverage and evidence capture.
7. Phase 6 execution reporting.

## 7. Deliverables for Phase 6
- backend/ appointment feature implementation files.
- frontend/ appointment feature implementation files.
- tests/ unit and integration test files for HMS-6.
- configs/ authorization or policy files for appointment matrix.
- artifacts/implementation/HMS-6-execution-report.md

## 8. Acceptance Mapping
- AC-1 -> HMS6-IMP-01, HMS6-IMP-02, HMS6-IMP-04, HMS6-IMP-07, HMS6-IMP-09
- AC-2 -> HMS6-IMP-02, HMS6-IMP-04, HMS6-IMP-05, HMS6-IMP-09
- AC-3 -> HMS6-IMP-02, HMS6-IMP-04, HMS6-IMP-07, HMS6-IMP-09
- AC-4 -> HMS6-IMP-06, HMS6-IMP-09
- AC-5 -> HMS6-IMP-06, HMS6-IMP-09
- AC-6 -> HMS6-IMP-05, HMS6-IMP-09
- AC-7 -> HMS6-IMP-05, HMS6-IMP-09
- AC-8 -> HMS6-IMP-03, HMS6-IMP-08, HMS6-IMP-09

## 9. Risks and Mitigations
- Risk: Existing codebase currently centered on HMS-1 may require structural extension for appointment module.
- Mitigation: Introduce modular appointment package boundaries aligned with existing backend layering.

- Risk: Reminder scheduler behavior can be timing-sensitive in tests.
- Mitigation: Use clock abstraction and deterministic scheduler test harness.

- Risk: Database conflict constraints may surface provider-specific exception details.
- Mitigation: Normalize exceptions in repository layer to stable domain conflict errors.

- Risk: External notification providers are not integrated in this phase.
- Mitigation: Use adapter interfaces with mock provider and outbox verification as source of truth.

## 10. Ready-to-Execute Gate
Phase 5 planning is complete and ready to proceed to Phase 6 after approval.
