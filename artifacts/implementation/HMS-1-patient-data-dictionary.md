# HMS-1 Patient Data Dictionary

## Mandatory Fields
- `patient_id`: unique business identifier, immutable
- `first_name`: patient legal first name
- `last_name`: patient legal last name
- `date_of_birth`: ISO date, immutable
- `gender`: enumerated value, mutable only by registration clerk

## Optional Fields
- `phone`
- `email`
- `address`
- `emergency_contact_name`
- `emergency_contact_phone`
- `clinical_notes`

## Immutable Fields
- `patient_id`
- `date_of_birth`

## Mutability Rules
- `registration_clerk` may update demographic and contact fields except immutable fields.
- `nurse` may update contact fields and `clinical_notes` but not legal identity fields.
- `admin` has no update rights.

## Change Control Note
- Post-freeze field changes require artifact update, API contract review, and test updates.

## Traceability
- FR-1
- FR-2
- FR-3