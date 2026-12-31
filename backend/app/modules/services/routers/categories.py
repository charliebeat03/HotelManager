from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/service-categories", tags=["Servicios y tarifas"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[CategoryRead])
def list_categories(q: str | None = Query(default=None, max_length=120), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    with pool.connection() as conn:
        return service.list_categories(conn, q, limit, offset)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_category(conn, category_id)
    except ServiceError as exc: _raise(exc)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=CategoryRead)
def create_category(payload: CategoryCreate):
    try:
        with pool.connection() as conn: return service.create_category(conn, payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(payload: CategoryUpdate, category_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_category(conn, category_id, payload)
    except ServiceError as exc: _raise(exc)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: service.delete_category(conn, category_id)
    except ServiceError as exc: _raise(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
