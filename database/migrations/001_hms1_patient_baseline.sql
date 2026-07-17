-- Migration: 001_hms1_patient_baseline
-- Purpose: Introduce patient and audit tables for HMS-1

BEGIN;

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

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

COMMIT;
