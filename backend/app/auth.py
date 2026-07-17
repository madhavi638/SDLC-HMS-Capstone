import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, Optional, Set

from .errors import AppError


DEFAULT_ACTION_MATRIX: Dict[str, Set[str]] = {
    "write": {"Admin", "RegistrationStaff"},
    "read": {"Admin", "RegistrationStaff", "Doctor"},
}

POLICY_KEY_BY_ACTION = {
    "write": "patient_write_roles",
    "read": "patient_read_roles",
}


def _default_policy_path() -> Path:
    return Path(__file__).resolve().parents[2] / "configs" / "hms1_policy.json"


@lru_cache(maxsize=1)
def load_policy_role_matrix(policy_path: Optional[Path] = None) -> Dict[str, Set[str]]:
    resolved_path = policy_path or _default_policy_path()
    payload = json.loads(resolved_path.read_text(encoding="utf-8"))
    matrix = payload.get("role_matrix")
    if not isinstance(matrix, dict):
        raise AppError(code="POLICY_LOAD_ERROR", message="Policy file is missing role_matrix")

    normalized: Dict[str, Set[str]] = {}
    for action, key in POLICY_KEY_BY_ACTION.items():
        roles = matrix.get(key)
        if not isinstance(roles, list):
            raise AppError(code="POLICY_LOAD_ERROR", message=f"Policy key '{key}' must be a list")
        normalized[action] = {str(role) for role in roles}

    return normalized


def is_authorized(action: str, role: str, role_matrix: Optional[Dict[str, Set[str]]] = None) -> bool:
    matrix = role_matrix or load_policy_role_matrix()
    allowed_roles: Iterable[str] = matrix.get(action, set())
    return role in allowed_roles


def require_authorized(action: str, role: str, role_matrix: Optional[Dict[str, Set[str]]] = None) -> None:
    matrix = role_matrix or load_policy_role_matrix()
    if action not in matrix:
        fallback = DEFAULT_ACTION_MATRIX.get(action, set())
        matrix = {**matrix, action: fallback}
    if not is_authorized(action=action, role=role, role_matrix=matrix):
        raise AppError(code="AUTH_FORBIDDEN", message="User is not authorized for this action")
