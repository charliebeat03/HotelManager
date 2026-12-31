from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import HotelServiceCreate, HotelServiceRead, HotelServiceUpdate

router = APIRouter(prefix="/hotels/{hotel_id}/services", tags=["Servicios y tarifas"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[HotelServiceRead])
def list_hotel_services(hotel_id: int = Path(gt=0), activo: bool | None = Query(None), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    with pool.connection() as conn:
        return service.list_hotel_services(conn, hotel_id, activo, limit, offset)


@router.get("/{service_id}", response_model=HotelServiceRead)
def get_hotel_service(hotel_id: int = Path(gt=0), service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_hotel_service(conn, hotel_id, service_id)
    except ServiceError as exc: _raise(exc)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=HotelServiceRead)
def create_hotel_service(payload: HotelServiceCreate, hotel_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.create_hotel_service(conn, hotel_id, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{service_id}", response_model=HotelServiceRead)
def update_hotel_service(payload: HotelServiceUpdate, hotel_id: int = Path(gt=0), service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_hotel_service(conn, hotel_id, service_id, payload)
    except ServiceError as exc: _raise(exc)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_hotel_service(hotel_id: int = Path(gt=0), service_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: service.delete_hotel_service(conn, hotel_id, service_id)
    except ServiceError as exc: _raise(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
