import json
import tempfile
import unittest
from pathlib import Path

from backend.app import auth
from backend.app.errors import ApiError
from backend.app.repository import InMemoryPatientRepository
from backend.app.router import PatientsRouter
from backend.app.security import Actor, Authorizer
from backend.app.service import PatientService


class TestRouterSecurityIntegration(unittest.TestCase):
    def setUp(self) -> None:
        policy_path = Path(__file__).resolve().parents[1] / "configs" / "hms1_policy.json"
        self.authorizer = Authorizer.from_file(policy_path)
        self.repo = InMemoryPatientRepository()
        self.service = PatientService(repository=self.repo)
        self.router = PatientsRouter(service=self.service, authorizer=self.authorizer)

    def test_router_service_create_and_get_flow(self) -> None:
        creator = Actor(user_id="staff-100", role="RegistrationStaff", authenticated=True)
        created = self.router.create_patient(
            payload={
                "first_name": "Anita",
                "last_name": "Shah",
                "date_of_birth": "1990-09-08",
                "email": "anita@example.com",
            },
            actor=creator,
        )

        self.assertEqual(created["status"], "created")
        patient_id = created["patient"]["patient_id"]

        viewer = Actor(user_id="doctor-200", role="Doctor", authenticated=True)
        fetched = self.router.get_patient(patient_id=patient_id, actor=viewer)
        self.assertEqual(fetched["status"], "ok")
        self.assertEqual(fetched["patient"]["patient_id"], patient_id)

    def test_router_security_denies_unauthorized_write(self) -> None:
        doctor = Actor(user_id="doctor-001", role="Doctor", authenticated=True)
        with self.assertRaises(ApiError) as ctx:
            self.router.create_patient(
                payload={
                    "first_name": "Rahul",
                    "last_name": "Das",
                    "date_of_birth": "1988-01-09",
                },
                actor=doctor,
            )

        self.assertEqual(ctx.exception.status_code, 403)
        self.assertEqual(ctx.exception.code, "FORBIDDEN")

    def test_router_security_denies_unauthenticated_access(self) -> None:
        unauthenticated = Actor(user_id="unknown", role="Admin", authenticated=False)
        with self.assertRaises(ApiError) as ctx:
            self.router.get_patient(patient_id="does-not-matter", actor=unauthenticated)

        self.assertEqual(ctx.exception.status_code, 401)
        self.assertEqual(ctx.exception.code, "UNAUTHORIZED")

    def test_policy_loading_validation(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as temp:
            temp.write(json.dumps({"ticket_id": "HMS-1"}))
            path = Path(temp.name)

        try:
            with self.assertRaises(ValueError):
                Authorizer.from_file(path)
        finally:
            path.unlink(missing_ok=True)

    def test_security_policy_authorization_matrix(self) -> None:
        auth.load_policy_role_matrix.cache_clear()
        matrix = auth.load_policy_role_matrix()
        self.assertIn("RegistrationStaff", matrix["write"])
        self.assertIn("Doctor", matrix["read"])
        self.assertTrue(auth.is_authorized(action="read", role="Doctor", role_matrix=matrix))
        self.assertFalse(auth.is_authorized(action="write", role="Doctor", role_matrix=matrix))

    def test_update_flow_success(self) -> None:
        creator = Actor(user_id="staff-100", role="RegistrationStaff", authenticated=True)
        created = self.router.create_patient(
            payload={
                "first_name": "Meera",
                "last_name": "Khan",
                "date_of_birth": "1995-06-11",
                "phone": "+91-9000000001",
            },
            actor=creator,
        )

        patient_id = created["patient"]["patient_id"]

        updated = self.router.update_patient(
            patient_id=patient_id,
            payload={"phone": "+91-9000000002", "email": "meera.khan@example.com"},
            actor=creator,
        )

        self.assertEqual(updated["status"], "updated")
        self.assertEqual(updated["patient"]["phone"], "+91-9000000002")
        self.assertEqual(updated["patient"]["email"], "meera.khan@example.com")


if __name__ == "__main__":
    unittest.main()
