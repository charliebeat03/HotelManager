from typing import Any


def _dict(row):
    return dict(row) if row is not None else None


def exists(conn, table: str, column: str, value: int) -> bool:
    return conn.execute(f"SELECT 1 FROM {table} WHERE {column}=%s", (value,)).fetchone() is not None


def exists_city(conn, city_id): return exists(conn, "ciudad", "id_ciudad", city_id)
def exists_hotel_category(conn, category_id): return exists(conn, "categoria_hotel", "id_categoria_hotel", category_id)
def exists_room_type(conn, type_id): return exists(conn, "tipo_habitacion", "id_tipo_habitacion", type_id)
def exists_currency(conn, currency_id): return exists(conn, "moneda", "id_moneda", currency_id)
def exists_hotel(conn, hotel_id): return exists(conn, "hotel", "id_hotel", hotel_id)


def get_hotel(conn, hotel_id):
    return _dict(conn.execute(
        """SELECT id_hotel,nombre,id_ciudad,id_categoria_hotel,direccion,codigo_postal,
                  telefono,email,fecha_apertura,activo FROM hotel WHERE id_hotel=%s""",
        (hotel_id,),
    ).fetchone())


def insert_hotel(conn, data):
    return _dict(conn.execute(
        """INSERT INTO hotel (nombre,id_ciudad,id_categoria_hotel,direccion,codigo_postal,telefono,email,fecha_apertura,activo)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
           RETURNING id_hotel,nombre,id_ciudad,id_categoria_hotel,direccion,codigo_postal,telefono,email,fecha_apertura,activo""",
        (data["nombre"],data["id_ciudad"],data["id_categoria_hotel"],data["direccion"],data.get("codigo_postal"),
         data.get("telefono"),data.get("email"),data.get("fecha_apertura"),data.get("activo",True)),
    ).fetchone())


def update_hotel(conn, hotel_id, changes):
    allowed=("nombre","id_ciudad","id_categoria_hotel","direccion","codigo_postal","telefono","email","fecha_apertura","activo")
    cols=[c for c in allowed if c in changes]
    if not cols: return get_hotel(conn,hotel_id)
    assignments=", ".join(f"{c}=%s" for c in cols)
    return _dict(conn.execute(
        f"UPDATE hotel SET {assignments} WHERE id_hotel=%s RETURNING id_hotel,nombre,id_ciudad,id_categoria_hotel,direccion,codigo_postal,telefono,email,fecha_apertura,activo",
        [*(changes[c] for c in cols),hotel_id],
    ).fetchone())


def list_room_types(conn, q, limit, offset):
    rows=conn.execute(
        """SELECT id_tipo_habitacion,nombre,descripcion,capacidad_maxima FROM tipo_habitacion
           WHERE (%s::text IS NULL OR nombre ILIKE %s OR COALESCE(descripcion,'') ILIKE %s)
           ORDER BY nombre,id_tipo_habitacion LIMIT %s OFFSET %s""",
        (q,f"%{q}%" if q else None,f"%{q}%" if q else None,limit,offset),
    ).fetchall()
    return [dict(r) for r in rows]


def get_room_type(conn, type_id):
    return _dict(conn.execute(
        "SELECT id_tipo_habitacion,nombre,descripcion,capacidad_maxima FROM tipo_habitacion WHERE id_tipo_habitacion=%s",
        (type_id,),
    ).fetchone())


def insert_room_type(conn,data):
    return _dict(conn.execute(
        """INSERT INTO tipo_habitacion (nombre,descripcion,capacidad_maxima) VALUES (%s,%s,%s)
           RETURNING id_tipo_habitacion,nombre,descripcion,capacidad_maxima""",
        (data["nombre"],data.get("descripcion"),data["capacidad_maxima"]),
    ).fetchone())


def update_room_type(conn,type_id,changes):
    cols=[c for c in ("nombre","descripcion","capacidad_maxima") if c in changes]
    if not cols: return get_room_type(conn,type_id)
    assignments=", ".join(f"{c}=%s" for c in cols)
    return _dict(conn.execute(
        f"UPDATE tipo_habitacion SET {assignments} WHERE id_tipo_habitacion=%s RETURNING id_tipo_habitacion,nombre,descripcion,capacidad_maxima",
        [*(changes[c] for c in cols),type_id],
    ).fetchone())


def delete_room_type(conn,type_id):
    return conn.execute("DELETE FROM tipo_habitacion WHERE id_tipo_habitacion=%s RETURNING id_tipo_habitacion",(type_id,)).fetchone() is not None


def get_room(conn, hotel_id, room_id):
    return _dict(conn.execute(
        """SELECT hab.id_habitacion,hab.id_hotel,hab.numero,hab.piso,hab.estado,
                  hab.id_tipo_habitacion,t.nombre AS tipo,t.capacidad_maxima
           FROM habitacion hab JOIN tipo_habitacion t USING (id_tipo_habitacion)
           WHERE hab.id_hotel=%s AND hab.id_habitacion=%s""",
        (hotel_id,room_id),
    ).fetchone())


def insert_room(conn,hotel_id,data):
    row=conn.execute(
        """INSERT INTO habitacion (id_hotel,id_tipo_habitacion,numero,piso,estado)
           VALUES (%s,%s,%s,%s,%s) RETURNING id_habitacion""",
        (hotel_id,data["id_tipo_habitacion"],data["numero"],data.get("piso"),data.get("estado","DISPONIBLE")),
    ).fetchone()
    return get_room(conn,hotel_id,row["id_habitacion"])


def update_room(conn,hotel_id,room_id,changes):
    cols=[c for c in ("id_tipo_habitacion","numero","piso","estado") if c in changes]
    if not cols: return get_room(conn,hotel_id,room_id)
    assignments=", ".join(f"{c}=%s" for c in cols)
    row=conn.execute(
        f"UPDATE habitacion SET {assignments} WHERE id_hotel=%s AND id_habitacion=%s RETURNING id_habitacion",
        [*(changes[c] for c in cols),hotel_id,room_id],
    ).fetchone()
    return get_room(conn,hotel_id,room_id) if row else None


def list_hotel_currencies(conn,hotel_id,limit,offset):
    rows=conn.execute(
        """SELECT hm.id_hotel,m.id_moneda,m.codigo_iso,m.nombre,m.simbolo,m.decimales,
                  hm.es_principal,hm.fecha_habilitacion
           FROM hotel_moneda hm JOIN moneda m USING (id_moneda)
           WHERE hm.id_hotel=%s ORDER BY hm.es_principal DESC,m.codigo_iso,m.id_moneda
           LIMIT %s OFFSET %s""",
        (hotel_id,limit,offset),
    ).fetchall()
    return [dict(r) for r in rows]


def get_hotel_currency(conn,hotel_id,currency_id):
    return _dict(conn.execute(
        """SELECT hm.id_hotel,m.id_moneda,m.codigo_iso,m.nombre,m.simbolo,m.decimales,
                  hm.es_principal,hm.fecha_habilitacion
           FROM hotel_moneda hm JOIN moneda m USING (id_moneda)
           WHERE hm.id_hotel=%s AND hm.id_moneda=%s""",
        (hotel_id,currency_id),
    ).fetchone())


def enable_hotel_currency(conn,hotel_id,data):
    conn.execute(
        """INSERT INTO hotel_moneda (id_hotel,id_moneda,es_principal)
           VALUES (%s,%s,%s)
           ON CONFLICT (id_hotel,id_moneda) DO UPDATE SET es_principal=EXCLUDED.es_principal""",
        (hotel_id,data["id_moneda"],data.get("es_principal",False)),
    )
    return get_hotel_currency(conn,hotel_id,data["id_moneda"])


def set_primary_currency(conn,hotel_id,currency_id,is_primary):
    if is_primary:
        conn.execute("UPDATE hotel_moneda SET es_principal=false WHERE id_hotel=%s",(hotel_id,))
    row=conn.execute(
        "UPDATE hotel_moneda SET es_principal=%s WHERE id_hotel=%s AND id_moneda=%s RETURNING id_moneda",
        (is_primary,hotel_id,currency_id),
    ).fetchone()
    return get_hotel_currency(conn,hotel_id,currency_id) if row else None


def delete_hotel_currency(conn,hotel_id,currency_id):
    return conn.execute(
        "DELETE FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s RETURNING id_moneda",
        (hotel_id,currency_id),
    ).fetchone() is not None


def update_room_rate(conn,hotel_id,rate_id,changes):
    cols=[c for c in ("precio_noche","fecha_inicio","fecha_fin") if c in changes]
    if not cols:
        return conn.execute(
            """SELECT id_tarifa_habitacion,id_hotel,id_tipo_habitacion,id_moneda,
                      precio_noche,fecha_inicio,fecha_fin FROM tarifa_habitacion
               WHERE id_hotel=%s AND id_tarifa_habitacion=%s""",(hotel_id,rate_id)
        ).fetchone()
    assignments=", ".join(f"{c}=%s" for c in cols)
    return conn.execute(
        f"""UPDATE tarifa_habitacion SET {assignments}
            WHERE id_hotel=%s AND id_tarifa_habitacion=%s
            RETURNING id_tarifa_habitacion,id_hotel,id_tipo_habitacion,id_moneda,precio_noche,fecha_inicio,fecha_fin""",
        [*(changes[c] for c in cols),hotel_id,rate_id],
    ).fetchone()


def list_cities(conn,q,limit,offset):
    pattern=f"%{q}%" if q else None
    rows=conn.execute(
        """SELECT c.id_ciudad,c.nombre,p.nombre AS pais
           FROM ciudad c JOIN pais p USING (id_pais)
           WHERE (%s::text IS NULL OR c.nombre ILIKE %s OR p.nombre ILIKE %s)
           ORDER BY p.nombre,c.nombre,c.id_ciudad LIMIT %s OFFSET %s""",
        (q,pattern,pattern,limit,offset),
    ).fetchall()
    return [dict(r) for r in rows]


def list_hotel_categories(conn):
    rows=conn.execute(
        "SELECT id_categoria_hotel,nombre,estrellas FROM categoria_hotel ORDER BY estrellas,nombre,id_categoria_hotel"
    ).fetchall()
    return [dict(r) for r in rows]


def list_currencies(conn,q,limit,offset):
    pattern=f"%{q}%" if q else None
    rows=conn.execute(
        """SELECT id_moneda,codigo_iso,nombre,simbolo,decimales FROM moneda
           WHERE (%s::text IS NULL OR codigo_iso ILIKE %s OR nombre ILIKE %s)
           ORDER BY codigo_iso,id_moneda LIMIT %s OFFSET %s""",
        (q,pattern,pattern,limit,offset),
    ).fetchall()
    return [dict(r) for r in rows]
