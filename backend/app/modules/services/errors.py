from psycopg import IntegrityError


class ServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def integrity_error(exc: IntegrityError, messages: dict[str, str], fallback: str) -> ServiceError:
    diag = getattr(exc, "diag", None)
    name = getattr(diag, "constraint_name", None) if diag else None
    return ServiceError(409, messages.get(name, fallback))
