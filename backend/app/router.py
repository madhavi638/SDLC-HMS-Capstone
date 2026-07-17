from typing import Dict

from .schemas import (
    AppointmentCancelRequest,
    AppointmentCreateRequest,
    AppointmentListQuery,
    AppointmentRescheduleRequest,
    PatientCreateRequest,
    PatientUpdateRequest,
)
from .security import Actor, Authorizer
from .service import AppointmentService, PatientService


class PatientsRouter:
    POST_PATH = "/api/v1/patients"
    PUT_PATH = "/api/v1/patients/{patient_id}"
    GET_PATH = "/api/v1/patients/{patient_id}"

    def __init__(self, service: PatientService, authorizer: Authorizer) -> None:
        self._service = service
        self._authorizer = authorizer

    def create_patient(self, payload: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_write(actor)
        request = PatientCreateRequest.from_dict(payload)
        created = self._service.create_patient(
            payload=request.__dict__,
            actor_user_id=actor.user_id,
            actor_role=actor.role,
        )
        return {"status": "created", "patient": created.__dict__}

    def update_patient(self, patient_id: str, payload: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_write(actor)
        request = PatientUpdateRequest.from_dict(payload)
        updated = self._service.update_patient(
            patient_id=patient_id,
            payload={k: v for k, v in request.to_dict().items() if v is not None},
            actor_user_id=actor.user_id,
            actor_role=actor.role,
        )
        return {"status": "updated", "patient": updated.__dict__}

    def get_patient(self, patient_id: str, actor: Actor) -> Dict[str, object]:
        self._authorizer.require_read(actor)
        patient = self._service.get_patient(patient_id=patient_id, actor_role=actor.role)
        return {"status": "ok", "patient": patient.__dict__}


class AppointmentsRouter:
    POST_PATH = "/api/v1/appointments"
    PATCH_RESCHEDULE_PATH = "/api/v1/appointments/{appointment_id}/reschedule"
    PATCH_CANCEL_PATH = "/api/v1/appointments/{appointment_id}/cancel"
    GET_PATH = "/api/v1/appointments"

    def __init__(self, service: AppointmentService, authorizer: Authorizer) -> None:
        self._service = service
        self._authorizer = authorizer

    def create_appointment(self, payload: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_appointment_write(actor)
        request = AppointmentCreateRequest.from_dict(payload)
        created = self._service.create_appointment(
            payload={
                "patient_id": request.patient_id,
                "doctor_id": request.doctor_id,
                "starts_at": request.starts_at,
                "ends_at": request.ends_at,
                "room_id": request.room_id,
                "reason": request.reason,
                "appointment_type": payload.get("appointment_type", "IN_PERSON"),
            },
            actor_user_id=actor.user_id,
            actor_role=actor.role,
        )
        return {"status": "created", "appointment": self._service._appointment_snapshot(created)}

    def reschedule_appointment(self, appointment_id: str, payload: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_appointment_write(actor)
        request = AppointmentRescheduleRequest.from_dict(payload)
        updated = self._service.reschedule_appointment(
            appointment_id=appointment_id,
            payload={
                "new_starts_at": request.new_starts_at,
                "new_ends_at": request.new_ends_at,
                "new_room_id": request.new_room_id,
            },
            actor_user_id=actor.user_id,
            actor_role=actor.role,
        )
        return {"status": "updated", "appointment": self._service._appointment_snapshot(updated)}

    def cancel_appointment(self, appointment_id: str, payload: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_appointment_write(actor)
        request = AppointmentCancelRequest.from_dict(payload)
        updated = self._service.cancel_appointment(
            appointment_id=appointment_id,
            payload={"cancellation_reason": request.cancellation_reason},
            actor_user_id=actor.user_id,
            actor_role=actor.role,
        )
        return {"status": "cancelled", "appointment": self._service._appointment_snapshot(updated)}

    def list_appointments(self, query: Dict[str, object], actor: Actor) -> Dict[str, object]:
        self._authorizer.require_appointment_read(actor)
        parsed_query = AppointmentListQuery.from_dict(query)
        result = self._service.list_appointments(
            filters={
                "view_mode": parsed_query.view_mode,
                "doctor_id": parsed_query.doctor_id,
                "patient_id": parsed_query.patient_id,
                "room_id": parsed_query.room_id,
                "status": parsed_query.status,
                "start_date": parsed_query.start_date,
                "end_date": parsed_query.end_date,
            }
        )
        return {"status": "ok", "appointments": result["items"], "total": result["total"], "view_mode": result["view_mode"]}
