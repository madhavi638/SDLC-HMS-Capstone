import unittest
from datetime import datetime, timedelta, timezone

from backend.app.errors import AppError
from backend.app.repository import InMemoryAppointmentRepository
from backend.app.service import AppointmentService


class TestAppointmentService(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = InMemoryAppointmentRepository()
        self.service = AppointmentService(repository=self.repo)
        self.base_start = datetime.now(timezone.utc) + timedelta(hours=2)

    def _create_default(self):
        return self.service.create_appointment(
            payload={
                "patient_id": "patient-1",
                "doctor_id": "doctor-1",
                "room_id": "room-1",
                "starts_at": self.base_start,
                "ends_at": self.base_start + timedelta(minutes=30),
                "reason": "Follow-up",
                "appointment_type": "IN_PERSON",
            },
            actor_user_id="reception-1",
            actor_role="Receptionist",
        )

    def test_create_appointment_success(self) -> None:
        appointment = self._create_default()
        self.assertEqual(appointment.status, "BOOKED")
        self.assertEqual(len(self.repo.list_status_history(appointment.appointment_id)), 1)
        self.assertEqual(len(self.repo.list_outbox_events(appointment.appointment_id)), 1)

    def test_create_appointment_conflict_doctor(self) -> None:
        self._create_default()
        with self.assertRaises(AppError) as ctx:
            self.service.create_appointment(
                payload={
                    "patient_id": "patient-2",
                    "doctor_id": "doctor-1",
                    "room_id": "room-2",
                    "starts_at": self.base_start + timedelta(minutes=10),
                    "ends_at": self.base_start + timedelta(minutes=40),
                    "appointment_type": "IN_PERSON",
                },
                actor_user_id="reception-2",
                actor_role="Receptionist",
            )
        self.assertEqual(ctx.exception.code, "SLOT_CONFLICT")

    def test_reschedule_and_cancel_flow(self) -> None:
        appointment = self._create_default()
        updated = self.service.reschedule_appointment(
            appointment_id=appointment.appointment_id,
            payload={
                "new_starts_at": self.base_start + timedelta(hours=1),
                "new_ends_at": self.base_start + timedelta(hours=1, minutes=30),
                "new_room_id": "room-3",
            },
            actor_user_id="reception-1",
            actor_role="Receptionist",
        )
        self.assertEqual(updated.status, "RESCHEDULED")

        cancelled = self.service.cancel_appointment(
            appointment_id=appointment.appointment_id,
            payload={"cancellation_reason": "Patient requested"},
            actor_user_id="reception-1",
            actor_role="Receptionist",
        )
        self.assertEqual(cancelled.status, "CANCELLED")

    def test_generate_reminder_idempotent(self) -> None:
        start = datetime.now(timezone.utc) + timedelta(minutes=30)
        appointment = self.service.create_appointment(
            payload={
                "patient_id": "patient-1",
                "doctor_id": "doctor-1",
                "room_id": "room-1",
                "starts_at": start,
                "ends_at": start + timedelta(minutes=30),
                "appointment_type": "IN_PERSON",
            },
            actor_user_id="reception-1",
            actor_role="Receptionist",
        )

        first = self.service.generate_reminders(now=datetime.now(timezone.utc), lead_minutes=60)
        second = self.service.generate_reminders(now=datetime.now(timezone.utc), lead_minutes=60)

        self.assertEqual(first, 1)
        self.assertEqual(second, 0)
        outbox = self.repo.list_outbox_events(appointment.appointment_id)
        reminder_events = [event for event in outbox if event.event_type == "APPOINTMENT_REMINDER"]
        self.assertEqual(len(reminder_events), 1)


if __name__ == "__main__":
    unittest.main()
