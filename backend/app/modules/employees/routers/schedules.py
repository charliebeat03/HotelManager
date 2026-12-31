from datetime import date

from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import ScheduleCreate, ScheduleRead, ScheduleUpdate

router = APIRouter(prefix="/employee-schedules", tags=["Empleados y organización"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[ScheduleRead])
def list_schedules(
    id_empleado: int | None = Query(default=None, gt=0),
    dia_semana: int | None = Query(default=None, ge=1, le=7),
    vigente_en: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_schedules(conn, id_empleado, dia_semana, vigente_en, limit, offset)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{schedule_id}", response_model=ScheduleRead)
def get_schedule(schedule_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_schedule(conn, schedule_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ScheduleRead)
def create_schedule(payload: ScheduleCreate):
    try:
        with pool.connection() as conn:
            return service.create_schedule(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{schedule_id}", response_model=ScheduleRead)
def update_schedule(payload: ScheduleUpdate, schedule_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_schedule(conn, schedule_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(schedule_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_schedule(conn, schedule_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
