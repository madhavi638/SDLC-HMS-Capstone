from dataclasses import dataclass

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_settings
from app.core.errors import forbidden, unauthorized
from app.core.rbac import has_permission


security_scheme = HTTPBearer(auto_error=False)


@dataclass
class AuthContext:
    subject: str
    role: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
) -> AuthContext:
    if credentials is None:
        raise unauthorized()

    settings = get_settings()
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise unauthorized("Invalid authentication token.") from exc

    subject = payload.get("sub")
    role = payload.get("role")
    if not subject or not role:
        raise unauthorized("Authentication token is missing required claims.")

    return AuthContext(subject=subject, role=role)


def require_permission(permission: str):
    def dependency(user: AuthContext = Depends(get_current_user)) -> AuthContext:
        if not has_permission(user.role, permission):
            raise forbidden()
        return user

    return dependency