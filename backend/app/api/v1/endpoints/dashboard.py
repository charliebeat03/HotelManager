from fastapi import APIRouter, HTTPException, Query

from ....db import pool

router = APIRouter(prefix="/dashboard", tags=["Panel de control"])


@router.get("/summary")
def dashboard_summary(id_hotel: int | None = Query(default=None, gt=0)):
    hotel_filter = " AND id_hotel = %s" if id_hotel is not None else ""
    args = (id_hotel,) if id_hotel is not None else ()
    with pool.connection() as conn:
        if id_hotel is not None and conn.execute(
            "SELECT 1 FROM hotel WHERE id_hotel = %s", (id_hotel,)
        ).fetchone() is None:
            raise HTTPException(status_code=404, detail="El hotel indicado no existe.")

        hotels = conn.execute(
            "SELECT count(*) AS total FROM hotel WHERE activo = true"
            + (" AND id_hotel = %s" if id_hotel is not None else ""),
            args,
        ).fetchone()["total"]
        rooms = conn.execute(
            "SELECT count(*) AS total, count(*) FILTER (WHERE estado = 'OCUPADA') AS occupied "
            "FROM habitacion WHERE true" + hotel_filter,
            args,
        ).fetchone()
        reservations = conn.execute(
            """
            SELECT count(*) FILTER (WHERE estado = 'PENDIENTE') AS pending,
                   count(*) FILTER (WHERE estado = 'CONFIRMADA') AS confirmed,
                   count(*) FILTER (WHERE estado = 'EN_CURSO') AS in_house
            FROM reserva WHERE true
            """ + hotel_filter,
            args,
        ).fetchone()
        arrivals = conn.execute(
            """
            SELECT count(*) AS total
            FROM reserva_habitacion rh
            JOIN reserva r ON r.id_reserva = rh.id_reserva
            WHERE r.estado = 'CONFIRMADA' AND rh.fecha_entrada = CURRENT_DATE
            """ + (" AND r.id_hotel = %s" if id_hotel is not None else ""),
            args,
        ).fetchone()["total"]
        incidents = conn.execute(
            """
            SELECT count(*) AS total
            FROM incidencia i
            JOIN v_incidencia_hotel v ON v.id_incidencia = i.id_incidencia
            WHERE i.estado IN ('ABIERTA', 'EN_PROCESO')
            """ + (" AND v.id_hotel = %s" if id_hotel is not None else ""),
            args,
        ).fetchone()["total"]
        revenue = conn.execute(
            """
            SELECT m.codigo_iso AS moneda, round(sum(p.monto_aplicado), 2) AS total
            FROM pago p
            JOIN factura f ON f.id_factura = p.id_factura
            JOIN reserva r ON r.id_reserva = f.id_reserva
            JOIN moneda m ON m.id_moneda = r.id_moneda
            WHERE p.estado = 'APLICADO'
              AND date_trunc('month', p.fecha_pago) = date_trunc('month', now())
            """ + (" AND r.id_hotel = %s" if id_hotel is not None else "") + """
            GROUP BY m.codigo_iso ORDER BY m.codigo_iso
            """,
            args,
        ).fetchall()
        recent = conn.execute(
            """
            SELECT r.id_reserva, r.codigo_reserva, r.estado, r.id_hotel, h.nombre AS hotel,
                   min(rh.fecha_entrada) AS proxima_entrada,
                   max(rh.fecha_salida) AS ultima_salida
            FROM reserva r
            JOIN hotel h ON h.id_hotel = r.id_hotel
            LEFT JOIN reserva_habitacion rh ON rh.id_reserva = r.id_reserva
            WHERE true
            """ + (" AND r.id_hotel = %s" if id_hotel is not None else "") + """
            GROUP BY r.id_reserva, h.nombre
            ORDER BY r.fecha_creacion DESC, r.id_reserva DESC
            LIMIT 8
            """,
            args,
        ).fetchall()

    room_total = rooms["total"]
    occupied = rooms["occupied"]
    return {
        "hotels_active": hotels,
        "rooms_total": room_total,
        "rooms_occupied": occupied,
        "occupancy_percent": round(occupied * 100 / room_total, 1) if room_total else 0,
        "reservations_pending": reservations["pending"],
        "reservations_confirmed": reservations["confirmed"],
        "reservations_in_house": reservations["in_house"],
        "arrivals_today": arrivals,
        "open_incidents": incidents,
        "monthly_revenue_by_currency": [dict(row) for row in revenue],
        "recent_reservations": [dict(row) for row in recent],
    }
