# HMS-6 Code Review Report

## Document Control
- Ticket ID: HMS-6
- Phase: 7 (Code Review)
- Inputs:
  - source_code/
  - artifacts/implementation/HMS-6-execution-report.md
- Agent: SDLC Code Review Agent
- Status: Updated for Approval

## Findings (Ordered by Severity)

### High
1. Conflict detection and create/update writes are not atomic.
- Evidence: backend/app/service.py performs conflict checks before write, while repository write operations occur in separate calls without locking/transaction semantics.
- Impact: Under concurrent requests, two overlapping bookings may both pass conflict checks and be created, violating no double-booking requirements.
- Recommendation: Move conflict check + write into a single atomic repository operation with lock/transaction semantics (or DB-level exclusion constraints in runtime repository).

### Medium
2. Appointment authorization is enforced only at router level and not in service methods.
- Evidence: backend/app/service.py appointment methods accept actor_role but do not enforce authorization, relying on router pre-checks.
- Impact: Any direct service usage (tests, scripts, future integrations) can bypass role restrictions.
- Recommendation: Add service-level authorization guard or explicitly document and enforce a single protected entry boundary.

3. Test coverage misses explicit room-conflict and invalid-transition negative scenarios in router-level tests.
- Evidence: tests/test_appointment_router_security.py validates auth flows, but does not cover room overlap conflict behavior or invalid lifecycle transition through router endpoints.
- Impact: Regressions in key business rules (FR-023, BR-010) may go undetected.
- Recommendation: Add integration tests for room conflict rejection and cancel/reschedule invalid state transitions.

### Low
4. Router depends on a private service helper.
- Evidence: backend/app/router.py calls AppointmentService._appointment_snapshot directly.
- Impact: Tight coupling to internal implementation details increases refactor risk.
- Recommendation: Expose a public serializer method or return already-serialized payloads from service methods.

## Positive Observations
1. Appointment lifecycle operations (book, reschedule, cancel, list) are implemented end to end with coherent contracts.
2. Outbox event generation and reminder idempotency logic are present and covered in service-level tests.
3. Role matrix for HMS-6 is externalized into dedicated config and integrated with security checks.
4. Validation logic for datetime fields and appointment windows is implemented at schema boundary.

## Testing and Verification Gaps
1. No concurrency stress evidence demonstrating conflict-prevention reliability under simultaneous booking attempts.
2. No performance measurement evidence yet for p95 response-time thresholds.
3. Frontend remains a payload prototype and is not validated against live backend execution paths.

## Overall Decision
- Review result: APPROVED_WITH_NOTES
- Phase progression guidance: Proceed to Phase 8 verification with priority on concurrency validation and expanded negative-path integration tests.
