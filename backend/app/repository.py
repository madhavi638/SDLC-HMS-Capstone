from copy import deepcopy
from datetime import date, datetime
from typing import Dict, List, Optional

from .models import Appointment, AppointmentOutboxEvent, AppointmentStatusHistory, AuditLog, Patient


class InMemoryPatientRepository:
    def __init__(self) -> None:
        self._patients: Dict[str, Patient] = {}
        self._audit_logs: List[AuditLog] = []

    def create_patient(self, patient: Patient) -> Patient:
        self._patients[patient.patient_id] = deepcopy(patient)
        return deepcopy(patient)

    def get_patient(self, patient_id: str) -> Optional[Patient]:
        patient = self._patients.get(patient_id)
        return deepcopy(patient) if patient else None

    def update_patient(self, patient: Patient) -> Patient:
        self._patients[patient.patient_id] = deepcopy(patient)
        return deepcopy(patient)

    def add_audit_log(self, audit_log: AuditLog) -> AuditLog:
        self._audit_logs.append(deepcopy(audit_log))
        return deepcopy(audit_log)

    def list_audit_logs(self, entity_id: Optional[str] = None) -> List[AuditLog]:
        if entity_id is None:
            return deepcopy(self._audit_logs)
        return [deepcopy(log) for log in self._audit_logs if log.entity_id == entity_id]


class InMemoryAppointmentRepository:
    ACTIVE_STATUSES = {"BOOKED", "RESCHEDULED", "CHECKED_IN"}

    def __init__(self) -> None:
        self._appointments: Dict[str, Appointment] = {}
        self._status_history: List[AppointmentStatusHistory] = []
        self._outbox_events: List[AppointmentOutboxEvent] = []

    def create_appointment(self, appointment: Appointment) -> Appointment:
        self._appointments[appointment.appointment_id] = deepcopy(appointment)
        return deepcopy(appointment)

    def get_appointment(self, appointment_id: str) -> Optional[Appointment]:
        appointment = self._appointments.get(appointment_id)
        return deepcopy(appointment) if appointment else None

    def update_appointment(self, appointment: Appointment) -> Appointment:
        self._appointments[appointment.appointment_id] = deepcopy(appointment)
        return deepcopy(appointment)

    def list_appointments(self, filters: Dict[str, object]) -> List[Appointment]:
        items = [deepcopy(item) for item in self._appointments.values()]

        doctor_id = filters.get("doctor_id")
        patient_id = filters.get("patient_id")
        room_id = filters.get("room_id")
        status = filters.get("status")
        start_date = filters.get("start_date")
        end_date = filters.get("end_date")

        if doctor_id:
            items = [item for item in items if item.doctor_id == doctor_id]
        if patient_id:
            items = [item for item in items if item.patient_id == patient_id]
        if room_id:
            items = [item for item in items if item.room_id == room_id]
        if status:
            items = [item for item in items if item.status == status]
        if isinstance(start_date, date):
            items = [item for item in items if item.starts_at.date() >= start_date]
        if isinstance(end_date, date):
            items = [item for item in items if item.starts_at.date() <= end_date]

        return sorted(items, key=lambda item: item.starts_at)

    def has_conflict(
        self,
        doctor_id: str,
        starts_at: datetime,
        ends_at: datetime,
        room_id: Optional[str] = None,
        exclude_appointment_id: Optional[str] = None,
    ) -> bool:
        for item in self._appointments.values():
            if exclude_appointment_id and item.appointment_id == exclude_appointment_id:
                continue
            if item.status not in self.ACTIVE_STATUSES:
                continue

            overlaps = starts_at < item.ends_at and ends_at > item.starts_at
            if not overlaps:
                continue

            if item.doctor_id == doctor_id:
                return True

            if room_id and item.room_id and item.room_id == room_id:
                return True

        return False

    def add_status_history(self, entry: AppointmentStatusHistory) -> AppointmentStatusHistory:
        self._status_history.append(deepcopy(entry))
        return deepcopy(entry)

    def list_status_history(self, appointment_id: Optional[str] = None) -> List[AppointmentStatusHistory]:
        if appointment_id is None:
            return deepcopy(self._status_history)
        return [deepcopy(entry) for entry in self._status_history if entry.appointment_id == appointment_id]

    def add_outbox_event(self, event: AppointmentOutboxEvent) -> AppointmentOutboxEvent:
        self._outbox_events.append(deepcopy(event))
        return deepcopy(event)

    def list_outbox_events(self, appointment_id: Optional[str] = None) -> List[AppointmentOutboxEvent]:
        if appointment_id is None:
            return deepcopy(self._outbox_events)
        return [deepcopy(entry) for entry in self._outbox_events if entry.appointment_id == appointment_id]

    def has_outbox_idempotency_key(self, idempotency_key: str) -> bool:
        for event in self._outbox_events:
            if event.idempotency_key == idempotency_key:
                return True
        return False
