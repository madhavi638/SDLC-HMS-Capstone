# HMS-6 Architecture Design Specification

## Document Control
- Ticket ID: HMS-6
- Phase: 2 (Architecture)
- Input Artifact: artifacts/requirements/HMS-6-problem-spec.md
- Source Constraints: artifacts/requirements/SRS.md
- Status: Draft for Approval

## 1. Scope
This design covers HMS-6 Appointment Management:
- Appointment booking (create)
- Appointment rescheduling
- Appointment cancellation
- Calendar and list schedule views
- Transactional notifications for booking lifecycle events
- Reminder notifications before appointment start
- Conflict prevention for doctor and room double-booking

Out of scope: doctor profile management, billing/payments, prescription workflows, AI diagnostics, and mobile app-specific UX.

## 2. Requirements Traceability
| Requirement | Architectural Response |
|---|---|
| FR-016 Book appointment | FastAPI endpoint POST /api/v1/appointments with field validation and conflict checks |
| FR-017 Reschedule appointment | FastAPI endpoint PATCH /api/v1/appointments/{appointment_id}/reschedule with atomic slot reassignment |
| FR-018 Cancel appointment | FastAPI endpoint PATCH /api/v1/appointments/{appointment_id}/cancel with lifecycle transition validation |
| FR-019 Calendar/list views | FastAPI endpoint GET /api/v1/appointments with role-aware filters for doctor, patient, and staff |
| FR-020 Transactional notifications | Notification event outbox entry emitted on create/reschedule/cancel transitions |
| FR-021 Reminder notifications | Scheduler-driven reminder generation based on configurable lead-time policy |
| FR-022 Doctor conflict prevention | Unique conflict guard and transactional lock strategy on doctor_id + slot interval |
| FR-023 Room conflict prevention | Unique conflict guard and transactional lock strategy on room_id + slot interval |
| NFR-001 | JWT authentication required for all appointment APIs |
| NFR-002 | RBAC policy checks at API boundary and service layer |
| NFR-014 | Request time budget, indexed query paths, bounded payloads, and observability for latency tracking |
| NFR-018 | Reliable notification outbox with retries, dead-letter tracking, and idempotent dispatch |

## 3. Logical Architecture
The HMS-6 slice follows the layered model in the SRS:
- Presentation layer: Appointment booking/reschedule/cancel forms and calendar/list views.
- Service layer: Appointment orchestration, state transitions, conflict resolution, and event publication.
- Data layer: PostgreSQL appointment, schedule, room allocation, and notification-outbox persistence.
- Governance layer: SDLC artifact and approval workflow outside runtime request path.

## 4. Component Design
### 4.1 Frontend Components
- AppointmentCreateForm: captures patient, doctor, room (when required), date/time, and reason.
- AppointmentListView: tabular list with filter controls (date range, doctor, patient, status).
- AppointmentCalendarView: time-grid representation by doctor/room.
- AppointmentActions: reschedule and cancel actions gated by role policy.
- NotificationBanner: user feedback for success, conflict, and authorization errors.

### 4.2 Backend Components
- Router: appointment routes under versioned namespace.
- AppointmentService: validation, lifecycle transition checks, and orchestration.
- ConflictService: doctor/room overlap detection with transactional consistency.
- NotificationService: outbox event creation and dispatch contract.
- ReminderScheduler: periodic job selecting upcoming appointments and creating reminder events.
- AuthorizationPolicy: role-action checks for create, update, cancel, and view.
- Repository: data access for appointments, outbox, and scheduling queries.

### 4.3 Database Components
- appointments table for lifecycle data.
- appointment_outbox table for notification dispatch reliability.
- Optional appointment_status_history table for transition auditability.
- Indexes supporting low-latency list/calendar queries and conflict checks.

## 5. API Contract (Initial)
### POST /api/v1/appointments
- Purpose: create appointment.
- Auth: required role in appointment-write roles.
- Request fields (baseline): patient_id, doctor_id, starts_at, ends_at, room_id (conditional), reason.
- Behavior: validates required fields, checks conflicts, persists appointment, writes transactional notification outbox event.
- Responses:
  - 201 Created on success.
  - 409 Conflict for doctor/room overlap.
  - 403 Forbidden when role is unauthorized.

### PATCH /api/v1/appointments/{appointment_id}/reschedule
- Purpose: move existing appointment to a new valid slot.
- Auth: required role in appointment-write roles.
- Request fields: new_starts_at, new_ends_at, new_room_id (optional/conditional).
- Behavior: enforces lifecycle constraints, atomically swaps slot assignment, emits transactional notification event.
- Responses: 200, 404, 409, 403.

### PATCH /api/v1/appointments/{appointment_id}/cancel
- Purpose: cancel existing appointment.
- Auth: required role in appointment-write roles.
- Request fields: cancellation_reason (optional), cancelled_by.
- Behavior: transitions to Cancelled state, records timestamp, emits transactional notification event.
- Responses: 200, 404, 409 (invalid state transition), 403.

### GET /api/v1/appointments
- Purpose: list/calendar source endpoint.
- Auth: required role in appointment-read roles.
- Query fields: view_mode=list|calendar, doctor_id, patient_id, room_id, start_date, end_date, status.
- Behavior: applies role-aware filters and pagination.
- Response: 200 with appointment collection and metadata.

## 6. Data Model (Conceptual)
### Appointment
- appointment_id: UUID (PK)
- patient_id: UUID (FK -> Patient)
- doctor_id: UUID (FK -> Doctor)
- room_id: UUID (FK -> Room, nullable when not required)
- starts_at: timestamptz
- ends_at: timestamptz
- status: enum(Booked, Rescheduled, Cancelled, CheckedIn, Completed)
- reason: text
- created_by: string
- created_at: timestamptz
- updated_at: timestamptz

### AppointmentOutbox
- outbox_id: UUID (PK)
- appointment_id: UUID (FK -> Appointment)
- event_type: enum(APPOINTMENT_BOOKED, APPOINTMENT_RESCHEDULED, APPOINTMENT_CANCELLED, APPOINTMENT_REMINDER)
- recipient_scope: jsonb
- payload: jsonb
- status: enum(PENDING, SENT, FAILED, DEAD_LETTER)
- retry_count: integer
- next_retry_at: timestamptz
- created_at: timestamptz
- sent_at: timestamptz

### AppointmentStatusHistory (Optional but recommended)
- history_id: UUID (PK)
- appointment_id: UUID (FK -> Appointment)
- from_status: string
- to_status: string
- actor_id: string
- changed_at: timestamptz

## 7. Conflict Resolution Design
- Primary strategy: execute conflict check and write in one database transaction.
- Doctor conflict rule: reject requests where requested interval overlaps existing non-cancelled appointment for the same doctor.
- Room conflict rule: reject requests where requested interval overlaps existing non-cancelled appointment for the same room when room is required.
- Concurrency control:
  - Use transaction isolation and row-level locking on candidate overlapping rows.
  - Enforce defensive database constraints/indexes for overlap prevention where supported.
- API behavior: return 409 Conflict with deterministic conflict code and human-readable message.

## 8. Notifications and Reminders Design
- Transactional notifications:
  - Triggered on booked, rescheduled, and cancelled transitions.
  - Persist event to outbox before transaction commit.
- Reminder notifications:
  - Scheduler runs at fixed cadence and selects upcoming appointments by configured lead-time windows.
  - Generates APPOINTMENT_REMINDER outbox events idempotently.
- Delivery reliability:
  - Background dispatcher retries failed sends with bounded exponential backoff.
  - Failed events beyond retry threshold move to DEAD_LETTER status for operational review.

## 9. Security and Compliance Design
- JWT validation on every appointment endpoint.
- RBAC policies for read and write operations by role.
- Sensitive fields minimized in logs and error payloads.
- Notification payload templates avoid exposing unnecessary PHI.
- Auditability via status history and outbox event trail.

## 10. Reliability and Performance Design
- Stateless API services support horizontal scaling.
- Indexing strategy:
  - Composite indexes for doctor_id + starts_at and room_id + starts_at.
  - Filter indexes for status and date-range list queries.
- Pagination and bounded date windows on list/calendar endpoint.
- Monitoring: latency, conflict-rate, outbox backlog size, retry/dead-letter rates.

## 11. Validation Strategy
- Unit tests:
  - Lifecycle transitions and invalid transition rejection.
  - Conflict detection logic for doctor and room overlaps.
  - Reminder selection and idempotent event generation.
- Integration tests:
  - Booking, reschedule, cancel, and list/calendar retrieval with auth checks.
  - End-to-end outbox creation on lifecycle transitions.
- Concurrency tests:
  - Simultaneous booking attempts for same doctor/slot and room/slot.
- Non-functional tests:
  - Latency measurement for booking/list operations.
  - Retry and dead-letter behavior under notification delivery failures.

## 12. Risks and Mitigations
- Risk: Undefined SLA values for NFR-014/NFR-018.
  - Mitigation: instrument metrics now and enforce threshold configs once approved.
- Risk: Role-action matrix remains unresolved.
  - Mitigation: centralize policy configuration and gate deployment on PO approval.
- Risk: Room assignment policy differs by appointment type.
  - Mitigation: make room requirement policy-driven and validate at service layer.

## 13. Open Decisions
- Mandatory notification channels and channel-specific fallback behavior.
- Reminder lead-time defaults and recipient matrix.
- Exact lifecycle transition matrix including post-visit states.
- Whether room assignment is globally required or appointment-type specific.

## 14. Deliverables Produced in Phase 2
- artifacts/architecture/HMS-6-design-spec.md
- artifacts/architecture/adr/HMS-6-ADR-001.md
