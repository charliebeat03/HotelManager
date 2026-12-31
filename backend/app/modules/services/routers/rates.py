from datetime import date

from fastapi import APIRouter, HTTPException, Path, Query, status

from ....db import pool
from .. import service
from ..errors import ServiceError
from ..schemas import ServiceRateCreate, ServiceRateRead

router = APIRouter(prefix="/hotels/{hotel_id}/service-rates", tags=["Servicios y tarifas"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("", response_model=list[ServiceRateRead])
def list_rates(
    hotel_id: int = Path(gt=0),
    id_servicio: int | None = Query(None, gt=0),
    id_moneda: int | None = Query(None, gt=0),
    fecha: date | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    with pool.connection() as conn:
        return service.list_rates(conn, hotel_id, id_servicio, id_moneda, fecha, limit, offset)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ServiceRateRead)
def create_rate(payload: ServiceRateCreate, hotel_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn: return service.create_rate(conn, hotel_id, payload)
    except ServiceError as exc: _raise(exc)
