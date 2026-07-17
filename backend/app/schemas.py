from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Dict, Optional

from .errors import ApiError


@dataclass
class PatientCreateRequest:
    first_name: str
    last_name: str
    date_of_birth: date
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "PatientCreateRequest":
        required = ["first_name", "last_name", "date_of_birth"]
        missing = [field for field in required if not payload.get(field)]
        if missing:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Missing required patient fields.",
                field_errors={name: "required" for name in missing},
            )

        return cls(
            first_name=str(payload["first_name"]).strip(),
            last_name=str(payload["last_name"]).strip(),
            date_of_birth=_parse_date(payload["date_of_birth"]),
            gender=_optional_str(payload.get("gender")),
            phone=_optional_str(payload.get("phone")),
            email=_optional_str(payload.get("email")),
            address=_optional_str(payload.get("address")),
        )


@dataclass
class PatientUpdateRequest:
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "PatientUpdateRequest":
        if not payload:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Update payload cannot be empty.",
            )

        parsed = cls(
            first_name=_optional_str(payload.get("first_name")),
            last_name=_optional_str(payload.get("last_name")),
            date_of_birth=_parse_date(payload["date_of_birth"]) if "date_of_birth" in payload and payload["date_of_birth"] is not None else None,
            gender=_optional_str(payload.get("gender")),
            phone=_optional_str(payload.get("phone")),
            email=_optional_str(payload.get("email")),
            address=_optional_str(payload.get("address")),
        )

        if not any(value is not None for value in parsed.to_dict().values()):
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="No updatable fields were provided.",
            )

        return parsed

    def to_dict(self) -> Dict[str, object]:
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
        }


def _parse_date(value: object) -> date:
    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise ApiError(
            status_code=400,
            code="VALIDATION_ERROR",
            message="date_of_birth must be a date string.",
            field_errors={"date_of_birth": "invalid_format"},
        )

    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ApiError(
            status_code=400,
            code="VALIDATION_ERROR",
            message="date_of_birth must use YYYY-MM-DD.",
            field_errors={"date_of_birth": "invalid_format"},
        ) from exc


def _optional_str(value: object) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


@dataclass
class AppointmentCreateRequest:
    patient_id: str
    doctor_id: str
    starts_at: datetime
    ends_at: datetime
    room_id: Optional[str] = None
    reason: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "AppointmentCreateRequest":
        required = ["patient_id", "doctor_id", "starts_at", "ends_at"]
        missing = [field for field in required if not payload.get(field)]
        if missing:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Missing required appointment fields.",
                field_errors={name: "required" for name in missing},
            )

        starts_at = _parse_datetime(payload["starts_at"], "starts_at")
        ends_at = _parse_datetime(payload["ends_at"], "ends_at")
        if ends_at <= starts_at:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Appointment end time must be after start time.",
                field_errors={"ends_at": "must_be_after_starts_at"},
            )

        return cls(
            patient_id=str(payload["patient_id"]).strip(),
            doctor_id=str(payload["doctor_id"]).strip(),
            starts_at=starts_at,
            ends_at=ends_at,
            room_id=_optional_str(payload.get("room_id")),
            reason=_optional_str(payload.get("reason")),
        )


@dataclass
class AppointmentRescheduleRequest:
    new_starts_at: datetime
    new_ends_at: datetime
    new_room_id: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "AppointmentRescheduleRequest":
        required = ["new_starts_at", "new_ends_at"]
        missing = [field for field in required if not payload.get(field)]
        if missing:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Missing required reschedule fields.",
                field_errors={name: "required" for name in missing},
            )

        new_starts_at = _parse_datetime(payload["new_starts_at"], "new_starts_at")
        new_ends_at = _parse_datetime(payload["new_ends_at"], "new_ends_at")
        if new_ends_at <= new_starts_at:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Appointment end time must be after start time.",
                field_errors={"new_ends_at": "must_be_after_new_starts_at"},
            )

        return cls(
            new_starts_at=new_starts_at,
            new_ends_at=new_ends_at,
            new_room_id=_optional_str(payload.get("new_room_id")),
        )


@dataclass
class AppointmentCancelRequest:
    cancellation_reason: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "AppointmentCancelRequest":
        return cls(cancellation_reason=_optional_str(payload.get("cancellation_reason")))


@dataclass
class AppointmentListQuery:
    view_mode: str = "list"
    doctor_id: Optional[str] = None
    patient_id: Optional[str] = None
    room_id: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "AppointmentListQuery":
        view_mode = _optional_str(payload.get("view_mode")) or "list"
        if view_mode not in {"list", "calendar"}:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="view_mode must be 'list' or 'calendar'.",
                field_errors={"view_mode": "invalid_value"},
            )

        start_date = _parse_date(payload["start_date"]) if payload.get("start_date") else None
        end_date = _parse_date(payload["end_date"]) if payload.get("end_date") else None
        if start_date and end_date and end_date < start_date:
            raise ApiError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="end_date must be greater than or equal to start_date.",
                field_errors={"end_date": "must_be_on_or_after_start_date"},
            )

        return cls(
            view_mode=view_mode,
            doctor_id=_optional_str(payload.get("doctor_id")),
            patient_id=_optional_str(payload.get("patient_id")),
            room_id=_optional_str(payload.get("room_id")),
            status=_optional_str(payload.get("status")),
            start_date=start_date,
            end_date=end_date,
        )


def _parse_datetime(value: object, field_name: str) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

    if not isinstance(value, str):
        raise ApiError(
            status_code=400,
            code="VALIDATION_ERROR",
            message=f"{field_name} must be an ISO datetime string.",
            field_errors={field_name: "invalid_format"},
        )

    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ApiError(
            status_code=400,
            code="VALIDATION_ERROR",
            message=f"{field_name} must use ISO datetime format.",
            field_errors={field_name: "invalid_format"},
        ) from exc

    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
