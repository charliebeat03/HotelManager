from psycopg import IntegrityError

from . import repository
from ..catalog.errors import ServiceError, translate


def list_people(conn,q,limit,offset):
    return repository.list_people(conn,q,limit,offset)


def get_person(conn,person_id):
    row=repository.get_person(conn,person_id)
    if row is None: raise ServiceError(404,"Persona no encontrada")
    return row


def create_person(conn,payload):
    if payload.id_pais_nacionalidad is not None:
        if conn.execute("SELECT 1 FROM pais WHERE id_pais=%s",(payload.id_pais_nacionalidad,)).fetchone() is None:
            raise ServiceError(422,"El país de nacionalidad no existe")
    try:
        with conn.transaction():
            return repository.insert_person(conn,payload.model_dump())
    except IntegrityError as exc:
        raise translate(exc,{"uq_per_tipo_documento_numero_documento":"Ya existe una persona con ese tipo y número de documento."}) from exc


def update_person(conn,person_id,payload):
    changes=payload.model_dump(exclude_unset=True)
    if "id_pais_nacionalidad" in changes and changes["id_pais_nacionalidad"] is not None:
        if conn.execute("SELECT 1 FROM pais WHERE id_pais=%s",(changes["id_pais_nacionalidad"],)).fetchone() is None:
            raise ServiceError(422,"El país de nacionalidad no existe")
    try:
        with conn.transaction():
            row=repository.update_person(conn,person_id,changes)
            if row is None: raise ServiceError(404,"Persona no encontrada")
            return row
    except IntegrityError as exc:
        raise translate(exc,{"uq_per_tipo_documento_numero_documento":"Ya existe una persona con ese tipo y número de documento."}) from exc
