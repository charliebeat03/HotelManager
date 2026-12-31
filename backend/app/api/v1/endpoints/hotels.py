from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException, Path, Query

from ....db import pool

router = APIRouter()

RoomState = Literal[
    "DISPONIBLE",
    "OCUPADA",
    "LIMPIEZA",
    "MANTENIMIENTO",
    "FUERA_DE_SERVICIO",
]


def _ensure_hotel_exists(conn, hotel_id: int) -> None:
    row = conn.execute(
        "SELECT 1 FROM hotel WHERE id_hotel=%s",
        (hotel_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Hotel no encontrado")


@router.get("")
def list_hotels(
    active: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    filters = []
    params = []
    if active is not None:
        filters.append("h.activo=%s")
        params.append(active)
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    sql = f"""SELECT h.id_hotel, h.nombre, h.direccion, h.telefono, h.email, h.activo,
                     c.nombre AS ciudad, p.nombre AS pais, ch.nombre AS categoria, ch.estrellas
              FROM hotel h JOIN ciudad c ON c.id_ciudad=h.id_ciudad
              JOIN pais p ON p.id_pais=c.id_pais
              JOIN categoria_hotel ch ON ch.id_categoria_hotel=h.id_categoria_hotel
              {where_sql}
              ORDER BY h.nombre, h.id_hotel LIMIT %s OFFSET %s"""
    params.extend((limit, offset))
    with pool.connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@router.get("/{hotel_id}")
def get_hotel(hotel_id: int):
    sql = """SELECT h.id_hotel, h.nombre, h.id_ciudad, h.id_categoria_hotel, h.direccion, h.codigo_postal, h.telefono, h.email,
                     h.fecha_apertura, h.activo, c.nombre AS ciudad, p.nombre AS pais,
                     ch.nombre AS categoria, ch.estrellas
              FROM hotel h JOIN ciudad c ON c.id_ciudad=h.id_ciudad
              JOIN pais p ON p.id_pais=c.id_pais
              JOIN categoria_hotel ch ON ch.id_categoria_hotel=h.id_categoria_hotel
              WHERE h.id_hotel=%s"""
    with pool.connection() as conn:
        row = conn.execute(sql, (hotel_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Hotel no encontrado")
    return dict(row)


@router.get("/{hotel_id}/rooms")
def list_hotel_rooms(
    hotel_id: int,
    state: RoomState | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    filters = ["hab.id_hotel=%s"]
    params = [hotel_id]
    if state is not None:
        filters.append("hab.estado=%s")
        params.append(state)
    where_sql = " AND ".join(filters)
    sql = f"""SELECT hab.id_habitacion, hab.numero, hab.piso, hab.estado,
                     th.id_tipo_habitacion, th.nombre AS tipo, th.capacidad_maxima
              FROM habitacion hab JOIN tipo_habitacion th ON th.id_tipo_habitacion=hab.id_tipo_habitacion
              WHERE {where_sql}
              ORDER BY hab.numero, hab.id_habitacion LIMIT %s OFFSET %s"""
    params.extend((limit, offset))
    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@router.get("/{hotel_id}/currencies")
def list_hotel_currencies(
    hotel_id: int,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    sql = """SELECT m.id_moneda, m.codigo_iso, m.nombre, m.simbolo, m.decimales,
                     hm.es_principal, hm.fecha_habilitacion
              FROM hotel_moneda hm JOIN moneda m ON m.id_moneda=hm.id_moneda
              WHERE hm.id_hotel=%s
              ORDER BY hm.es_principal DESC, m.codigo_iso, m.id_moneda
              LIMIT %s OFFSET %s"""
    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, (hotel_id, limit, offset)).fetchall()
    return [dict(row) for row in rows]


@router.get("/{hotel_id}/availability")
def list_available_rooms(
    hotel_id: int = Path(gt=0),
    fecha_entrada: date = Query(...),
    fecha_salida: date = Query(...),
    huespedes: int = Query(default=1, ge=1, le=100),
):
    if fecha_salida <= fecha_entrada:
        raise HTTPException(status_code=422, detail="fecha_salida debe ser posterior a fecha_entrada")
    sql = """SELECT hab.id_habitacion,hab.numero,hab.piso,hab.estado,
                    tih.id_tipo_habitacion,tih.nombre AS tipo,tih.capacidad_maxima
             FROM habitacion hab
             JOIN tipo_habitacion tih ON tih.id_tipo_habitacion=hab.id_tipo_habitacion
             WHERE hab.id_hotel=%s AND hab.estado='DISPONIBLE'
               AND tih.capacidad_maxima >= %s
               AND NOT EXISTS (
                   SELECT 1 FROM reserva_habitacion rh
                   WHERE rh.id_habitacion=hab.id_habitacion
                     AND rh.estado_asignacion='ACTIVA'
                     AND daterange(rh.fecha_entrada,rh.fecha_salida,'[)')
                         && daterange(%s,%s,'[)')
               )
             ORDER BY tih.nombre,hab.numero,hab.id_habitacion"""
    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, (hotel_id,huespedes,fecha_entrada,fecha_salida)).fetchall()
    return [dict(row) for row in rows]
