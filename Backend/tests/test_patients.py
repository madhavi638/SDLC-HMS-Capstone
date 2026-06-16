import importlib
import os
from pathlib import Path

import jwt
from fastapi.testclient import TestClient


def build_client(tmp_path: Path):
    db_path = tmp_path / "test_hms.db"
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
    import app.main as main_module

    db_module = importlib.reload(db_module)
    models_module = importlib.reload(models_module)
    schemas_module = importlib.reload(schemas_module)
    services_module = importlib.reload(services_module)
    patients_module = importlib.reload(patients_module)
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


def test_create_patient_and_write_audit(tmp_path: Path):
    client, session_factory = build_client(tmp_path)

    response = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["patient_id"].startswith("PAT-")
    assert body["national_id"] == "IND123456789"
    assert response.headers["X-Correlation-ID"]

    from app.models import AuditLog

    with session_factory() as session:
        audits = session.query(AuditLog).all()
        assert len(audits) == 1
        assert audits[0].action == "CREATE"
        assert audits[0].entity_id == body["patient_id"]


def test_registration_clerk_receives_masked_phi(tmp_path: Path):
    client, _ = build_client(tmp_path)
    create_response = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload())
    assert create_response.status_code == 201
    created = create_response.json()

    response = client.get(f"/api/v1/patients/{created['patient_id']}", headers=token("registration_clerk"))

    assert response.status_code == 200
    body = response.json()
    assert body["national_id"].endswith("6789")
    assert body["national_id"].startswith("********")
    assert body["insurance_policy_number"].endswith("3456")
    assert "notes" not in body


def test_nurse_cannot_create_patient(tmp_path: Path):
    client, _ = build_client(tmp_path)

    response = client.post("/api/v1/patients", headers=token("nurse"), json=patient_payload())

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_update_patient_rejects_immutable_field_changes(tmp_path: Path):
    client, _ = build_client(tmp_path)
    create_response = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload())
    assert create_response.status_code == 201
    created = create_response.json()

    response = client.put(
        f"/api/v1/patients/{created['patient_id']}",
        headers=token("admin"),
        json={"version": created["version"], "national_id": "NEW12345"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


def test_update_patient_increments_version_and_audits(tmp_path: Path):
    client, session_factory = build_client(tmp_path)
    create_response = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload())
    assert create_response.status_code == 201
    created = create_response.json()

    response = client.put(
        f"/api/v1/patients/{created['patient_id']}",
        headers=token("nurse", "nurse-9"),
        json={"version": created["version"], "phone": "555-7777"},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["version"] == created["version"] + 1
    assert updated["phone"] == "555-7777"

    from app.models import AuditLog

    with session_factory() as session:
        audits = session.query(AuditLog).order_by(AuditLog.id).all()
        assert len(audits) == 2
        assert audits[-1].action == "UPDATE"
        assert audits[-1].actor_id == "nurse-9"


def test_update_patient_rejects_stale_version(tmp_path: Path):
    client, _ = build_client(tmp_path)
    create_response = client.post("/api/v1/patients", headers=token("admin"), json=patient_payload())
    assert create_response.status_code == 201
    created = create_response.json()

    response = client.put(
        f"/api/v1/patients/{created['patient_id']}",
        headers=token("admin"),
        json={"version": created["version"] + 1, "phone": "555-3333"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


def test_missing_token_is_unauthorized(tmp_path: Path):
    client, _ = build_client(tmp_path)

    response = client.get("/api/v1/patients/unknown")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"