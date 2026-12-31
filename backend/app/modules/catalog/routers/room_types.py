from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import RoomTypeCreate, RoomTypeRead, RoomTypeUpdate

router = APIRouter(prefix="/room-types", tags=["Habitaciones"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[RoomTypeRead])
def list_room_types(q: str | None = Query(None, max_length=120), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    with pool.connection() as conn: return service.list_room_types(conn, q, limit, offset)


@router.get("/{type_id}", response_model=RoomTypeRead)
def get_room_type(type_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_room_type(conn, type_id)
    except ServiceError as exc: _raise(exc)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=RoomTypeRead)
def create_room_type(payload: RoomTypeCreate):
    try:
        with pool.connection() as conn: return service.create_room_type(conn, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{type_id}", response_model=RoomTypeRead)
def update_room_type(payload: RoomTypeUpdate, type_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_room_type(conn, type_id, payload)
    except ServiceError as exc: _raise(exc)


@router.delete("/{type_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_type(type_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: service.delete_room_type(conn, type_id)
    except ServiceError as exc: _raise(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
