from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import (
    EquipmentCreate,
    EquipmentRead,
    EquipmentState,
    EquipmentUpdate,
)

router = APIRouter(prefix="/equipment", tags=["Instalaciones y mantenimiento"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[EquipmentRead])
def list_equipment(
    id_hotel: int | None = Query(default=None, gt=0),
    id_tipo_equipamiento: int | None = Query(default=None, gt=0),
    id_instalacion: int | None = Query(default=None, gt=0),
    id_habitacion: int | None = Query(default=None, gt=0),
    estado: EquipmentState | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_equipment(
                conn,
                id_hotel,
                id_tipo_equipamiento,
                id_instalacion,
                id_habitacion,
                estado,
                q,
                limit,
                offset,
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(equipment_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_equipment(conn, equipment_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=EquipmentRead)
def create_equipment(payload: EquipmentCreate):
    try:
        with pool.connection() as conn:
            return service.create_equipment(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{equipment_id}", response_model=EquipmentRead)
def update_equipment(payload: EquipmentUpdate, equipment_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_equipment(conn, equipment_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(equipment_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_equipment(conn, equipment_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
