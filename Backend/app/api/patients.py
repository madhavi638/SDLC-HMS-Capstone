from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.auth import AuthContext, require_permission
from app.db import get_db
from app.schemas import PatientCreate, PatientUpdate
from app.services import create_patient, get_patient, update_patient


router = APIRouter(prefix="/api/v1/patients", tags=["patients"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_patient_endpoint(
    payload: PatientCreate,
    request: Request,
    user: AuthContext = Depends(require_permission("patient:create")),
    session: Session = Depends(get_db),
):
    return create_patient(session, payload, user, request.state.correlation_id)


@router.put("/{patient_id}")
def update_patient_endpoint(
    patient_id: str,
    payload: PatientUpdate,
    request: Request,
    user: AuthContext = Depends(require_permission("patient:update")),
    session: Session = Depends(get_db),
):
    return update_patient(session, patient_id, payload, user, request.state.correlation_id)


@router.get("/{patient_id}")
def get_patient_endpoint(
    patient_id: str,
    user: AuthContext = Depends(require_permission("patient:read")),
    session: Session = Depends(get_db),
):
    return get_patient(session, patient_id, user)