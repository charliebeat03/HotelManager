from typing import Any


def _one(row):
    return dict(row) if row is not None else None


def _exists(conn, table: str, id_column: str, value: int) -> bool:
    # table/id_column son constantes internas, nunca datos del usuario.
    row = conn.execute(f"SELECT 1 FROM {table} WHERE {id_column} = %s", (value,)).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Existencia de referencias
# ---------------------------------------------------------------------------


def exists_hotel(conn, hotel_id: int) -> bool:
    return _exists(conn, "hotel", "id_hotel", hotel_id)


def exists_room(conn, room_id: int) -> bool:
    return _exists(conn, "habitacion", "id_habitacion", room_id)


def exists_employee(conn, employee_id: int) -> bool:
    return _exists(conn, "empleado", "id_empleado", employee_id)


def exists_facility_type(conn, facility_type_id: int) -> bool:
    return _exists(conn, "tipo_instalacion", "id_tipo_instalacion", facility_type_id)


def exists_facility(conn, facility_id: int) -> bool:
    return _exists(conn, "instalacion", "id_instalacion", facility_id)


def exists_equipment_type(conn, equipment_type_id: int) -> bool:
    return _exists(conn, "tipo_equipamiento", "id_tipo_equipamiento", equipment_type_id)


def exists_equipment(conn, equipment_id: int) -> bool:
    return _exists(conn, "equipamiento", "id_equipamiento", equipment_id)


def exists_incident(conn, incident_id: int) -> bool:
    return _exists(conn, "incidencia", "id_incidencia", incident_id)


def exists_intervention(conn, intervention_id: int) -> bool:
    return _exists(conn, "intervencion_mantenimiento", "id_intervencion", intervention_id)


def employee_hotel(conn, employee_id: int) -> int | None:
    row = conn.execute(
        "SELECT id_hotel FROM empleado WHERE id_empleado = %s", (employee_id,)
    ).fetchone()
    return row["id_hotel"] if row is not None else None


def affected_hotel(
    conn,
    id_habitacion: int | None,
    id_instalacion: int | None,
    id_equipamiento: int | None,
) -> int | None:
    row = conn.execute(
        """SELECT COALESCE(
               (SELECT id_hotel FROM habitacion WHERE id_habitacion = %s),
               (SELECT id_hotel FROM instalacion WHERE id_instalacion = %s),
               (SELECT COALESCE(h.id_hotel, i.id_hotel)
                  FROM equipamiento e
                  LEFT JOIN habitacion h ON h.id_habitacion = e.id_habitacion
                  LEFT JOIN instalacion i ON i.id_instalacion = e.id_instalacion
                 WHERE e.id_equipamiento = %s)
           ) AS id_hotel""",
        (id_habitacion, id_instalacion, id_equipamiento),
    ).fetchone()
    return row["id_hotel"] if row is not None else None


# ---------------------------------------------------------------------------
# Tipos de instalación
# ---------------------------------------------------------------------------

_FACILITY_TYPE_COLUMNS = "id_tipo_instalacion, nombre"


def list_facility_types(conn, q: str | None, limit: int, offset: int) -> list[dict[str, Any]]:
    params: list[Any] = []
    where_sql = ""
    if q:
        where_sql = "WHERE nombre ILIKE %s"
        params.append(f"%{q}%")
    rows = conn.execute(
        f"SELECT {_FACILITY_TYPE_COLUMNS} FROM tipo_instalacion {where_sql} "
        "ORDER BY nombre, id_tipo_instalacion LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_facility_type(conn, facility_type_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        f"SELECT {_FACILITY_TYPE_COLUMNS} FROM tipo_instalacion WHERE id_tipo_instalacion = %s",
        (facility_type_id,),
    ).fetchone()
    return _one(row)


def insert_facility_type(conn, data: dict[str, Any]) -> dict[str, Any]:
    row = conn.execute(
        "INSERT INTO tipo_instalacion (nombre) VALUES (%s) "
        f"RETURNING {_FACILITY_TYPE_COLUMNS}",
        (data["nombre"],),
    ).fetchone()
    return dict(row)


def update_facility_type(conn, facility_type_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    if "nombre" not in changes:
        return get_facility_type(conn, facility_type_id)
    row = conn.execute(
        "UPDATE tipo_instalacion SET nombre = %s WHERE id_tipo_instalacion = %s "
        f"RETURNING {_FACILITY_TYPE_COLUMNS}",
        (changes["nombre"], facility_type_id),
    ).fetchone()
    return _one(row)


def delete_facility_type(conn, facility_type_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM tipo_instalacion WHERE id_tipo_instalacion = %s RETURNING id_tipo_instalacion",
        (facility_type_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Instalaciones
# ---------------------------------------------------------------------------

_FACILITY_SELECT = """
    SELECT i.id_instalacion, i.id_hotel, h.nombre AS hotel_nombre,
           i.id_tipo_instalacion, ti.nombre AS tipo_instalacion_nombre,
           i.nombre, i.ubicacion, i.capacidad
    FROM instalacion i
    JOIN hotel h ON h.id_hotel = i.id_hotel
    JOIN tipo_instalacion ti ON ti.id_tipo_instalacion = i.id_tipo_instalacion
"""


def list_facilities(
    conn,
    id_hotel: int | None,
    id_tipo_instalacion: int | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_hotel is not None:
        filters.append("i.id_hotel = %s")
        params.append(id_hotel)
    if id_tipo_instalacion is not None:
        filters.append("i.id_tipo_instalacion = %s")
        params.append(id_tipo_instalacion)
    if q:
        filters.append("(i.nombre ILIKE %s OR COALESCE(i.ubicacion, '') ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _FACILITY_SELECT
        + f" {where_sql} ORDER BY i.id_hotel, i.nombre, i.id_instalacion LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_facility(conn, facility_id: int) -> dict[str, Any] | None:
    row = conn.execute(_FACILITY_SELECT + " WHERE i.id_instalacion = %s", (facility_id,)).fetchone()
    return _one(row)


def insert_facility(conn, data: dict[str, Any]) -> dict[str, Any] | None:
    row = conn.execute(
        "INSERT INTO instalacion (id_hotel, id_tipo_instalacion, nombre, ubicacion, capacidad) "
        "VALUES (%s, %s, %s, %s, %s) RETURNING id_instalacion",
        (
            data["id_hotel"],
            data["id_tipo_instalacion"],
            data["nombre"],
            data.get("ubicacion"),
            data.get("capacidad"),
        ),
    ).fetchone()
    return get_facility(conn, row["id_instalacion"])


def update_facility(conn, facility_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = ("id_hotel", "id_tipo_instalacion", "nombre", "ubicacion", "capacidad")
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_facility(conn, facility_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [facility_id]
    row = conn.execute(
        f"UPDATE instalacion SET {assignments} WHERE id_instalacion = %s RETURNING id_instalacion",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_facility(conn, facility_id)


def delete_facility(conn, facility_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM instalacion WHERE id_instalacion = %s RETURNING id_instalacion",
        (facility_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Tipos de equipamiento
# ---------------------------------------------------------------------------

_EQUIPMENT_TYPE_COLUMNS = "id_tipo_equipamiento, nombre"


def list_equipment_types(conn, q: str | None, limit: int, offset: int) -> list[dict[str, Any]]:
    params: list[Any] = []
    where_sql = ""
    if q:
        where_sql = "WHERE nombre ILIKE %s"
        params.append(f"%{q}%")
    rows = conn.execute(
        f"SELECT {_EQUIPMENT_TYPE_COLUMNS} FROM tipo_equipamiento {where_sql} "
        "ORDER BY nombre, id_tipo_equipamiento LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_equipment_type(conn, equipment_type_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        f"SELECT {_EQUIPMENT_TYPE_COLUMNS} FROM tipo_equipamiento WHERE id_tipo_equipamiento = %s",
        (equipment_type_id,),
    ).fetchone()
    return _one(row)


def insert_equipment_type(conn, data: dict[str, Any]) -> dict[str, Any]:
    row = conn.execute(
        "INSERT INTO tipo_equipamiento (nombre) VALUES (%s) "
        f"RETURNING {_EQUIPMENT_TYPE_COLUMNS}",
        (data["nombre"],),
    ).fetchone()
    return dict(row)


def update_equipment_type(conn, equipment_type_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    if "nombre" not in changes:
        return get_equipment_type(conn, equipment_type_id)
    row = conn.execute(
        "UPDATE tipo_equipamiento SET nombre = %s WHERE id_tipo_equipamiento = %s "
        f"RETURNING {_EQUIPMENT_TYPE_COLUMNS}",
        (changes["nombre"], equipment_type_id),
    ).fetchone()
    return _one(row)


def delete_equipment_type(conn, equipment_type_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM tipo_equipamiento WHERE id_tipo_equipamiento = %s "
        "RETURNING id_tipo_equipamiento",
        (equipment_type_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Equipamiento
# ---------------------------------------------------------------------------

_EQUIPMENT_SELECT = """
    SELECT e.id_equipamiento, e.id_tipo_equipamiento,
           te.nombre AS tipo_equipamiento_nombre,
           e.id_instalacion, e.id_habitacion,
           COALESCE(ins.id_hotel, hab.id_hotel) AS id_hotel,
           e.nombre, e.marca, e.modelo, e.numero_serie, e.fecha_adquisicion, e.estado
    FROM equipamiento e
    JOIN tipo_equipamiento te ON te.id_tipo_equipamiento = e.id_tipo_equipamiento
    LEFT JOIN instalacion ins ON ins.id_instalacion = e.id_instalacion
    LEFT JOIN habitacion hab ON hab.id_habitacion = e.id_habitacion
"""


def list_equipment(
    conn,
    id_hotel: int | None,
    id_tipo_equipamiento: int | None,
    id_instalacion: int | None,
    id_habitacion: int | None,
    estado: str | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_hotel is not None:
        filters.append("COALESCE(ins.id_hotel, hab.id_hotel) = %s")
        params.append(id_hotel)
    if id_tipo_equipamiento is not None:
        filters.append("e.id_tipo_equipamiento = %s")
        params.append(id_tipo_equipamiento)
    if id_instalacion is not None:
        filters.append("e.id_instalacion = %s")
        params.append(id_instalacion)
    if id_habitacion is not None:
        filters.append("e.id_habitacion = %s")
        params.append(id_habitacion)
    if estado is not None:
        filters.append("e.estado = %s")
        params.append(estado)
    if q:
        filters.append(
            "(e.nombre ILIKE %s OR COALESCE(e.marca, '') ILIKE %s OR "
            "COALESCE(e.modelo, '') ILIKE %s OR COALESCE(e.numero_serie, '') ILIKE %s)"
        )
        pattern = f"%{q}%"
        params.extend([pattern] * 4)
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _EQUIPMENT_SELECT
        + f" {where_sql} ORDER BY e.nombre, e.id_equipamiento LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_equipment(conn, equipment_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        _EQUIPMENT_SELECT + " WHERE e.id_equipamiento = %s", (equipment_id,)
    ).fetchone()
    return _one(row)


def insert_equipment(conn, data: dict[str, Any]) -> dict[str, Any] | None:
    row = conn.execute(
        "INSERT INTO equipamiento (id_tipo_equipamiento, id_instalacion, id_habitacion, "
        "nombre, marca, modelo, numero_serie, fecha_adquisicion, estado) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_equipamiento",
        (
            data["id_tipo_equipamiento"],
            data.get("id_instalacion"),
            data.get("id_habitacion"),
            data["nombre"],
            data.get("marca"),
            data.get("modelo"),
            data.get("numero_serie"),
            data.get("fecha_adquisicion"),
            data.get("estado", "OPERATIVO"),
        ),
    ).fetchone()
    return get_equipment(conn, row["id_equipamiento"])


def update_equipment(conn, equipment_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = (
        "id_tipo_equipamiento",
        "id_instalacion",
        "id_habitacion",
        "nombre",
        "marca",
        "modelo",
        "numero_serie",
        "fecha_adquisicion",
        "estado",
    )
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_equipment(conn, equipment_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [equipment_id]
    row = conn.execute(
        f"UPDATE equipamiento SET {assignments} WHERE id_equipamiento = %s "
        "RETURNING id_equipamiento",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_equipment(conn, equipment_id)


def delete_equipment(conn, equipment_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM equipamiento WHERE id_equipamiento = %s RETURNING id_equipamiento",
        (equipment_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Incidencias
# ---------------------------------------------------------------------------

_INCIDENT_SELECT = """
    SELECT i.id_incidencia, i.id_habitacion, i.id_instalacion, i.id_equipamiento,
           v.id_hotel, i.titulo, i.descripcion, i.prioridad, i.estado,
           i.id_empleado_reporta, i.fecha_reporte, i.fecha_resolucion
    FROM incidencia i
    JOIN v_incidencia_hotel v ON v.id_incidencia = i.id_incidencia
"""


def list_incidents(
    conn,
    estado: str | None,
    prioridad: str | None,
    id_habitacion: int | None,
    id_instalacion: int | None,
    id_equipamiento: int | None,
    id_empleado_reporta: int | None,
    id_hotel: int | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if estado is not None:
        filters.append("i.estado = %s")
        params.append(estado)
    if prioridad is not None:
        filters.append("i.prioridad = %s")
        params.append(prioridad)
    if id_habitacion is not None:
        filters.append("i.id_habitacion = %s")
        params.append(id_habitacion)
    if id_instalacion is not None:
        filters.append("i.id_instalacion = %s")
        params.append(id_instalacion)
    if id_equipamiento is not None:
        filters.append("i.id_equipamiento = %s")
        params.append(id_equipamiento)
    if id_empleado_reporta is not None:
        filters.append("i.id_empleado_reporta = %s")
        params.append(id_empleado_reporta)
    if id_hotel is not None:
        filters.append("v.id_hotel = %s")
        params.append(id_hotel)
    if q:
        filters.append("(i.titulo ILIKE %s OR COALESCE(i.descripcion, '') ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _INCIDENT_SELECT
        + f" {where_sql} ORDER BY i.fecha_reporte DESC, i.id_incidencia DESC LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_incident(conn, incident_id: int) -> dict[str, Any] | None:
    row = conn.execute(_INCIDENT_SELECT + " WHERE i.id_incidencia = %s", (incident_id,)).fetchone()
    return _one(row)


def insert_incident(conn, data: dict[str, Any]) -> dict[str, Any] | None:
    row = conn.execute(
        "INSERT INTO incidencia (id_habitacion, id_instalacion, id_equipamiento, titulo, "
        "descripcion, prioridad, estado, id_empleado_reporta, fecha_reporte, fecha_resolucion) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_incidencia",
        (
            data.get("id_habitacion"),
            data.get("id_instalacion"),
            data.get("id_equipamiento"),
            data["titulo"],
            data.get("descripcion"),
            data.get("prioridad", "MEDIA"),
            data.get("estado", "ABIERTA"),
            data.get("id_empleado_reporta"),
            data.get("fecha_reporte"),
            data.get("fecha_resolucion"),
        ),
    ).fetchone()
    return get_incident(conn, row["id_incidencia"])


def update_incident(conn, incident_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = (
        "id_habitacion",
        "id_instalacion",
        "id_equipamiento",
        "titulo",
        "descripcion",
        "prioridad",
        "estado",
        "id_empleado_reporta",
        "fecha_resolucion",
    )
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_incident(conn, incident_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [incident_id]
    row = conn.execute(
        f"UPDATE incidencia SET {assignments} WHERE id_incidencia = %s RETURNING id_incidencia",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_incident(conn, incident_id)


def delete_incident(conn, incident_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM incidencia WHERE id_incidencia = %s RETURNING id_incidencia",
        (incident_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Intervenciones de mantenimiento
# ---------------------------------------------------------------------------

_INTERVENTION_SELECT = """
    SELECT im.id_intervencion, im.id_incidencia, v.id_hotel, im.descripcion_trabajo,
           im.fecha_inicio, im.fecha_fin, im.resultado
    FROM intervencion_mantenimiento im
    JOIN v_incidencia_hotel v ON v.id_incidencia = im.id_incidencia
"""


def list_interventions(
    conn,
    id_incidencia: int | None,
    id_empleado: int | None,
    id_hotel: int | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_incidencia is not None:
        filters.append("im.id_incidencia = %s")
        params.append(id_incidencia)
    if id_empleado is not None:
        filters.append(
            "EXISTS (SELECT 1 FROM intervencion_empleado ie "
            "WHERE ie.id_intervencion = im.id_intervencion AND ie.id_empleado = %s)"
        )
        params.append(id_empleado)
    if id_hotel is not None:
        filters.append("v.id_hotel = %s")
        params.append(id_hotel)
    if q:
        filters.append(
            "(im.descripcion_trabajo ILIKE %s OR COALESCE(im.resultado, '') ILIKE %s)"
        )
        pattern = f"%{q}%"
        params.extend([pattern, pattern])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _INTERVENTION_SELECT
        + f" {where_sql} ORDER BY im.fecha_inicio DESC, im.id_intervencion DESC LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_intervention(conn, intervention_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        _INTERVENTION_SELECT + " WHERE im.id_intervencion = %s", (intervention_id,)
    ).fetchone()
    return _one(row)


def assignments_for(conn, intervention_ids: list[int]) -> list[dict[str, Any]]:
    if not intervention_ids:
        return []
    rows = conn.execute(
        "SELECT id_intervencion, id_empleado, horas_trabajadas FROM intervencion_empleado "
        "WHERE id_intervencion = ANY(%s) ORDER BY id_intervencion, id_empleado",
        (intervention_ids,),
    ).fetchall()
    return [dict(row) for row in rows]


def list_assignments(conn, intervention_id: int) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id_empleado, horas_trabajadas FROM intervencion_empleado "
        "WHERE id_intervencion = %s ORDER BY id_empleado",
        (intervention_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def insert_intervention(conn, data: dict[str, Any]) -> int:
    row = conn.execute(
        "INSERT INTO intervencion_mantenimiento (id_incidencia, descripcion_trabajo, "
        "fecha_inicio, fecha_fin, resultado) VALUES (%s, %s, %s, %s, %s) RETURNING id_intervencion",
        (
            data["id_incidencia"],
            data["descripcion_trabajo"],
            data["fecha_inicio"],
            data.get("fecha_fin"),
            data.get("resultado"),
        ),
    ).fetchone()
    return row["id_intervencion"]


def update_intervention(conn, intervention_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = ("descripcion_trabajo", "fecha_fin", "resultado")
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_intervention(conn, intervention_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [intervention_id]
    row = conn.execute(
        f"UPDATE intervencion_mantenimiento SET {assignments} WHERE id_intervencion = %s "
        "RETURNING id_intervencion",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_intervention(conn, intervention_id)


def delete_intervention(conn, intervention_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM intervencion_mantenimiento WHERE id_intervencion = %s RETURNING id_intervencion",
        (intervention_id,),
    ).fetchone()
    return row is not None


def insert_assignment(
    conn, intervention_id: int, employee_id: int, horas_trabajadas
) -> dict[str, Any]:
    row = conn.execute(
        "INSERT INTO intervencion_empleado (id_intervencion, id_empleado, horas_trabajadas) "
        "VALUES (%s, %s, %s) RETURNING id_empleado, horas_trabajadas",
        (intervention_id, employee_id, horas_trabajadas),
    ).fetchone()
    return dict(row)


def delete_assignments(conn, intervention_id: int) -> None:
    conn.execute(
        "DELETE FROM intervencion_empleado WHERE id_intervencion = %s", (intervention_id,)
    )


def update_assignment(
    conn, intervention_id: int, employee_id: int, horas_trabajadas
) -> dict[str, Any] | None:
    row = conn.execute(
        "UPDATE intervencion_empleado SET horas_trabajadas = %s "
        "WHERE id_intervencion = %s AND id_empleado = %s "
        "RETURNING id_empleado, horas_trabajadas",
        (horas_trabajadas, intervention_id, employee_id),
    ).fetchone()
    return _one(row)


def delete_assignment(conn, intervention_id: int, employee_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM intervencion_empleado WHERE id_intervencion = %s AND id_empleado = %s "
        "RETURNING id_empleado",
        (intervention_id, employee_id),
    ).fetchone()
    return row is not None
