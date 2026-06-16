# Design Review Report

## Executive Summary
This review assesses HMS-3 Appointment Management architecture and ADR decisions against requirements and governance expectations. The design is directionally strong: modular monolith continuity, clear endpoint boundaries, transactional persistence intent, and explicit audit durability constraints.

Primary risks are policy incompleteness and cross-artifact consistency gaps. The design is suitable to proceed if the listed critical and medium items are explicitly tracked as implementation gates.

## Architecture Strengths
- Scope is well-bounded to appointment create, reschedule, cancel, and query.
- Architecture and ADR are aligned on modular monolith, policy-driven conflict checks, and durable audit requirements.
- Traceability from FR/NFR to architectural coverage is explicit and reviewable.
- Security baseline is coherent: JWT authentication, RBAC, default-deny, and encryption controls.
- UTC-centric time model is correctly identified for scheduling data consistency.

## Security Review
- Strength: clear JWT + RBAC controls and deny-by-default posture.
- Strength: audit events are required for all lifecycle mutations.
- Risk (High): role-permission matrix for appointment actions is unresolved and release-impacting.
- Risk (Medium): PHI visibility/masking policy for appointment payload fields is still TBD.
- Risk (Medium): cancellation reason taxonomy and validation ownership are unresolved, creating inconsistent enforcement risk.

## Scalability Review
- Strength: indexed query paths for patient/doctor/date are present in the design.
- Strength: horizontal API scaling and connection pooling strategy are appropriate for initial scope.
- Risk (Medium): no quantified latency/throughput SLOs are defined, limiting capacity validation.
- Risk (Low): conflict checks may become expensive with growth if overlap query paths are not optimized by policy-aware indexing.

## Reliability Review
- Strength: ACID transactions and explicit mutation + audit durability semantics are documented.
- Strength: deployment guidance includes stateless API scaling and DB backup/restore expectations.
- Risk (High): idempotency policy is unresolved; client retries could produce duplicate lifecycle mutations.
- Risk (Medium): dependency degradation behavior (JWT issuer latency/outage) is not explicitly defined.

## Maintainability Review
- Strength: component boundaries (routing, service, conflict policy, repository, audit) are well separated.
- Strength: ADR captures why alternatives were rejected, improving future decision traceability.
- Risk (Medium): unresolved overlap policy can cause branching logic sprawl if not frozen before implementation.

## Backward Compatibility Review
- Strength: versioned API base path supports controlled evolution.
- Risk (Medium): required fields and validation rules (especially cancellation reason handling) can drift without a frozen API contract.
- Risk (Low): future service decomposition path is acknowledged but not yet accompanied by compatibility guardrails.

## Risk Assessment

### High Risks
- H1: Unresolved role-permission matrix for appointment operations.
  - Impact: authorization defects, inconsistent access behavior, production security risk.
- H2: Missing idempotency strategy for mutation endpoints.
  - Impact: duplicate creates/cancels under retry scenarios, data integrity and audit noise.

### Medium Risks
- M1: Overlap/double-booking policy unresolved.
  - Impact: functional ambiguity and late rework across service, API, and tests.
- M2: Missing quantitative SLO/performance thresholds.
  - Impact: QA acceptance cannot objectively validate NFR-3/NFR-4 readiness.
- M3: PHI visibility/masking policy incomplete.
  - Impact: overexposure risk in responses and logs.
- M4: Cancellation reason catalog and validation layer ownership unresolved.
  - Impact: inconsistent behavior across endpoints and persistence.
- M5: Cross-artifact naming consistency must be guarded (schema/migration/seed drift risk).
  - Impact: rollout instability if artifact updates diverge.

### Low Risks
- L1: Conflict-check query cost at scale without policy-tuned optimization.
- L2: Modular monolith boundary drift over time if review gates are not enforced.

## Recommendations
- R1 mapped to H1: finalize and approve appointment RBAC matrix before implementation starts.
- R2 mapped to H2: define idempotency key contract for create/reschedule/cancel and enforce server behavior.
- R3 mapped to M1: freeze overlap policy (allow/deny/override behavior) in implementation planning.
- R4 mapped to M2: define measurable SLOs (p95 latency and throughput targets) and acceptance thresholds.
- R5 mapped to M3: finalize PHI masking/visibility policy for appointment APIs and log payloads.
- R6 mapped to M4: define cancellation reason reference set and validation ownership (API vs domain vs DB).
- R7 mapped to M5: add a migration verification checklist to prevent schema/migration/seed field mismatch.
- R8 mapped to L2: enforce module-boundary checks in implementation PR review criteria.

## Open Concerns
- Final role matrix and permission names for appointment operations.
- Final overlap and override policy.
- Idempotency contract for mutation retries.
- Quantitative performance/reliability thresholds.
- Finalized cancellation reason governance rules.

## Final Assessment
- APPROVED WITH CONCERNS
