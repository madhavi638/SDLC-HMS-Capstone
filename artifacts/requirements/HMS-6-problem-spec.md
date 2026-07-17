# Problem Specification

## Ticket Information
- Ticket ID: HMS-6
- Title: Appointment Booking, Lifecycle Management, and Coordination Module
- Priority: Critical

## Problem Statement
The hospital needs a reliable appointment management capability that automates booking and lifecycle updates while preventing schedule conflicts. Current manual coordination introduces avoidable delays, operational overhead, and missed appointments.

## Business Context
HMS-6 maps to EPIC-004 (Appointment Booking and Coordination). The business intent is to automate appointment operations so patients receive timely updates, staff spend less time on manual follow-up, and doctors have an accurate schedule.

Source inputs used for this specification:
- User-confirmed scope: Appointment Management (EPIC-004)
- User-provided references: FR-016 through FR-021, NFR-001, NFR-002, NFR-014, NFR-018, BR-009 through BR-013
- Repository SRS: Appointment Management module and system-level NFR/security expectations

## Business Objective
Enable fast, organized, and automated appointment booking and coordination to:
- Reduce administrative effort for reception staff
- Reduce patient no-shows through timely reminders
- Prevent double-booking of doctors and appointment slots
- Improve visibility of upcoming schedules for doctors and staff

## Current State
- Appointment handling is described at a high level in the SRS but lacks ticket-level acceptance and boundaries in repository artifacts.
- Jira backlog source markdown files expected by the import script are not present in the workspace.
- HMS-6 details were provided directly by user confirmation during clarification.

## Desired State
A complete, testable appointment-management requirement set exists for HMS-6 that supports:
- Booking, rescheduling, cancellation, and appointment visibility
- Automated notifications on booking lifecycle changes
- Conflict prevention to avoid double-booking
- Clear acceptance criteria for QA and downstream delivery agents

## Stakeholders
- Patient
- Doctor
- Receptionist / Front-desk operations
- Hospital Admin / Operations manager
- Product Owner / Business sponsor

## Functional Requirements
| ID | Requirement (testable) | Traceability |
|---|---|---|
| FR-016 | The system shall allow authorized users to book an appointment by selecting patient, doctor, date, and available time slot. | User input (EPIC-004), SRS Appointment Management |
| FR-017 | The system shall allow authorized users to reschedule an existing appointment to another valid slot. | User input (EPIC-004), SRS Appointment Management |
| FR-018 | The system shall allow authorized users to cancel an appointment and capture cancellation status. | User input (EPIC-004), SRS Appointment Management |
| FR-019 | The system shall provide appointment list/calendar views filtered by role-appropriate criteria (for example, doctor schedule, patient appointments). | User-confirmed in-scope capability: view calendar/list |
| FR-020 | The system shall automatically trigger transactional notifications when an appointment is booked, rescheduled, or cancelled. | User-confirmed business rule: instant alerts |
| FR-021 | The system shall automatically generate reminder notifications before appointment start time for configured recipients and reminder windows. | User-confirmed in-scope capability: reminders to stakeholders |
| FR-022 | The system shall prevent conflicting bookings for the same doctor and timeslot. | User-confirmed in-scope capability: prevent slot conflicts; business rule: no double-booking |
| FR-023 | The system shall prevent conflicting bookings for the same room and timeslot where room allocation is required. | User-confirmed in-scope capability: prevent room double-booking |

## Non-Functional Requirements
| ID | Requirement (testable) | Traceability |
|---|---|---|
| NFR-001 | Appointment actions shall be available only to authenticated users. | User-provided NFR refs; SRS Security |
| NFR-002 | Authorization shall enforce role-based access to appointment actions and views. | User-provided NFR refs; SRS Authorization |
| NFR-014 | Appointment lifecycle updates (book/reschedule/cancel) shall be processed within agreed response-time thresholds (exact target TBD). | User-provided NFR refs |
| NFR-018 | Notification delivery shall be reliable with defined retry/error handling behavior (exact SLA and channels TBD). | User-provided NFR refs |

## Business Rules
- BR-009: No double-booking for the same doctor and timeslot.
- BR-009A: No double-booking for the same room and timeslot where room assignment is mandatory.
- BR-010: Appointment lifecycle shall follow valid state progression (at minimum: Booked, Checked In, Completed; cancellation path permitted).
- BR-011: Booking, reschedule, and cancellation events shall generate immediate notification triggers.
- BR-011A: Reminder notifications shall be generated based on configured lead times prior to appointment start.
- BR-012: Only authorized roles may create or modify appointments.
- BR-013: Appointment updates shall remain visible in role-appropriate schedule views.

## Assumptions
- HMS-6 is the ticket-level realization of EPIC-004 Appointment Management.
- Notification channels include at least one outbound channel (for example email or SMS), but channel set is not yet finalized.
- Lifecycle states provided by the business are minimum baseline states and may be extended later.

## Constraints
- Requirements are limited to business/problem specification level and exclude implementation design.
- Quantitative NFR thresholds were not provided and remain TBD.
- Target release/sprint was not provided.

## Dependencies
- Product owner confirmation of target sprint/release
- Policy decision on notification channels and delivery SLAs
- Role matrix confirmation for doctor/receptionist/admin/patient operations
- Data/privacy policy review for notification content

## Risks
- Missing quantitative performance and notification targets may delay QA sign-off.
- Unclear role boundaries could cause authorization defects.
- If reminder timing rules are undefined, no-show reduction outcomes may be inconsistent.

## Acceptance Criteria
| AC ID | Acceptance Criterion (testable) | Maps To |
|---|---|---|
| AC-1 | Given an authorized user and a free doctor slot, when booking is submitted with required fields, then an appointment is created and visible in schedule views. | FR-016, FR-019 |
| AC-2 | Given an existing appointment, when an authorized user reschedules to a free slot, then the prior slot is released and new slot is confirmed. | FR-017, FR-022, FR-023 |
| AC-3 | Given an existing appointment, when an authorized user cancels it, then status is updated and downstream schedule views reflect cancellation. | FR-018, FR-019 |
| AC-4 | Given booking/reschedule/cancel actions, when state change succeeds, then a transactional notification event is generated for configured recipients. | FR-020 |
| AC-5 | Given a configured reminder policy, when an appointment approaches the reminder window, then reminder notification events are generated for configured recipients. | FR-021, BR-011A |
| AC-6 | Given an attempt to book a doctor into an already occupied slot, when request is submitted, then the system rejects the action with a conflict outcome. | FR-022, BR-009 |
| AC-7 | Given an attempt to book a room into an already occupied slot, when request is submitted, then the system rejects the action with a conflict outcome. | FR-023, BR-009A |
| AC-8 | Given a user lacking required permissions, when create/update/cancel is attempted, then access is denied. | NFR-001, NFR-002, BR-012 |

## Success Metrics
- Appointment scheduling conflict rate for same doctor and slot is 0 in validated test scenarios.
- Notification event generation coverage is 100% for booking/reschedule/cancel actions in QA tests.
- Reminder notification event generation coverage is 100% for appointments matching configured reminder windows in QA tests.
- Appointment lifecycle operations (book/reschedule/cancel/view) are fully test-case mapped to acceptance criteria.
- Business no-show reduction target is TBD pending baseline and KPI agreement.

## Out Of Scope
- Doctor profile management
- Billing and payment collection
- Prescription authoring and medication management
- AI diagnostics and clinical decision support
- Mobile app-specific UX requirements

## Open Questions
1. What is the target sprint/release for HMS-6?
2. Which exact roles can perform each action (book, reschedule, cancel, view)?
3. Which notification channels are mandatory (SMS, email, both)?
4. What are required reminder timings (for example 24h/2h before appointment) and who receives each reminder?
5. What are quantitative response-time and notification-delivery SLAs for NFR-014 and NFR-018?
6. Is room allocation mandatory for all appointment types or only a subset?
7. Are there appointment rules for working hours, holidays, and overbooking exceptions?
8. Should patients be allowed to self-book directly, or only through staff?
