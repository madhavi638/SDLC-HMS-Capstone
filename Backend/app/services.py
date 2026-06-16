import json
from datetime import datetime
from uuid import uuid4

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.core.auth import AuthContext
from app.core.errors import bad_request, conflict, not_found, service_unavailable
from app.core.masking import mask_changes, shape_patient_response
from app.models import Appointment, AppointmentAuditLog, AuditLog, Doctor, Patient
from app.schemas import (
    AppointmentCancel,
    AppointmentCreate,
    AppointmentReschedule,
    AppointmentResponse,
    PatientCreate,
    PatientResponse,
    PatientUpdate,
)


IMMUTABLE_FIELDS = {"patient_id", "national_id", "date_of_birth", "created_at", "created_by"}


def serialize_patient(patient: Patient) -> dict:
    return PatientResponse.model_validate(patient).model_dump(mode="json")


def build_patient_id() -> str:
    return f"PAT-{uuid4().hex[:10].upper()}"


def build_appointment_id() -> str:
    return f"APT-{uuid4().hex[:10].upper()}"


def write_audit_log(
    session: Session,
    *,
    request_id: str,
    patient_id: str,
    action: str,
    actor: AuthContext,
    change_summary: dict,
) -> None:
    session.add(
        AuditLog(
            request_id=request_id,
            entity_id=patient_id,
            action=action,
            actor_id=actor.subject,
            actor_role=actor.role,
            change_summary=json.dumps(change_summary, default=str),
        )
    )


def _flush_audit_and_commit(
    session: Session,
    *,
    request_id: str,
    patient_id: str,
    action: str,
    actor: AuthContext,
    change_summary: dict,
) -> None:
    try:
        session.flush()
        write_audit_log(
            session,
            request_id=request_id,
            patient_id=patient_id,
            action=action,
            actor=actor,
            change_summary=change_summary,
        )
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise conflict("Patient identifier or national ID already exists.") from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise service_unavailable() from exc


def create_patient(session: Session, payload: PatientCreate, actor: AuthContext, request_id: str) -> dict:
    patient = Patient(
        patient_id=build_patient_id(),
        created_by=actor.subject,
        updated_by=actor.subject,
        **payload.model_dump(),
    )
    session.add(patient)
    _flush_audit_and_commit(
        session,
        request_id=request_id,
        patient_id=patient.patient_id,
        action="CREATE",
        actor=actor,
        change_summary={"created_fields": mask_changes(actor.role, payload.model_dump())},
    )
    return shape_patient_response(actor.role, serialize_patient(patient))


def update_patient(
    session: Session,
    patient_id: str,
    payload: PatientUpdate,
    actor: AuthContext,
    request_id: str,
) -> dict:
    patient = session.query(Patient).filter(Patient.patient_id == patient_id).one_or_none()
    if patient is None:
        raise not_found("Patient record was not found.")

    if payload.version != patient.version:
        raise conflict("Patient record version mismatch.")

    updates = payload.model_dump(exclude_unset=True)
    updates.pop("version", None)

    immutable_attempts = [
        f for f in IMMUTABLE_FIELDS if f in updates and updates[f] != getattr(patient, f)
    ]
    if immutable_attempts:
        raise conflict(f"Immutable fields cannot be changed: {', '.join(sorted(immutable_attempts))}.")

    before = serialize_patient(patient)
    for field_name, value in updates.items():
        setattr(patient, field_name, value)
    patient.version += 1
    patient.updated_by = actor.subject

    changed_fields = {f: getattr(patient, f) for f in updates}
    _flush_audit_and_commit(
        session,
        request_id=request_id,
        patient_id=patient.patient_id,
        action="UPDATE",
        actor=actor,
        change_summary={
            "before": mask_changes(actor.role, {k: before[k] for k in updates}),
            "after": mask_changes(actor.role, changed_fields),
        },
    )
    return shape_patient_response(actor.role, serialize_patient(patient))


def get_patient(session: Session, patient_id: str, actor: AuthContext) -> dict:
    patient = session.query(Patient).filter(Patient.patient_id == patient_id).one_or_none()
    if patient is None:
        raise not_found("Patient record was not found.")
    return shape_patient_response(actor.role, serialize_patient(patient))


def serialize_appointment(appointment: Appointment) -> dict:
    return AppointmentResponse.model_validate(appointment).model_dump(mode="json")


def _write_appointment_audit(
    session: Session,
    *,
    request_id: str,
    appointment_id: str,
    action: str,
    actor: AuthContext,
    change_summary: dict,
) -> None:
    session.add(
        AppointmentAuditLog(
            request_id=request_id,
            entity_id=appointment_id,
            action=action,
            actor_id=actor.subject,
            actor_role=actor.role,
            change_summary=json.dumps(change_summary, default=str),
        )
    )


def _effective_request_id(request_id: str, idempotency_key: str | None) -> str:
    return (idempotency_key or request_id)[:64]


def _get_overlapping_appointment(
    session: Session,
    *,
    doctor_id: str,
    start_time_utc: datetime,
    end_time_utc: datetime,
    exclude_appointment_id: str | None = None,
) -> Appointment | None:
    query = session.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.status.in_(["SCHEDULED", "RESCHEDULED"]),
        Appointment.start_time_utc < end_time_utc,
        Appointment.end_time_utc > start_time_utc,
    )
    if exclude_appointment_id:
        query = query.filter(Appointment.appointment_id != exclude_appointment_id)
    return query.one_or_none()


def _validate_appointment_references(session: Session, patient_id: str, doctor_id: str) -> None:
    patient_exists = session.query(Patient.id).filter(Patient.patient_id == patient_id).one_or_none()
    if patient_exists is None:
        raise bad_request("patient_id does not reference an existing patient.")

    doctor = session.query(Doctor).filter(Doctor.doctor_id == doctor_id).one_or_none()
    if doctor is None:
        raise bad_request("doctor_id does not reference an existing doctor.")
    if not doctor.is_active:
        raise conflict("Appointments cannot be created for inactive doctors.")


def create_appointment(
    session: Session,
    payload: AppointmentCreate,
    actor: AuthContext,
    request_id: str,
    idempotency_key: str | None = None,
) -> dict:
    replay_key = _effective_request_id(request_id, idempotency_key)
    replay_audit = session.query(AppointmentAuditLog).filter(
        AppointmentAuditLog.request_id == replay_key,
        AppointmentAuditLog.action == "CREATE",
    ).one_or_none()
    if replay_audit is not None:
        replayed = session.query(Appointment).filter(Appointment.appointment_id == replay_audit.entity_id).one_or_none()
        if replayed is not None:
            return serialize_appointment(replayed)

    _validate_appointment_references(session, payload.patient_id, payload.doctor_id)
    overlap = _get_overlapping_appointment(
        session,
        doctor_id=payload.doctor_id,
        start_time_utc=payload.start_time_utc,
        end_time_utc=payload.end_time_utc,
    )
    if overlap is not None:
        raise conflict("Requested time overlaps an existing appointment for this doctor.")

    appointment = Appointment(
        appointment_id=build_appointment_id(),
        patient_id=payload.patient_id,
        doctor_id=payload.doctor_id,
        start_time_utc=payload.start_time_utc,
        end_time_utc=payload.end_time_utc,
        status="SCHEDULED",
        created_by=actor.subject,
        updated_by=actor.subject,
    )
    session.add(appointment)

    try:
        session.flush()
        _write_appointment_audit(
            session,
            request_id=replay_key,
            appointment_id=appointment.appointment_id,
            action="CREATE",
            actor=actor,
            change_summary={"created_fields": payload.model_dump(mode="json")},
        )
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise conflict("Appointment or reference constraints were violated.") from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise service_unavailable() from exc

    return serialize_appointment(appointment)


def reschedule_appointment(
    session: Session,
    appointment_id: str,
    payload: AppointmentReschedule,
    actor: AuthContext,
    request_id: str,
    idempotency_key: str | None = None,
) -> dict:
    replay_key = _effective_request_id(request_id, idempotency_key)
    replay_audit = session.query(AppointmentAuditLog).filter(
        AppointmentAuditLog.request_id == replay_key,
        AppointmentAuditLog.action == "RESCHEDULE",
        AppointmentAuditLog.entity_id == appointment_id,
    ).one_or_none()

    appointment = session.query(Appointment).filter(Appointment.appointment_id == appointment_id).one_or_none()
    if appointment is None:
        raise not_found("Appointment record was not found.")
    if replay_audit is not None:
        return serialize_appointment(appointment)

    if payload.version != appointment.version:
        raise conflict("Appointment record version mismatch.")
    if appointment.status == "CANCELED":
        raise conflict("Canceled appointments cannot be rescheduled.")

    overlap = _get_overlapping_appointment(
        session,
        doctor_id=appointment.doctor_id,
        start_time_utc=payload.start_time_utc,
        end_time_utc=payload.end_time_utc,
        exclude_appointment_id=appointment.appointment_id,
    )
    if overlap is not None:
        raise conflict("Requested time overlaps an existing appointment for this doctor.")

    before = serialize_appointment(appointment)
    appointment.start_time_utc = payload.start_time_utc
    appointment.end_time_utc = payload.end_time_utc
    appointment.status = "RESCHEDULED"
    appointment.version += 1
    appointment.updated_by = actor.subject

    try:
        session.flush()
        _write_appointment_audit(
            session,
            request_id=replay_key,
            appointment_id=appointment.appointment_id,
            action="RESCHEDULE",
            actor=actor,
            change_summary={
                "before": {
                    "start_time_utc": before["start_time_utc"],
                    "end_time_utc": before["end_time_utc"],
                    "status": before["status"],
                },
                "after": {
                    "start_time_utc": appointment.start_time_utc,
                    "end_time_utc": appointment.end_time_utc,
                    "status": appointment.status,
                },
            },
        )
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise conflict("Appointment update violated a data constraint.") from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise service_unavailable() from exc

    return serialize_appointment(appointment)


def cancel_appointment(
    session: Session,
    appointment_id: str,
    payload: AppointmentCancel,
    actor: AuthContext,
    request_id: str,
    idempotency_key: str | None = None,
) -> dict:
    replay_key = _effective_request_id(request_id, idempotency_key)
    replay_audit = session.query(AppointmentAuditLog).filter(
        AppointmentAuditLog.request_id == replay_key,
        AppointmentAuditLog.action == "CANCEL",
        AppointmentAuditLog.entity_id == appointment_id,
    ).one_or_none()

    appointment = session.query(Appointment).filter(Appointment.appointment_id == appointment_id).one_or_none()
    if appointment is None:
        raise not_found("Appointment record was not found.")
    if replay_audit is not None:
        return serialize_appointment(appointment)

    if payload.version != appointment.version:
        raise conflict("Appointment record version mismatch.")
    if appointment.status == "CANCELED":
        raise conflict("Appointment is already canceled.")

    appointment.status = "CANCELED"
    appointment.cancellation_reason = payload.cancellation_reason
    appointment.version += 1
    appointment.updated_by = actor.subject

    try:
        session.flush()
        _write_appointment_audit(
            session,
            request_id=replay_key,
            appointment_id=appointment.appointment_id,
            action="CANCEL",
            actor=actor,
            change_summary={"cancellation_reason": payload.cancellation_reason},
        )
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise conflict("Appointment cancellation violated a data constraint.") from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise service_unavailable() from exc

    return serialize_appointment(appointment)


def list_appointments(
    session: Session,
    actor: AuthContext,
    patient_id: str | None,
    doctor_id: str | None,
    start_time_from: datetime | None,
    start_time_to: datetime | None,
) -> list[dict]:
    del actor
    query = session.query(Appointment)
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    if doctor_id:
        query = query.filter(Appointment.doctor_id == doctor_id)
    if start_time_from:
        query = query.filter(Appointment.start_time_utc >= start_time_from)
    if start_time_to:
        query = query.filter(Appointment.start_time_utc <= start_time_to)

    if start_time_from and start_time_to and start_time_to < start_time_from:
        raise bad_request("start_time_to must be greater than or equal to start_time_from.")

    appointments = query.order_by(Appointment.start_time_utc.asc()).all()
    return [serialize_appointment(row) for row in appointments]