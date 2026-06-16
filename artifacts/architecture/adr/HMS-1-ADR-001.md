# HMS-1-ADR-001: Initial Delivery Architecture - Modular Monolith with RBAC and Audit Logging

## Status
Accepted

## Date
2026-06-15

## Context
HMS-1 is the first delivery slice for the Hospital Management System and is focused on Patient Management baseline (create, update, view patient records). The SRS mandates:
- React frontend, FastAPI backend, PostgreSQL database
- JWT authentication
- Role-based authorization
- Encryption for sensitive data
- High availability target (99.9%)

The delivery context includes the need for fast initial implementation, clear traceability, and reduced architectural risk while preserving future scalability.

## Decision
For HMS-1, the team will implement a modular monolith architecture using FastAPI as a single deployable backend with clear internal modules, backed by PostgreSQL, and secured by JWT-based RBAC. Patient create/update operations must generate immutable audit log entries.

Decision details:
1. Architecture style: modular monolith (single deployable backend service).
2. Security model: JWT authentication + role-based access control per endpoint/action.
3. Auditability model: append-only audit log for patient create/update events including actor and timestamp.
4. Data model approach: relational schema with unique patient identifier and transactional consistency for patient and audit writes.

## Consequences

### Positive
- Faster time-to-delivery for HMS-1 compared to distributed microservices.
- Lower operational complexity in early phase.
- Clear security and compliance baseline through RBAC and audit logging.
- Straightforward traceability from requirements to architecture and test design.

### Negative
- Single deployable unit can become larger over time if module boundaries are not enforced.
- Independent scaling of sub-domains is limited in the short term.
- Future decomposition to services may require refactoring and additional platform work.

### Neutral/Follow-up
- Enforce module boundaries with coding standards and architecture review gates.
- Revisit architecture style after additional HMS modules are onboarded.
- Define audit retention and archival policy before production release.

## Alternatives Considered

### A1: Microservices from Day 1
- Rejected for HMS-1 due to high operational and delivery overhead relative to ticket scope.

### A2: Layered Monolith without Explicit Module Boundaries
- Rejected due to increased risk of tight coupling and harder future decomposition.

### A3: Modular Monolith without Mandatory Audit Logging
- Rejected because it does not satisfy HMS-1 FR-6 and weakens compliance posture.

## Compliance and Traceability
- FR-5, NFR-1, NFR-2 addressed by JWT + RBAC decision.
- FR-6 addressed by mandatory audit logging decision.
- FR-1..FR-4 supported by modular patient service and transactional data approach.
- NFR-3 supported by secure transport/storage requirements in architecture design.

## Implementation Guardrails (Non-Code)
- All patient APIs require authenticated context and RBAC checks.
- Create/update actions must emit audit records as part of request completion.
- Patient identifier uniqueness must be enforced at database level.
- Security and audit behavior are release-blocking acceptance checks for HMS-1.

## Open Issues
- Final role matrix and permission naming conventions are TBD.
- Audit log retention period and access policy are TBD.
- Data masking rules by role are TBD.
