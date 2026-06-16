# Problem Specification

## Ticket Information
- Ticket ID: HMS-3
- Title: TBD (not available in repository)
- Priority: TBD (not available in repository)

## Problem Statement
The Hospital Management System (HMS) needs a scoped and testable requirement set for HMS-3. The repository does not contain Jira narrative for HMS-3, so this specification defines a bounded scope inferred from the SRS and marks unresolved business details as TBD for stakeholder confirmation.

## Business Context
The SRS defines core modules including Appointment Management. HMS-3 is treated as a delivery item to establish appointment lifecycle capabilities with governance-ready acceptance criteria and traceability.

## Business Objective
Define complete, testable, and reviewable requirements for appointment scheduling, update, cancellation, and retrieval workflows.

## Current State
- SRS is available with system-level functional and non-functional expectations.
- HMS-3 Jira description and acceptance criteria are not present in the repository.
- Existing backend implementation primarily covers patient workflows.

## Desired State
A reviewed HMS-3 requirement artifact exists with:
- Explicit in-scope appointment workflows.
- Clear out-of-scope boundaries.
- Testable functional and non-functional requirements.
- Traceability to known source evidence.
- Open questions for unresolved ticket specifics.

## Stakeholders
- Product Owner / Business Sponsor (TBD)
- Front-desk / Scheduling staff
- Doctors / Clinical operations
- Compliance/Security reviewer
- QA and SDLC governance agents

## Functional Requirements
Scope inferred for HMS-3: Appointment Management baseline.

| ID | Requirement (testable) | Traceability |
|---|---|---|
| FR-1 | The system shall allow authorized staff to create a new appointment linking an existing patient and doctor with date/time and status. | SRS Section 4 Appointment Management; Ticket HMS-3 placeholder |
| FR-2 | The system shall prevent creation of appointments that reference non-existent patient or doctor records. | SRS Section 8 Data Requirements; SRS Section 4 Appointment Management |
| FR-3 | The system shall allow authorized staff to reschedule an existing appointment. | SRS Section 4 Appointment Management |
| FR-4 | The system shall allow authorized staff to cancel an existing appointment with a recorded cancellation reason. | SRS Section 4 Appointment Management; Ticket HMS-3 placeholder |
| FR-5 | The system shall allow authorized users to retrieve appointments by patient, doctor, and date range. | SRS Section 4 Appointment Management |
| FR-6 | The system shall enforce role-based access for create/update/cancel/view appointment operations. | SRS Section 9 Authorization |
| FR-7 | The system shall log create, reschedule, and cancel actions with actor identity and timestamp. | SRS Section 9; governance logging intent |

## Non-Functional Requirements
| ID | Requirement (testable) | Traceability |
|---|---|---|
| NFR-1 | The system shall require authenticated access for all appointment operations. | SRS Section 9 Authentication |
| NFR-2 | The system shall protect sensitive patient-linked appointment data in transit and at rest using approved encryption controls. | SRS Section 9 Data Protection |
| NFR-3 | Appointment operations shall meet approved performance targets for concurrent users (exact thresholds TBD). | SRS Section 6 Performance |
| NFR-4 | Appointment operations shall meet 99.9% availability over agreed reporting windows. | SRS Section 6 Reliability |
| NFR-5 | Appointment workflows for authorized staff shall be usable with standard onboarding expectations (validation method TBD). | SRS Section 6 Usability |

## Business Rules
- BR-1: An appointment must reference valid patient and doctor entities.
- BR-2: Only authorized roles may create, modify, cancel, or view appointments.
- BR-3: Appointment status transitions must be auditable.
- BR-4: Policy-specific cancellation reason taxonomy is TBD.

## Assumptions
- A1: HMS-3 scope can be inferred as Appointment Management baseline.
- A2: Detailed Jira acceptance criteria will be supplied during review.
- A3: Role definitions and scheduling conflict policies exist but are not fully documented in-repo.

## Constraints
- C1: Requirements are based only on repository evidence plus clearly marked TBD placeholders.
- C2: This artifact does not prescribe implementation design decisions.
- C3: Ticket title, owner, and release target remain unknown until Jira confirmation.

## Dependencies
- D1: Product Owner confirmation of exact HMS-3 scope and acceptance criteria.
- D2: Final RBAC role matrix for scheduling operations.
- D3: Scheduling policy decisions (double-booking, overlap rules, time-zone handling).
- D4: Quantitative performance and usability thresholds.

## Risks
- R1: Missing Jira narrative may cause scope mismatch and rework.
- R2: Unclear scheduling conflict policy may delay implementation.
- R3: Absent quantitative NFR thresholds may block QA sign-off.

## Acceptance Criteria
| AC ID | Acceptance Criterion (testable) | Maps To |
|---|---|---|
| AC-1 | Given an authorized user and valid patient/doctor references, when appointment data is submitted, then an appointment is created and persisted. | FR-1, FR-2 |
| AC-2 | Given an authorized user, when an existing appointment is rescheduled, then updated date/time is persisted and retrievable. | FR-3, FR-5 |
| AC-3 | Given an authorized user, when an appointment is canceled with reason, then status becomes canceled and reason is persisted. | FR-4 |
| AC-4 | Given an unauthorized user, when appointment create/update/cancel/view is attempted, then access is denied. | FR-6, NFR-1 |
| AC-5 | Given appointment lifecycle changes, when create/reschedule/cancel occurs, then auditable entries with actor and timestamp are recorded. | FR-7 |
| AC-6 | Given approved reliability and performance thresholds, then measured outcomes for appointment APIs meet targets. | NFR-3, NFR-4 |

## Success Metrics
- SM-1: 100% requirements have traceability to SRS and/or ticket placeholder.
- SM-2: 100% acceptance criteria are QA-test-case mappable.
- SM-3: 0 unresolved ambiguity in in-scope rules after stakeholder review.
- SM-4: Quantitative NFR baselines approved by stakeholders (TBD).

## Out Of Scope
- Doctor profile administration
- Billing and payment operations
- Prescription workflows
- Admin analytics dashboards
- AI governance agent implementation changes

## Open Questions
1. What is the exact Jira HMS-3 title, description, and business priority?
2. Which roles are permitted to create, reschedule, cancel, and view appointments?
3. Are appointment overlap/double-booking scenarios allowed, and under what conditions?
4. What are mandatory cancellation reasons and retention rules?
5. What date/time and time-zone standards apply?
6. What are approved performance targets for appointment APIs?
7. Are patient-facing self-service appointment capabilities in or out of scope for HMS-3?
