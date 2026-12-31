from psycopg import IntegrityError


class ServiceError(Exception):
    """Domain error translated to an HTTP response by the routers."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def translate_integrity_error(
    exc: IntegrityError,
    constraint_messages: dict[str, str],
    fallback: str,
    check_message: str | None = None,
) -> ServiceError:
    diag = getattr(exc, "diag", None)
    constraint = getattr(diag, "constraint_name", None) if diag is not None else None
    if constraint and constraint in constraint_messages:
        return ServiceError(409, constraint_messages[constraint])
    sqlstate = getattr(exc, "sqlstate", None)
    if check_message and sqlstate == "23514":
        # Los triggers de dominio (empleado_reporta / intervencion_empleado)
        # lanzan check_violation sin nombre de restricción.
        return ServiceError(409, check_message)
    return ServiceError(409, fallback)
