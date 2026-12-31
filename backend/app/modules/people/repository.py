def list_people(conn, q, limit, offset):
    pattern=f"%{q}%" if q else None
    rows=conn.execute(
        """SELECT id_persona,nombres,apellidos,tipo_documento,numero_documento,
                  fecha_nacimiento,id_pais_nacionalidad,email,telefono
           FROM persona
           WHERE (%s::text IS NULL OR nombres ILIKE %s OR apellidos ILIKE %s
                  OR numero_documento ILIKE %s OR COALESCE(email,'') ILIKE %s)
           ORDER BY apellidos,nombres,id_persona LIMIT %s OFFSET %s""",
        (q,pattern,pattern,pattern,pattern,limit,offset),
    ).fetchall()
    return [dict(r) for r in rows]


def get_person(conn, person_id):
    row=conn.execute(
        """SELECT id_persona,nombres,apellidos,tipo_documento,numero_documento,
                  fecha_nacimiento,id_pais_nacionalidad,email,telefono
           FROM persona WHERE id_persona=%s""",(person_id,)
    ).fetchone()
    return dict(row) if row else None


def insert_person(conn,data):
    row=conn.execute(
        """INSERT INTO persona (nombres,apellidos,tipo_documento,numero_documento,fecha_nacimiento,id_pais_nacionalidad,email,telefono)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
           RETURNING id_persona,nombres,apellidos,tipo_documento,numero_documento,fecha_nacimiento,id_pais_nacionalidad,email,telefono""",
        (data["nombres"],data["apellidos"],data["tipo_documento"],data["numero_documento"],
         data.get("fecha_nacimiento"),data.get("id_pais_nacionalidad"),data.get("email"),data.get("telefono")),
    ).fetchone()
    return dict(row)


def update_person(conn,person_id,changes):
    cols=[c for c in ("nombres","apellidos","tipo_documento","numero_documento","fecha_nacimiento","id_pais_nacionalidad","email","telefono") if c in changes]
    assignments=", ".join(f"{c}=%s" for c in cols)
    row=conn.execute(
        f"""UPDATE persona SET {assignments} WHERE id_persona=%s
            RETURNING id_persona,nombres,apellidos,tipo_documento,numero_documento,fecha_nacimiento,id_pais_nacionalidad,email,telefono""",
        [*(changes[c] for c in cols),person_id],
    ).fetchone()
    return dict(row) if row else None
