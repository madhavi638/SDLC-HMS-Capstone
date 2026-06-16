FULL_ACCESS_FIELDS = {
    "patient_id",
    "first_name",
    "last_name",
    "date_of_birth",
    "gender",
    "phone",
    "email",
    "address_line1",
    "address_line2",
    "city",
    "state",
    "postal_code",
    "country",
    "emergency_contact_name",
    "emergency_contact_phone",
    "national_id",
    "insurance_policy_number",
    "notes",
    "version",
    "created_at",
    "updated_at",
    "created_by",
    "updated_by",
}

REGISTRATION_CLERK_FIELDS = {
    "patient_id",
    "first_name",
    "last_name",
    "date_of_birth",
    "gender",
    "phone",
    "email",
    "address_line1",
    "address_line2",
    "city",
    "state",
    "postal_code",
    "country",
    "emergency_contact_name",
    "emergency_contact_phone",
    "national_id",
    "insurance_policy_number",
    "version",
    "created_at",
    "updated_at",
}

MASKED_FIELDS_BY_ROLE = {
    "registration_clerk": {"national_id", "insurance_policy_number"},
}

VISIBLE_FIELDS_BY_ROLE = {
    "admin": FULL_ACCESS_FIELDS,
    "nurse": FULL_ACCESS_FIELDS,
    "registration_clerk": REGISTRATION_CLERK_FIELDS,
}


def mask_value(value: str | None) -> str | None:
    if not value:
        return value
    if len(value) <= 4:
        return "*" * len(value)
    return "*" * (len(value) - 4) + value[-4:]


def shape_patient_response(role: str, patient: dict) -> dict:
    visible_fields = VISIBLE_FIELDS_BY_ROLE.get(role, set())
    masked_fields = MASKED_FIELDS_BY_ROLE.get(role, set())
    shaped = {}
    for key, value in patient.items():
        if key not in visible_fields:
            continue
        if key in masked_fields:
            shaped[key] = mask_value(value)
            continue
        shaped[key] = value
    return shaped


def mask_changes(role: str, changes: dict[str, object]) -> dict[str, object]:
    masked_fields = MASKED_FIELDS_BY_ROLE.get(role, set())
    result = {}
    for key, value in changes.items():
        if key in masked_fields and isinstance(value, str):
            result[key] = mask_value(value)
        else:
            result[key] = value
    return result