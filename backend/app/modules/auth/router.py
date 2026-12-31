import hashlib

from fastapi import APIRouter, HTTPException, Request

from ...db import pool
from . import service
from .schemas import LoginInput, LoginRead, PasswordChangeInput, SessionRead, SwitchHotelInput

router = APIRouter(prefix="/auth", tags=["Autenticación"])


def _http_error(exc: service.AuthError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.post("/login", response_model=LoginRead)
def login(payload: LoginInput, request: Request):
    client_host = request.client.host if request.client else "unknown"
    ip_hash = hashlib.sha256(client_host.encode("utf-8")).hexdigest()
    try:
        with pool.connection() as conn:
            return service.login(conn, payload.email, payload.password, ip_hash)
    except service.AuthError as exc:
        raise _http_error(exc) from exc


@router.get("/me", response_model=SessionRead)
def current_session(request: Request):
    auth = request.state.auth
    return {
        "user": {
            "id_usuario": auth["id_usuario"],
            "nombre": auth["nombre"],
            "email": auth["email"],
            "debe_cambiar_password": auth["debe_cambiar_password"],
        },
        "selected_hotel": {
            "id_hotel": auth["id_hotel"],
            "hotel": auth["hotel"],
            "rol": auth["rol"],
        },
        "memberships": auth["memberships"],
    }


@router.post("/logout", status_code=204)
def logout(request: Request):
    with pool.connection() as conn:
        service.logout(conn, request.state.auth)
    return None


@router.post("/switch-hotel")
def switch_hotel(payload: SwitchHotelInput, request: Request):
    try:
        with pool.connection() as conn:
            selected = service.switch_hotel(conn, request.state.auth, payload.id_hotel)
        return selected
    except service.AuthError as exc:
        raise _http_error(exc) from exc


@router.post("/password", status_code=204)
def change_password(payload: PasswordChangeInput, request: Request):
    try:
        with pool.connection() as conn:
            service.change_password(
                conn, request.state.auth, payload.current_password, payload.new_password
            )
    except service.AuthError as exc:
        raise _http_error(exc) from exc
    return None
