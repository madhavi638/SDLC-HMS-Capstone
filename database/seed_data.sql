-- HMS-1 baseline seed data
-- Safe to rerun: inserts use ON CONFLICT DO NOTHING.

BEGIN;

INSERT INTO patients (
    patient_id,
    first_name,
    last_name,
    date_of_birth,
    gender,
    phone,
    email,
    address_line1,
    address_line2,
    city,
    state,
    postal_code,
    country,
    emergency_contact_name,
    emergency_contact_phone,
    national_id,
    insurance_policy_number,
    notes,
    version,
    created_by,
    updated_by
)
VALUES
(
    'PAT-000001',
    'Asha',
    'Kumar',
    DATE '1995-02-14',
    'Female',
    '555-0101',
    'asha@example.com',
    '42 Health St',
    'Suite 3',
    'Hyderabad',
    'Telangana',
    '500001',
    'India',
    'Ravi Kumar',
    '555-0202',
    'IND123456789',
    'POL123456',
    'Needs language support',
    1,
    'seed-admin',
    'seed-admin'
),
(
    'PAT-000002',
    'Meera',
    'Shah',
    DATE '1988-11-03',
    'Female',
    '555-0199',
    'meera@example.com',
    '12 Lake View Rd',
    NULL,
    'Pune',
    'Maharashtra',
    '411001',
    'India',
    'Anil Shah',
    '555-0222',
    'IND987654321',
    'POL654321',
    'Diabetic follow-up required',
    1,
    'seed-admin',
    'seed-admin'
)
ON CONFLICT (patient_id) DO NOTHING;

INSERT INTO audit_log (
    request_id,
    entity_type,
    entity_id,
    action,
    actor_id,
    actor_role,
    change_summary
)
VALUES
(
    'seed-req-0001',
    'Patient',
    'PAT-000001',
    'CREATE',
    'seed-admin',
    'admin',
    '{"changed_fields":["patient_id","first_name","last_name","national_id"],"masked":{"national_id":"********6789"}}'
),
(
    'seed-req-0002',
    'Patient',
    'PAT-000002',
    'CREATE',
    'seed-admin',
    'admin',
    '{"changed_fields":["patient_id","first_name","last_name","national_id"],"masked":{"national_id":"********4321"}}'
)
ON CONFLICT DO NOTHING;

INSERT INTO doctors (
    doctor_id,
    first_name,
    last_name,
    specialty,
    phone,
    email,
    created_by,
    updated_by
)
VALUES
(
    'DOC-000001',
    'Ananya',
    'Rao',
    'General Medicine',
    '555-1001',
    'ananya.rao@example.com',
    'seed-admin',
    'seed-admin'
),
(
    'DOC-000002',
    'Vikram',
    'Iyer',
    'Cardiology',
    '555-1002',
    'vikram.iyer@example.com',
    'seed-admin',
    'seed-admin'
)
ON CONFLICT (doctor_id) DO NOTHING;

INSERT INTO appointments (
    appointment_id,
    patient_id,
    doctor_id,
    start_time_utc,
    end_time_utc,
    status,
    cancellation_reason,
    version,
    created_by,
    updated_by
)
VALUES
(
    'APT-000001',
    'PAT-000001',
    'DOC-000001',
    TIMESTAMPTZ '2026-06-20 09:00:00+00',
    TIMESTAMPTZ '2026-06-20 09:30:00+00',
    'SCHEDULED',
    NULL,
    1,
    'seed-admin',
    'seed-admin'
)
ON CONFLICT (appointment_id) DO NOTHING;

INSERT INTO appointment_audit_log (
    request_id,
    entity_type,
    entity_id,
    action,
    actor_id,
    actor_role,
    change_summary
)
VALUES
(
    'seed-apt-req-0001',
    'Appointment',
    'APT-000001',
    'CREATE',
    'seed-admin',
    'admin',
    '{"changed_fields":["appointment_id","patient_id","doctor_id","start_time_utc","end_time_utc","status"]}'
)
ON CONFLICT DO NOTHING;

COMMIT;
