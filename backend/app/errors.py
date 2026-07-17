from dataclasses import dataclass, field
from typing import Any, Dict, Optional
from uuid import uuid4


@dataclass
class ApiError(Exception):
    status_code: int
    code: str
    message: str
    field_errors: Dict[str, str] = field(default_factory=dict)
    trace_id: str = field(default_factory=lambda: str(uuid4()))

    def to_dict(self) -> Dict[str, object]:
        return {
            "code": self.code,
            "message": self.message,
            "trace_id": self.trace_id,
            "field_errors": self.field_errors,
        }


class AppError(Exception):
    def __init__(self, code: str, message: str, field_errors: Optional[Dict[str, str]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.field_errors = field_errors or {}

    def to_error_payload(self, trace_id: str) -> Dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "trace_id": trace_id,
            "field_errors": self.field_errors,
        }
