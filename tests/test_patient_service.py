import unittest
from datetime import date

from backend.app.errors import AppError
from backend.app.repository import InMemoryPatientRepository
from backend.app.service import PatientService


class TestPatientService(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = InMemoryPatientRepository()
        self.service = PatientService(repository=self.repo)

    def test_create_patient_success(self) -> None:
        patient = self.service.create_patient(
            payload={
                "first_name": "Asha",
                "last_name": "Reddy",
                "date_of_birth": date(1992, 3, 14),
                "email": "asha.reddy@example.com",
            },
            actor_user_id="staff-001",
            actor_role="RegistrationStaff",
        )
        self.assertEqual(patient.first_name, "Asha")
        logs = self.repo.list_audit_logs(entity_id=patient.patient_id)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0].action, "CREATE")

    def test_update_immutable_field_rejected(self) -> None:
        patient = self.service.create_patient(
            payload={
                "first_name": "Asha",
                "last_name": "Reddy",
                "date_of_birth": date(1992, 3, 14),
            },
            actor_user_id="staff-001",
            actor_role="RegistrationStaff",
        )
        with self.assertRaises(AppError) as ctx:
            self.service.update_patient(
                patient_id=patient.patient_id,
                payload={"date_of_birth": date(1990, 1, 1)},
                actor_user_id="staff-001",
                actor_role="RegistrationStaff",
            )
        self.assertEqual(ctx.exception.code, "IMMUTABLE_FIELD_UPDATE")


if __name__ == "__main__":
    unittest.main()
