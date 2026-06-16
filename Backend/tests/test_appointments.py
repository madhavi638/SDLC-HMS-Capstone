import importlib
import os
from pathlib import Path

import jwt
from fastapi.testclient import TestClient


def build_client(tmp_path: Path):
    db_path = tmp_path / "test_hms_appointments.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"
    os.environ["JWT_SECRET"] = "test-secret"
    os.environ["JWT_ALGORITHM"] = "HS256"

    from app.core import config as config_module

    config_module.get_settings.cache_clear()

    import app.db as db_module
    import app.models as models_module
    import app.schemas as schemas_module
    import app.services as services_module
    import app.api.patients as patients_module
    import app.api.appointments as appointments_module
    import app.main as main_module

    db_module = importlib.reload(db_module)
    models_module = importlib.reload(models_module)
    schemas_module = importlib.reload(schemas_module)
    services_module = importlib.reload(services_module)
    patients_module = importlib.reload(patients_module)
    appointments_module = importlib.reload(appointments_module)
    main_module = importlib.reload(main_module)

    return TestClient(main_module.app), db_module.SessionLocal


def token(role: str, subject: str = "user-1") -> dict[str, str]:
    encoded = jwt.encode({"sub": subject, "role": role}, "test-secret", algorithm="HS256")
    return {"Authorization": f"Bearer {encoded}"}


def patient_payload() -> dict:
    return {
        "first_name": "Asha",
        "last_name": "Kumar",
        "date_of_birth": "1995-02-14",
        "gender": "Female",
        "phone": "555-0101",
        "email": "asha@example.com",
        "address_line1": "42 Health St",
        "address_line2": "Suite 3",
        "city": "Hyderabad",
        "state": "Telangana",
        "postal_code": "500001",
        "country": "India",
        "emergency_contact_name": "Ravi Kumar",
        "emergency_contact_phone": "555-0202",
        "national_id": "IND123456789",
        "insurance_policy_number": "POL123456",
        "notes": "Needs language support",
    }


def seed_doctor(session_factory):
    from app.models import Doctor

    with session_factory() as session:
        session.add(
            Doctor(
                doctor_id="DOC-000001",
                first_name="Ananya",
                last_name="Rao",
                specialty="General Medicine",
                is_active=True,
                created_by="seed-admin",
                updated_by="seed-admin",
            )
        )
        session.commit()


def test_create_appointment_and_audit(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    created_patient = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload()).json()
    seed_doctor(session_factory)

    response = client.post(
        "/api/v1/appointments",
        headers={**token("registration_clerk"), "Idempotency-Key": "create-apt-1"},
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["appointment_id"].startswith("APT-")
    assert body["status"] == "SCHEDULED"

    from app.models import AppointmentAuditLog

    with session_factory() as session:
        audits = session.query(AppointmentAuditLog).all()
        assert len(audits) == 1
        assert audits[0].action == "CREATE"
        assert audits[0].entity_id == body["appointment_id"]


def test_create_appointment_rejects_overlap(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    created_patient = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload()).json()
    seed_doctor(session_factory)

    first = client.post(
        "/api/v1/appointments",
        headers=token("admin"),
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    )
    assert first.status_code == 201

    second = client.post(
        "/api/v1/appointments",
        headers=token("admin"),
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:15:00Z",
            "end_time_utc": "2026-06-20T09:45:00Z",
        },
    )

    assert second.status_code == 409
    assert second.json()["error"]["code"] == "CONFLICT"


def test_reschedule_and_cancel_appointment(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    created_patient = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload()).json()
    seed_doctor(session_factory)

    created = client.post(
        "/api/v1/appointments",
        headers=token("admin"),
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    ).json()

    rescheduled = client.put(
        f"/api/v1/appointments/{created['appointment_id']}/reschedule",
        headers=token("admin"),
        json={
            "version": created["version"],
            "start_time_utc": "2026-06-20T10:00:00Z",
            "end_time_utc": "2026-06-20T10:30:00Z",
        },
    )
    assert rescheduled.status_code == 200
    body = rescheduled.json()
    assert body["status"] == "RESCHEDULED"

    canceled = client.put(
        f"/api/v1/appointments/{created['appointment_id']}/cancel",
        headers=token("admin"),
        json={"version": body["version"], "cancellation_reason": "Patient request"},
    )

    assert canceled.status_code == 200
    cancel_body = canceled.json()
    assert cancel_body["status"] == "CANCELED"
    assert cancel_body["cancellation_reason"] == "Patient request"


def test_nurse_cannot_mutate_appointment(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    created_patient = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload()).json()
    seed_doctor(session_factory)

    response = client.post(
        "/api/v1/appointments",
        headers=token("nurse"),
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_idempotent_create_replay_returns_same_appointment(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    created_patient = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload()).json()
    seed_doctor(session_factory)

    headers = {**token("admin"), "Idempotency-Key": "idem-create-1"}
    first = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    )
    second = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={
            "patient_id": created_patient["patient_id"],
            "doctor_id": "DOC-000001",
            "start_time_utc": "2026-06-20T09:00:00Z",
            "end_time_utc": "2026-06-20T09:30:00Z",
        },
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["appointment_id"] == second.json()["appointment_id"]
