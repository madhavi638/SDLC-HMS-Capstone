import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from .errors import ApiError


@dataclass
class Actor:
    user_id: str
    role: str
    authenticated: bool = True


class Authorizer:
    def __init__(self, policy: Dict[str, object]) -> None:
        self._policy = policy

    DEFAULT_PATIENT_WRITE_ROLES = ["Admin", "RegistrationStaff"]
    DEFAULT_PATIENT_READ_ROLES = ["Admin", "RegistrationStaff", "Doctor"]
    DEFAULT_APPOINTMENT_WRITE_ROLES = ["Admin", "Receptionist"]
    DEFAULT_APPOINTMENT_READ_ROLES = ["Admin", "Receptionist", "Doctor", "Patient"]

    @classmethod
    def from_file(cls, policy_path: Path) -> "Authorizer":
        payload = json.loads(policy_path.read_text(encoding="utf-8"))
        cls._validate_policy(payload)
        return cls(payload)

    @staticmethod
    def _validate_policy(policy: Dict[str, object]) -> None:
        role_matrix = policy.get("role_matrix")
        if not isinstance(role_matrix, dict):
            raise ValueError("Policy must contain role_matrix")

        matrix_keys = (
            "patient_write_roles",
            "patient_read_roles",
            "appointment_write_roles",
            "appointment_read_roles",
        )
        found_key = False
        for key in matrix_keys:
            roles = role_matrix.get(key)
            if roles is None:
                continue
            if not isinstance(roles, list):
                raise ValueError(f"Policy key '{key}' must be a list")
            found_key = True

        if not found_key:
            raise ValueError("Policy role_matrix must define at least one supported role list")

    def require_write(self, actor: Actor) -> None:
        self._require_authenticated(actor)
        allowed_roles = self._roles("patient_write_roles", self.DEFAULT_PATIENT_WRITE_ROLES)
        if actor.role not in allowed_roles:
            raise ApiError(403, "FORBIDDEN", "Role is not allowed to create or update patients.")

    def require_read(self, actor: Actor) -> None:
        self._require_authenticated(actor)
        allowed_roles = self._roles("patient_read_roles", self.DEFAULT_PATIENT_READ_ROLES)
        if actor.role not in allowed_roles:
            raise ApiError(403, "FORBIDDEN", "Role is not allowed to view patients.")

    def require_appointment_write(self, actor: Actor) -> None:
        self._require_authenticated(actor)
        allowed_roles = self._roles("appointment_write_roles", self.DEFAULT_APPOINTMENT_WRITE_ROLES)
        if actor.role not in allowed_roles:
            raise ApiError(403, "FORBIDDEN", "Role is not allowed to create or update appointments.")

    def require_appointment_read(self, actor: Actor) -> None:
        self._require_authenticated(actor)
        allowed_roles = self._roles("appointment_read_roles", self.DEFAULT_APPOINTMENT_READ_ROLES)
        if actor.role not in allowed_roles:
            raise ApiError(403, "FORBIDDEN", "Role is not allowed to view appointments.")

    def _require_authenticated(self, actor: Actor) -> None:
        if not actor.authenticated:
            raise ApiError(401, "UNAUTHORIZED", "Authentication is required.")

    def _roles(self, key: str, fallback: List[str]) -> List[str]:
        role_matrix = self._policy.get("role_matrix", {})
        roles = role_matrix.get(key, []) if isinstance(role_matrix, dict) else []
        if isinstance(roles, list) and roles:
            return roles
        return fallback
