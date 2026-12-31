from typing import Any


def _one(row):
    return dict(row) if row is not None else None


# ---------------------------------------------------------------------------
# Existencia de referencias
# ---------------------------------------------------------------------------


def _exists(conn, table: str, id_column: str, value: int) -> bool:
    # table/id_column son constantes internas, nunca datos del usuario.
    row = conn.execute(f"SELECT 1 FROM {table} WHERE {id_column} = %s", (value,)).fetchone()
    return row is not None


def exists_department(conn, department_id: int) -> bool:
    return _exists(conn, "departamento", "id_departamento", department_id)


def exists_position(conn, position_id: int) -> bool:
    return _exists(conn, "cargo", "id_cargo", position_id)


def exists_employee(conn, employee_id: int) -> bool:
    return _exists(conn, "empleado", "id_empleado", employee_id)


def exists_hotel(conn, hotel_id: int) -> bool:
    return _exists(conn, "hotel", "id_hotel", hotel_id)


def exists_person(conn, person_id: int) -> bool:
    return _exists(conn, "persona", "id_persona", person_id)


# ---------------------------------------------------------------------------
# Departamentos
# ---------------------------------------------------------------------------

_DEPARTMENT_COLUMNS = "id_departamento, nombre, descripcion"


def list_departments(conn, q: str | None, limit: int, offset: int) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if q:
        filters.append("(nombre ILIKE %s OR COALESCE(descripcion, '') ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        f"SELECT {_DEPARTMENT_COLUMNS} FROM departamento {where_sql} "
        "ORDER BY nombre, id_departamento LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_department(conn, department_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        f"SELECT {_DEPARTMENT_COLUMNS} FROM departamento WHERE id_departamento = %s",
        (department_id,),
    ).fetchone()
    return _one(row)


def insert_department(conn, data: dict[str, Any]) -> dict[str, Any]:
    row = conn.execute(
        "INSERT INTO departamento (nombre, descripcion) VALUES (%s, %s) "
        f"RETURNING {_DEPARTMENT_COLUMNS}",
        (data["nombre"], data.get("descripcion")),
    ).fetchone()
    return dict(row)


def update_department(conn, department_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = ("nombre", "descripcion")
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_department(conn, department_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [department_id]
    row = conn.execute(
        f"UPDATE departamento SET {assignments} WHERE id_departamento = %s "
        f"RETURNING {_DEPARTMENT_COLUMNS}",
        params,
    ).fetchone()
    return _one(row)


def delete_department(conn, department_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM departamento WHERE id_departamento = %s RETURNING id_departamento",
        (department_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Cargos
# ---------------------------------------------------------------------------

_POSITION_SELECT = """
    SELECT c.id_cargo, c.id_departamento, d.nombre AS departamento_nombre,
           c.nombre, c.descripcion
    FROM cargo c
    JOIN departamento d ON d.id_departamento = c.id_departamento
"""


def list_positions(
    conn,
    id_departamento: int | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_departamento is not None:
        filters.append("c.id_departamento = %s")
        params.append(id_departamento)
    if q:
        filters.append("(c.nombre ILIKE %s OR COALESCE(c.descripcion, '') ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _POSITION_SELECT
        + f" {where_sql} ORDER BY c.nombre, c.id_cargo LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_position(conn, position_id: int) -> dict[str, Any] | None:
    row = conn.execute(_POSITION_SELECT + " WHERE c.id_cargo = %s", (position_id,)).fetchone()
    return _one(row)


def insert_position(conn, data: dict[str, Any]) -> dict[str, Any] | None:
    row = conn.execute(
        "INSERT INTO cargo (id_departamento, nombre, descripcion) VALUES (%s, %s, %s) "
        "RETURNING id_cargo",
        (data["id_departamento"], data["nombre"], data.get("descripcion")),
    ).fetchone()
    return get_position(conn, row["id_cargo"])


def update_position(conn, position_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = ("id_departamento", "nombre", "descripcion")
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_position(conn, position_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [position_id]
    row = conn.execute(
        f"UPDATE cargo SET {assignments} WHERE id_cargo = %s RETURNING id_cargo",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_position(conn, position_id)


def delete_position(conn, position_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM cargo WHERE id_cargo = %s RETURNING id_cargo",
        (position_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Empleados
# ---------------------------------------------------------------------------

_EMPLOYEE_SELECT = """
    SELECT e.id_empleado, e.id_persona, p.nombres, p.apellidos,
           e.id_hotel, h.nombre AS hotel_nombre,
           e.id_cargo, c.nombre AS cargo_nombre, c.id_departamento,
           d.nombre AS departamento_nombre,
           e.codigo_empleado, e.fecha_contratacion, e.fecha_baja
    FROM empleado e
    JOIN persona p ON p.id_persona = e.id_persona
    JOIN hotel h ON h.id_hotel = e.id_hotel
    JOIN cargo c ON c.id_cargo = e.id_cargo
    JOIN departamento d ON d.id_departamento = c.id_departamento
"""


def list_employees(
    conn,
    id_hotel: int | None,
    id_departamento: int | None,
    id_cargo: int | None,
    activo: bool | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_hotel is not None:
        filters.append("e.id_hotel = %s")
        params.append(id_hotel)
    if id_departamento is not None:
        filters.append("c.id_departamento = %s")
        params.append(id_departamento)
    if id_cargo is not None:
        filters.append("e.id_cargo = %s")
        params.append(id_cargo)
    if activo is not None:
        filters.append("e.fecha_baja IS NULL" if activo else "e.fecha_baja IS NOT NULL")
    if q:
        filters.append(
            "(e.codigo_empleado ILIKE %s OR p.nombres ILIKE %s OR p.apellidos ILIKE %s "
            "OR c.nombre ILIKE %s)"
        )
        pattern = f"%{q}%"
        params.extend([pattern] * 4)
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        _EMPLOYEE_SELECT
        + f" {where_sql} ORDER BY p.apellidos, p.nombres, e.id_empleado LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_employee(conn, employee_id: int) -> dict[str, Any] | None:
    row = conn.execute(_EMPLOYEE_SELECT + " WHERE e.id_empleado = %s", (employee_id,)).fetchone()
    return _one(row)


def insert_employee(conn, data: dict[str, Any]) -> dict[str, Any] | None:
    row = conn.execute(
        "INSERT INTO empleado (id_persona, id_hotel, id_cargo, codigo_empleado, "
        "fecha_contratacion, fecha_baja) VALUES (%s, %s, %s, %s, %s, %s) "
        "RETURNING id_empleado",
        (
            data["id_persona"],
            data["id_hotel"],
            data["id_cargo"],
            data["codigo_empleado"],
            data["fecha_contratacion"],
            data.get("fecha_baja"),
        ),
    ).fetchone()
    return get_employee(conn, row["id_empleado"])


def update_employee(conn, employee_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = (
        "id_persona",
        "id_hotel",
        "id_cargo",
        "codigo_empleado",
        "fecha_contratacion",
        "fecha_baja",
    )
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_employee(conn, employee_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [employee_id]
    row = conn.execute(
        f"UPDATE empleado SET {assignments} WHERE id_empleado = %s RETURNING id_empleado",
        params,
    ).fetchone()
    if row is None:
        return None
    return get_employee(conn, employee_id)


def delete_employee(conn, employee_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM empleado WHERE id_empleado = %s RETURNING id_empleado",
        (employee_id,),
    ).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Horarios de empleados
# ---------------------------------------------------------------------------

_SCHEDULE_COLUMNS = (
    "id_horario_empleado, id_empleado, dia_semana, hora_inicio, hora_fin, "
    "vigente_desde, vigente_hasta"
)


def list_schedules(
    conn,
    id_empleado: int | None,
    dia_semana: int | None,
    vigente_en,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_empleado is not None:
        filters.append("id_empleado = %s")
        params.append(id_empleado)
    if dia_semana is not None:
        filters.append("dia_semana = %s")
        params.append(dia_semana)
    if vigente_en is not None:
        filters.append("vigente_desde <= %s AND (vigente_hasta IS NULL OR vigente_hasta >= %s)")
        params.extend([vigente_en, vigente_en])
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        f"SELECT {_SCHEDULE_COLUMNS} FROM horario_empleado {where_sql} "
        "ORDER BY id_empleado, dia_semana, hora_inicio, vigente_desde DESC, id_horario_empleado "
        "LIMIT %s OFFSET %s",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows]


def get_schedule(conn, schedule_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        f"SELECT {_SCHEDULE_COLUMNS} FROM horario_empleado WHERE id_horario_empleado = %s",
        (schedule_id,),
    ).fetchone()
    return _one(row)


def insert_schedule(conn, data: dict[str, Any]) -> dict[str, Any]:
    row = conn.execute(
        "INSERT INTO horario_empleado (id_empleado, dia_semana, hora_inicio, hora_fin, "
        "vigente_desde, vigente_hasta) VALUES (%s, %s, %s, %s, %s, %s) "
        f"RETURNING {_SCHEDULE_COLUMNS}",
        (
            data["id_empleado"],
            data["dia_semana"],
            data["hora_inicio"],
            data["hora_fin"],
            data["vigente_desde"],
            data.get("vigente_hasta"),
        ),
    ).fetchone()
    return dict(row)


def update_schedule(conn, schedule_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    allowed = (
        "id_empleado",
        "dia_semana",
        "hora_inicio",
        "hora_fin",
        "vigente_desde",
        "vigente_hasta",
    )
    columns = [column for column in allowed if column in changes]
    if not columns:
        return get_schedule(conn, schedule_id)
    assignments = ", ".join(f"{column} = %s" for column in columns)
    params = [changes[column] for column in columns] + [schedule_id]
    row = conn.execute(
        f"UPDATE horario_empleado SET {assignments} WHERE id_horario_empleado = %s "
        f"RETURNING {_SCHEDULE_COLUMNS}",
        params,
    ).fetchone()
    return _one(row)


def delete_schedule(conn, schedule_id: int) -> bool:
    row = conn.execute(
        "DELETE FROM horario_empleado WHERE id_horario_empleado = %s "
        "RETURNING id_horario_empleado",
        (schedule_id,),
    ).fetchone()
    return row is not None
