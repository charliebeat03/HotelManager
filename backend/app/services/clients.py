from app.repositories.clients import insert_client_link, insert_company, insert_person


def create_client(conn, payload):
    person_id = None
    company_id = None

    with conn.transaction():
        if payload.tipo_cliente == "PERSONA":
            person_id = insert_person(conn, payload.persona.model_dump())
        else:
            company_id = insert_company(conn, payload.empresa.model_dump())

        client = insert_client_link(conn, person_id, company_id)

    return {
        "id_cliente": client["id_cliente"],
        "tipo_cliente": payload.tipo_cliente,
        "fecha_registro": client["fecha_registro"],
        "id_persona": person_id,
        "id_empresa": company_id,
    }


def link_existing_person_as_client(conn, person_id: int):
    with conn.transaction():
        exists = conn.execute(
            "SELECT 1 FROM persona WHERE id_persona=%s",
            (person_id,),
        ).fetchone()
        if exists is None:
            return None
        client = insert_client_link(conn, person_id, None)
    return {
        "id_cliente": client["id_cliente"],
        "tipo_cliente": "PERSONA",
        "fecha_registro": client["fecha_registro"],
        "id_persona": person_id,
        "id_empresa": None,
    }
