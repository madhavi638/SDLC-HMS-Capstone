import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.app.errors import ApiError
from backend.app.repository import InMemoryAppointmentRepository
from backend.app.router import AppointmentsRouter
from backend.app.security import Actor, Authorizer
from backend.app.service import AppointmentService


class TestAppointmentRouterSecurity(unittest.TestCase):
    def setUp(self) -> None:
        policy_path = Path(__file__).resolve().parents[1] / "configs" / "hms6_policy.json"
        self.authorizer = Authorizer.from_file(policy_path)
        self.repo = InMemoryAppointmentRepository()
        self.service = AppointmentService(repository=self.repo)
        self.router = AppointmentsRouter(service=self.service, authorizer=self.authorizer)

    def _create_payload(self):
        starts_at = datetime.now(timezone.utc) + timedelta(hours=3)
        ends_at = starts_at + timedelta(minutes=30)
        return {
            "patient_id": "patient-1",
            "doctor_id": "doctor-1",
            "room_id": "room-1",
            "starts_at": starts_at.isoformat(),
            "ends_at": ends_at.isoformat(),
            "appointment_type": "IN_PERSON",
        }

    def test_create_and_list_appointment_authorized(self) -> None:
        actor = Actor(user_id="reception-1", role="Receptionist", authenticated=True)
        created = self.router.create_appointment(payload=self._create_payload(), actor=actor)
        self.assertEqual(created["status"], "created")

        doctor_actor = Actor(user_id="doctor-1", role="Doctor", authenticated=True)
        listed = self.router.list_appointments(query={"view_mode": "list"}, actor=doctor_actor)
        self.assertEqual(listed["status"], "ok")
        self.assertEqual(listed["total"], 1)

    def test_write_denied_for_patient_role(self) -> None:
        patient_actor = Actor(user_id="patient-1", role="Patient", authenticated=True)
        with self.assertRaises(ApiError) as ctx:
            self.router.create_appointment(payload=self._create_payload(), actor=patient_actor)
        self.assertEqual(ctx.exception.status_code, 403)
        self.assertEqual(ctx.exception.code, "FORBIDDEN")

    def test_unauthenticated_denied(self) -> None:
        unauthenticated = Actor(user_id="unknown", role="Admin", authenticated=False)
        with self.assertRaises(ApiError) as ctx:
            self.router.list_appointments(query={"view_mode": "calendar"}, actor=unauthenticated)
        self.assertEqual(ctx.exception.status_code, 401)
        self.assertEqual(ctx.exception.code, "UNAUTHORIZED")


if __name__ == "__main__":
    unittest.main()
