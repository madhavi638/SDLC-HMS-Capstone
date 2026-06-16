-- Migration: 002_hms3_appointment_schema
-- Purpose: Add doctor, appointment, and appointment audit persistence for HMS-3.

BEGIN;

CREATE TABLE IF NOT EXISTS doctors (
    id BIGSERIAL PRIMARY KEY,
    doctor_id VARCHAR(32) NOT NULL UNIQUE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    specialty VARCHAR(120) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by VARCHAR(100) NOT NULL,
    updated_by VARCHAR(100) NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_doctors_doctor_id ON doctors (doctor_id);
CREATE INDEX IF NOT EXISTS ix_doctors_name ON doctors (last_name, first_name);

CREATE TABLE IF NOT EXISTS appointments (
    id BIGSERIAL PRIMARY KEY,
    appointment_id VARCHAR(32) NOT NULL UNIQUE,
    patient_id VARCHAR(32) NOT NULL,
    doctor_id VARCHAR(32) NOT NULL,
    start_time_utc TIMESTAMPTZ NOT NULL,
    end_time_utc TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SCHEDULED',
    cancellation_reason TEXT,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by VARCHAR(100) NOT NULL,
    updated_by VARCHAR(100) NOT NULL,
    CONSTRAINT fk_appointments_patient_id
        FOREIGN KEY (patient_id)
        REFERENCES patients (patient_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT fk_appointments_doctor_id
        FOREIGN KEY (doctor_id)
        REFERENCES doctors (doctor_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT chk_appointments_time_window CHECK (end_time_utc > start_time_utc),
    CONSTRAINT chk_appointments_status CHECK (status IN ('SCHEDULED', 'RESCHEDULED', 'CANCELED')),
    CONSTRAINT chk_appointments_version_positive CHECK (version >= 1)
);

CREATE INDEX IF NOT EXISTS ix_appointments_appointment_id ON appointments (appointment_id);
CREATE INDEX IF NOT EXISTS ix_appointments_doctor_start ON appointments (doctor_id, start_time_utc);
CREATE INDEX IF NOT EXISTS ix_appointments_patient_start ON appointments (patient_id, start_time_utc);
CREATE INDEX IF NOT EXISTS ix_appointments_start_time ON appointments (start_time_utc);
CREATE INDEX IF NOT EXISTS ix_appointments_status ON appointments (status);

CREATE TABLE IF NOT EXISTS appointment_audit_log (
    id BIGSERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    appointment_id VARCHAR(32) NOT NULL,
    action VARCHAR(30) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    change_summary TEXT NOT NULL,
    CONSTRAINT fk_appointment_audit_appointment_id
        FOREIGN KEY (appointment_id)
        REFERENCES appointments (appointment_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT chk_appointment_audit_action CHECK (action IN ('CREATE', 'RESCHEDULE', 'CANCEL'))
);

CREATE INDEX IF NOT EXISTS ix_appointment_audit_request_id ON appointment_audit_log (request_id);
CREATE INDEX IF NOT EXISTS ix_appointment_audit_appointment_id ON appointment_audit_log (appointment_id);
CREATE INDEX IF NOT EXISTS ix_appointment_audit_action_ts ON appointment_audit_log (appointment_id, action, event_timestamp DESC);

CREATE OR REPLACE FUNCTION set_doctors_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_doctors_set_updated_at ON doctors;
CREATE TRIGGER trg_doctors_set_updated_at
BEFORE UPDATE ON doctors
FOR EACH ROW
EXECUTE FUNCTION set_doctors_updated_at();

CREATE OR REPLACE FUNCTION set_appointments_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_appointments_set_updated_at ON appointments;
CREATE TRIGGER trg_appointments_set_updated_at
BEFORE UPDATE ON appointments
FOR EACH ROW
EXECUTE FUNCTION set_appointments_updated_at();

DROP TRIGGER IF EXISTS trg_appointment_audit_log_no_update ON appointment_audit_log;
CREATE TRIGGER trg_appointment_audit_log_no_update
BEFORE UPDATE ON appointment_audit_log
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();

DROP TRIGGER IF EXISTS trg_appointment_audit_log_no_delete ON appointment_audit_log;
CREATE TRIGGER trg_appointment_audit_log_no_delete
BEFORE DELETE ON appointment_audit_log
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();

COMMIT;
