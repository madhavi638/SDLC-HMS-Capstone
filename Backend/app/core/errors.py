from fastapi import HTTPException, status


class AppError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(status_code=status_code, detail={"code": code, "message": message})


def bad_request(message: str) -> AppError:
    return AppError(status.HTTP_400_BAD_REQUEST, "BAD_REQUEST", message)


def unauthorized(message: str = "Authentication is required.") -> AppError:
    return AppError(status.HTTP_401_UNAUTHORIZED, "UNAUTHORIZED", message)


def forbidden(message: str = "You do not have access to perform this action.") -> AppError:
    return AppError(status.HTTP_403_FORBIDDEN, "FORBIDDEN", message)


def not_found(message: str) -> AppError:
    return AppError(status.HTTP_404_NOT_FOUND, "NOT_FOUND", message)


def conflict(message: str) -> AppError:
    return AppError(status.HTTP_409_CONFLICT, "CONFLICT", message)


def service_unavailable(message: str = "The service is temporarily unavailable.") -> AppError:
    return AppError(status.HTTP_503_SERVICE_UNAVAILABLE, "SERVICE_UNAVAILABLE", message)