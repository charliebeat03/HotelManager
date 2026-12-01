from fastapi import APIRouter, HTTPException, Query
from ....db import pool

router = APIRouter()


@router.get("")
def list_reservations(hotel_id: int | None = None, status: str | None = None, limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    sql = """SELECT r.id_reserva, r.codigo_reserva, r.id_hotel, h.nombre AS hotel,
                     r.id_cliente, r.id_moneda, r.fecha_creacion, r.estado, r.observaciones
              FROM reserva r JOIN hotel h ON h.id_hotel=r.id_hotel
              WHERE (%s IS NULL OR r.id_hotel=%s) AND (%s IS NULL OR r.estado=%s)
              ORDER BY r.fecha_creacion DESC LIMIT %s OFFSET %s"""
    with pool.connection() as conn:
        rows = conn.execute(sql, (hotel_id, hotel_id, status, status, limit, offset)).fetchall()
    return [dict(row) for row in rows]


@router.get("/{reservation_id}")
def get_reservation(reservation_id: int):
    header_sql = """SELECT r.id_reserva, r.codigo_reserva, r.id_hotel, h.nombre AS hotel,
                           r.id_cliente, r.id_moneda, r.fecha_creacion, r.estado, r.observaciones
                    FROM reserva r JOIN hotel h ON h.id_hotel=r.id_hotel WHERE r.id_reserva=%s"""
    with pool.connection() as conn:
        header = conn.execute(header_sql, (reservation_id,)).fetchone()
        if header is None:
            raise HTTPException(status_code=404, detail="Reserva no encontrada")
        rooms = conn.execute("""SELECT rh.id_reserva_habitacion, rh.id_habitacion, hab.numero,
                                      rh.fecha_entrada, rh.fecha_salida, rh.precio_noche_acordado,
                                      rh.estado_asignacion
                               FROM reserva_habitacion rh JOIN habitacion hab ON hab.id_habitacion=rh.id_habitacion
                               WHERE rh.id_reserva=%s ORDER BY rh.fecha_entrada""", (reservation_id,)).fetchall()
        guests = conn.execute("""SELECT p.id_persona, p.nombres, p.apellidos, rh.es_titular
                                FROM reserva_huesped rh JOIN persona p ON p.id_persona=rh.id_persona
                                WHERE rh.id_reserva=%s ORDER BY rh.es_titular DESC, p.apellidos""", (reservation_id,)).fetchall()
    result = dict(header)
    result["rooms"] = [dict(row) for row in rooms]
    result["guests"] = [dict(row) for row in guests]
    return result
