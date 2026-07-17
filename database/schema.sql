-- HMS-1 Patient Management baseline schema
-- PostgreSQL dialect

CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "btree_gist";

CREATE TABLE IF NOT EXISTS patients (
    patient_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(20),
    phone VARCHAR(25),
    email VARCHAR(255),
    address TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_patients_email ON patients (email) WHERE email IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_patients_last_name ON patients (last_name);

CREATE TABLE IF NOT EXISTS patient_audit_logs (
    audit_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(50) NOT NULL DEFAULT 'Patient',
    entity_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    action VARCHAR(20) NOT NULL CHECK (action IN ('CREATE', 'UPDATE')),
    actor_user_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50) NOT NULL,
    event_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    before_snapshot JSONB,
    after_snapshot JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_patient_audit_entity ON patient_audit_logs (entity_id, event_time DESC);
CREATE INDEX IF NOT EXISTS idx_patient_audit_actor ON patient_audit_logs (actor_user_id, event_time DESC);

-- HMS-6 Appointment Management schema

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(150) NOT NULL,
    specialty VARCHAR(120),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_doctors_full_name ON doctors (full_name);

CREATE TABLE IF NOT EXISTS rooms (
    room_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    room_code VARCHAR(50) NOT NULL,
    room_name VARCHAR(120) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_rooms_room_code UNIQUE (room_code)
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE RESTRICT,
    doctor_id UUID NOT NULL REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
    room_id UUID REFERENCES rooms(room_id) ON DELETE RESTRICT,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'BOOKED' CHECK (status IN ('BOOKED', 'RESCHEDULED', 'CANCELLED', 'CHECKED_IN', 'COMPLETED')),
    reason TEXT,
    cancellation_reason TEXT,
    created_by VARCHAR(100) NOT NULL,
    updated_by VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cancelled_at TIMESTAMPTZ,
    CONSTRAINT chk_appointments_time_window CHECK (ends_at > starts_at),
    CONSTRAINT ex_appointments_doctor_timeslot
        EXCLUDE USING GIST (
            doctor_id WITH =,
            tstzrange(starts_at, ends_at, '[)') WITH &&
        )
        WHERE (status IN ('BOOKED', 'RESCHEDULED', 'CHECKED_IN')),
    CONSTRAINT ex_appointments_room_timeslot
        EXCLUDE USING GIST (
            room_id WITH =,
            tstzrange(starts_at, ends_at, '[)') WITH &&
        )
        WHERE (room_id IS NOT NULL AND status IN ('BOOKED', 'RESCHEDULED', 'CHECKED_IN'))
);

CREATE INDEX IF NOT EXISTS idx_appointments_patient_starts_at ON appointments (patient_id, starts_at DESC);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor_starts_at ON appointments (doctor_id, starts_at DESC);
CREATE INDEX IF NOT EXISTS idx_appointments_room_starts_at ON appointments (room_id, starts_at DESC);
CREATE INDEX IF NOT EXISTS idx_appointments_status_starts_at ON appointments (status, starts_at DESC);

CREATE TABLE IF NOT EXISTS appointment_status_history (
    history_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    appointment_id UUID NOT NULL REFERENCES appointments(appointment_id) ON DELETE CASCADE,
    from_status VARCHAR(20),
    to_status VARCHAR(20) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50),
    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    details JSONB,
    CONSTRAINT chk_appointment_history_status_to CHECK (to_status IN ('BOOKED', 'RESCHEDULED', 'CANCELLED', 'CHECKED_IN', 'COMPLETED'))
);

CREATE INDEX IF NOT EXISTS idx_appointment_status_history_appt ON appointment_status_history (appointment_id, changed_at DESC);

CREATE TABLE IF NOT EXISTS appointment_outbox (
    outbox_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    appointment_id UUID NOT NULL REFERENCES appointments(appointment_id) ON DELETE CASCADE,
    event_type VARCHAR(40) NOT NULL CHECK (event_type IN ('APPOINTMENT_BOOKED', 'APPOINTMENT_RESCHEDULED', 'APPOINTMENT_CANCELLED', 'APPOINTMENT_REMINDER')),
    recipient_scope JSONB NOT NULL,
    payload JSONB NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'SENT', 'FAILED', 'DEAD_LETTER')),
    retry_count INTEGER NOT NULL DEFAULT 0 CHECK (retry_count >= 0),
    next_retry_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sent_at TIMESTAMPTZ,
    reminder_for TIMESTAMPTZ,
    idempotency_key VARCHAR(120),
    CONSTRAINT uq_appointment_outbox_idempotency UNIQUE (idempotency_key)
);

CREATE INDEX IF NOT EXISTS idx_appointment_outbox_status_next_retry ON appointment_outbox (status, next_retry_at, created_at);
CREATE INDEX IF NOT EXISTS idx_appointment_outbox_appointment ON appointment_outbox (appointment_id, created_at DESC);
