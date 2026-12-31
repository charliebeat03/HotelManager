from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import EmployeeCreate, EmployeeRead, EmployeeUpdate

router = APIRouter(prefix="/employees", tags=["Empleados y organización"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[EmployeeRead])
def list_employees(
    id_hotel: int | None = Query(default=None, gt=0),
    id_departamento: int | None = Query(default=None, gt=0),
    id_cargo: int | None = Query(default=None, gt=0),
    activo: bool | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_employees(
                conn, id_hotel, id_departamento, id_cargo, activo, q, limit, offset
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_employee(conn, employee_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=EmployeeRead)
def create_employee(payload: EmployeeCreate):
    try:
        with pool.connection() as conn:
            return service.create_employee(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{employee_id}", response_model=EmployeeRead)
def update_employee(payload: EmployeeUpdate, employee_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_employee(conn, employee_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_employee(conn, employee_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
