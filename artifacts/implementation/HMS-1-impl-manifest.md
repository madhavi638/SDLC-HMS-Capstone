# Implementation Manifest

## Executive Summary
This manifest decomposes HMS-1 Patient Management baseline delivery into small, independently reviewable implementation tasks with explicit dependencies, test plans, and acceptance checks. The plan is structured to close all high and medium concerns from the design review before feature-complete sign-off, with priority focus on RBAC policy finalization, deterministic audit durability semantics, PHI masking and field visibility, measurable performance targets, reliability failure-mode behavior, and mandatory immutable patient field freeze.

## Implementation Strategy
- Use policy-and-contract-first sequencing to remove ambiguity before endpoint implementation.
- Gate functional implementation on frozen security, data, and audit semantics.
- Separate implementation concerns into thin slices: governance artifacts, API contracts, data model controls, enforcement logic, non-functional validation, and release-readiness checks.
- Enforce measurable outcomes for performance and reliability to make NFR validation objective.
- Keep each task independently reviewable with concrete deliverables and explicit pass/fail checks.

## Task Breakdown

### TASK-001

Name:
RBAC Role-Permission Matrix Finalization

Description:
Finalize, review, and approve the HMS-1 role-permission matrix for patient:create, patient:update, and patient:read actions. Define role inventory, permission naming, deny-by-default behavior, and exception handling. Record policy as a versioned artifact for implementation and QA traceability.

## Dependencies:
- None

## Deliverables:
- Approved RBAC matrix document for HMS-1 roles and permissions
- Permission naming convention and mapping table
- Review sign-off record from security and product stakeholders

## Test Plan:
- Policy consistency review to ensure every endpoint action has allow/deny mapping for each role
- Negative-case review to confirm missing roles and unknown permissions resolve to deny
- Traceability check from FR-5 and NFR-2 to matrix entries

## Acceptance Validation:
- Matrix explicitly covers create, update, and view operations for all in-scope roles
- Default-deny behavior is documented and unambiguous
- Security reviewer and product owner approvals are recorded

---

### TASK-002

Name:
Patient Data Dictionary and Immutable Field Freeze

Description:
Define and freeze mandatory patient attributes and immutable fields for HMS-1. Establish validation rules, mutation constraints, and field ownership semantics to prevent late contract churn.

## Dependencies:
- None

## Deliverables:
- Frozen patient data dictionary (mandatory, optional, immutable fields)
- Update mutability rule set and rationale
- Change-control note for post-freeze modifications

## Test Plan:
- Schema-contract alignment review against patient create and update workflows
- Mutation-rule walkthrough with edge cases for immutable fields
- Backward-compatibility impact assessment for potential post-freeze changes

## Acceptance Validation:
- Mandatory and immutable field lists are approved and baseline-tagged
- Mutability rules are explicit for every patient field category
- Review confirms no unresolved field-level TBD items remain

---

### TASK-003

Name:
Deterministic Audit Durability Semantics Specification

Description:
Define mandatory request completion semantics for create/update so success responses are deterministic with respect to audit persistence. Specify transactional guarantees, failure behavior, retry boundaries, and operator-observable outcomes.

## Dependencies:
- TASK-002

## Deliverables:
- Audit durability semantics specification
- Request outcome matrix (success/failure states for data and audit paths)
- Error classification and client-facing response semantics for audit-related failures

## Test Plan:
- State-transition review for create/update under normal and faulted conditions
- Consistency validation ensuring no success case permits missing required audit record
- Scenario-based tabletop validation for audit write failure and transient dependency faults

## Acceptance Validation:
- Success semantics require durably persisted required audit record
- Failure-mode outcomes are deterministic and documented for all relevant branches
- FR-6 traceability and reliability reviewer sign-off are complete

---

### TASK-004

Name:
PHI Field Visibility and Masking Policy Finalization

Description:
Define role-based response-field visibility and masking/redaction rules for patient view and update responses, including log and error payload exposure controls under least-privilege principles.

## Dependencies:
- TASK-001
- TASK-002

## Deliverables:
- PHI visibility matrix by role and field
- Masking/redaction rules for API responses, logs, and error payloads
- Compliance and security approval record

## Test Plan:
- Role-by-role policy review validating exposed, masked, and hidden fields
- Sensitive logging review for create/update/view error and audit paths
- Negative tests definition for overexposure prevention

## Acceptance Validation:
- Every PHI field has explicit per-role visibility behavior
- Non-clinical role exposure is minimized and documented
- Security/compliance sign-off confirms policy adequacy

---

### TASK-005

Name:
API Contract and Error Semantics Freeze

Description:
Finalize HMS-1 contract definitions for POST/PUT/GET patient endpoints, including request/response schemas, validation failures, authz/authn outcomes, correlation handling, and failure semantics derived from RBAC, immutability, PHI, and audit policies.

## Dependencies:
- TASK-001
- TASK-002
- TASK-003
- TASK-004

## Deliverables:
- Frozen API contract specification for all in-scope endpoints
- Standardized error model and status semantics
- Correlation and observability field requirements

## Test Plan:
- Contract review for schema completeness and policy consistency
- Error-mapping review for 400/401/403/conflict/failure modes
- Traceability check to FR-1 through FR-6 and relevant NFRs

## Acceptance Validation:
- Endpoint contracts are approved with no unresolved TBD markers
- Error semantics align with deterministic audit and RBAC policies
- Consumer-facing contract version baseline is recorded

---

### TASK-006

Name:
Persistence Constraints and Concurrency Control Implementation Plan

Description:
Define implementation-ready data-layer changes for patient and audit persistence: uniqueness constraints, immutable field enforcement strategy, transaction boundary behavior, and concurrency conflict handling approach.

## Dependencies:
- TASK-002
- TASK-003
- TASK-005

## Deliverables:
- Database change plan for patient and audit tables
- Constraint and index specification for identity and access patterns
- Concurrency and conflict behavior specification

## Test Plan:
- Data integrity test design for uniqueness and immutable updates
- Transaction consistency tests for patient and audit writes
- Concurrency scenario design for conflicting updates

## Acceptance Validation:
- Constraint set prevents duplicate identifiers and illegal immutable mutations
- Transaction behavior satisfies audit durability semantics
- Concurrency conflict outcomes are deterministic and documented

---

### TASK-007

Name:
Authorization and PHI Enforcement Implementation Plan

Description:
Define implementation-ready service and middleware enforcement behavior for RBAC authorization checks and PHI response shaping/masking. Include deny-by-default and forbidden-access response behavior.

## Dependencies:
- TASK-001
- TASK-004
- TASK-005

## Deliverables:
- Route-level authorization enforcement mapping
- Service-layer field filtering and masking specification
- Authorization and data-exposure test case catalog

## Test Plan:
- Role-based access test scenarios for allow/deny across all endpoints
- Field-level visibility tests for each role and endpoint
- Regression suite definition for unauthorized and overexposure prevention

## Acceptance Validation:
- All endpoint-role combinations map to expected allow/deny outcomes
- PHI masking/visibility behavior matches approved policy under test scenarios
- Security validation confirms no identified overexposure paths

---

### TASK-008

Name:
Performance Target Definition and Baseline Validation Plan

Description:
Define measurable performance objectives and execute baseline validation planning for create, update, and view operations under expected concurrency, including audit overhead impact and threshold-based pass/fail criteria.

## Dependencies:
- TASK-005
- TASK-006
- TASK-007

## Deliverables:
- Quantified performance SLO/SLI targets for HMS-1 endpoints
- Load profile and concurrency model for baseline testing
- Performance validation report template and pass/fail thresholds

## Test Plan:
- Baseline load test plan for read/write workflows with audit enabled
- Latency and throughput measurement plan with percentile targets
- Resource saturation and bottleneck observation checklist

## Acceptance Validation:
- Endpoint-specific measurable targets are documented and approved
- Baseline plan demonstrates objective pass/fail criteria
- Audit overhead is explicitly measured in the performance approach

---

### TASK-009

Name:
Reliability Failure-Mode Behavior Definition and Validation Plan

Description:
Define expected system behavior and operator response for dependency degradation and outage conditions, including auth provider disruption, database failover lag, transient write failures, and degraded-mode semantics.

## Dependencies:
- TASK-003
- TASK-005
- TASK-006

## Deliverables:
- Failure-mode behavior matrix with expected API outcomes
- Operational runbook updates for degraded and recovery states
- Reliability validation scenarios and acceptance thresholds

## Test Plan:
- Fault-injection scenario plan for auth and database dependencies
- Recovery verification plan covering failover and return-to-steady-state
- Availability evidence collection plan aligned to uptime target

## Acceptance Validation:
- Failure behaviors are deterministic and documented for all critical dependencies
- Runbook steps are complete, reviewable, and assigned to owners
- Reliability validation scenarios have explicit expected outcomes and pass criteria

---

### TASK-010

Name:
Integrated Verification, Traceability Closure, and Release Readiness Gate

Description:
Execute cross-cutting validation to ensure FR/NFR coverage, policy enforcement, and unresolved-review-item closure. Consolidate evidence into a release readiness package for HMS-1 implementation approval.

## Dependencies:
- TASK-006
- TASK-007
- TASK-008
- TASK-009

## Deliverables:
- Consolidated verification report (functional, security, performance, reliability)
- Requirement traceability closure matrix
- Release readiness decision record with remaining risks and mitigations

## Test Plan:
- End-to-end scenario validation across create/update/view with policy controls active
- Evidence audit for RBAC, PHI, audit durability, performance, and reliability concerns
- Final checklist-based gate review with stakeholder sign-off

## Acceptance Validation:
- All high-risk review concerns are closed or formally waived with owner approval
- FR/NFR traceability is complete and test evidence-linked
- Implementation can proceed without ambiguity for downstream execution agents

## Dependency Graph
- TASK-001 -> TASK-004, TASK-005, TASK-007
- TASK-002 -> TASK-003, TASK-004, TASK-005, TASK-006
- TASK-003 -> TASK-005, TASK-006, TASK-009
- TASK-004 -> TASK-005, TASK-007
- TASK-005 -> TASK-006, TASK-007, TASK-008, TASK-009
- TASK-006 -> TASK-008, TASK-009, TASK-010
- TASK-007 -> TASK-008, TASK-010
- TASK-008 -> TASK-010
- TASK-009 -> TASK-010

## Critical Path
TASK-002 -> TASK-003 -> TASK-005 -> TASK-006 -> TASK-009 -> TASK-010

## Blockers
- Unapproved RBAC matrix blocks policy-aligned contract and authorization planning.
- Unfrozen mandatory/immutable field definitions block schema and contract stability.
- Undefined audit durability semantics block deterministic success/failure behavior.
- Missing measurable performance targets block objective NFR validation.

## Risks
- Policy review latency may delay contract freeze and push critical path milestones.
- Late field-definition changes may trigger rework in contracts, tests, and data constraints.
- Under-specified failure behavior may produce inconsistent runtime outcomes during incidents.
- Insufficient baseline load realism may underrepresent production contention and audit overhead.

## Recommended Execution Order
1. TASK-001 RBAC Role-Permission Matrix Finalization
2. TASK-002 Patient Data Dictionary and Immutable Field Freeze
3. TASK-003 Deterministic Audit Durability Semantics Specification
4. TASK-004 PHI Field Visibility and Masking Policy Finalization
5. TASK-005 API Contract and Error Semantics Freeze
6. TASK-006 Persistence Constraints and Concurrency Control Implementation Plan
7. TASK-007 Authorization and PHI Enforcement Implementation Plan
8. TASK-008 Performance Target Definition and Baseline Validation Plan
9. TASK-009 Reliability Failure-Mode Behavior Definition and Validation Plan
10. TASK-010 Integrated Verification, Traceability Closure, and Release Readiness Gate

validation_rules:

* Tasks must be implementation-ready.
* Tasks must be independently reviewable.
* Dependencies must be explicit.
* Every task must have a test plan.
* Every task must have acceptance validation.
* No code generation.
* No architecture redesign.

success_criteria:

* impl_manifest.md is generated.
* Tasks are decomposed correctly.
* Dependencies are clearly defined.
* Test plans exist for every task.
* Implementation agents can execute tasks without ambiguity.