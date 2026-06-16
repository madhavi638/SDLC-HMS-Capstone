# HMS-3 Database Design

## 1. Document Control
- Ticket ID: HMS-3
- Owner: SDLC Database Agent
- Date: 2026-06-15
- Inputs:
  - artifacts/architecture/HMS-3-design-spec.md
  - artifacts/architecture/adr/HMS-3-ADR-001.md
  - artifacts/requirements/HMS-3-problem-spec.md
  - database/schema.sql
  - database/migrations/001_hms1_initial_schema.sql

## 2. Scope
This design adds Appointment Management baseline persistence for HMS-3 with additive database changes:
- Doctor reference table for appointment linkage
- Appointment lifecycle table
- Appointment audit table with append-only durability semantics
- Seed data for local verification
- Migration script for incremental rollout

## 3. Design Decisions
- Preserve HMS-1 schema compatibility by using additive changes only.
- Model appointments with business identifier `appointment_id` and referential links to patient and doctor entities.
- Enforce temporal invariants (`end_time_utc > start_time_utc`) and lifecycle status constraints.
- Persist appointment mutation audit events in an append-only `appointment_audit_log` table.
- Keep all timestamps in UTC (`TIMESTAMPTZ`) for consistent scheduling semantics.

## 4. Logical Data Model
### 4.1 Entity: doctors
Purpose: Provides doctor identifiers for appointment references.

Key fields:
- `doctor_id` (UNIQUE business identifier)
- doctor profile fields (`first_name`, `last_name`, `specialty`)
- `is_active` for availability control

### 4.2 Entity: appointments
Purpose: Stores appointment lifecycle records.

Key fields:
- `appointment_id` (UNIQUE business identifier)
- `patient_id` FK to `patients.patient_id`
- `doctor_id` FK to `doctors.doctor_id`
- `start_time_utc`, `end_time_utc`
- `status` (`SCHEDULED`, `RESCHEDULED`, `CANCELED`)
- `cancellation_reason` (required by policy when canceled at service layer)
- optimistic concurrency via `version`

### 4.3 Entity: appointment_audit_log
Purpose: Durable append-only audit for appointment lifecycle mutations.

Key fields:
- `request_id`
- `appointment_id` FK to `appointments.appointment_id`
- `action` (`CREATE`, `RESCHEDULE`, `CANCEL`)
- `actor_id`, `actor_role`
- `event_timestamp`
- `change_summary`

## 5. Physical Schema Artifacts
- database/schema.sql (updated)
- database/migrations/002_hms3_appointment_schema.sql (new)
- database/seed_data.sql (updated)
- database/docker-compose.yml (reused for local provisioning)

## 6. Constraints and Indexing
### 6.1 Integrity Constraints
- `doctors.doctor_id` UNIQUE
- `appointments.appointment_id` UNIQUE
- FK: `appointments.patient_id -> patients.patient_id`
- FK: `appointments.doctor_id -> doctors.doctor_id`
- Check: `appointments.end_time_utc > appointments.start_time_utc`
- Check: `appointments.status IN ('SCHEDULED','RESCHEDULED','CANCELED')`
- `appointments.version >= 1`
- Check: `appointment_audit_log.action IN ('CREATE','RESCHEDULE','CANCEL')`

### 6.2 Indexes
- `ix_doctors_doctor_id`
- `ix_appointments_appointment_id`
- `ix_appointments_doctor_start`
- `ix_appointments_patient_start`
- `ix_appointments_start_time`
- `ix_appointments_status`
- `ix_appointment_audit_request_id`
- `ix_appointment_audit_appointment_id`
- `ix_appointment_audit_action_ts`

## 7. Migration Strategy
- Baseline HMS-1 schema remains in migration 001.
- HMS-3 introduces additive migration 002 for doctors, appointments, and appointment_audit_log.
- Existing patient and audit data remain intact.
- Roll-forward approach only; no destructive schema changes in this phase.

## 8. Seed Data Strategy
Updated `database/seed_data.sql` adds:
- Two doctors (`DOC-000001`, `DOC-000002`)
- One scheduled appointment linked to existing patient/doctor
- One CREATE audit row for appointment lifecycle

Seed behavior:
- Uses `ON CONFLICT DO NOTHING` to allow safe reruns.

## 9. Local Verification
1. Start DB: `docker compose -f database/docker-compose.yml up -d`
2. Validate tables:
   - `doctors`
   - `appointments`
   - `appointment_audit_log`
3. Validate sample data links:
   - appointment references existing patient and doctor identifiers
4. Validate append-only triggers by attempting update/delete on audit tables (should fail)

## 10. Traceability
- FR-1, FR-2: appointments + patient/doctor FK validation
- FR-3, FR-4: status/cancellation lifecycle persistence model
- FR-5: search indexes by patient, doctor, date
- FR-6: actor metadata model supports RBAC/audit provenance
- FR-7: durable appointment audit table and append-only trigger
- NFR-1/NFR-2: supports secure service-layer enforcement and protected persistence
- NFR-3/NFR-4: indexing and transactional model for scale/reliability readiness

## 11. Open Items
- Final overlap policy is service-level logic and not hard-enforced at schema level in this phase.
- Idempotency key model for retries remains an API/service concern.
- Mandatory cancellation reason at DB level may be tightened in a later migration once policy is finalized.
