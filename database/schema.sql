-- HMS-1 baseline PostgreSQL schema
-- Ticket: HMS-1

BEGIN;

CREATE TABLE IF NOT EXISTS patients (
    id BIGSERIAL PRIMARY KEY,
    patient_id VARCHAR(32) NOT NULL UNIQUE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(30) NOT NULL,
    phone VARCHAR(30) NOT NULL,
    email VARCHAR(255),
    address_line1 VARCHAR(255) NOT NULL,
    address_line2 VARCHAR(255),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    postal_code VARCHAR(30) NOT NULL,
    country VARCHAR(100) NOT NULL,
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(30),
    national_id VARCHAR(50) NOT NULL UNIQUE,
    insurance_policy_number VARCHAR(100),
    notes TEXT,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by VARCHAR(100) NOT NULL,
    updated_by VARCHAR(100) NOT NULL,
    CONSTRAINT chk_patients_version_positive CHECK (version >= 1),
    CONSTRAINT chk_patients_dob_past CHECK (date_of_birth < CURRENT_DATE)
);

CREATE INDEX IF NOT EXISTS ix_patients_patient_id ON patients (patient_id);
CREATE INDEX IF NOT EXISTS ix_patients_name ON patients (last_name, first_name);
CREATE INDEX IF NOT EXISTS ix_patients_updated_at ON patients (updated_at DESC);

CREATE TABLE IF NOT EXISTS doctors (
    id BIGSERIAL PRIMARY KEY,
    doctor_id VARCHAR(32) NOT NULL UNIQUE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    specialty VARCHAR(120) NOT NULL,
    phone VARCHAR(30),
    email VARCHAR(255),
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
    status VARCHAR(30) NOT NULL,
    cancellation_reason VARCHAR(255),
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
    CONSTRAINT chk_appointments_cancel_reason_required
        CHECK (status <> 'CANCELED' OR cancellation_reason IS NOT NULL),
    CONSTRAINT chk_appointments_version_positive CHECK (version >= 1)
);

CREATE INDEX IF NOT EXISTS ix_appointments_appointment_id ON appointments (appointment_id);
CREATE INDEX IF NOT EXISTS ix_appointments_doctor_time ON appointments (doctor_id, start_time_utc);
CREATE INDEX IF NOT EXISTS ix_appointments_patient_time ON appointments (patient_id, start_time_utc);
CREATE INDEX IF NOT EXISTS ix_appointments_time_window ON appointments (start_time_utc, end_time_utc);

CREATE TABLE IF NOT EXISTS audit_log (
    id BIGSERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    entity_type VARCHAR(30) NOT NULL DEFAULT 'Patient',
    entity_id VARCHAR(32) NOT NULL,
    action VARCHAR(30) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    change_summary TEXT NOT NULL,
    CONSTRAINT uq_audit_log_request_id UNIQUE (request_id),
    CONSTRAINT fk_audit_entity_patient_id
        FOREIGN KEY (entity_id)
        REFERENCES patients (patient_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT chk_audit_action CHECK (action IN ('CREATE', 'UPDATE'))
);

CREATE INDEX IF NOT EXISTS ix_audit_log_request_id ON audit_log (request_id);
CREATE INDEX IF NOT EXISTS ix_audit_log_entity_id ON audit_log (entity_id);
CREATE INDEX IF NOT EXISTS ix_audit_log_entity_action_ts ON audit_log (entity_id, action, event_timestamp DESC);

CREATE TABLE IF NOT EXISTS appointment_audit_log (
    id BIGSERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    entity_type VARCHAR(30) NOT NULL DEFAULT 'Appointment',
    entity_id VARCHAR(32) NOT NULL,
    action VARCHAR(30) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    change_summary TEXT NOT NULL,
    CONSTRAINT uq_appointment_audit_log_request_id UNIQUE (request_id),
    CONSTRAINT fk_appointment_audit_entity_id
        FOREIGN KEY (entity_id)
        REFERENCES appointments (appointment_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT chk_appointment_audit_action CHECK (action IN ('CREATE', 'RESCHEDULE', 'CANCEL'))
);

CREATE INDEX IF NOT EXISTS ix_appointment_audit_log_request_id ON appointment_audit_log (request_id);
CREATE INDEX IF NOT EXISTS ix_appointment_audit_log_entity_id ON appointment_audit_log (entity_id);
CREATE INDEX IF NOT EXISTS ix_appointment_audit_log_entity_action_ts ON appointment_audit_log (entity_id, action, event_timestamp DESC);

CREATE OR REPLACE FUNCTION set_patients_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_patients_set_updated_at ON patients;
CREATE TRIGGER trg_patients_set_updated_at
BEFORE UPDATE ON patients
FOR EACH ROW
EXECUTE FUNCTION set_patients_updated_at();

DROP TRIGGER IF EXISTS trg_doctors_set_updated_at ON doctors;
CREATE TRIGGER trg_doctors_set_updated_at
BEFORE UPDATE ON doctors
FOR EACH ROW
EXECUTE FUNCTION set_patients_updated_at();

DROP TRIGGER IF EXISTS trg_appointments_set_updated_at ON appointments;
CREATE TRIGGER trg_appointments_set_updated_at
BEFORE UPDATE ON appointments
FOR EACH ROW
EXECUTE FUNCTION set_patients_updated_at();

CREATE OR REPLACE FUNCTION prevent_audit_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'audit_log is append-only';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_log_no_update ON audit_log;
CREATE TRIGGER trg_audit_log_no_update
BEFORE UPDATE ON audit_log
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();

DROP TRIGGER IF EXISTS trg_audit_log_no_delete ON audit_log;
CREATE TRIGGER trg_audit_log_no_delete
BEFORE DELETE ON audit_log
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();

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
