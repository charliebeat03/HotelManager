from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import DepartmentCreate, DepartmentRead, DepartmentUpdate

router = APIRouter(prefix="/departments", tags=["Empleados y organización"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[DepartmentRead])
def list_departments(
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    with pool.connection() as conn:
        return service.list_departments(conn, q, limit, offset)


@router.get("/{department_id}", response_model=DepartmentRead)
def get_department(department_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_department(conn, department_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=DepartmentRead)
def create_department(payload: DepartmentCreate):
    try:
        with pool.connection() as conn:
            return service.create_department(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{department_id}", response_model=DepartmentRead)
def update_department(payload: DepartmentUpdate, department_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_department(conn, department_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(department_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_department(conn, department_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
