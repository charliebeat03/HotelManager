from fastapi import APIRouter, HTTPException, Path, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import (
    HotelCurrencyCreate, HotelCurrencyRead, HotelCurrencyUpdate,
    RoomCreate, RoomRead, RoomUpdate,
)

router = APIRouter(prefix="/hotels", tags=["Hoteles y catálogo"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post("/{hotel_id}/rooms", status_code=status.HTTP_201_CREATED, response_model=RoomRead)
def create_room(payload: RoomCreate, hotel_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.create_room(conn, hotel_id, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{hotel_id}/rooms/{room_id}", response_model=RoomRead)
def update_room(payload: RoomUpdate, hotel_id: int = Path(gt=0), room_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_room(conn, hotel_id, room_id, payload)
    except ServiceError as exc: _raise(exc)


@router.post("/{hotel_id}/currencies", status_code=status.HTTP_201_CREATED, response_model=HotelCurrencyRead)
def enable_currency(payload: HotelCurrencyCreate, hotel_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.enable_hotel_currency(conn, hotel_id, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{hotel_id}/currencies/{currency_id}", response_model=HotelCurrencyRead)
def update_currency(payload: HotelCurrencyUpdate, hotel_id: int = Path(gt=0), currency_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_hotel_currency(conn, hotel_id, currency_id, payload)
    except ServiceError as exc: _raise(exc)


@router.delete("/{hotel_id}/currencies/{currency_id}", status_code=status.HTTP_204_NO_CONTENT)
def disable_currency(hotel_id: int = Path(gt=0), currency_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: service.disable_hotel_currency(conn, hotel_id, currency_id)
    except ServiceError as exc: _raise(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{hotel_id}/room-rates/{rate_id}", response_model=RoomRead | dict)
def update_room_rate(payload, hotel_id: int = Path(gt=0), rate_id: int = Path(gt=0)):
    # Replaced below by typed route import to keep response schema explicit.
    from ..schemas import RoomRateUpdate, RoomRateRead
    if not isinstance(payload, RoomRateUpdate):
        payload = RoomRateUpdate.model_validate(payload)
    try:
        with pool.connection() as conn: return service.update_room_rate(conn, hotel_id, rate_id, payload)
    except ServiceError as exc: _raise(exc)
