from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import (
    IncidentCreate,
    IncidentPriority,
    IncidentRead,
    IncidentStatus,
    IncidentUpdate,
)

router = APIRouter(prefix="/incidents", tags=["Instalaciones y mantenimiento"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[IncidentRead])
def list_incidents(
    estado: IncidentStatus | None = Query(default=None),
    prioridad: IncidentPriority | None = Query(default=None),
    id_habitacion: int | None = Query(default=None, gt=0),
    id_instalacion: int | None = Query(default=None, gt=0),
    id_equipamiento: int | None = Query(default=None, gt=0),
    id_empleado_reporta: int | None = Query(default=None, gt=0),
    id_hotel: int | None = Query(default=None, gt=0),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_incidents(
                conn,
                estado,
                prioridad,
                id_habitacion,
                id_instalacion,
                id_equipamiento,
                id_empleado_reporta,
                id_hotel,
                q,
                limit,
                offset,
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{incident_id}", response_model=IncidentRead)
def get_incident(incident_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_incident(conn, incident_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=IncidentRead)
def create_incident(payload: IncidentCreate):
    try:
        with pool.connection() as conn:
            return service.create_incident(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{incident_id}", response_model=IncidentRead)
def update_incident(payload: IncidentUpdate, incident_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_incident(conn, incident_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(incident_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_incident(conn, incident_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
