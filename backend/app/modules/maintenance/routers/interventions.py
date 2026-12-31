from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import (
    InterventionCreate,
    InterventionEmployeeCreate,
    InterventionEmployeeRead,
    InterventionEmployeeUpdate,
    InterventionRead,
    InterventionUpdate,
)

router = APIRouter(
    prefix="/maintenance-interventions",
    tags=["Instalaciones y mantenimiento"],
)


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[InterventionRead])
def list_interventions(
    id_incidencia: int | None = Query(default=None, gt=0),
    id_empleado: int | None = Query(default=None, gt=0),
    id_hotel: int | None = Query(default=None, gt=0),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_interventions(
                conn, id_incidencia, id_empleado, id_hotel, q, limit, offset
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{intervention_id}", response_model=InterventionRead)
def get_intervention(intervention_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_intervention(conn, intervention_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=InterventionRead)
def create_intervention(payload: InterventionCreate):
    try:
        with pool.connection() as conn:
            return service.create_intervention(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{intervention_id}", response_model=InterventionRead)
def update_intervention(payload: InterventionUpdate, intervention_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_intervention(conn, intervention_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{intervention_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_intervention(intervention_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_intervention(conn, intervention_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{intervention_id}/employees",
    status_code=status.HTTP_201_CREATED,
    response_model=InterventionEmployeeRead,
)
def add_intervention_employee(
    payload: InterventionEmployeeCreate, intervention_id: int = Path(gt=0)
):
    try:
        with pool.connection() as conn:
            return service.add_intervention_employee(conn, intervention_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch(
    "/{intervention_id}/employees/{employee_id}",
    response_model=InterventionEmployeeRead,
)
def update_intervention_employee(
    payload: InterventionEmployeeUpdate,
    intervention_id: int = Path(gt=0),
    employee_id: int = Path(gt=0),
):
    try:
        with pool.connection() as conn:
            return service.update_intervention_employee(
                conn, intervention_id, employee_id, payload
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete(
    "/{intervention_id}/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_intervention_employee(
    intervention_id: int = Path(gt=0), employee_id: int = Path(gt=0)
):
    try:
        with pool.connection() as conn:
            service.remove_intervention_employee(conn, intervention_id, employee_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
