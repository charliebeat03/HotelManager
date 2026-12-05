from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.db import pool
from app.main import app


@pytest.fixture(scope="session")
def api_client():
    with TestClient(app) as client:
        yield client


def test_create_search_and_read_person_client(api_client):
    document = f"TEST-{uuid4().hex[:12]}"
    payload = {
        "tipo_cliente": "PERSONA",
        "persona": {
            "nombres": "Prueba",
            "apellidos": "Integración",
            "tipo_documento": "PASAPORTE",
            "numero_documento": document,
            "email": "test.person@example.org",
        },
    }

    created = api_client.post("/api/v1/clients", json=payload)
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["tipo_cliente"] == "PERSONA"
    assert data["id_persona"] is not None
    assert data["id_empresa"] is None

    detail = api_client.get(f"/api/v1/clients/{data['id_cliente']}")
    assert detail.status_code == 200
    assert detail.json()["persona"]["numero_documento"] == document

    search = api_client.get("/api/v1/clients", params={"q": document})
    assert search.status_code == 200
    assert any(item["id_cliente"] == data["id_cliente"] for item in search.json())

    duplicate = api_client.post("/api/v1/clients", json=payload)
    assert duplicate.status_code == 409


def test_create_and_filter_company_client(api_client):
    fiscal_id = f"FISCAL-{uuid4().hex[:12]}"
    payload = {
        "tipo_cliente": "EMPRESA",
        "empresa": {
            "razon_social": "Empresa de prueba",
            "identificador_fiscal": fiscal_id,
            "email": "company@example.org",
        },
    }

    created = api_client.post("/api/v1/clients", json=payload)
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["tipo_cliente"] == "EMPRESA"
    assert data["id_empresa"] is not None
    assert data["id_persona"] is None

    filtered = api_client.get("/api/v1/clients", params={"tipo_cliente": "EMPRESA", "q": fiscal_id})
    assert filtered.status_code == 200
    assert any(item["id_cliente"] == data["id_cliente"] for item in filtered.json())


def test_person_client_creation_rolls_back_when_nationality_fk_fails(api_client):
    document = f"ROLLBACK-{uuid4().hex[:10]}"
    payload = {
        "tipo_cliente": "PERSONA",
        "persona": {
            "nombres": "Rollback",
            "apellidos": "Prueba",
            "tipo_documento": "OTRO",
            "numero_documento": document,
            "id_pais_nacionalidad": 2147483647,
        },
    }

    response = api_client.post("/api/v1/clients", json=payload)
    assert response.status_code == 409

    with pool.connection() as conn:
        row = conn.execute(
            "SELECT count(*) AS total FROM persona WHERE tipo_documento='OTRO' AND numero_documento=%s",
            (document,),
        ).fetchone()

    assert row["total"] == 0
