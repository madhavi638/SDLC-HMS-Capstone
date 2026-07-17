from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from .auth import require_authorized
from .errors import AppError
from .models import Appointment, AppointmentOutboxEvent, AppointmentStatusHistory, AuditLog, Patient
from .repository import InMemoryAppointmentRepository, InMemoryPatientRepository


IMMUTABLE_FIELDS = {"patient_id", "created_at", "date_of_birth"}
REQUIRED_FIELDS = {"first_name", "last_name", "date_of_birth"}


class PatientService:
    def __init__(self, repository: InMemoryPatientRepository) -> None:
        self.repository = repository

    def create_patient(self, payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Patient:
        require_authorized(action="write", role=actor_role)
        self._validate_create_payload(payload)
        patient = Patient(**payload)
        stored = self.repository.create_patient(patient)
        self.repository.add_audit_log(
            AuditLog(
                entity_id=stored.patient_id,
                action="CREATE",
                actor_user_id=actor_user_id,
                actor_role=actor_role,
                before_snapshot=None,
                after_snapshot=self._patient_snapshot(stored),
            )
        )
        return stored

    def get_patient(self, patient_id: str, actor_role: str) -> Patient:
        require_authorized(action="read", role=actor_role)
        patient = self.repository.get_patient(patient_id)
        if patient is None:
            raise AppError(code="PATIENT_NOT_FOUND", message="Patient does not exist")
        return patient

    def update_patient(self, patient_id: str, payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Patient:
        require_authorized(action="write", role=actor_role)
        existing = self.repository.get_patient(patient_id)
        if existing is None:
            raise AppError(code="PATIENT_NOT_FOUND", message="Patient does not exist")

        immutable_updates = [field for field in payload if field in IMMUTABLE_FIELDS]
        if immutable_updates:
            raise AppError(
                code="IMMUTABLE_FIELD_UPDATE",
                message="Attempted update to immutable field",
                field_errors={name: "immutable" for name in immutable_updates},
            )

        before = self._patient_snapshot(existing)
        for key, value in payload.items():
            setattr(existing, key, value)
        existing.updated_at = datetime.now(timezone.utc)

        stored = self.repository.update_patient(existing)
        self.repository.add_audit_log(
            AuditLog(
                entity_id=stored.patient_id,
                action="UPDATE",
                actor_user_id=actor_user_id,
                actor_role=actor_role,
                before_snapshot=before,
                after_snapshot=self._patient_snapshot(stored),
            )
        )
        return stored

    @staticmethod
    def _patient_snapshot(patient: Patient) -> Dict[str, Any]:
        snapshot = asdict(patient)
        snapshot["created_at"] = patient.created_at.isoformat()
        snapshot["updated_at"] = patient.updated_at.isoformat()
        if patient.date_of_birth is not None:
            snapshot["date_of_birth"] = patient.date_of_birth.isoformat()
        return snapshot

    @staticmethod
    def _validate_create_payload(payload: Dict[str, Any]) -> None:
        missing = [name for name in REQUIRED_FIELDS if name not in payload or payload[name] in (None, "")]
        if missing:
            raise AppError(
                code="VALIDATION_ERROR",
                message="Missing required fields",
                field_errors={name: "required" for name in missing},
            )


class AppointmentService:
    VALID_STATUSES = {"BOOKED", "RESCHEDULED", "CANCELLED", "CHECKED_IN", "COMPLETED"}
    CANCELLABLE_STATUSES = {"BOOKED", "RESCHEDULED"}
    ROOM_REQUIRED_APPOINTMENT_TYPES = {"IN_PERSON"}

    def __init__(self, repository: InMemoryAppointmentRepository) -> None:
        self.repository = repository

    def create_appointment(self, payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Appointment:
        starts_at = payload["starts_at"]
        ends_at = payload["ends_at"]
        room_id = payload.get("room_id")

        self._validate_time_window(starts_at=starts_at, ends_at=ends_at)
        self._enforce_room_policy(payload)

        if self.repository.has_conflict(
            doctor_id=payload["doctor_id"],
            starts_at=starts_at,
            ends_at=ends_at,
            room_id=room_id,
        ):
            raise AppError(code="SLOT_CONFLICT", message="Doctor or room is already booked for the requested time slot")

        now = datetime.now(timezone.utc)
        appointment = Appointment(
            patient_id=payload["patient_id"],
            doctor_id=payload["doctor_id"],
            room_id=room_id,
            starts_at=starts_at,
            ends_at=ends_at,
            status="BOOKED",
            reason=payload.get("reason"),
            created_by=actor_user_id,
            updated_by=actor_user_id,
            created_at=now,
            updated_at=now,
        )
        stored = self.repository.create_appointment(appointment)

        self.repository.add_status_history(
            AppointmentStatusHistory(
                appointment_id=stored.appointment_id,
                from_status=None,
                to_status="BOOKED",
                actor_id=actor_user_id,
                actor_role=actor_role,
                details={"reason": payload.get("reason")},
            )
        )
        self._emit_outbox_event(
            appointment_id=stored.appointment_id,
            event_type="APPOINTMENT_BOOKED",
            recipient_scope={"patient": True, "doctor": True, "staff": True},
            payload={"status": stored.status, "starts_at": stored.starts_at.isoformat()},
            idempotency_key=f"{stored.appointment_id}:booked",
        )
        return stored

    def reschedule_appointment(
        self,
        appointment_id: str,
        payload: Dict[str, Any],
        actor_user_id: str,
        actor_role: str,
    ) -> Appointment:
        existing = self.repository.get_appointment(appointment_id)
        if existing is None:
            raise AppError(code="APPOINTMENT_NOT_FOUND", message="Appointment does not exist")
        if existing.status not in self.CANCELLABLE_STATUSES:
            raise AppError(code="INVALID_STATE_TRANSITION", message="Appointment cannot be rescheduled from current status")

        self._validate_time_window(starts_at=payload["new_starts_at"], ends_at=payload["new_ends_at"])
        new_room_id = payload.get("new_room_id") if payload.get("new_room_id") is not None else existing.room_id

        if self.repository.has_conflict(
            doctor_id=existing.doctor_id,
            starts_at=payload["new_starts_at"],
            ends_at=payload["new_ends_at"],
            room_id=new_room_id,
            exclude_appointment_id=existing.appointment_id,
        ):
            raise AppError(code="SLOT_CONFLICT", message="Doctor or room is already booked for the requested time slot")

        from_status = existing.status
        existing.starts_at = payload["new_starts_at"]
        existing.ends_at = payload["new_ends_at"]
        existing.room_id = new_room_id
        existing.status = "RESCHEDULED"
        existing.updated_by = actor_user_id
        existing.updated_at = datetime.now(timezone.utc)

        stored = self.repository.update_appointment(existing)
        self.repository.add_status_history(
            AppointmentStatusHistory(
                appointment_id=stored.appointment_id,
                from_status=from_status,
                to_status="RESCHEDULED",
                actor_id=actor_user_id,
                actor_role=actor_role,
                details={"new_starts_at": stored.starts_at.isoformat(), "new_ends_at": stored.ends_at.isoformat()},
            )
        )
        self._emit_outbox_event(
            appointment_id=stored.appointment_id,
            event_type="APPOINTMENT_RESCHEDULED",
            recipient_scope={"patient": True, "doctor": True, "staff": True},
            payload={"status": stored.status, "starts_at": stored.starts_at.isoformat()},
            idempotency_key=f"{stored.appointment_id}:rescheduled:{stored.updated_at.isoformat()}",
        )
        return stored

    def cancel_appointment(
        self,
        appointment_id: str,
        payload: Dict[str, Any],
        actor_user_id: str,
        actor_role: str,
    ) -> Appointment:
        existing = self.repository.get_appointment(appointment_id)
        if existing is None:
            raise AppError(code="APPOINTMENT_NOT_FOUND", message="Appointment does not exist")
        if existing.status not in self.CANCELLABLE_STATUSES:
            raise AppError(code="INVALID_STATE_TRANSITION", message="Appointment cannot be cancelled from current status")

        from_status = existing.status
        existing.status = "CANCELLED"
        existing.cancellation_reason = payload.get("cancellation_reason")
        existing.cancelled_at = datetime.now(timezone.utc)
        existing.updated_by = actor_user_id
        existing.updated_at = datetime.now(timezone.utc)

        stored = self.repository.update_appointment(existing)
        self.repository.add_status_history(
            AppointmentStatusHistory(
                appointment_id=stored.appointment_id,
                from_status=from_status,
                to_status="CANCELLED",
                actor_id=actor_user_id,
                actor_role=actor_role,
                details={"cancellation_reason": stored.cancellation_reason},
            )
        )
        self._emit_outbox_event(
            appointment_id=stored.appointment_id,
            event_type="APPOINTMENT_CANCELLED",
            recipient_scope={"patient": True, "doctor": True, "staff": True},
            payload={"status": stored.status, "cancellation_reason": stored.cancellation_reason},
            idempotency_key=f"{stored.appointment_id}:cancelled",
        )
        return stored

    def list_appointments(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        items = self.repository.list_appointments(filters)
        return {
            "items": [self._appointment_snapshot(item) for item in items],
            "total": len(items),
            "view_mode": filters.get("view_mode", "list"),
        }

    def generate_reminders(self, now: datetime, lead_minutes: int = 60) -> int:
        generated = 0
        for appointment in self.repository.list_appointments({}):
            if appointment.status not in {"BOOKED", "RESCHEDULED"}:
                continue

            delta_seconds = (appointment.starts_at - now).total_seconds()
            if delta_seconds < 0 or delta_seconds > lead_minutes * 60:
                continue

            idempotency_key = f"{appointment.appointment_id}:reminder:{appointment.starts_at.isoformat()}:{lead_minutes}"
            if self.repository.has_outbox_idempotency_key(idempotency_key):
                continue

            self._emit_outbox_event(
                appointment_id=appointment.appointment_id,
                event_type="APPOINTMENT_REMINDER",
                recipient_scope={"patient": True, "doctor": True},
                payload={"starts_at": appointment.starts_at.isoformat(), "lead_minutes": lead_minutes},
                idempotency_key=idempotency_key,
                reminder_for=appointment.starts_at,
            )
            generated += 1

        return generated

    def _emit_outbox_event(
        self,
        appointment_id: str,
        event_type: str,
        recipient_scope: Dict[str, Any],
        payload: Dict[str, Any],
        idempotency_key: str,
        reminder_for: Optional[datetime] = None,
    ) -> None:
        if self.repository.has_outbox_idempotency_key(idempotency_key):
            return
        self.repository.add_outbox_event(
            AppointmentOutboxEvent(
                appointment_id=appointment_id,
                event_type=event_type,
                recipient_scope=recipient_scope,
                payload=payload,
                idempotency_key=idempotency_key,
                reminder_for=reminder_for,
            )
        )

    def _enforce_room_policy(self, payload: Dict[str, Any]) -> None:
        appointment_type = str(payload.get("appointment_type", "IN_PERSON"))
        room_id = payload.get("room_id")
        if appointment_type in self.ROOM_REQUIRED_APPOINTMENT_TYPES and not room_id:
            raise AppError(
                code="VALIDATION_ERROR",
                message="room_id is required for this appointment type",
                field_errors={"room_id": "required"},
            )

    @staticmethod
    def _validate_time_window(starts_at: datetime, ends_at: datetime) -> None:
        if ends_at <= starts_at:
            raise AppError(
                code="VALIDATION_ERROR",
                message="Appointment end time must be after start time",
                field_errors={"ends_at": "must_be_after_starts_at"},
            )

    @staticmethod
    def _appointment_snapshot(item: Appointment) -> Dict[str, Any]:
        snapshot = asdict(item)
        snapshot["starts_at"] = item.starts_at.isoformat()
        snapshot["ends_at"] = item.ends_at.isoformat()
        snapshot["created_at"] = item.created_at.isoformat()
        snapshot["updated_at"] = item.updated_at.isoformat()
        if item.cancelled_at is not None:
            snapshot["cancelled_at"] = item.cancelled_at.isoformat()
        return snapshot
