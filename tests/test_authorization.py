import unittest
from datetime import date

from backend.app.errors import AppError
from backend.app.repository import InMemoryPatientRepository
from backend.app.service import PatientService


class TestAuthorization(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = InMemoryPatientRepository()
        self.service = PatientService(repository=self.repo)
        self.patient = self.service.create_patient(
            payload={
                "first_name": "Kiran",
                "last_name": "Patel",
                "date_of_birth": date(1987, 11, 2),
            },
            actor_user_id="staff-001",
            actor_role="RegistrationStaff",
        )

    def test_read_allowed_for_doctor(self) -> None:
        found = self.service.get_patient(patient_id=self.patient.patient_id, actor_role="Doctor")
        self.assertEqual(found.patient_id, self.patient.patient_id)

    def test_write_denied_for_doctor(self) -> None:
        with self.assertRaises(AppError) as ctx:
            self.service.update_patient(
                patient_id=self.patient.patient_id,
                payload={"phone": "+91-9000000099"},
                actor_user_id="doctor-001",
                actor_role="Doctor",
            )
        self.assertEqual(ctx.exception.code, "AUTH_FORBIDDEN")


if __name__ == "__main__":
    unittest.main()
