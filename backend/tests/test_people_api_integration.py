from uuid import uuid4

from app.db import pool


def test_people_create_search_update_and_link_as_client(api_client):
    document=f"PEOPLE-{uuid4().hex[:12]}"
    created=api_client.post("/api/v1/people",json={
        "nombres":"Persona","apellidos":"Invitada","tipo_documento":"OTRO",
        "numero_documento":document,"email":"person@example.org",
    })
    assert created.status_code==201,created.text
    person_id=created.json()["id_persona"]
    search=api_client.get("/api/v1/people",params={"q":document})
    assert search.status_code==200
    assert any(row["id_persona"]==person_id for row in search.json())
    patched=api_client.patch(f"/api/v1/people/{person_id}",json={"telefono":"+5350000000","email":None})
    assert patched.status_code==200,patched.text
    assert patched.json()["email"] is None
    client=api_client.post(f"/api/v1/clients/from-person/{person_id}")
    assert client.status_code==201,client.text
    assert client.json()["id_persona"]==person_id
    duplicate=api_client.post(f"/api/v1/clients/from-person/{person_id}")
    assert duplicate.status_code==409
    assert api_client.get(f"/api/v1/people/{person_id}").status_code==200


def test_people_duplicate_document_returns_conflict(api_client):
    document=f"DUP-{uuid4().hex[:12]}"
    payload={"nombres":"A","apellidos":"B","tipo_documento":"OTRO","numero_documento":document}
    assert api_client.post("/api/v1/people",json=payload).status_code==201
    assert api_client.post("/api/v1/people",json=payload).status_code==409
