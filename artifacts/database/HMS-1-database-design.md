# HMS-1 Database Design

## 1. Document Control
- Ticket ID: HMS-1
- Owner: SDLC Database Agent
- Date: 2026-06-15
- Inputs:
  - artifacts/architecture/HMS-1-design-spec.md
  - artifacts/architecture/adr/HMS-1-ADR-001.md
  - artifacts/implementation/HMS-1-impl-manifest.md
  - artifacts/implementation/HMS-1-policy-and-validation-pack.md
  - artifacts/implementation/HMS-1-audit-durability-semantics.md
  - artifacts/implementation/HMS-1-patient-data-dictionary.md
  - Backend/app/models.py

## 2. Scope
This design covers the HMS-1 Patient Management baseline database artifacts:
- PostgreSQL schema for patient and audit persistence
- Initial migration script
- Seed data for local verification
- Docker Compose deployment for local PostgreSQL

## 3. Design Decisions
- Use PostgreSQL relational schema with normalized entities for patient master data and append-only audit events.
- Enforce unique business identifiers at database level (`patient_id`, `national_id`).
- Preserve deterministic audit durability by modeling audit rows that are written in the same transaction as patient create/update operations.
- Add optimistic concurrency support via `patients.version`.
- Enforce immutable audit history with triggers that block update/delete on `audit_log`.

## 4. Logical Data Model
### 4.1 Entity: patients
Purpose: Stores patient demographic, contact, and policy-scoped clinical note fields.

Primary key:
- `id` (BIGSERIAL)

Business identifiers:
- `patient_id` (UNIQUE, immutable by service policy)
- `national_id` (UNIQUE, immutable by service policy)

Concurrency and metadata:
- `version` for optimistic locking
- `created_at`, `updated_at`, `created_by`, `updated_by`

### 4.2 Entity: audit_log
Purpose: Stores append-only CREATE/UPDATE patient audit events.

Primary key:
- `id` (BIGSERIAL)

Relationship:
- `entity_id` references `patients.patient_id`

Durability and observability fields:
- `request_id` (correlation id)
- `action` (CREATE/UPDATE)
- `actor_id`, `actor_role`
- `event_timestamp`
- `change_summary` (JSON serialized as text, with masking rules applied by service layer)

## 5. Physical Schema Artifacts
- `database/schema.sql`
- `database/migrations/001_hms1_initial_schema.sql`
- `database/seed_data.sql`
- `database/docker-compose.yml`

## 6. Constraints and Indexing
### 6.1 Integrity Constraints
- `patients.patient_id` UNIQUE
- `patients.national_id` UNIQUE
- `patients.version >= 1`
- `patients.date_of_birth < current_date`
- `audit_log.action IN ('CREATE', 'UPDATE')`
- `audit_log.entity_id` FK to `patients.patient_id`

### 6.2 Indexes
- `ix_patients_patient_id`
- `ix_patients_name (last_name, first_name)`
- `ix_patients_updated_at`
- `ix_audit_log_request_id`
- `ix_audit_log_entity_id`
- `ix_audit_log_entity_action_ts`

## 7. Migration Strategy
- Initial baseline migration is in `database/migrations/001_hms1_initial_schema.sql`.
- Future changes should use additive migration files (002, 003, ...), preserving backward compatibility where possible.
- Immutable-field policy remains enforced by application services; database constraints enforce identity uniqueness and structural invariants.

## 8. Seed Data Strategy
`database/seed_data.sql` inserts two patient records and corresponding CREATE audit rows for local development and smoke verification.

Seed behavior:
- Uses `ON CONFLICT DO NOTHING` for safe re-runs.
- Includes masked values in audit summaries for sensitive fields.

## 9. Local Deployment Instructions
1. From repository root, run:
   - `docker compose -f database/docker-compose.yml up -d`
2. Verify container health:
   - `docker ps`
   - `docker logs hms1-postgres`
3. Connect (example):
   - Host: `localhost`
   - Port: `5432`
   - DB: `hms`
   - User: `hms_user`
   - Password: `hms_password`

Notes:
- On first startup, Postgres init scripts automatically apply `schema.sql` and `seed_data.sql`.
- To reinitialize from scratch, remove the `postgres_data` volume and restart.

## 10. Traceability
- FR-1, FR-2, FR-3, FR-4: `patients` table and uniqueness/integrity constraints
- FR-6: `audit_log` append-only design and transactional compatibility
- NFR-1, NFR-2: supports authenticated/RBAC service behavior via actor metadata and deterministic persistence model
- NFR-3: supports PHI masking policy by storing change summaries rather than full PHI snapshots
- NFR-6: indexing and versioning support concurrent read/write access patterns

## 11. Conflict Resolution Note
Implementation artifacts include role-policy and PHI-policy variants. This database design anchors to the currently implemented backend data model and the finalized persistence requirements (unique identifiers, optimistic concurrency, same-transaction audit durability), while remaining compatible with evolving policy semantics at the service layer.
