# HMS-1 Database Design

## Document Control
- Ticket ID: HMS-1
- Phase: 3 (Database)
- Inputs:
  - artifacts/architecture/HMS-1-design-spec.md
  - artifacts/architecture/adr/HMS-1-ADR-001.md
- Status: Draft for Approval

## 1. Scope
This database design implements HMS-1 Patient Management baseline:
- Store patient records with unique identifiers.
- Persist auditable create/update events.
- Support secure and performant lookup by patient ID.

Out of scope: doctor, appointments, billing, prescriptions, analytics.

## 2. Deliverables
- database/schema.sql
- database/migrations/001_hms1_patient_baseline.sql
- database/seed_data.sql
- database/docker-compose.yml
- artifacts/database/HMS-1-database-design.md

## 3. Physical Schema
### 3.1 Extensions
- pgcrypto: required for UUID generation via gen_random_uuid().

### 3.2 Table: patients
Columns:
- patient_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- first_name VARCHAR(100) NOT NULL
- last_name VARCHAR(100) NOT NULL
- date_of_birth DATE NOT NULL
- gender VARCHAR(20)
- phone VARCHAR(25)
- email VARCHAR(255)
- address TEXT
- created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
- updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

Indexes:
- uq_patients_email unique partial index on email where email is not null.
- idx_patients_last_name standard lookup index.

### 3.3 Table: patient_audit_logs
Columns:
- audit_id UUID PRIMARY KEY DEFAULT gen_random_uuid()
- entity_type VARCHAR(50) NOT NULL DEFAULT 'Patient'
- entity_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE
- action VARCHAR(20) NOT NULL CHECK action IN ('CREATE', 'UPDATE')
- actor_user_id VARCHAR(100) NOT NULL
- actor_role VARCHAR(50) NOT NULL
- event_time TIMESTAMPTZ NOT NULL DEFAULT NOW()
- before_snapshot JSONB
- after_snapshot JSONB NOT NULL

Indexes:
- idx_patient_audit_entity on (entity_id, event_time DESC)
- idx_patient_audit_actor on (actor_user_id, event_time DESC)

## 4. Migration Strategy
Migration file: database/migrations/001_hms1_patient_baseline.sql

Approach:
- Transactional migration (BEGIN/COMMIT).
- Idempotent create patterns using IF NOT EXISTS.
- Safe to apply in environments where objects may already be present.

## 5. Seed Strategy
Seed file: database/seed_data.sql

Seed content:
- Two deterministic patient rows for integration testing.
- Two corresponding audit rows for CREATE events.
- Conflict handling with ON CONFLICT DO NOTHING for repeatable setup.

## 6. Local Runtime Configuration
Compose file: database/docker-compose.yml

Configuration:
- PostgreSQL 16 container.
- Initialization scripts mounted in order:
  - 01_schema.sql
  - 02_seed.sql
- Persistent volume for local development data.

## 7. Traceability to Requirements
- FR-1 Create patient: patients table supports insert and persistence.
- FR-2 Unique patient identifier: UUID primary key.
- FR-3 Update patient: mutable profile fields with updated_at metadata.
- FR-4 View patient: indexed primary key retrieval.
- FR-5 Access constraints: enforced by application/AuthZ layer; schema supports audited actor metadata.
- FR-6 Audit logging: patient_audit_logs captures actor identity and timestamp.
- NFR-6 Performance: indexes on patient and audit lookup paths.

## 8. Validation Checklist
- Schema file exists and is non-empty.
- Migration file exists and is non-empty.
- Seed file exists and is non-empty.
- Docker compose exists and is non-empty.
- Naming conventions follow ticket and phase outputs.

## 9. Risks and Follow-Ups
- Final mandatory patient fields may evolve after product clarification.
- Email uniqueness policy may require additional normalization rules.
- Audit retention and archival policy is pending compliance input.
