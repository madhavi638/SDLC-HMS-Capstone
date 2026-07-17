# ADR-001: HMS-6 Appointment Lifecycle and Conflict-Safe Scheduling Architecture

- ADR ID: HMS-6-ADR-001
- Ticket ID: HMS-6
- Status: Proposed
- Date: 2026-07-17

## Context
HMS-6 requires appointment booking, rescheduling, cancellation, calendar/list views, lifecycle notifications, reminders, and strict prevention of doctor or room double-booking. The SRS constrains the stack to React, FastAPI, and PostgreSQL with RBAC and authentication.

## Decision
Implement HMS-6 as a layered appointment-management slice with:
- REST endpoints for booking, rescheduling, cancellation, and schedule retrieval.
- Service-layer lifecycle state management and role policy enforcement.
- Transactional conflict detection for doctor and room overlaps.
- Notification outbox pattern for reliable transactional notifications and reminder dispatch.
- Scheduler-based reminder event generation with idempotency protections.

## Rationale
- Directly satisfies FR-016 through FR-023 and related NFR constraints.
- Keeps conflict prevention deterministic and safe under concurrent requests.
- Decouples user-facing workflows from external notification channel instability.
- Maintains testability through clear router, service, and repository boundaries.

## Alternatives Considered
1. Direct notification sending inside request transaction.
- Rejected because transient delivery failures would increase user-facing latency and reduce reliability.

2. In-memory conflict locking without database transactional guards.
- Rejected because it is unsafe in multi-instance deployments and risks race conditions.

3. Separate scheduling microservice for HMS-6.
- Rejected for initial scope due to operational overhead and unnecessary complexity.

## Consequences
### Positive
- Strong double-booking prevention under concurrency.
- Better resilience for notifications through retries and dead-letter handling.
- Clear extensibility for new channels and additional lifecycle states.

### Negative
- Additional implementation complexity for outbox and scheduler components.
- Requires operational monitoring for backlog, retries, and dead-letter queues.
- Requires explicit policy configuration for role matrix and reminder lead times.

## Follow-Up Actions
- Finalize role-action matrix for appointment APIs and views.
- Define measurable latency and notification reliability SLAs.
- Confirm room requirement rules by appointment type.
- Approve reminder cadence and recipient policy.
