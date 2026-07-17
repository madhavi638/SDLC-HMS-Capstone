# HMS-1 Solution Overview

This folder-level note links the HMS-1 implementation to concrete code paths.

## Backend Flow
1. Patient actions enter through router methods in backend/app/router.py.
2. The backend application entry functions in backend/app/main.py route all patient operations through a single PatientsRouter path.
3. Authorization checks are enforced via backend/app/security.py and backend/app/auth.py.
4. Request validation occurs in backend/app/schemas.py.
5. Domain logic runs in backend/app/service.py.
6. Data and audit records are persisted in backend/app/repository.py.

## Policy and Governance Inputs
- Role matrix (`role_matrix.patient_write_roles` and `role_matrix.patient_read_roles`), immutable field policy, audit retention, and baseline SLOs are defined in configs/hms1_policy.json.

## Frontend Prototype
- frontend/patient.html and frontend/patient.js provide a lightweight patient form payload builder for HMS-1 interactions.

## Tests
- tests/test_patient_service.py validates create and immutable-field behavior.
- tests/test_authorization.py validates role-based read/write authorization behavior.
- tests/test_integration_router_security.py validates Router -> Service, Router -> Security, Security -> Policy, authorization success/failure, and patient create/update/view flows.
