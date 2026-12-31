from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import ServiceCreate, ServiceRead, ServiceUpdate

router = APIRouter(prefix="/services", tags=["Servicios y tarifas"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[ServiceRead])
def list_services(id_categoria_servicio: int | None = Query(None, gt=0), q: str | None = Query(None, max_length=120), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    with pool.connection() as conn:
        return service.list_services(conn, id_categoria_servicio, q, limit, offset)


@router.get("/{service_id}", response_model=ServiceRead)
def get_service(service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_service(conn, service_id)
    except ServiceError as exc: _raise(exc)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ServiceRead)
def create_service(payload: ServiceCreate):
    try:
        with pool.connection() as conn: return service.create_service(conn, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{service_id}", response_model=ServiceRead)
def update_service(payload: ServiceUpdate, service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_service(conn, service_id, payload)
    except ServiceError as exc: _raise(exc)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: service.delete_service(conn, service_id)
    except ServiceError as exc: _raise(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
