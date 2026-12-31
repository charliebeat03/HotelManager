from fastapi import APIRouter, HTTPException, Path, Query, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import ServiceRequestCreate, ServiceRequestRead, ServiceRequestUpdate

router = APIRouter(prefix="/service-requests", tags=["Servicios y tarifas"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[ServiceRequestRead])
def list_requests(
    id_hotel: int | None = Query(None, gt=0),
    id_reserva: int | None = Query(None, gt=0),
    estado: str | None = Query(None, pattern="^(SOLICITADO|EN_PROCESO|COMPLETADO|CANCELADO)$"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    with pool.connection() as conn:
        return service.list_requests(conn, id_hotel, id_reserva, estado, limit, offset)


@router.get("/{request_id}", response_model=ServiceRequestRead)
def get_request(request_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_request(conn, request_id)
    except ServiceError as exc: _raise(exc)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ServiceRequestRead)
def create_request(payload: ServiceRequestCreate):
    try:
        with pool.connection() as conn: return service.create_request(conn, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{request_id}", response_model=ServiceRequestRead)
def update_request(payload: ServiceRequestUpdate, request_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_request(conn, request_id, payload)
    except ServiceError as exc: _raise(exc)
