# HMS-6 Database Design

## Document Control
- Ticket ID: HMS-6
- Phase: 3 (Database)
- Inputs:
  - artifacts/architecture/HMS-6-design-spec.md
  - artifacts/architecture/adr/HMS-6-ADR-001.md
- Status: Draft for Approval

## 1. Scope
This database design implements HMS-6 Appointment Management:
- Appointment booking, rescheduling, and cancellation persistence.
- Calendar/list query support for schedule visibility.
- Conflict prevention for doctor and room double-booking.
- Transactional notification and reminder event persistence.
- Lifecycle transition history for auditability.

Out of scope: doctor profile administration features, billing, prescriptions, and analytics reporting.

## 2. Deliverables
- database/schema.sql
- database/migrations/002_hms6_appointment_management.sql
- database/seed_data.sql
- database/docker-compose.yml
- artifacts/database/HMS-6-database-design.md

## 3. Physical Schema
### 3.1 Extensions
- pgcrypto: UUID generation via gen_random_uuid().
- btree_gist: enables GiST exclusion constraints using UUID equality for overlap prevention.

### 3.2 Reference Tables
#### doctors
Columns:
- doctor_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- full_name VARCHAR(150) NOT NULL
- specialty VARCHAR(120)
- is_active BOOLEAN NOT NULL DEFAULT TRUE
- created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

Indexes/constraints:
- uq_doctors_full_name unique index.

#### rooms
Columns:
- room_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- room_code VARCHAR(50) NOT NULL
- room_name VARCHAR(120) NOT NULL
- is_active BOOLEAN NOT NULL DEFAULT TRUE
- created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

Indexes/constraints:
- uq_rooms_room_code unique constraint.

### 3.3 Core Table: appointments
Columns:
- appointment_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- patient_id UUID NOT NULL REFERENCES patients(patient_id)
- doctor_id UUID NOT NULL REFERENCES doctors(doctor_id)
- room_id UUID NULL REFERENCES rooms(room_id)
- starts_at TIMESTAMPTZ NOT NULL
- ends_at TIMESTAMPTZ NOT NULL
- status VARCHAR(20) NOT NULL DEFAULT 'BOOKED'
- reason TEXT
- cancellation_reason TEXT
- created_by VARCHAR(100) NOT NULL
- updated_by VARCHAR(100)
- created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- cancelled_at TIMESTAMPTZ

Checks:
- chk_appointments_time_window: ends_at > starts_at.
- status check in ('BOOKED', 'RESCHEDULED', 'CANCELLED', 'CHECKED_IN', 'COMPLETED').

Conflict prevention constraints:
- ex_appointments_doctor_timeslot exclusion constraint on:
  - doctor_id equality
  - tstzrange(starts_at, ends_at, '[)') overlap
  - applied only for active states ('BOOKED', 'RESCHEDULED', 'CHECKED_IN')
- ex_appointments_room_timeslot exclusion constraint on:
  - room_id equality
  - tstzrange(starts_at, ends_at, '[)') overlap
  - applied only when room_id is not null and status is active

Indexes:
- idx_appointments_patient_starts_at
- idx_appointments_doctor_starts_at
- idx_appointments_room_starts_at
- idx_appointments_status_starts_at

### 3.4 Table: appointment_status_history
Columns:
- history_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- appointment_id UUID NOT NULL REFERENCES appointments(appointment_id) ON DELETE CASCADE
- from_status VARCHAR(20)
- to_status VARCHAR(20) NOT NULL
- actor_id VARCHAR(100) NOT NULL
- actor_role VARCHAR(50)
- changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- details JSONB

Checks/indexes:
- to_status check aligned with appointment lifecycle states.
- idx_appointment_status_history_appt on (appointment_id, changed_at DESC).

### 3.5 Table: appointment_outbox
Columns:
- outbox_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- appointment_id UUID NOT NULL REFERENCES appointments(appointment_id) ON DELETE CASCADE
- event_type VARCHAR(40) NOT NULL
- recipient_scope JSONB NOT NULL
- payload JSONB NOT NULL
- status VARCHAR(20) NOT NULL DEFAULT 'PENDING'
- retry_count INTEGER NOT NULL DEFAULT 0
- next_retry_at TIMESTAMPTZ
- created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- sent_at TIMESTAMPTZ
- reminder_for TIMESTAMPTZ
- idempotency_key VARCHAR(120)

Checks/constraints:
- event_type check in ('APPOINTMENT_BOOKED', 'APPOINTMENT_RESCHEDULED', 'APPOINTMENT_CANCELLED', 'APPOINTMENT_REMINDER').
- status check in ('PENDING', 'SENT', 'FAILED', 'DEAD_LETTER').
- uq_appointment_outbox_idempotency unique constraint for idempotent dispatch/event generation.

Indexes:
- idx_appointment_outbox_status_next_retry
- idx_appointment_outbox_appointment

## 4. Migration Strategy
Migration file: database/migrations/002_hms6_appointment_management.sql

Approach:
- Transactional migration with BEGIN/COMMIT.
- IF NOT EXISTS idempotent object creation where supported.
- Extension setup included for consistent local/provisioned environments.

Ordering assumptions:
- HMS-1 migration (patients table) must be applied before HMS-6 migration.

## 5. Seed Strategy
Seed file updates include:
- Two deterministic doctor rows.
- Two deterministic room rows.
- Two non-overlapping appointment rows.
- Initial status history records for appointment creation.
- Two outbox records: one sent booking event and one pending reminder event.

Seed safety:
- Uses ON CONFLICT DO NOTHING on primary keys.

## 6. Local Runtime Configuration
Compose file remains valid for HMS-6 without structural change:
- database/schema.sql initializes schema.
- database/seed_data.sql initializes baseline data.

## 7. Traceability to Requirements
- FR-016, FR-017, FR-018: appointments table supports create/reschedule/cancel lifecycle state storage.
- FR-019: indexed schedule queries across doctor/patient/room/status/date dimensions.
- FR-020: appointment_outbox stores transactional lifecycle notification events.
- FR-021: appointment_outbox supports reminder events with reminder_for and idempotency_key.
- FR-022, FR-023: exclusion constraints prevent doctor/room overlap for active states.
- NFR-014: supporting indexes and query patterns for low-latency operations.
- NFR-018: outbox retry/dead-letter fields support reliable delivery operations.

## 8. Validation Checklist
- schema.sql includes HMS-6 objects and constraints.
- migration 002 exists and is non-empty.
- seed_data.sql includes deterministic HMS-6 sample data.
- database design artifact exists and is non-empty.
- naming convention follows ticket and phase output expectations.

## 9. Risks and Follow-Ups
- Reminder and notification SLA thresholds remain TBD and should drive operational tuning.
- Room allocation policy by appointment type is still pending business confirmation.
- Timezone normalization policy for starts_at/ends_at must be finalized for multi-location use.
