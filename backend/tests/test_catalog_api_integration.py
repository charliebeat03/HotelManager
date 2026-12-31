from uuid import uuid4

from app.db import pool


def _suffix():
    return uuid4().hex[:8]


def test_create_update_hotel_and_reject_duplicate_name(api_client):
    with pool.connection() as conn:
        refs = conn.execute(
            """SELECT (SELECT id_ciudad FROM ciudad ORDER BY id_ciudad LIMIT 1) AS id_ciudad,
                      (SELECT id_categoria_hotel FROM categoria_hotel ORDER BY id_categoria_hotel LIMIT 1) AS id_categoria"""
        ).fetchone()
    assert refs["id_ciudad"] and refs["id_categoria"]
    name = f"Hotel API { _suffix() }"
    payload = {
        "nombre": name, "id_ciudad": refs["id_ciudad"], "id_categoria_hotel": refs["id_categoria"],
        "direccion": "Calle de integración", "email": "hotel.api@example.org",
    }
    created = api_client.post("/api/v1/hotels", json=payload)
    assert created.status_code == 201, created.text
    hotel_id = created.json()["id_hotel"]
    duplicate = api_client.post("/api/v1/hotels", json=payload)
    assert duplicate.status_code == 409
    with pool.connection() as conn:
        currency_id=conn.execute("SELECT id_moneda FROM moneda ORDER BY id_moneda LIMIT 1").fetchone()["id_moneda"]
    currency=api_client.post(f"/api/v1/hotels/{hotel_id}/currencies",json={"id_moneda":currency_id,"es_principal":False})
    assert currency.status_code==201,currency.text
    assert currency.json()["es_principal"] is True
    updated = api_client.patch(f"/api/v1/hotels/{hotel_id}", json={"telefono": "+5350000000", "activo": False})
    assert updated.status_code == 200, updated.text
    assert updated.json()["activo"] is False
    assert updated.json()["telefono"] == "+5350000000"


def test_room_type_and_room_crud_preserve_hotel_ownership(api_client):
    with pool.connection() as conn:
        hotel = conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 1").fetchone()
    assert hotel is not None
    suffix = _suffix()
    room_type = api_client.post("/api/v1/room-types", json={
        "nombre": f"Tipo {suffix}", "descripcion": "Tipo de prueba", "capacidad_maxima": 3,
    })
    assert room_type.status_code == 201, room_type.text
    type_id = room_type.json()["id_tipo_habitacion"]
    room = api_client.post(f"/api/v1/hotels/{hotel['id_hotel']}/rooms", json={
        "id_tipo_habitacion": type_id, "numero": f"T{suffix[:6]}", "piso": 2,
    })
    assert room.status_code == 201, room.text
    room_id = room.json()["id_habitacion"]
    patched = api_client.patch(f"/api/v1/hotels/{hotel['id_hotel']}/rooms/{room_id}", json={"estado": "LIMPIEZA"})
    assert patched.status_code == 200, patched.text
    assert patched.json()["estado"] == "LIMPIEZA"
    assert api_client.delete(f"/api/v1/room-types/{type_id}").status_code == 409


def test_hotel_currency_primary_is_unique_and_primary_cannot_be_removed(api_client):
    with pool.connection() as conn:
        source = conn.execute(
            """SELECT hm.id_hotel,hm.id_moneda FROM hotel_moneda hm
               ORDER BY hm.id_hotel,hm.es_principal DESC,hm.id_moneda LIMIT 1"""
        ).fetchone()
    assert source is not None
    hotel_id, currency_id = source["id_hotel"], source["id_moneda"]
    enabled = api_client.post(f"/api/v1/hotels/{hotel_id}/currencies", json={
        "id_moneda": currency_id, "es_principal": True,
    })
    assert enabled.status_code == 201, enabled.text
    assert enabled.json()["es_principal"] is True
    unset_primary=api_client.patch(f"/api/v1/hotels/{hotel_id}/currencies/{currency_id}",json={"es_principal":False})
    assert unset_primary.status_code==409
    rows = api_client.get(f"/api/v1/hotels/{hotel_id}/currencies").json()
    assert sum(1 for row in rows if row["es_principal"]) == 1
    blocked = api_client.delete(f"/api/v1/hotels/{hotel_id}/currencies/{currency_id}")
    assert blocked.status_code == 409


def test_room_rate_can_be_corrected_without_bypassing_overlap_constraint(api_client):
    with pool.connection() as conn:
        source = conn.execute(
            "SELECT hm.id_hotel,hm.id_moneda FROM hotel_moneda hm ORDER BY hm.id_hotel,hm.id_moneda LIMIT 1"
        ).fetchone()
    assert source is not None
    room_type = api_client.post("/api/v1/room-types", json={
        "nombre": f"Tarifa tipo {_suffix()}", "capacidad_maxima": 2,
    })
    assert room_type.status_code == 201, room_type.text
    payload = {
        "id_tipo_habitacion": room_type.json()["id_tipo_habitacion"], "id_moneda": source["id_moneda"],
        "precio_noche": "33.00", "fecha_inicio": "2097-01-01", "fecha_fin": "2097-01-10",
    }
    created = api_client.post(f"/api/v1/hotels/{source['id_hotel']}/room-rates", json=payload)
    assert created.status_code == 201, created.text
    rate_id = created.json()["id_tarifa_habitacion"]
    updated = api_client.patch(f"/api/v1/hotels/{source['id_hotel']}/room-rates/{rate_id}", json={"precio_noche": "44.50"})
    assert updated.status_code == 200, updated.text
    assert updated.json()["precio_noche"] == "44.50"
    invalid = api_client.patch(f"/api/v1/hotels/{source['id_hotel']}/room-rates/{rate_id}", json={"fecha_fin": "2096-01-01"})
    assert invalid.status_code == 422
