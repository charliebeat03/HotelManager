from fastapi import APIRouter, HTTPException, Query
from ....db import pool

router = APIRouter()


def _ensure_hotel_exists(conn, hotel_id: int) -> None:
    row = conn.execute(
        "SELECT 1 FROM hotel WHERE id_hotel=%s",
        (hotel_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Hotel no encontrado")


@router.get("")
def list_hotels(active: bool | None = Query(default=None), limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    sql = """SELECT h.id_hotel, h.nombre, h.direccion, h.telefono, h.email, h.activo,
                     c.nombre AS ciudad, p.nombre AS pais, ch.nombre AS categoria, ch.estrellas
              FROM hotel h JOIN ciudad c ON c.id_ciudad=h.id_ciudad
              JOIN pais p ON p.id_pais=c.id_pais
              JOIN categoria_hotel ch ON ch.id_categoria_hotel=h.id_categoria_hotel
              WHERE (%s IS NULL OR h.activo=%s)
              ORDER BY h.nombre LIMIT %s OFFSET %s"""
    with pool.connection() as conn:
        rows = conn.execute(sql, (active, active, limit, offset)).fetchall()
    return [dict(row) for row in rows]


@router.get("/{hotel_id}")
def get_hotel(hotel_id: int):
    sql = """SELECT h.id_hotel, h.nombre, h.direccion, h.codigo_postal, h.telefono, h.email,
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
def list_hotel_rooms(hotel_id: int, state: str | None = None):
    sql = """SELECT hab.id_habitacion, hab.numero, hab.piso, hab.estado,
                     th.id_tipo_habitacion, th.nombre AS tipo, th.capacidad_maxima
              FROM habitacion hab JOIN tipo_habitacion th ON th.id_tipo_habitacion=hab.id_tipo_habitacion
              WHERE hab.id_hotel=%s AND (%s IS NULL OR hab.estado=%s)
              ORDER BY hab.numero"""
    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, (hotel_id, state, state)).fetchall()
    return [dict(row) for row in rows]


@router.get("/{hotel_id}/currencies")
def list_hotel_currencies(hotel_id: int):
    sql = """SELECT m.id_moneda, m.codigo_iso, m.nombre, m.simbolo, m.decimales,
                     hm.es_principal, hm.fecha_habilitacion
              FROM hotel_moneda hm JOIN moneda m ON m.id_moneda=hm.id_moneda
              WHERE hm.id_hotel=%s ORDER BY hm.es_principal DESC, m.codigo_iso"""
    with pool.connection() as conn:
        _ensure_hotel_exists(conn, hotel_id)
        rows = conn.execute(sql, (hotel_id,)).fetchall()
    return [dict(row) for row in rows]
