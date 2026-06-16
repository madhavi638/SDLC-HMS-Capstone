# Requirement Coverage Matrix

## Ticket: HMS-1

## Summary

HMS-1 is partially verified in-repo. The patient-management functional slice is implemented and supported by backend API tests for create, update, read, authorization, masking, audit logging, and version conflicts. However, several non-functional requirements in the problem specification remain unverified or not implemented in the repository evidence, especially encryption, availability, usability, and measurable concurrency/performance validation.

The repository does not contain a dedicated HMS-1 review-notes artifact, so this verification uses the problem specification, implementation log, implementation manifest, design review, policy pack, source code, and tests as the evidence set.

## Traceability Matrix

| Requirement ID | Requirement Description | Implementation Status | Test Coverage | Overall Status | Notes |
|---|---|---|---|---|---|
| FR-1 | The system shall allow authorized staff to create a new patient record. | Implemented in `Backend/app/api/patients.py`, `Backend/app/services.py`, and `Backend/app/core/auth.py`. | Covered by `Backend/tests/test_patients.py::test_create_patient_and_write_audit` and authorization tests. | Fully covered | Create endpoint requires `patient:create` and persists the patient record. |
| FR-2 | The system shall store each patient record with a unique patient identifier. | Implemented via generated `patient_id` values and a unique constraint in `Backend/app/models.py`. | Partially covered by create test assertions on generated identifier shape; no explicit duplicate-identifier negative test. | Partially covered | Functional behavior is present, but the repository does not prove collision handling with a direct test. |
| FR-3 | The system shall allow authorized staff to update an existing patient record. | Implemented in `Backend/app/api/patients.py` and `Backend/app/services.py`. | Covered by `Backend/tests/test_patients.py::test_update_patient_increments_version_and_audits` and stale-version/immutable-field rejection tests. | Fully covered | Update flow requires `patient:update` and optimistic concurrency. |
| FR-4 | The system shall allow authorized users to retrieve and view an existing patient record by patient identifier. | Implemented in `Backend/app/services.py` and exposed via `GET /api/v1/patients/{patient_id}`. | Covered by `Backend/tests/test_patients.py::test_registration_clerk_receives_masked_phi`. | Fully covered | Read behavior is present and response shaping is exercised. |
| FR-5 | The system shall prevent unauthorized users from creating, updating, or viewing patient records. | Implemented by `require_permission(...)` in `Backend/app/core/auth.py` and role permissions in `Backend/app/core/rbac.py`. | Partially covered by `Backend/tests/test_patients.py::test_nurse_cannot_create_patient` and missing-token coverage. | Partially covered | Default-deny is implemented, but the test suite does not explicitly exercise every deny path for all patient operations. |
| FR-6 | The system shall log create and update actions on patient records with actor identity and timestamp. | Implemented in `Backend/app/services.py` and `Backend/app/models.py` via `AuditLog`. | Covered by create and update tests that assert audit records are written. | Fully covered | Audit entries include actor identity and event timestamp defaults. |
| NFR-1 | The system shall enforce authenticated access before any patient-management action is performed. | Implemented in `Backend/app/core/auth.py`. | Covered by missing-token unauthorized test. | Fully covered | JWT claims are required before permission checks run. |
| NFR-2 | The system shall enforce role-based authorization for patient-management actions. | Implemented in `Backend/app/core/rbac.py` and route dependencies in `Backend/app/api/patients.py`. | Partially covered by forbidden-access tests. | Partially covered | RBAC policy exists, but not every role/action combination is directly tested in the repository. |
| NFR-3 | The system shall protect sensitive patient data in transit and at rest using encryption mechanisms approved by project policy. | Not implemented in code evidence. | No in-repo test evidence for encryption in transit or at rest. | Missing | The repository shows masking and auth controls, but no provable encryption mechanism for patient data. |
| NFR-4 | The system shall meet availability of 99.9% for patient-management functionality over the agreed reporting period. | Not verifiable from repository evidence. | No availability or failover test evidence in the repository. | Missing | This requires deployment/runtime evidence that is not present in the workspace. |
| NFR-5 | The patient-management workflows for authorized staff shall be usable without role-specific training materials beyond standard onboarding. | Not verifiable from repository evidence. | No usability study, workflow validation, or training-material evidence in the repository. | Missing | Usability is only described as a requirement, not demonstrated or measured. |
| NFR-6 | The patient-management module shall support concurrent use aligned with project-defined load targets. | Not verifiable from repository evidence. | No load/performance test evidence matching the stated concurrency target in the repository. | Missing | The implementation log mentions downstream execution, but no executed load results are present here. |

## Fully Covered Requirements

- FR-1
- FR-3
- FR-4
- FR-6
- NFR-1

## Partially Covered Requirements

- FR-2
- FR-5
- NFR-2

## Missing Requirements

- NFR-3
- NFR-4
- NFR-5
- NFR-6

## Missing Test Coverage

- No explicit duplicate-patient collision test for FR-2.
- No explicit deny tests for every patient endpoint and every unauthorized role for FR-5 and NFR-2.
- No encryption validation test or deployment evidence for NFR-3.
- No availability, failover, or recovery evidence for NFR-4.
- No usability validation evidence for NFR-5.
- No executed load or concurrency validation evidence for NFR-6.

## Regression Risks

- RBAC regressions could expose patient data if role mappings in `Backend/app/core/rbac.py` drift from the policy pack.
- PHI masking regressions could leak `national_id` or `insurance_policy_number` if response shaping in `Backend/app/core/masking.py` changes.
- Audit regressions could break FR-6 if commit ordering or rollback behavior changes in `Backend/app/services.py`.
- Concurrency regressions could surface if optimistic version checks or uniqueness constraints are altered.
- NFR regressions remain unbounded until deployment-level performance, reliability, and encryption validation are added.

## Final Verification Status
- FAIL
