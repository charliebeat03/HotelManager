from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import PositionCreate, PositionRead, PositionUpdate

router = APIRouter(prefix="/positions", tags=["Empleados y organización"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[PositionRead])
def list_positions(
    id_departamento: int | None = Query(default=None, gt=0),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_positions(conn, id_departamento, q, limit, offset)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{position_id}", response_model=PositionRead)
def get_position(position_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_position(conn, position_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=PositionRead)
def create_position(payload: PositionCreate):
    try:
        with pool.connection() as conn:
            return service.create_position(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{position_id}", response_model=PositionRead)
def update_position(payload: PositionUpdate, position_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_position(conn, position_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_position(position_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_position(conn, position_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
