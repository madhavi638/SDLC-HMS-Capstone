ROLE_PERMISSIONS = {
    "admin": {
        "patient:create",
        "patient:update",
        "patient:read",
        "appointment:create",
        "appointment:update",
        "appointment:cancel",
        "appointment:read",
    },
    "registration_clerk": {
        "patient:create",
        "patient:update",
        "patient:read",
        "appointment:create",
        "appointment:update",
        "appointment:read",
    },
    "nurse": {"patient:update", "patient:read", "appointment:read"},
}


def has_permission(role: str | None, permission: str) -> bool:
    if not role:
        return False
    return permission in ROLE_PERMISSIONS.get(role, set())