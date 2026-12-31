from datetime import date
from uuid import uuid4

from app.db import pool


def _suffix():
    return uuid4().hex[:10]


def _create_catalog(api_client):
    suffix = _suffix()
    category = api_client.post("/api/v1/service-categories", json={"nombre": f"Cat {suffix}"})
    assert category.status_code == 201, category.text
    service = api_client.post("/api/v1/services", json={
        "id_categoria_servicio": category.json()["id_categoria_servicio"],
        "nombre": f"Servicio {suffix}",
        "descripcion": "Servicio de prueba",
    })
    assert service.status_code == 201, service.text
    return category.json(), service.json()


def test_service_catalog_crud_filters_and_restrictive_deletes(api_client):
    category, item = _create_catalog(api_client)
    category_id = category["id_categoria_servicio"]
    service_id = item["id_servicio"]

    assert api_client.get(f"/api/v1/service-categories/{category_id}").status_code == 200
    assert api_client.get("/api/v1/service-categories", params={"q": category["nombre"]}).json()[0]["id_categoria_servicio"] == category_id
    assert api_client.patch(f"/api/v1/service-categories/{category_id}", json={"descripcion": "Actualizada"}).json()["descripcion"] == "Actualizada"
    assert api_client.get(f"/api/v1/services/{service_id}").status_code == 200
    assert api_client.get("/api/v1/services", params={"id_categoria_servicio": category_id}).json()[0]["id_servicio"] == service_id
    assert api_client.patch(f"/api/v1/services/{service_id}", json={"nombre": f"Renovado {item['nombre']}"}).status_code == 200
    assert api_client.delete(f"/api/v1/service-categories/{category_id}").status_code == 409
    assert api_client.delete(f"/api/v1/services/{service_id}").status_code == 204
    assert api_client.delete(f"/api/v1/service-categories/{category_id}").status_code == 204


def test_hotel_service_offering_and_service_rate_conflicts(api_client):
    category, item = _create_catalog(api_client)
    service_id = item["id_servicio"]
    offered = api_client.post("/api/v1/hotels/1/services", json={"id_servicio": service_id})
    assert offered.status_code == 201, offered.text
    assert offered.json()["activo"] is True

    listing = api_client.get("/api/v1/hotels/1/services", params={"activo": True})
    assert listing.status_code == 200
    assert any(row["id_servicio"] == service_id for row in listing.json())

    today = date.today().isoformat()
    rate_payload = {
        "id_servicio": service_id, "id_moneda": 1, "unidad_cobro": "UNIDAD",
        "precio": "15.25", "fecha_inicio": today,
    }
    created = api_client.post("/api/v1/hotels/1/service-rates", json=rate_payload)
    assert created.status_code == 201, created.text
    assert created.json()["precio"] == "15.25"
    assert api_client.get("/api/v1/hotels/1/service-rates", params={"id_servicio": service_id, "fecha": today}).status_code == 200
    conflict = api_client.post("/api/v1/hotels/1/service-rates", json=rate_payload)
    assert conflict.status_code == 409

    disabled = api_client.patch(f"/api/v1/hotels/1/services/{service_id}", json={"activo": False})
    assert disabled.status_code == 200
    assert disabled.json()["activo"] is False
    # A tariff is immutable history and remains queryable after the offer is disabled.
    assert api_client.get("/api/v1/hotels/1/service-rates", params={"id_servicio": service_id}).status_code == 200


def test_service_request_snapshots_current_rate_and_enforces_lifecycle(api_client):
    category, item = _create_catalog(api_client)
    service_id = item["id_servicio"]
    suffix = _suffix()

    with pool.connection() as conn:
        source = conn.execute(
            """SELECT hm.id_hotel,hm.id_moneda,hab.id_habitacion,
                      (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                      (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona
               FROM hotel_moneda hm JOIN habitacion hab ON hab.id_hotel=hm.id_hotel
               ORDER BY hm.id_hotel,hab.id_habitacion LIMIT 1"""
        ).fetchone()
    assert source is not None

    reservation = api_client.post("/api/v1/reservations", json={
        "id_hotel": source["id_hotel"], "id_cliente": source["id_cliente"],
        "id_moneda": source["id_moneda"], "codigo_reserva": f"SRV{suffix}",
        "rooms": [{
            "id_habitacion": source["id_habitacion"],
            "fecha_entrada": "2098-01-01", "fecha_salida": "2098-01-03",
            "precio_noche_acordado": "10.00",
        }],
        "guests": [{"id_persona": source["id_persona"], "es_titular": True}],
        "assignments": [{"id_habitacion": source["id_habitacion"], "id_persona": source["id_persona"]}],
    })
    assert reservation.status_code == 201, reservation.text
    reservation_id = reservation.json()["id_reserva"]
    hotel_id = source["id_hotel"]
    currency_id = source["id_moneda"]

    offering = api_client.post(f"/api/v1/hotels/{hotel_id}/services", json={"id_servicio": service_id})
    assert offering.status_code == 201, offering.text
    rate = api_client.post(f"/api/v1/hotels/{hotel_id}/service-rates", json={
        "id_servicio": service_id, "id_moneda": currency_id, "unidad_cobro": "HORA",
        "precio": "22.50", "fecha_inicio": date.today().isoformat(),
    })
    assert rate.status_code == 201, rate.text

    created = api_client.post("/api/v1/service-requests", json={
        "id_reserva": reservation_id, "id_servicio": service_id,
        "id_habitacion": source["id_habitacion"], "cantidad": "2.00",
        "observaciones": "Prueba de servicio",
    })
    assert created.status_code == 201, created.text
    request_id = created.json()["id_solicitud_servicio"]
    assert created.json()["unidad_cobro"] == "HORA"
    assert created.json()["precio_unitario_acordado"] == "22.50"

    started = api_client.patch(f"/api/v1/service-requests/{request_id}", json={"estado": "EN_PROCESO"})
    assert started.status_code == 200, started.text
    completed = api_client.patch(f"/api/v1/service-requests/{request_id}", json={"estado": "COMPLETADO"})
    assert completed.status_code == 200, completed.text
    immutable = api_client.patch(f"/api/v1/service-requests/{request_id}", json={"observaciones": "Cambio tardío"})
    assert immutable.status_code == 409

    listed = api_client.get("/api/v1/service-requests", params={"id_hotel": hotel_id, "id_reserva": reservation_id})
    assert listed.status_code == 200
    assert any(row["id_solicitud_servicio"] == request_id for row in listed.json())
