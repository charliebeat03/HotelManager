from contextvars import ContextVar
from typing import Any

current_auth_context: ContextVar[dict[str, Any] | None] = ContextVar(
    "hotelmanager_auth_context", default=None
)
