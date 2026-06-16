# Implementation Manifest

## Executive Summary
This manifest decomposes HMS-3 Appointment Management delivery into independently reviewable implementation tasks with explicit dependencies, test plans, and acceptance checks. The plan prioritizes closure of design-review high risks first: appointment RBAC finalization and idempotency strategy for mutation endpoints.

## Implementation Strategy
- Freeze policy and contract decisions before endpoint implementation.
- Sequence work to close security and data-integrity risks early.
- Keep each task small, testable, and gateable.
- Preserve additive delivery compatible with existing HMS-1 baseline.

## Task Breakdown

### TASK-001

Name:
Appointment RBAC Matrix Finalization

Description:
Define and approve role-permission mappings for appointment:create, appointment:update, appointment:cancel, and appointment:read. Include deny-by-default and unknown-role behavior.

Dependencies:
- None

Deliverables:
- Appointment RBAC matrix artifact
- Permission naming convention and examples
- Security review sign-off

Test Plan:
- Policy coverage review across all endpoint actions
- Negative behavior checks for unknown or missing roles
- Traceability validation to FR-6 and NFR-1

Acceptance Validation:
- All appointment actions have explicit role mappings
- Deny-by-default is documented and unambiguous
- Security and product approvals are recorded

---

### TASK-002

Name:
Scheduling Conflict Policy Freeze

Description:
Finalize overlap and double-booking policy for create and reschedule operations, including override conditions and expected error semantics.

Dependencies:
- None

Deliverables:
- Conflict policy ruleset artifact
- Decision table for allow/deny outcomes
- Exception and override policy note

Test Plan:
- Scenario matrix for overlapping windows by doctor and patient
- Boundary tests for exact-edge intervals
- Traceability check to FR-1, FR-3, and design review risks

Acceptance Validation:
- Policy outcomes are deterministic for all overlap scenarios
- Overrides are explicitly constrained by role/policy
- No unresolved overlap-policy TBD remains

---

### TASK-003

Name:
Idempotency Contract for Mutation Endpoints

Description:
Define idempotency behavior for POST create and PUT reschedule/cancel endpoints, including client key format, replay window, and duplicate-response semantics.

Dependencies:
- TASK-002

Deliverables:
- Idempotency contract specification
- Error and replay behavior matrix
- Correlation and audit linkage requirements

Test Plan:
- Retry simulation plan for network timeout and retry storms
- Duplicate-request behavior verification scenarios
- Failure-mode mapping validation for partial dependency faults

Acceptance Validation:
- Duplicate mutations cannot create inconsistent state
- Replay responses are deterministic and documented
- Design-review high-risk H2 is closed

---

### TASK-004

Name:
Cancellation Reason Governance Finalization

Description:
Finalize cancellation reason taxonomy, requiredness rules, and validation ownership (API/domain/database).

Dependencies:
- None

Deliverables:
- Cancellation reason catalog
- Validation ownership decision record
- Error semantics for invalid/missing reason cases

Test Plan:
- Positive and negative validation scenarios
- Policy consistency review with status-transition rules
- Cross-check with API contract expectations

Acceptance Validation:
- Cancellation reasons are versioned and review-approved
- Validation responsibilities are explicit and non-overlapping
- No unresolved cancellation-policy ambiguity remains

---

### TASK-005

Name:
Appointment API Contract and Error Semantics Freeze

Description:
Finalize endpoint request/response schemas, query filters, auth errors, validation errors, conflict errors, and correlation-id behavior.

Dependencies:
- TASK-001
- TASK-002
- TASK-003
- TASK-004

Deliverables:
- API contract artifact for appointment endpoints
- Standard error model and status-code mapping
- Query/filter validation rules

Test Plan:
- Contract-review checklist across create/reschedule/cancel/query
- Negative-case mapping for auth/validation/conflict errors
- Traceability check to FR-1..FR-7 and NFR-1..NFR-2

Acceptance Validation:
- No unresolved contract TBD markers remain
- Error semantics align with idempotency and conflict policy
- Contract version baseline is recorded

---

### TASK-006

Name:
Persistence and Transaction Semantics Implementation Plan

Description:
Define implementation-ready persistence behavior for appointment writes, audit durability, conflict checks, and concurrency handling.

Dependencies:
- TASK-002
- TASK-003
- TASK-005

Deliverables:
- Data-layer implementation plan
- Transaction boundary and rollback behavior specification
- Concurrency conflict handling rules

Test Plan:
- Transaction atomicity tests for mutation + audit writes
- Concurrency tests for overlapping updates
- Constraint validation tests for time-window and status checks

Acceptance Validation:
- Mutation success requires durable audit persistence
- Concurrency outcomes are deterministic
- FR-7 and reliability expectations are satisfied

---

### TASK-007

Name:
Authorization and PHI Visibility Enforcement Plan

Description:
Define service and middleware enforcement behavior for appointment authorization and field-level PHI visibility/masking.

Dependencies:
- TASK-001
- TASK-005

Deliverables:
- Route-level authorization mapping
- Field-visibility/masking rule implementation plan
- Security test catalog

Test Plan:
- Role-based allow/deny endpoint tests
- Field-level visibility tests per role
- Log payload sensitivity checks

Acceptance Validation:
- Endpoint-role behavior matches approved RBAC policy
- PHI exposure controls are validated and documented
- Design-review security concerns are addressed

---

### TASK-008

Name:
Performance and Reliability Validation Plan

Description:
Define measurable SLO/SLA thresholds and validation scenarios for appointment flows under realistic concurrency and dependency degradation.

Dependencies:
- TASK-005
- TASK-006
- TASK-007

Deliverables:
- SLO target artifact (latency, throughput, error rate)
- Load and fault-injection validation plan
- Reliability behavior matrix for auth and DB degradation

Test Plan:
- Baseline load profile for create/reschedule/cancel/query
- Fault simulation for auth latency and DB transient errors
- Pass/fail criteria verification against targets

Acceptance Validation:
- Quantitative thresholds are approved and testable
- Reliability behaviors are deterministic and documented
- NFR-3 and NFR-4 have objective validation criteria

---

### TASK-009

Name:
Implementation Execution Package and Definition of Done

Description:
Produce a code-ready execution package including task sequencing, owner handoffs, regression suite scope, and release gating checklist.

Dependencies:
- TASK-006
- TASK-007
- TASK-008

Deliverables:
- Sprint-ready execution package
- End-to-end test coverage matrix
- Release gate checklist with risk closure status

Test Plan:
- Coverage review for functional and non-functional requirements
- Traceability closure verification
- Final governance checklist walkthrough

Acceptance Validation:
- All high risks are closed or explicitly waived with owner approval
- Implementation tasks are execution-ready with no blocker ambiguity
- Governance handoff is complete for Phase 6

## Dependency Graph
- TASK-001 -> TASK-005, TASK-007
- TASK-002 -> TASK-003, TASK-005, TASK-006
- TASK-003 -> TASK-005, TASK-006
- TASK-004 -> TASK-005
- TASK-005 -> TASK-006, TASK-007, TASK-008
- TASK-006 -> TASK-008, TASK-009
- TASK-007 -> TASK-008, TASK-009
- TASK-008 -> TASK-009

## Critical Path
TASK-002 -> TASK-003 -> TASK-005 -> TASK-006 -> TASK-008 -> TASK-009

## Blockers
- Final appointment RBAC approvals pending from stakeholders.
- Final overlap and idempotency policy approvals pending.
- Quantitative performance targets not yet signed off.

## Risks
- Policy freeze delays can push endpoint implementation start dates.
- Late contract changes can trigger test and schema rework.
- Under-specified fault handling can impact production resilience.

## Recommended Execution Order
1. TASK-001 Appointment RBAC Matrix Finalization
2. TASK-002 Scheduling Conflict Policy Freeze
3. TASK-003 Idempotency Contract for Mutation Endpoints
4. TASK-004 Cancellation Reason Governance Finalization
5. TASK-005 Appointment API Contract and Error Semantics Freeze
6. TASK-006 Persistence and Transaction Semantics Implementation Plan
7. TASK-007 Authorization and PHI Visibility Enforcement Plan
8. TASK-008 Performance and Reliability Validation Plan
9. TASK-009 Implementation Execution Package and Definition of Done

validation_rules:

- Tasks must be implementation-ready.
- Tasks must be independently reviewable.
- Dependencies must be explicit.
- Every task must include a test plan.
- Every task must include acceptance validation.
- No code generation.
- No architecture redesign.

success_criteria:

- HMS-3 implementation manifest is generated.
- Tasks are decomposed correctly.
- Dependencies are clearly defined.
