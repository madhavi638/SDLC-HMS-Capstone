# HMS-6 Design Review Report

## Document Control
- Ticket ID: HMS-6
- Phase: 4 (Design Review)
- Inputs Reviewed:
  - artifacts/architecture/HMS-6-design-spec.md
  - artifacts/architecture/adr/HMS-6-ADR-001.md
  - artifacts/database/HMS-6-database-design.md
- Reviewer Agent: sdlc-design-review
- Status: Draft for Approval

## Review Outcome
- Overall assessment: APPROVED WITH ACTIONS
- Design quality: Strong and implementation-ready for core HMS-6 scope
- Governance compliance: Meets phase expectations with manageable open decisions

## Strengths
1. Complete functional coverage for booking, rescheduling, cancellation, schedule views, notifications, reminders, and conflict prevention.
2. Strong consistency between architecture and database design, especially on lifecycle states and outbox event patterns.
3. Robust concurrency protection through database-level exclusion constraints for both doctor and room overlaps.
4. Security controls are clearly defined at API boundary using JWT and RBAC policy checks.
5. Reliability design includes retry/dead-letter handling and idempotency for reminder/notification events.

## Findings
### High Priority
1. Role-action matrix is not yet fully specified.
- Impact: Authorization behavior may be inconsistent across create, reschedule, cancel, and view operations.
- Recommendation: Define and version a canonical role matrix before implementation execution begins.

2. Lifecycle transition policy is partially defined.
- Impact: Ambiguity in allowed transitions (for example CheckedIn/Completed paths) may cause service and test divergence.
- Recommendation: Finalize state transition table with valid and invalid transition rules.

### Medium Priority
3. Notification/reminder SLA targets remain TBD.
- Impact: NFR-014 and NFR-018 verification criteria are not yet measurable.
- Recommendation: Define p95 API latency targets and delivery success/retry thresholds before verification phase.

4. Room-assignment requirement policy is unresolved.
- Impact: Ambiguity on when room_id is mandatory may produce inconsistent validation behavior.
- Recommendation: Define appointment-type-based room policy and encode it in service validation rules.

### Low Priority
5. API error contract is not fully standardized.
- Impact: Frontend handling of conflict and authorization failures may vary.
- Recommendation: Adopt a standard error payload format (error_code, message, trace_id, details).

## Standards and Traceability Check
- Architecture artifact naming: PASS
- ADR naming and content completeness: PASS
- Database artifact traceability to FR/NFR: PASS
- Evidence of conflict-prevention and notification reliability design: PASS
- Known open decisions documented: PASS

## Risk Register Update
- R-DR6-1: Authorization ambiguity due to unresolved role matrix. Severity: High.
- R-DR6-2: Lifecycle transition ambiguity for post-booking states. Severity: High.
- R-DR6-3: Unquantified latency and notification reliability thresholds. Severity: Medium.
- R-DR6-4: Room mandatory-policy uncertainty by appointment type. Severity: Medium.

## Action Items for Next Phases
1. Publish finalized role-action matrix and wire into implementation policy config.
2. Publish lifecycle state transition matrix and add negative transition tests.
3. Define measurable NFR thresholds for latency and notification reliability.
4. Finalize room requirement policy and enforce in API validation.
5. Standardize API error payload contract across appointment endpoints.

## Exit Criteria Decision
- Phase 4 can proceed to implementation planning because:
  - Core architecture and database design are coherent and feasible.
  - Critical risks are known and can be tracked in planning/execution.
  - No blocker prevents sprint-level implementation planning.
- Condition: Action items must be reflected in Phase 5 implementation manifest and Phase 8 verification report.
