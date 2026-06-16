from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ErrorEnvelope(BaseModel):
    error: dict[str, str]


class PatientBase(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    date_of_birth: date
    gender: str = Field(min_length=1, max_length=30)
    phone: str = Field(min_length=1, max_length=30)
    email: EmailStr | None = None
    address_line1: str = Field(min_length=1, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=30)
    country: str = Field(min_length=1, max_length=100)
    emergency_contact_name: str | None = Field(default=None, max_length=100)
    emergency_contact_phone: str | None = Field(default=None, max_length=30)
    national_id: str = Field(min_length=4, max_length=50)
    insurance_policy_number: str | None = Field(default=None, max_length=100)
    notes: str | None = None

    @field_validator("date_of_birth")
    @classmethod
    def validate_birth_date(cls, value: date) -> date:
        if value >= date.today():
            raise ValueError("date_of_birth must be in the past")
        return value


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    version: int = Field(ge=1)
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, min_length=1, max_length=30)
    phone: str | None = Field(default=None, min_length=1, max_length=30)
    email: EmailStr | None = None
    address_line1: str | None = Field(default=None, min_length=1, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    state: str | None = Field(default=None, min_length=1, max_length=100)
    postal_code: str | None = Field(default=None, min_length=1, max_length=30)
    country: str | None = Field(default=None, min_length=1, max_length=100)
    emergency_contact_name: str | None = Field(default=None, max_length=100)
    emergency_contact_phone: str | None = Field(default=None, max_length=30)
    national_id: str | None = Field(default=None, min_length=4, max_length=50)
    insurance_policy_number: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class PatientResponse(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    patient_id: str
    version: int
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None


class AppointmentCreate(BaseModel):
    patient_id: str = Field(min_length=1, max_length=32)
    doctor_id: str = Field(min_length=1, max_length=32)
    start_time_utc: datetime
    end_time_utc: datetime

    @field_validator("end_time_utc")
    @classmethod
    def validate_end_after_start(cls, value: datetime, info) -> datetime:
        start = info.data.get("start_time_utc")
        if start is not None and value <= start:
            raise ValueError("end_time_utc must be greater than start_time_utc")
        return value


class AppointmentReschedule(BaseModel):
    version: int = Field(ge=1)
    start_time_utc: datetime
    end_time_utc: datetime

    @field_validator("end_time_utc")
    @classmethod
    def validate_end_after_start(cls, value: datetime, info) -> datetime:
        start = info.data.get("start_time_utc")
        if start is not None and value <= start:
            raise ValueError("end_time_utc must be greater than start_time_utc")
        return value


class AppointmentCancel(BaseModel):
    version: int = Field(ge=1)
    cancellation_reason: str = Field(min_length=3, max_length=255)


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    appointment_id: str
    patient_id: str
    doctor_id: str
    start_time_utc: datetime
    end_time_utc: datetime
    status: str
    cancellation_reason: str | None = None
    version: int
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None