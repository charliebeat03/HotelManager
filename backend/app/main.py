import json
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.v1.router import api_router
from .core.config import settings
from .db import lifespan_pool, pool
from .modules.auth import service as auth_service
from .modules.auth.context import current_auth_context


class JsonLogFormatter(logging.Formatter):
    """Emit structured JSON logs without request bodies or query-string values."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in (
            "request_method",
            "request_path",
            "status_code",
            "duration_ms",
            "exception_type",
        ):
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value
        return json.dumps(payload, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonLogFormatter())
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    handlers=[handler],
    force=True,
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with lifespan_pool():
        yield


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="API del sistema académico HotelManager",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type", "X-Requested-With"],
)



def _auth_error_response(request: Request, status_code: int, detail: str, code: str, challenge: bool = False):
    headers = {"WWW-Authenticate": "Bearer"} if challenge else {}
    headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "strict-origin-when-cross-origin"})
    origin = request.headers.get("origin")
    allowed_origins = {item.strip() for item in settings.cors_origins.split(",") if item.strip()}
    if origin and origin in allowed_origins:
        headers.update({
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Headers": "Authorization, Content-Type",
            "Access-Control-Allow-Methods": "GET, POST, PATCH, PUT, DELETE, OPTIONS",
            "Vary": "Origin",
        })
    return JSONResponse(
        status_code=status_code,
        headers=headers,
        content={"detail": detail, "error": {"code": code}},
    )


def _role_can_access(method: str, path: str, role: str) -> bool:
    if role in {"ADMIN_CADENA", "ADMIN_HOTEL"}:
        return True
    prefix = settings.api_v1_prefix
    relative = path[len(prefix):] if path.startswith(prefix) else path
    read = method in {"GET", "HEAD"}

    if relative.startswith(("/auth", "/dashboard")):
        return True
    if relative.startswith(("/invoices", "/payments", "/payment-methods")):
        return role == "FINANZAS"
    if relative.startswith(("/facilities", "/equipment", "/incidents", "/maintenance-interventions")):
        return role == "MANTENIMIENTO"
    if relative.startswith(("/employees",)):
        return role == "MANTENIMIENTO" and read
    if relative.startswith(("/reservations", "/clients", "/people")):
        return role in {"RECEPCION", "FINANZAS"} and (role == "RECEPCION" or read)
    if relative.startswith(("/service-requests",)):
        return role == "RECEPCION"
    if relative.startswith(("/services", "/service-categories", "/hotel-services", "/service-rates")):
        return role == "RECEPCION" and read
    if relative.startswith(("/hotels",)):
        return read and role in {"RECEPCION", "FINANZAS", "MANTENIMIENTO"}
    if relative.startswith(("/cities", "/hotel-categories", "/currencies", "/room-types")):
        return read and role in {"RECEPCION", "FINANZAS", "MANTENIMIENTO"}
    return False


class AuthenticationASGIMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        path = request.url.path
        public_paths = {
            f"{settings.api_v1_prefix}/health",
            f"{settings.api_v1_prefix}/auth/login",
        }
        if request.method == "OPTIONS" or path in public_paths or not path.startswith(settings.api_v1_prefix):
            await self.app(scope, receive, send)
            return

        authorization = request.headers.get("authorization", "")
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            response = _auth_error_response(
                request, 401, "Autenticación requerida.", "AUTH_REQUIRED", challenge=True
            )
            await response(scope, receive, send)
            return

        try:
            with pool.connection() as connection:
                auth = auth_service.authenticate(connection, token.strip())
        except Exception as exc:
            logger.error(
                "auth_session_validation_failed",
                extra={"request_path": path, "exception_type": type(exc).__name__},
            )
            response = _auth_error_response(
                request, 503, "No se pudo validar la sesión.", "AUTH_UNAVAILABLE"
            )
            await response(scope, receive, send)
            return

        if auth is None:
            response = _auth_error_response(
                request, 401, "La sesión no existe, expiró o fue revocada.",
                "SESSION_INVALID", challenge=True
            )
            await response(scope, receive, send)
            return

        if not _role_can_access(request.method, path, auth["rol"]):
            response = _auth_error_response(
                request, 403, "Su rol no tiene permiso para esta operación.", "ROLE_FORBIDDEN"
            )
            await response(scope, receive, send)
            return

        request.state.auth = auth
        context_token = current_auth_context.set(auth)
        try:
            await self.app(scope, receive, send)
        finally:
            current_auth_context.reset(context_token)


@app.middleware("http")
async def structured_request_log(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    logger.info(
        "http_request",
        extra={
            "request_method": request.method,
            "request_path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        },
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "La solicitud no pudo completarse."
    return JSONResponse(
        status_code=exc.status_code,
        headers=exc.headers,
        content={
            "detail": message,
            "error": {"code": "HTTP_ERROR", "message": message},
        },
    )


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError):
    fields = [
        {
            "field": ".".join(str(part) for part in error.get("loc", ())),
            "message": error.get("msg", "Valor inválido"),
            "type": error.get("type", "value_error"),
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Los datos enviados no son válidos.",
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Los datos enviados no son válidos.",
                "fields": fields,
            },
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Never log exception text/traceback: psycopg errors can contain SQL values
    # and submitted personal data. The error class is enough for initial diagnosis.
    logger.error(
        "unhandled_api_exception",
        extra={
            "request_method": request.method,
            "request_path": request.url.path,
            "exception_type": type(exc).__name__,
        },
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Error interno del servidor.",
            "error": {"code": "INTERNAL_ERROR", "message": "Error interno del servidor."},
        },
    )


@app.get("/", tags=["Sistema"])
def root():
    return {"name": settings.app_name, "version": app.version, "docs": "/docs"}


app.add_middleware(AuthenticationASGIMiddleware)

app.include_router(api_router, prefix=settings.api_v1_prefix)
