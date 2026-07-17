from pathlib import Path
from typing import Any, Dict

from .errors import ApiError, AppError
from .repository import InMemoryAppointmentRepository, InMemoryPatientRepository
from .router import AppointmentsRouter, PatientsRouter
from .security import Actor, Authorizer
from .service import AppointmentService, PatientService


repository = InMemoryPatientRepository()
service = PatientService(repository=repository)
policy_path = Path(__file__).resolve().parents[2] / "configs" / "hms1_policy.json"
authorizer = Authorizer.from_file(policy_path)
router = PatientsRouter(service=service, authorizer=authorizer)

appointment_repository = InMemoryAppointmentRepository()
appointment_service = AppointmentService(repository=appointment_repository)
appointment_policy_path = Path(__file__).resolve().parents[2] / "configs" / "hms6_policy.json"
appointment_authorizer = Authorizer.from_file(appointment_policy_path)
appointments_router = AppointmentsRouter(service=appointment_service, authorizer=appointment_authorizer)


def create_patient(payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Dict[str, Any]:
    try:
        actor = Actor(user_id=actor_user_id, role=actor_role, authenticated=True)
        result = router.create_patient(payload=payload, actor=actor)
        patient = result["patient"]
        return {"patient_id": patient["patient_id"], "status": result["status"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms1-create-patient")


def get_patient(patient_id: str, actor_role: str) -> Dict[str, Any]:
    try:
        actor = Actor(user_id="system", role=actor_role, authenticated=True)
        result = router.get_patient(patient_id=patient_id, actor=actor)
        patient = result["patient"]
        return {"patient_id": patient["patient_id"], "first_name": patient["first_name"], "last_name": patient["last_name"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms1-get-patient")


def update_patient(patient_id: str, payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Dict[str, Any]:
    try:
        actor = Actor(user_id=actor_user_id, role=actor_role, authenticated=True)
        result = router.update_patient(patient_id=patient_id, payload=payload, actor=actor)
        patient = result["patient"]
        return {"patient_id": patient["patient_id"], "status": result["status"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms1-update-patient")


def create_appointment(payload: Dict[str, Any], actor_user_id: str, actor_role: str) -> Dict[str, Any]:
    try:
        actor = Actor(user_id=actor_user_id, role=actor_role, authenticated=True)
        result = appointments_router.create_appointment(payload=payload, actor=actor)
        return {"appointment_id": result["appointment"]["appointment_id"], "status": result["status"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms6-create-appointment")


def reschedule_appointment(
    appointment_id: str,
    payload: Dict[str, Any],
    actor_user_id: str,
    actor_role: str,
) -> Dict[str, Any]:
    try:
        actor = Actor(user_id=actor_user_id, role=actor_role, authenticated=True)
        result = appointments_router.reschedule_appointment(appointment_id=appointment_id, payload=payload, actor=actor)
        return {"appointment_id": result["appointment"]["appointment_id"], "status": result["status"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms6-reschedule-appointment")


def cancel_appointment(
    appointment_id: str,
    payload: Dict[str, Any],
    actor_user_id: str,
    actor_role: str,
) -> Dict[str, Any]:
    try:
        actor = Actor(user_id=actor_user_id, role=actor_role, authenticated=True)
        result = appointments_router.cancel_appointment(appointment_id=appointment_id, payload=payload, actor=actor)
        return {"appointment_id": result["appointment"]["appointment_id"], "status": result["status"]}
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms6-cancel-appointment")


def list_appointments(query: Dict[str, Any], actor_role: str) -> Dict[str, Any]:
    try:
        actor = Actor(user_id="system", role=actor_role, authenticated=True)
        result = appointments_router.list_appointments(query=query, actor=actor)
        return {
            "status": result["status"],
            "total": result["total"],
            "view_mode": result["view_mode"],
            "appointments": result["appointments"],
        }
    except ApiError as err:
        return err.to_dict()
    except AppError as err:
        return err.to_error_payload(trace_id="hms6-list-appointments")
