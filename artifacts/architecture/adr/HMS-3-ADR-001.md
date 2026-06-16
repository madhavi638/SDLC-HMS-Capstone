# HMS-3-ADR-001: Appointment Management in Modular Monolith with Policy-Driven Conflict Validation

## Status
Accepted

## Date
2026-06-15

## Context
HMS-3 introduces appointment lifecycle capabilities (create, reschedule, cancel, retrieve) with governance requirements for RBAC, auditability, and reliability. The SRS technology baseline is React + FastAPI + PostgreSQL with JWT authentication and encrypted data handling.

The team requires rapid delivery with low operational overhead while preserving a clean path to future decomposition.

## Decision
For HMS-3, implement Appointment Management inside the existing modular monolith backend with an explicit appointment domain module, policy-driven conflict validation, and mandatory audit durability for lifecycle mutations.

Decision details:
1. Keep modular monolith architecture for this phase.
2. Expose appointment REST endpoints under /api/v1/appointments.
3. Enforce JWT authentication and RBAC permissions per action.
4. Enforce conflict checks through a dedicated policy component.
5. Treat create/reschedule/cancel as success only when both mutation and audit event persist durably.

## Consequences

### Positive
- Fast delivery and lower runtime complexity for current scope.
- Consistent security and observability model across patient and appointment modules.
- Conflict rules can evolve centrally through policy configuration.
- Strong compliance posture through enforced audit durability.

### Negative
- Single deployable unit can grow and require boundary discipline.
- Independent scaling of appointment domain remains limited short-term.
- Policy ambiguity (double-booking rules) may still cause late change risk if not frozen early.

### Neutral/Follow-up
- Finalize role-permission matrix before implementation starts.
- Freeze overlap policy and exception handling in design review.
- Define idempotency policy for client retries on mutation endpoints.

## Alternatives Considered

### A1: Event-Driven Scheduling Service (separate microservice)
- Rejected for HMS-3 due to unnecessary platform overhead and integration complexity.

### A2: Inline conflict checks in controllers only
- Rejected due to poor testability and maintainability of policy logic.

### A3: Appointment writes without strict audit durability coupling
- Rejected because it weakens traceability and governance requirements.

## Compliance and Traceability
- FR-1..FR-5 addressed by appointment endpoints and domain service behavior.
- FR-6 and NFR-1 addressed by JWT + RBAC enforcement.
- FR-7 addressed by mandatory durable audit events for lifecycle mutations.
- NFR-2 addressed by transport/storage protection controls.
- NFR-4 supported via deployment and reliability guardrails.

## Implementation Guardrails (Non-Code)
- Deny-by-default for unknown roles/permissions.
- Persist all appointment times in UTC.
- Enforce end_time > start_time invariants.
- Require cancellation reason when transition to CANCELED.
- Audit persistence is release-blocking for lifecycle mutation endpoints.

## Open Issues
- Final overlap/double-booking policy and overrides.
- Final role matrix for scheduling operations.
- Time-zone display policy for cross-location use.
- Quantitative latency and throughput SLO targets.
