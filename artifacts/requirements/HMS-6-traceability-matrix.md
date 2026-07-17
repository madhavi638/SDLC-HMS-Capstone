# HMS-6 Traceability Matrix

## Document Control
- Ticket ID: HMS-6
- Source Specification: artifacts/requirements/HMS-6-problem-spec.md
- Purpose: QA handoff traceability from requirements and business rules to acceptance criteria
- Generated On: 2026-07-17

## Coverage Summary
| Type | Total Items | Mapped to >=1 AC | Unmapped |
|---|---:|---:|---:|
| Functional Requirements (FR) | 6 | 6 | 0 |
| Non-Functional Requirements (NFR) | 4 | 2 | 2 |
| Business Rules (BR) | 5 | 2 | 3 |

## Forward Traceability (FR/NFR/BR -> AC)

### Functional Requirements
| Requirement ID | Requirement Summary | Mapped AC IDs | Coverage Status | QA Notes |
|---|---|---|---|---|
| FR-016 | Book appointment with required fields and available slot | AC-1 | Covered | Validate required field rules and successful creation path. |
| FR-017 | Reschedule existing appointment to valid slot | AC-2 | Covered | Validate slot release + reassignment atomically. |
| FR-018 | Cancel appointment and persist cancellation state | AC-3 | Covered | Validate status transition and audit visibility if applicable. |
| FR-019 | View appointment calendar/list by role-appropriate filters | AC-1, AC-3 | Covered | Validate doctor/patient/staff view-filter behavior. |
| FR-020 | Trigger notifications on booking lifecycle changes | AC-4 | Covered | Validate event generation on all three transitions. |
| FR-021 | Prevent conflicting doctor-timeslot bookings | AC-2, AC-5 | Covered | Validate conflict handling in create and reschedule paths. |

### Non-Functional Requirements
| Requirement ID | Requirement Summary | Mapped AC IDs | Coverage Status | QA Notes |
|---|---|---|---|---|
| NFR-001 | Authenticated access required for appointment actions | AC-6 | Covered | Add positive and negative auth-path tests. |
| NFR-002 | RBAC enforced for appointment actions/views | AC-6 | Covered (partial for views) | Action-level access covered; add explicit view-authorization checks. |
| NFR-014 | Lifecycle updates meet response-time thresholds (TBD values) | None | Gap | Define SLA target values, then add performance AC and perf test cases. |
| NFR-018 | Notification reliability and retry/error handling (TBD) | None | Gap | Define delivery SLA and retry policy, then add reliability AC and fault-injection tests. |

### Business Rules
| Rule ID | Rule Summary | Mapped AC IDs | Coverage Status | QA Notes |
|---|---|---|---|---|
| BR-009 | No double-booking for same doctor-timeslot | AC-5 | Covered | Include concurrency tests for simultaneous booking attempts. |
| BR-010 | Valid lifecycle progression (Booked, Checked In, Completed, cancel path) | None | Gap | Add lifecycle state-machine ACs and invalid transition tests. |
| BR-011 | Immediate notification triggers on lifecycle events | AC-4 | Covered (timeliness undefined) | Add timing threshold when business defines "immediate". |
| BR-012 | Only authorized roles can create/modify appointments | AC-6 | Covered | Add role matrix test data once finalized. |
| BR-013 | Updates visible in role-appropriate schedule views | AC-1, AC-3 | Covered | Validate eventual consistency/refresh expectations. |

## Reverse Traceability (AC -> FR/NFR/BR)
| AC ID | Linked FR | Linked NFR | Linked BR | Reverse Coverage Status |
|---|---|---|---|---|
| AC-1 | FR-016, FR-019 | None | BR-013 (implicit) | Covered |
| AC-2 | FR-017, FR-021 | None | BR-009 (implicit) | Covered |
| AC-3 | FR-018, FR-019 | None | BR-013 (implicit) | Covered |
| AC-4 | FR-020 | None | BR-011 | Covered |
| AC-5 | FR-021 | None | BR-009 | Covered |
| AC-6 | None | NFR-001, NFR-002 | BR-012 | Covered |

## Gap Register for QA and PO Resolution
| Gap ID | Type | Source ID | Gap Description | Required Decision |
|---|---|---|---|---|
| GAP-001 | NFR | NFR-014 | Response-time thresholds are undefined. | PO/Architecture to define measurable SLA targets. |
| GAP-002 | NFR | NFR-018 | Notification reliability, retry policy, and delivery SLA undefined. | PO/Operations to define channel-specific reliability criteria. |
| GAP-003 | BR | BR-010 | Valid state transitions are incomplete in ACs. | Business to approve full state model and invalid transitions. |
| GAP-004 | BR | BR-011 | "Immediate" trigger timing not quantified. | PO to define maximum trigger delay. |
| GAP-005 | NFR/BR | NFR-002, BR-012 | Detailed role-action matrix not finalized. | Security/PO to provide role matrix for tests. |

## QA Handoff Notes
- Create test suites by capability: booking, rescheduling, cancellation, viewing, notifications, authorization, and conflict handling.
- Add non-functional test cases only after GAP-001 and GAP-002 are resolved with measurable targets.
- Add lifecycle state-transition test suite once GAP-003 is resolved.
- Include concurrency tests for conflict prevention and idempotency checks for repeated update requests.
