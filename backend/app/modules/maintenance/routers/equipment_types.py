from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import EquipmentTypeCreate, EquipmentTypeRead, EquipmentTypeUpdate

router = APIRouter(prefix="/equipment/types", tags=["Instalaciones y mantenimiento"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[EquipmentTypeRead])
def list_equipment_types(
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    with pool.connection() as conn:
        return service.list_equipment_types(conn, q, limit, offset)


@router.get("/{equipment_type_id}", response_model=EquipmentTypeRead)
def get_equipment_type(equipment_type_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_equipment_type(conn, equipment_type_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=EquipmentTypeRead)
def create_equipment_type(payload: EquipmentTypeCreate):
    try:
        with pool.connection() as conn:
            return service.create_equipment_type(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{equipment_type_id}", response_model=EquipmentTypeRead)
def update_equipment_type(
    payload: EquipmentTypeUpdate, equipment_type_id: int = Path(gt=0)
):
    try:
        with pool.connection() as conn:
            return service.update_equipment_type(conn, equipment_type_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{equipment_type_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment_type(equipment_type_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_equipment_type(conn, equipment_type_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
