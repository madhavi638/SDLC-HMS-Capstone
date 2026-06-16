# Design Review Report

## Executive Summary
This review evaluates the HMS-1 Patient Management baseline architecture and ADR decisions from an adversarial perspective. The architecture is coherent and appropriately constrained for first delivery: modular monolith, JWT + RBAC, PostgreSQL ACID transactions, and mandatory audit logging for create/update. The major risk profile is not in architectural direction, but in unresolved control details that directly affect security, reliability, and compliance at release time.

Overall, the design is viable for HMS-1 scope, but approval should be conditional on closure of critical control gaps already identified as TBD in the source artifacts.

## Architecture Strengths
- Scope discipline is strong: architecture is explicitly limited to patient create/update/view and avoids premature cross-module complexity.
- ADR and design-spec alignment is strong: modular monolith, RBAC, and audit logging decisions are consistent across both artifacts.
- Traceability quality is strong: FR/NFR mapping is explicit and supports governance and test planning.
- Security baseline is correctly anchored: authenticated endpoints, default-deny RBAC, TLS, and encryption at rest are all explicitly represented.
- Delivery pragmatism is strong: the chosen architecture minimizes early operational overhead while preserving a migration path for future decomposition.
- Data integrity posture is sound: uniqueness constraints and transactional approach address core patient identity correctness.

## Security Review
- Strength: Endpoint-level JWT validation and RBAC checks are defined with default-deny behavior.
- Strength: Sensitive data controls include encryption in transit and at rest, and intent to minimize sensitive logging.
- Risk (High): Role-permission matrix is unresolved. Authorization logic can be structurally correct yet materially unsafe if role-action mappings are ambiguous at implementation/release.
- Risk (Medium): Role-based field visibility and PHI masking/redaction rules are unresolved. This creates overexposure risk for non-clinical or least-privilege users.
- Risk (Medium): Secrets management is mentioned at environment level but key operational controls are unspecified in architecture text (rotation cadence and ownership), increasing misconfiguration risk.

## Scalability Review
- Strength: Horizontal API scaling, connection pooling, and indexing are appropriate first-line controls for HMS-1.
- Strength: Explicitly avoiding premature caching is an appropriate complexity control.
- Risk (Medium): Quantified load targets are unresolved, so capacity planning cannot be validated against NFR-6 and 99.9% availability expectations.
- Risk (Medium): Single shared database remains a scaling and contention boundary; read-replica strategy is deferred without concrete trigger criteria.
- Risk (Low): Audit logging in the request path can increase write latency under peak create/update bursts if change summaries are large.

## Reliability Review
- Strength: Managed PostgreSQL with backups and HA intent is directionally aligned with uptime goals.
- Strength: Stateless API + load balancer supports failover and horizontal resilience at the service tier.
- Risk (High): Audit write semantics are ambiguous (same transaction boundary or immediate guaranteed follow-up). This can produce inconsistent outcomes where data commits but audit evidence is missing or delayed.
- Risk (Medium): Availability target exists, but explicit recovery objectives and failure-mode behavior are not defined in this design artifact, reducing verifiability of 99.9% claims.
- Risk (Medium): No explicit architecture-level handling for dependency degradation (auth provider latency/outage, DB failover lag), creating operational uncertainty.

## Maintainability Review
- Strength: Modular monolith decision with internal boundaries is maintainable for HMS-1 velocity and governance.
- Strength: Clear component responsibility split (routing, auth, service, repository, audit) supports separation of concerns.
- Risk (Medium): Module boundary enforcement is governance-dependent; without strict gatekeeping, monolith coupling can grow quickly and increase change friction.
- Risk (Low): Open data dictionary items (mandatory/immutable fields) can cause schema/API churn during early sprints.

## Backward Compatibility Review
- Strength: Versioned API base path (/api/v1) establishes a compatibility control point.
- Risk (Medium): Core create/update field definitions remain TBD; late freezes may force contract changes for early consumers.
- Risk (Medium): Permission naming and role matrix TBD may change authorization behavior between test and production, affecting client integration assumptions.
- Risk (Low): Future decomposition path is acknowledged; however, no explicit compatibility guardrails for event/schema evolution are documented at this stage.

## Risk Assessment

### High Risks
- H1: Unresolved role-permission matrix for RBAC.
  - Rationale: Directly impacts FR-5/NFR-2 correctness; incorrect mappings create unauthorized access or unsafe denials.
- H2: Ambiguous patient-audit consistency model for create/update completion.
  - Rationale: FR-6 compliance and forensic integrity depend on deterministic audit guarantees tied to request success semantics.

### Medium Risks
- M1: PHI masking and role-based field visibility unresolved.
  - Rationale: High likelihood of over-disclosure if not concretely defined before release hardening.
- M2: No quantified concurrency/performance targets.
  - Rationale: Scalability controls cannot be tested for pass/fail without measurable thresholds.
- M3: Reliability objectives not operationalized in design (recovery/failure behavior details absent).
  - Rationale: 99.9% target remains aspirational without verifiable architecture-level failure handling expectations.
- M4: Compatibility sensitivity from unresolved mandatory/immutable patient fields.
  - Rationale: Late schema/contract movement can cause avoidable consumer regressions.

### Low Risks
- L1: Potential latency overhead from synchronous audit persistence under peak writes.
  - Rationale: Manageable for HMS-1 scale but should be observed in baseline performance tests.
- L2: Long-term modular drift risk in monolith.
  - Rationale: Not immediate for HMS-1, but technical debt accumulates quickly without boundary discipline.

## Recommendations
- R1 mapped to H1: Finalize and approve a concrete role-permission matrix before implementation gate; treat unresolved mappings as release-blocking.
- R2 mapped to H2: Define one explicit request-completion rule for audit durability (success response only when required audit record is durably persisted) and enforce it consistently.
- R3 mapped to M1: Finalize role-based field visibility and PHI masking policy before API contract freeze; verify logs/error payloads align with least-privilege exposure.
- R4 mapped to M2, L1: Set measurable load and latency thresholds for create/update/view and validate against expected concurrency with audit logging enabled.
- R5 mapped to M3: Document concrete failure-mode expectations for auth dependency disruption, DB failover behavior, and degraded-mode response semantics in architecture governance artifacts.
- R6 mapped to M4: Freeze mandatory and immutable patient attributes before consumer onboarding; version change policy must be applied if post-freeze contract changes are required.
- R7 mapped to L2: Add architecture review gate checks for module boundary adherence each sprint to prevent coupling drift within the modular monolith.

## Open Concerns
- Final role-permission matrix and permission naming remain unresolved.
- Audit retention duration and access policy remain unresolved.
- Role-based PHI masking/redaction rules remain unresolved.
- Mandatory and immutable patient field definitions remain unresolved.
- Quantitative concurrency and performance targets remain unresolved.

## Final Assessment
- APPROVED WITH CONCERNS
