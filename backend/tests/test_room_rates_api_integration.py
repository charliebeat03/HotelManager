from uuid import uuid4

from app.db import pool


def test_room_rates_list_filters_by_effective_date_and_currency(api_client):
    response = api_client.get(
        "/api/v1/hotels/1/room-rates",
        params={"id_tipo_habitacion": 2, "id_moneda": 1, "fecha": "2026-12-21"},
    )

    assert response.status_code == 200, response.text
    rows = response.json()
    assert len(rows) == 1
    assert rows[0]["id_tarifa_habitacion"] == 3
    assert rows[0]["tipo_habitacion"] == "Doble"
    assert float(rows[0]["precio_noche"]) == 140.0


def test_room_rates_missing_hotel_returns_404(api_client):
    response = api_client.get("/api/v1/hotels/2147483647/room-rates")
    assert response.status_code == 404


def test_room_rate_create_and_overlapping_period_returns_conflict(api_client):
    payload = {
        "id_tipo_habitacion": 1,
        "id_moneda": 1,
        "precio_noche": "125.50",
        "fecha_inicio": "2098-01-01",
        "fecha_fin": "2098-01-10",
    }

    created = api_client.post("/api/v1/hotels/2/room-rates", json=payload)
    assert created.status_code == 201, created.text
    assert created.json()["id_hotel"] == 2
    assert float(created.json()["precio_noche"]) == 125.5

    conflict = api_client.post("/api/v1/hotels/2/room-rates", json=payload)
    assert conflict.status_code == 409

    with pool.connection() as conn:
        count = conn.execute(
            """SELECT count(*) AS total
               FROM tarifa_habitacion
               WHERE id_hotel=2 AND id_tipo_habitacion=1 AND id_moneda=1
                 AND fecha_inicio='2098-01-01'""",
        ).fetchone()["total"]
    assert count == 1, "La inserción duplicada debe revertirse sin crear una segunda tarifa"


def test_room_rate_rejects_currency_not_enabled_for_hotel(api_client):
    response = api_client.post(
        "/api/v1/hotels/2/room-rates",
        json={
            "id_tipo_habitacion": 1,
            "id_moneda": 2,
            "precio_noche": "90.00",
            "fecha_inicio": "2099-01-01",
        },
    )
    assert response.status_code == 422


def test_room_rate_rejects_invalid_validity_range(api_client):
    response = api_client.post(
        "/api/v1/hotels/2/room-rates",
        json={
            "id_tipo_habitacion": 1,
            "id_moneda": 1,
            "precio_noche": "90.00",
            "fecha_inicio": "2099-01-10",
            "fecha_fin": "2099-01-01",
        },
    )
    assert response.status_code == 422
