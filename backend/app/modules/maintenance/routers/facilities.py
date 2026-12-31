from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import FacilityCreate, FacilityRead, FacilityUpdate

router = APIRouter(prefix="/facilities", tags=["Instalaciones y mantenimiento"])


def _http_error(exc: ServiceError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.get("", response_model=list[FacilityRead])
def list_facilities(
    id_hotel: int | None = Query(default=None, gt=0),
    id_tipo_instalacion: int | None = Query(default=None, gt=0),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_facilities(
                conn, id_hotel, id_tipo_instalacion, q, limit, offset
            )
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.get("/{facility_id}", response_model=FacilityRead)
def get_facility(facility_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_facility(conn, facility_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=FacilityRead)
def create_facility(payload: FacilityCreate):
    try:
        with pool.connection() as conn:
            return service.create_facility(conn, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.patch("/{facility_id}", response_model=FacilityRead)
def update_facility(payload: FacilityUpdate, facility_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_facility(conn, facility_id, payload)
    except ServiceError as exc:
        raise _http_error(exc) from exc


@router.delete("/{facility_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_facility(facility_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            service.delete_facility(conn, facility_id)
    except ServiceError as exc:
        raise _http_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
