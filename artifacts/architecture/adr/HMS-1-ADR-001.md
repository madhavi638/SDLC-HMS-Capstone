# ADR-001: HMS-1 Patient Management Architecture Slice

- ADR ID: HMS-1-ADR-001
- Ticket ID: HMS-1
- Status: Proposed
- Date: 2026-06-26

## Context
HMS-1 requires a secure and testable patient-management baseline supporting create, update, and view operations. The SRS constrains technology choices to React, FastAPI, and PostgreSQL, and requires role-based access, authentication, and encryption controls.

## Decision
Implement HMS-1 as a layered vertical slice with:
- React UI components for patient create/update/view.
- FastAPI endpoints for patient CRUD subset (create, update, get-by-id).
- PostgreSQL tables for patient data and audit events.
- JWT-based authentication and RBAC authorization at API boundary.
- Audit logging for create/update with actor identity and timestamp.

## Rationale
- Aligns directly with SRS architecture and security constraints.
- Minimizes delivery risk by limiting scope to one bounded domain slice.
- Supports traceable mapping from FR/NFR to components and tests.
- Enables straightforward extension to future modules.

## Alternatives Considered
1. Monolithic implementation without service/repository layering.
- Rejected because it reduces testability and complicates policy enforcement.

2. Event-driven architecture for patient updates.
- Rejected for HMS-1 due to unnecessary complexity for initial baseline.

3. GraphQL API instead of REST endpoints.
- Rejected because SRS and current repo direction favor standard REST patterns.

## Consequences
### Positive
- Clear separation of concerns and maintainable code structure.
- Easier authorization/audit enforcement at single API boundary.
- Better testability for service and repository layers.

### Negative
- Slightly higher upfront implementation overhead.
- Requires clear role policy configuration to avoid access ambiguity.

## Follow-Up Actions
- Define final role matrix for patient read/write operations.
- Confirm mandatory patient attributes with product owner.
- Finalize audit retention policy.
