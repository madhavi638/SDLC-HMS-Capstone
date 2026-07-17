# HMS-6 Solution Overview

This folder-level note links HMS-6 appointment implementation to concrete code paths.

## Backend Flow
1. Appointment actions enter through router methods in backend/app/router.py (AppointmentsRouter).
2. Application entry functions in backend/app/main.py route appointment operations through AppointmentsRouter.
3. Authorization checks are enforced by backend/app/security.py using appointment role matrix keys.
4. Request parsing and validation run in backend/app/schemas.py.
5. Lifecycle logic, conflict prevention, outbox writes, and reminder generation run in backend/app/service.py (AppointmentService).
6. Appointment state, history, and outbox events are persisted in backend/app/repository.py (InMemoryAppointmentRepository).

## Policy and Governance Inputs
- Appointment role matrix for write/read actions is defined in configs/hms6_policy.json.
- Lifecycle and conflict behavior are aligned with artifacts/implementation/HMS-6-impl-manifest.md.

## Frontend Prototype
- frontend/appointment.html and frontend/appointment.js provide a lightweight payload workbench for create/reschedule/cancel/list appointment interactions.

## Tests
- tests/test_appointment_service.py validates lifecycle flows, conflict handling, and reminder idempotency.
- tests/test_appointment_router_security.py validates appointment authorization paths and router-level integration behavior.
