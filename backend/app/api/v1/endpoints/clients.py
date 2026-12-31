from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from psycopg import IntegrityError

from ....db import pool
from ....repositories.clients import get_client, list_clients
from ....schemas.clients import ClientCreate, ClientCreated, ClientRead
from ....services.clients import create_client, link_existing_person_as_client

router = APIRouter()


@router.get("", response_model=list[ClientRead])
def get_clients(
    q: str | None = Query(default=None, max_length=120),
    tipo_cliente: Literal["PERSONA", "EMPRESA"] | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    with pool.connection() as conn:
        return list_clients(conn, q, tipo_cliente, limit, offset)


@router.get("/{client_id}", response_model=ClientRead)
def get_client_detail(client_id: int):
    with pool.connection() as conn:
        client = get_client(conn, client_id)

    if client is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return client


@router.post("", status_code=201, response_model=ClientCreated)
def post_client(payload: ClientCreate):
    try:
        with pool.connection() as conn:
            return create_client(conn, payload)
    except IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail="No se pudo crear el cliente: documento, identificador o referencia duplicada/no válida.",
        ) from exc


@router.post("/from-person/{person_id}", status_code=201, response_model=ClientCreated)
def create_client_from_person(person_id: int):
    try:
        with pool.connection() as conn:
            client = link_existing_person_as_client(conn, person_id)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="La persona ya está vinculada a un cliente o existe un conflicto de integridad.") from exc
    if client is None:
        raise HTTPException(status_code=404, detail="Persona no encontrada")
    return client
