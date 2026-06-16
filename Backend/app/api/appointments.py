from datetime import datetime

from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.orm import Session

from app.core.auth import AuthContext, require_permission
from app.db import get_db
from app.schemas import AppointmentCancel, AppointmentCreate, AppointmentReschedule
from app.services import cancel_appointment, create_appointment, list_appointments, reschedule_appointment


router = APIRouter(prefix="/api/v1/appointments", tags=["appointments"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_appointment_endpoint(
    payload: AppointmentCreate,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: AuthContext = Depends(require_permission("appointment:create")),
    session: Session = Depends(get_db),
):
    return create_appointment(session, payload, user, request.state.correlation_id, idempotency_key)


@router.put("/{appointment_id}/reschedule")
def reschedule_appointment_endpoint(
    appointment_id: str,
    payload: AppointmentReschedule,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: AuthContext = Depends(require_permission("appointment:update")),
    session: Session = Depends(get_db),
):
    return reschedule_appointment(session, appointment_id, payload, user, request.state.correlation_id, idempotency_key)


@router.put("/{appointment_id}/cancel")
def cancel_appointment_endpoint(
    appointment_id: str,
    payload: AppointmentCancel,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: AuthContext = Depends(require_permission("appointment:cancel")),
    session: Session = Depends(get_db),
):
    return cancel_appointment(session, appointment_id, payload, user, request.state.correlation_id, idempotency_key)


@router.get("")
def list_appointments_endpoint(
    patient_id: str | None = None,
    doctor_id: str | None = None,
    start_time_from: datetime | None = None,
    start_time_to: datetime | None = None,
    user: AuthContext = Depends(require_permission("appointment:read")),
    session: Session = Depends(get_db),
):
    return list_appointments(session, user, patient_id, doctor_id, start_time_from, start_time_to)
