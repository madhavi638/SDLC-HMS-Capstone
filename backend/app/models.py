from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Any, Dict, Optional
from uuid import uuid4


@dataclass
class Patient:
    patient_id: str = field(default_factory=lambda: str(uuid4()))
    first_name: str = ""
    last_name: str = ""
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class AuditLog:
    audit_id: str = field(default_factory=lambda: str(uuid4()))
    entity_type: str = "Patient"
    entity_id: str = ""
    action: str = ""
    actor_user_id: str = ""
    actor_role: str = ""
    event_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    before_snapshot: Optional[Dict[str, Any]] = None
    after_snapshot: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Appointment:
    appointment_id: str = field(default_factory=lambda: str(uuid4()))
    patient_id: str = ""
    doctor_id: str = ""
    room_id: Optional[str] = None
    starts_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    ends_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "BOOKED"
    reason: Optional[str] = None
    cancellation_reason: Optional[str] = None
    created_by: str = ""
    updated_by: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    cancelled_at: Optional[datetime] = None


@dataclass
class AppointmentStatusHistory:
    history_id: str = field(default_factory=lambda: str(uuid4()))
    appointment_id: str = ""
    from_status: Optional[str] = None
    to_status: str = ""
    actor_id: str = ""
    actor_role: str = ""
    changed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AppointmentOutboxEvent:
    outbox_id: str = field(default_factory=lambda: str(uuid4()))
    appointment_id: str = ""
    event_type: str = ""
    recipient_scope: Dict[str, Any] = field(default_factory=dict)
    payload: Dict[str, Any] = field(default_factory=dict)
    status: str = "PENDING"
    retry_count: int = 0
    next_retry_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    sent_at: Optional[datetime] = None
    reminder_for: Optional[datetime] = None
    idempotency_key: Optional[str] = None
