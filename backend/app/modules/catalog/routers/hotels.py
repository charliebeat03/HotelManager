from fastapi import APIRouter, HTTPException, Path, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import HotelCreate, HotelRead, HotelUpdate

router = APIRouter(prefix="/hotels", tags=["Hoteles y catálogo"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post("", status_code=status.HTTP_201_CREATED, response_model=HotelRead)
def create_hotel(payload: HotelCreate):
    try:
        with pool.connection() as conn: return service.create_hotel(conn, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{hotel_id}", response_model=HotelRead)
def update_hotel(payload: HotelUpdate, hotel_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_hotel(conn, hotel_id, payload)
    except ServiceError as exc: _raise(exc)
