from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, model_validator
from psycopg import IntegrityError

from ....db import pool

router = APIRouter()


class RoomRateCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id_tipo_habitacion: int = Field(gt=0)
    id_moneda: int = Field(gt=0)
    precio_noche: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    fecha_inicio: date
    fecha_fin: date | None = None

    @model_validator(mode="after")
    def validate_validity(self):
        if self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")
        return self


def _ensure_hotel_exists(conn, hotel_id: int) -> None:
    row = conn.execute("SELECT 1 FROM hotel WHERE id_hotel=%s", (hotel_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Hotel no encontrado")


@router.get("/{hotel_id}/room-rates")
def list_room_rates(
    hotel_id: int,
    id_tipo_habitacion: int | None = Query(default=None, gt=0),
    id_moneda: int | None = Query(default=None, gt=0),
    fecha: date | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    filters = ["tr.id_hotel=%s"]
    params: list[object] = [hotel_id]
    if id_tipo_habitacion is not None:
        filters.append("tr.id_tipo_habitacion=%s")
        params.append(id_tipo_habitacion)
    if id_moneda is not None:
        filters.append("tr.id_moneda=%s")
        params.append(id_moneda)
    if fecha is not None:
        filters.append("tr.fecha_inicio <= %s AND (tr.fecha_fin IS NULL OR tr.fecha_fin >= %s)")
        params.extend((fecha, fecha))

    sql = f"""SELECT tr.id_tarifa_habitacion, tr.id_hotel, tr.id_tipo_habitacion,
                     th.nombre AS tipo_habitacion, tr.id_moneda, m.codigo_iso,
                     m.nombre AS moneda, tr.precio_noche, tr.fecha_inicio, tr.fecha_fin
              FROM tarifa_habitacion tr
              JOIN tipo_habitacion th ON th.id_tipo_habitacion=tr.id_tipo_habitacion
              JOIN moneda m ON m.id_moneda=tr.id_moneda
              WHERE {' AND '.join(filters)}
              ORDER BY th.nombre, m.codigo_iso, tr.fecha_inicio DESC, tr.id_tarifa_habitacion DESC
              LIMIT %s OFFSET %s"""
    params.extend((limit, offset))

    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@router.post("/{hotel_id}/room-rates", status_code=status.HTTP_201_CREATED)
def create_room_rate(hotel_id: int, payload: RoomRateCreate):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                _ensure_hotel_exists(conn, hotel_id)

                room_type = conn.execute(
                    "SELECT 1 FROM tipo_habitacion WHERE id_tipo_habitacion=%s",
                    (payload.id_tipo_habitacion,),
                ).fetchone()
                if room_type is None:
                    raise HTTPException(status_code=422, detail="Tipo de habitación inexistente")

                enabled_currency = conn.execute(
                    "SELECT 1 FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s",
                    (hotel_id, payload.id_moneda),
                ).fetchone()
                if enabled_currency is None:
                    raise HTTPException(status_code=422, detail="La moneda no está habilitada para este hotel")

                row = conn.execute(
                    """INSERT INTO tarifa_habitacion
                       (id_hotel, id_tipo_habitacion, id_moneda, precio_noche, fecha_inicio, fecha_fin)
                       VALUES (%s, %s, %s, %s, %s, %s)
                       RETURNING id_tarifa_habitacion, id_hotel, id_tipo_habitacion,
                                 id_moneda, precio_noche, fecha_inicio, fecha_fin""",
                    (
                        hotel_id,
                        payload.id_tipo_habitacion,
                        payload.id_moneda,
                        payload.precio_noche,
                        payload.fecha_inicio,
                        payload.fecha_fin,
                    ),
                ).fetchone()
        return dict(row)
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail="La tarifa entra en conflicto con una restricción de integridad o con otra vigencia existente",
        ) from exc
