from typing import Any


_CLIENT_SELECT = """
    SELECT
        c.id_cliente,
        c.fecha_registro,
        p.id_persona,
        p.nombres,
        p.apellidos,
        p.tipo_documento,
        p.numero_documento,
        p.fecha_nacimiento,
        p.id_pais_nacionalidad,
        p.email AS persona_email,
        p.telefono AS persona_telefono,
        e.id_empresa,
        e.razon_social,
        e.identificador_fiscal,
        e.email AS empresa_email,
        e.telefono AS empresa_telefono,
        e.direccion,
        e.id_ciudad
    FROM cliente c
    LEFT JOIN persona p ON p.id_persona = c.id_persona
    LEFT JOIN empresa e ON e.id_empresa = c.id_empresa
"""


def _serialize_client(row: dict[str, Any]) -> dict[str, Any]:
    person = None
    company = None
    kind = "PERSONA" if row["id_persona"] is not None else "EMPRESA"

    if kind == "PERSONA":
        person = {
            "id_persona": row["id_persona"],
            "nombres": row["nombres"],
            "apellidos": row["apellidos"],
            "tipo_documento": row["tipo_documento"],
            "numero_documento": row["numero_documento"],
            "fecha_nacimiento": row["fecha_nacimiento"],
            "id_pais_nacionalidad": row["id_pais_nacionalidad"],
            "email": row["persona_email"],
            "telefono": row["persona_telefono"],
        }
    else:
        company = {
            "id_empresa": row["id_empresa"],
            "razon_social": row["razon_social"],
            "identificador_fiscal": row["identificador_fiscal"],
            "email": row["empresa_email"],
            "telefono": row["empresa_telefono"],
            "direccion": row["direccion"],
            "id_ciudad": row["id_ciudad"],
        }

    return {
        "id_cliente": row["id_cliente"],
        "tipo_cliente": kind,
        "fecha_registro": row["fecha_registro"],
        "persona": person,
        "empresa": company,
    }


def list_clients(conn, q: str | None, tipo_cliente: str | None, limit: int, offset: int):
    filters: list[str] = []
    params: list[Any] = []

    if tipo_cliente == "PERSONA":
        filters.append("c.id_persona IS NOT NULL")
    elif tipo_cliente == "EMPRESA":
        filters.append("c.id_empresa IS NOT NULL")

    if q:
        filters.append(
            "("
            "p.nombres ILIKE %s OR p.apellidos ILIKE %s OR "
            "p.numero_documento ILIKE %s OR p.email ILIKE %s OR "
            "e.razon_social ILIKE %s OR e.identificador_fiscal ILIKE %s"
            ")"
        )
        pattern = f"%{q}%"
        params.extend([pattern] * 6)

    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    sql = (
        _CLIENT_SELECT
        + f" {where_sql} ORDER BY c.id_cliente DESC LIMIT %s OFFSET %s"
    )
    params.extend([limit, offset])
    rows = conn.execute(sql, params).fetchall()
    return [_serialize_client(dict(row)) for row in rows]


def get_client(conn, client_id: int):
    row = conn.execute(
        _CLIENT_SELECT + " WHERE c.id_cliente = %s",
        (client_id,),
    ).fetchone()
    return _serialize_client(dict(row)) if row is not None else None


def insert_person(conn, data: dict[str, Any]) -> int:
    row = conn.execute(
        """
        INSERT INTO persona (
            nombres, apellidos, tipo_documento, numero_documento,
            fecha_nacimiento, id_pais_nacionalidad, email, telefono
        )
        VALUES (%(nombres)s, %(apellidos)s, %(tipo_documento)s, %(numero_documento)s,
                %(fecha_nacimiento)s, %(id_pais_nacionalidad)s, %(email)s, %(telefono)s)
        RETURNING id_persona
        """,
        data,
    ).fetchone()
    return row["id_persona"]


def insert_company(conn, data: dict[str, Any]) -> int:
    row = conn.execute(
        """
        INSERT INTO empresa (
            razon_social, identificador_fiscal, email, telefono, direccion, id_ciudad
        )
        VALUES (%(razon_social)s, %(identificador_fiscal)s, %(email)s,
                %(telefono)s, %(direccion)s, %(id_ciudad)s)
        RETURNING id_empresa
        """,
        data,
    ).fetchone()
    return row["id_empresa"]


def insert_client_link(conn, person_id: int | None, company_id: int | None):
    return conn.execute(
        """
        INSERT INTO cliente (id_persona, id_empresa)
        VALUES (%s, %s)
        RETURNING id_cliente, fecha_registro
        """,
        (person_id, company_id),
    ).fetchone()
