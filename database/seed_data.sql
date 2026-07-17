-- HMS-1 baseline seed data

INSERT INTO patients (patient_id, first_name, last_name, date_of_birth, gender, phone, email, address)
VALUES
('11111111-1111-1111-1111-111111111111', 'Asha', 'Reddy', '1992-03-14', 'Female', '+91-9000000001', 'asha.reddy@example.com', 'Hyderabad, Telangana'),
('22222222-2222-2222-2222-222222222222', 'Kiran', 'Patel', '1987-11-02', 'Male', '+91-9000000002', 'kiran.patel@example.com', 'Warangal, Telangana')
ON CONFLICT (patient_id) DO NOTHING;

INSERT INTO patient_audit_logs (audit_id, entity_type, entity_id, action, actor_user_id, actor_role, event_time, before_snapshot, after_snapshot)
VALUES
(
  'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  'Patient',
  '11111111-1111-1111-1111-111111111111',
  'CREATE',
  'staff-001',
  'RegistrationStaff',
  NOW(),
  NULL,
  '{"first_name":"Asha","last_name":"Reddy","email":"asha.reddy@example.com"}'::jsonb
),
(
  'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
  'Patient',
  '22222222-2222-2222-2222-222222222222',
  'CREATE',
  'staff-002',
  'RegistrationStaff',
  NOW(),
  NULL,
  '{"first_name":"Kiran","last_name":"Patel","email":"kiran.patel@example.com"}'::jsonb
)
ON CONFLICT (audit_id) DO NOTHING;

-- HMS-6 baseline reference and appointment data

INSERT INTO doctors (doctor_id, full_name, specialty, is_active)
VALUES
('33333333-3333-3333-3333-333333333333', 'Dr. Neha Varma', 'Cardiology', TRUE),
('44444444-4444-4444-4444-444444444444', 'Dr. Rohan Menon', 'General Medicine', TRUE)
ON CONFLICT (doctor_id) DO NOTHING;

INSERT INTO rooms (room_id, room_code, room_name, is_active)
VALUES
('55555555-5555-5555-5555-555555555555', 'RM-101', 'Consultation Room 101', TRUE),
('66666666-6666-6666-6666-666666666666', 'RM-102', 'Consultation Room 102', TRUE)
ON CONFLICT (room_id) DO NOTHING;

INSERT INTO appointments (
  appointment_id,
  patient_id,
  doctor_id,
  room_id,
  starts_at,
  ends_at,
  status,
  reason,
  created_by,
  updated_by,
  created_at,
  updated_at
)
VALUES
(
  '77777777-7777-7777-7777-777777777777',
  '11111111-1111-1111-1111-111111111111',
  '33333333-3333-3333-3333-333333333333',
  '55555555-5555-5555-5555-555555555555',
  NOW() + INTERVAL '1 day',
  NOW() + INTERVAL '1 day 30 minutes',
  'BOOKED',
  'Routine cardiac follow-up',
  'receptionist-001',
  'receptionist-001',
  NOW(),
  NOW()
),
(
  '88888888-8888-8888-8888-888888888888',
  '22222222-2222-2222-2222-222222222222',
  '44444444-4444-4444-4444-444444444444',
  '66666666-6666-6666-6666-666666666666',
  NOW() + INTERVAL '1 day 1 hour',
  NOW() + INTERVAL '1 day 1 hour 30 minutes',
  'BOOKED',
  'General consultation',
  'receptionist-002',
  'receptionist-002',
  NOW(),
  NOW()
)
ON CONFLICT (appointment_id) DO NOTHING;

INSERT INTO appointment_status_history (
  history_id,
  appointment_id,
  from_status,
  to_status,
  actor_id,
  actor_role,
  changed_at,
  details
)
VALUES
(
  '99999999-9999-9999-9999-999999999999',
  '77777777-7777-7777-7777-777777777777',
  NULL,
  'BOOKED',
  'receptionist-001',
  'Receptionist',
  NOW(),
  '{"source":"seed","note":"initial booking"}'::jsonb
),
(
  'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee',
  '88888888-8888-8888-8888-888888888888',
  NULL,
  'BOOKED',
  'receptionist-002',
  'Receptionist',
  NOW(),
  '{"source":"seed","note":"initial booking"}'::jsonb
)
ON CONFLICT (history_id) DO NOTHING;

INSERT INTO appointment_outbox (
  outbox_id,
  appointment_id,
  event_type,
  recipient_scope,
  payload,
  status,
  retry_count,
  next_retry_at,
  created_at,
  sent_at,
  reminder_for,
  idempotency_key
)
VALUES
(
  '12121212-1212-1212-1212-121212121212',
  '77777777-7777-7777-7777-777777777777',
  'APPOINTMENT_BOOKED',
  '{"patient":true,"doctor":true,"staff":true}'::jsonb,
  '{"channel":"email","template":"appointment_booked"}'::jsonb,
  'SENT',
  0,
  NULL,
  NOW(),
  NOW(),
  NULL,
  'appt-777-booked'
),
(
  '13131313-1313-1313-1313-131313131313',
  '77777777-7777-7777-7777-777777777777',
  'APPOINTMENT_REMINDER',
  '{"patient":true}'::jsonb,
  '{"channel":"sms","template":"appointment_reminder_24h"}'::jsonb,
  'PENDING',
  0,
  NOW() + INTERVAL '10 minutes',
  NOW(),
  NULL,
  NOW() + INTERVAL '1 day',
  'appt-777-reminder-24h'
)
ON CONFLICT (outbox_id) DO NOTHING;
