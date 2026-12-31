from typing import Any


def _dict(row):
    return dict(row) if row is not None else None


def exists(conn, table: str, column: str, value: int) -> bool:
    # Identifiers are module constants, never request input.
    return conn.execute(f"SELECT 1 FROM {table} WHERE {column}=%s", (value,)).fetchone() is not None


def exists_hotel(conn, hotel_id): return exists(conn, "hotel", "id_hotel", hotel_id)
def exists_category(conn, category_id): return exists(conn, "categoria_servicio", "id_categoria_servicio", category_id)
def exists_service(conn, service_id): return exists(conn, "servicio", "id_servicio", service_id)
def exists_currency(conn, currency_id): return exists(conn, "moneda", "id_moneda", currency_id)


def list_categories(conn, q, limit, offset):
    rows = conn.execute(
        """SELECT id_categoria_servicio, nombre, descripcion FROM categoria_servicio
           WHERE (%s::text IS NULL OR nombre ILIKE %s OR COALESCE(descripcion,'') ILIKE %s)
           ORDER BY nombre, id_categoria_servicio LIMIT %s OFFSET %s""",
        (q, f"%{q}%" if q else None, f"%{q}%" if q else None, limit, offset),
    ).fetchall()
    return [dict(row) for row in rows]


def get_category(conn, category_id):
    return _dict(conn.execute(
        "SELECT id_categoria_servicio, nombre, descripcion FROM categoria_servicio WHERE id_categoria_servicio=%s",
        (category_id,),
    ).fetchone())


def insert_category(conn, data):
    return _dict(conn.execute(
        """INSERT INTO categoria_servicio (nombre, descripcion) VALUES (%s,%s)
           RETURNING id_categoria_servicio, nombre, descripcion""",
        (data["nombre"], data.get("descripcion")),
    ).fetchone())


def update_category(conn, category_id, changes):
    allowed = ("nombre", "descripcion")
    cols = [c for c in allowed if c in changes]
    if not cols: return get_category(conn, category_id)
    assignments = ", ".join(f"{c}=%s" for c in cols)
    return _dict(conn.execute(
        f"UPDATE categoria_servicio SET {assignments} WHERE id_categoria_servicio=%s RETURNING id_categoria_servicio,nombre,descripcion",
        [*(changes[c] for c in cols), category_id],
    ).fetchone())


def delete_category(conn, category_id):
    return conn.execute(
        "DELETE FROM categoria_servicio WHERE id_categoria_servicio=%s RETURNING id_categoria_servicio",
        (category_id,),
    ).fetchone() is not None


def list_services(conn, category_id, q, limit, offset):
    rows = conn.execute(
        """SELECT s.id_servicio, s.id_categoria_servicio, c.nombre AS categoria, s.nombre, s.descripcion
           FROM servicio s JOIN categoria_servicio c USING (id_categoria_servicio)
           WHERE (%s::integer IS NULL OR s.id_categoria_servicio=%s)
             AND (%s::text IS NULL OR s.nombre ILIKE %s OR COALESCE(s.descripcion,'') ILIKE %s)
           ORDER BY s.nombre, s.id_servicio LIMIT %s OFFSET %s""",
        (category_id, category_id, q, f"%{q}%" if q else None, f"%{q}%" if q else None, limit, offset),
    ).fetchall()
    return [dict(row) for row in rows]


def get_service(conn, service_id):
    return _dict(conn.execute(
        """SELECT s.id_servicio, s.id_categoria_servicio, c.nombre AS categoria, s.nombre, s.descripcion
           FROM servicio s JOIN categoria_servicio c USING (id_categoria_servicio)
           WHERE s.id_servicio=%s""",
        (service_id,),
    ).fetchone())


def insert_service(conn, data):
    row = conn.execute(
        "INSERT INTO servicio (id_categoria_servicio,nombre,descripcion) VALUES (%s,%s,%s) RETURNING id_servicio",
        (data["id_categoria_servicio"], data["nombre"], data.get("descripcion")),
    ).fetchone()
    return get_service(conn, row["id_servicio"])


def update_service(conn, service_id, changes):
    allowed = ("id_categoria_servicio", "nombre", "descripcion")
    cols = [c for c in allowed if c in changes]
    if not cols: return get_service(conn, service_id)
    assignments = ", ".join(f"{c}=%s" for c in cols)
    row = conn.execute(
        f"UPDATE servicio SET {assignments} WHERE id_servicio=%s RETURNING id_servicio",
        [*(changes[c] for c in cols), service_id],
    ).fetchone()
    return get_service(conn, service_id) if row else None


def delete_service(conn, service_id):
    return conn.execute("DELETE FROM servicio WHERE id_servicio=%s RETURNING id_servicio", (service_id,)).fetchone() is not None


def list_hotel_services(conn, hotel_id, active, limit, offset):
    rows = conn.execute(
        """SELECT hs.id_hotel, hs.id_servicio, s.nombre AS servicio, hs.id_instalacion,
                  i.nombre AS instalacion, hs.activo
           FROM hotel_servicio hs JOIN servicio s USING (id_servicio)
           LEFT JOIN instalacion i ON i.id_instalacion=hs.id_instalacion AND i.id_hotel=hs.id_hotel
           WHERE hs.id_hotel=%s AND (%s::boolean IS NULL OR hs.activo=%s)
           ORDER BY s.nombre, hs.id_servicio LIMIT %s OFFSET %s""",
        (hotel_id, active, active, limit, offset),
    ).fetchall()
    return [dict(row) for row in rows]


def get_hotel_service(conn, hotel_id, service_id):
    return _dict(conn.execute(
        """SELECT hs.id_hotel, hs.id_servicio, s.nombre AS servicio, hs.id_instalacion,
                  i.nombre AS instalacion, hs.activo
           FROM hotel_servicio hs JOIN servicio s USING (id_servicio)
           LEFT JOIN instalacion i ON i.id_instalacion=hs.id_instalacion AND i.id_hotel=hs.id_hotel
           WHERE hs.id_hotel=%s AND hs.id_servicio=%s""",
        (hotel_id, service_id),
    ).fetchone())


def exists_facility_for_hotel(conn, facility_id, hotel_id):
    return conn.execute(
        "SELECT 1 FROM instalacion WHERE id_instalacion=%s AND id_hotel=%s",
        (facility_id, hotel_id),
    ).fetchone() is not None


def upsert_hotel_service(conn, hotel_id, data):
    conn.execute(
        """INSERT INTO hotel_servicio (id_hotel,id_servicio,id_instalacion,activo)
           VALUES (%s,%s,%s,%s)
           ON CONFLICT (id_hotel,id_servicio) DO UPDATE
           SET id_instalacion=EXCLUDED.id_instalacion, activo=EXCLUDED.activo""",
        (hotel_id, data["id_servicio"], data.get("id_instalacion"), data.get("activo", True)),
    )
    return get_hotel_service(conn, hotel_id, data["id_servicio"])


def update_hotel_service(conn, hotel_id, service_id, changes):
    allowed = ("id_instalacion", "activo")
    cols = [c for c in allowed if c in changes]
    if not cols: return get_hotel_service(conn, hotel_id, service_id)
    assignments = ", ".join(f"{c}=%s" for c in cols)
    row = conn.execute(
        f"UPDATE hotel_servicio SET {assignments} WHERE id_hotel=%s AND id_servicio=%s RETURNING id_servicio",
        [*(changes[c] for c in cols), hotel_id, service_id],
    ).fetchone()
    return get_hotel_service(conn, hotel_id, service_id) if row else None


def delete_hotel_service(conn, hotel_id, service_id):
    return conn.execute(
        "DELETE FROM hotel_servicio WHERE id_hotel=%s AND id_servicio=%s RETURNING id_servicio",
        (hotel_id, service_id),
    ).fetchone() is not None


def list_rates(conn, hotel_id, service_id, currency_id, valid_on, limit, offset):
    rows = conn.execute(
        """SELECT t.id_tarifa_servicio,t.id_hotel,t.id_servicio,s.nombre AS servicio,
                  t.id_moneda,m.codigo_iso,m.nombre AS moneda,t.unidad_cobro,t.precio,t.fecha_inicio,t.fecha_fin
           FROM tarifa_servicio t JOIN servicio s USING (id_servicio) JOIN moneda m USING (id_moneda)
           WHERE t.id_hotel=%s AND (%s::integer IS NULL OR t.id_servicio=%s)
             AND (%s::integer IS NULL OR t.id_moneda=%s)
             AND (%s::date IS NULL OR (t.fecha_inicio<=%s AND (t.fecha_fin IS NULL OR t.fecha_fin>=%s)))
           ORDER BY s.nombre,m.codigo_iso,t.fecha_inicio DESC,t.id_tarifa_servicio DESC
           LIMIT %s OFFSET %s""",
        (hotel_id, service_id, service_id, currency_id, currency_id, valid_on, valid_on, valid_on, limit, offset),
    ).fetchall()
    return [dict(row) for row in rows]


def insert_rate(conn, hotel_id, data):
    row = conn.execute(
        """INSERT INTO tarifa_servicio (id_hotel,id_servicio,id_moneda,unidad_cobro,precio,fecha_inicio,fecha_fin)
           VALUES (%s,%s,%s,%s,%s,%s,%s)
           RETURNING id_tarifa_servicio""",
        (hotel_id, data["id_servicio"], data["id_moneda"], data["unidad_cobro"], data["precio"], data["fecha_inicio"], data.get("fecha_fin")),
    ).fetchone()
    return conn.execute(
        """SELECT t.id_tarifa_servicio,t.id_hotel,t.id_servicio,s.nombre AS servicio,
                  t.id_moneda,m.codigo_iso,m.nombre AS moneda,t.unidad_cobro,t.precio,t.fecha_inicio,t.fecha_fin
           FROM tarifa_servicio t JOIN servicio s USING (id_servicio) JOIN moneda m USING (id_moneda)
           WHERE t.id_tarifa_servicio=%s""",
        (row["id_tarifa_servicio"],),
    ).fetchone()


_REQUEST_SELECT = """SELECT x.id_solicitud_servicio,x.id_reserva,r.id_hotel,r.codigo_reserva,
    x.id_servicio,s.nombre AS servicio,x.id_habitacion,hab.numero AS habitacion,
    x.id_empleado,(p.nombres || ' ' || p.apellidos) AS empleado,x.fecha_solicitud,
    x.cantidad,x.unidad_cobro,x.precio_unitario_acordado,x.estado,x.observaciones
    FROM solicitud_servicio x JOIN reserva r USING (id_reserva)
    JOIN servicio s USING (id_servicio)
    LEFT JOIN habitacion hab ON hab.id_habitacion=x.id_habitacion
    LEFT JOIN empleado e ON e.id_empleado=x.id_empleado
    LEFT JOIN persona p ON p.id_persona=e.id_persona"""


def list_requests(conn, hotel_id, reservation_id, state, limit, offset):
    filters, params = [], []
    if hotel_id is not None:
        filters.append("r.id_hotel=%s"); params.append(hotel_id)
    if reservation_id is not None:
        filters.append("x.id_reserva=%s"); params.append(reservation_id)
    if state is not None:
        filters.append("x.estado=%s"); params.append(state)
    where = " WHERE " + " AND ".join(filters) if filters else ""
    rows = conn.execute(
        _REQUEST_SELECT + where + " ORDER BY x.fecha_solicitud DESC,x.id_solicitud_servicio DESC LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_request(conn, request_id):
    return _dict(conn.execute(
        _REQUEST_SELECT + " WHERE x.id_solicitud_servicio=%s",
        (request_id,),
    ).fetchone())


def get_reservation_context(conn, reservation_id):
    return _dict(conn.execute(
        "SELECT id_reserva,id_hotel,id_moneda,estado FROM reserva WHERE id_reserva=%s FOR UPDATE",
        (reservation_id,),
    ).fetchone())


def get_active_rate(conn, hotel_id, service_id, currency_id, on_date):
    return _dict(conn.execute(
        """SELECT unidad_cobro,precio FROM tarifa_servicio
           WHERE id_hotel=%s AND id_servicio=%s AND id_moneda=%s
             AND fecha_inicio<=%s AND (fecha_fin IS NULL OR fecha_fin>=%s)
           ORDER BY fecha_inicio DESC,id_tarifa_servicio DESC LIMIT 1""",
        (hotel_id, service_id, currency_id, on_date, on_date),
    ).fetchone())


def insert_request(conn, data):
    row = conn.execute(
        """INSERT INTO solicitud_servicio
           (id_reserva,id_servicio,id_habitacion,id_empleado,cantidad,unidad_cobro,precio_unitario_acordado,observaciones)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
           RETURNING id_solicitud_servicio""",
        (data["id_reserva"],data["id_servicio"],data.get("id_habitacion"),data.get("id_empleado"),
         data["cantidad"],data["unidad_cobro"],data["precio_unitario_acordado"],data.get("observaciones")),
    ).fetchone()
    return get_request(conn, row["id_solicitud_servicio"])


def update_request(conn, request_id, changes):
    allowed = ("id_habitacion", "id_empleado", "cantidad", "estado", "observaciones")
    cols = [c for c in allowed if c in changes]
    if not cols: return get_request(conn, request_id)
    assignments = ", ".join(f"{c}=%s" for c in cols)
    row = conn.execute(
        f"UPDATE solicitud_servicio SET {assignments} WHERE id_solicitud_servicio=%s RETURNING id_solicitud_servicio",
        [*(changes[c] for c in cols), request_id],
    ).fetchone()
    return get_request(conn, request_id) if row else None
