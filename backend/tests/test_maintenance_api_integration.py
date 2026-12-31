"""Pruebas de integración del módulo 6 contra PostgreSQL real.

Los routers del módulo se montan en la app únicamente en pruebas, replicando la
integración acordada en `backend/app/api/v1/router.py`:
`api_router.include_router(maintenance_router)`.
"""

from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from app.db import pool
from app.main import app
from app.modules.maintenance.router import router as maintenance_router

if not any(getattr(route, "path", "").startswith("/api/v1/facilities") for route in app.routes):
    app.include_router(maintenance_router, prefix="/api/v1")

UNKNOWN_ID = 2147483647


def _suffix() -> str:
    return uuid4().hex[:8]


def _hours(value) -> Decimal:
    return Decimal(str(value))


def _instant(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.astimezone(timezone.utc)


def _create_incident(api_client, *, title: str, id_habitacion: int = 2, **extra):
    payload = {"id_habitacion": id_habitacion, "titulo": title, **extra}
    return api_client.post("/api/v1/incidents", json=payload)


# ---------------------------------------------------------------------------
# Tipos de instalación
# ---------------------------------------------------------------------------


def test_facility_types_crud_search_pagination_and_conflicts(api_client):
    suffix = _suffix()
    name = f"Tipo {suffix}"

    created = api_client.post("/api/v1/facilities/types", json={"nombre": f"  {name}  "})
    assert created.status_code == 201, created.text
    data = created.json()
    assert data == {"id_tipo_instalacion": data["id_tipo_instalacion"], "nombre": name}
    type_id = data["id_tipo_instalacion"]

    duplicate = api_client.post("/api/v1/facilities/types", json={"nombre": name})
    assert duplicate.status_code == 409

    assert api_client.get(f"/api/v1/facilities/types/{type_id}").json() == data

    search = api_client.get("/api/v1/facilities/types", params={"q": suffix})
    assert search.status_code == 200
    assert [item["id_tipo_instalacion"] for item in search.json()] == [type_id]

    page1 = api_client.get("/api/v1/facilities/types", params={"limit": 2, "offset": 0}).json()
    page2 = api_client.get("/api/v1/facilities/types", params={"limit": 2, "offset": 2}).json()
    assert len(page1) == 2 and len(page2) == 2
    assert {item["id_tipo_instalacion"] for item in page1}.isdisjoint(
        {item["id_tipo_instalacion"] for item in page2}
    )

    updated = api_client.patch(
        f"/api/v1/facilities/types/{type_id}", json={"nombre": f"{name} Renovado"}
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["nombre"] == f"{name} Renovado"

    seed_type = api_client.get("/api/v1/facilities/types/1")
    assert seed_type.status_code == 200
    assert seed_type.json()["nombre"] == "Restaurante"
    conflict = api_client.patch(
        f"/api/v1/facilities/types/{type_id}", json={"nombre": "Restaurante"}
    )
    assert conflict.status_code == 409
    assert api_client.patch(f"/api/v1/facilities/types/{type_id}", json={}).status_code == 422
    assert (
        api_client.patch(f"/api/v1/facilities/types/{type_id}", json={"nombre": None}).status_code
        == 422
    )

    for payload in ({"nombre": "   "}, {"nombre": "x" * 61}, {"nombre": "Valido", "extra": 1}, {}):
        assert api_client.post("/api/v1/facilities/types", json=payload).status_code == 422

    assert api_client.get(f"/api/v1/facilities/types/{UNKNOWN_ID}").status_code == 404
    assert api_client.patch(f"/api/v1/facilities/types/{UNKNOWN_ID}", json={"nombre": "Nuevo"}).status_code == 404
    assert api_client.delete(f"/api/v1/facilities/types/{UNKNOWN_ID}").status_code == 404

    # El tipo 2 (Piscina) tiene instalaciones en los datos de ejemplo.
    assert api_client.delete("/api/v1/facilities/types/2").status_code == 409

    deleted = api_client.delete(f"/api/v1/facilities/types/{type_id}")
    assert deleted.status_code == 204
    assert api_client.get(f"/api/v1/facilities/types/{type_id}").status_code == 404
    assert api_client.delete(f"/api/v1/facilities/types/{type_id}").status_code == 404


# ---------------------------------------------------------------------------
# Instalaciones
# ---------------------------------------------------------------------------


def test_facilities_crud_filters_and_conflicts(api_client):
    suffix = _suffix()
    name = f"Instalación {suffix}"

    created = api_client.post(
        "/api/v1/facilities",
        json={
            "id_hotel": 1,
            "id_tipo_instalacion": 1,
            "nombre": name,
            "ubicacion": "Planta baja",
            "capacidad": 30,
        },
    )
    assert created.status_code == 201, created.text
    data = created.json()
    facility_id = data["id_instalacion"]
    assert data["hotel_nombre"] == "HotelManager Madrid Centro"
    assert data["tipo_instalacion_nombre"] == "Restaurante"
    assert data["ubicacion"] == "Planta baja"
    assert data["capacidad"] == 30

    duplicate = api_client.post(
        "/api/v1/facilities",
        json={"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": name},
    )
    assert duplicate.status_code == 409
    other_hotel = api_client.post(
        "/api/v1/facilities",
        json={"id_hotel": 2, "id_tipo_instalacion": 1, "nombre": name},
    )
    assert other_hotel.status_code == 201, other_hotel.text
    other_id = other_hotel.json()["id_instalacion"]

    invalid_payloads = [
        {"id_hotel": UNKNOWN_ID, "id_tipo_instalacion": 1, "nombre": f"A {suffix}"},
        {"id_hotel": 1, "id_tipo_instalacion": UNKNOWN_ID, "nombre": f"B {suffix}"},
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": f"C {suffix}", "capacidad": 0},
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": f"D {suffix}", "capacidad": 32768},
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": "   "},
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": f"E {suffix}", "extra": 1},
        {"id_hotel": 0, "id_tipo_instalacion": 1, "nombre": f"F {suffix}"},
    ]
    for payload in invalid_payloads:
        response = api_client.post("/api/v1/facilities", json=payload)
        assert response.status_code == 422, (payload, response.text)

    assert api_client.get(f"/api/v1/facilities/{facility_id}").status_code == 200
    assert api_client.get(f"/api/v1/facilities/{UNKNOWN_ID}").status_code == 404

    filtered = api_client.get(
        "/api/v1/facilities",
        params={"id_hotel": 1, "id_tipo_instalacion": 1, "q": suffix},
    )
    assert filtered.status_code == 200
    assert [item["id_instalacion"] for item in filtered.json()] == [facility_id]

    by_other_hotel = api_client.get(
        "/api/v1/facilities", params={"id_hotel": 2, "q": suffix}
    ).json()
    assert [item["id_instalacion"] for item in by_other_hotel] == [other_id]

    assert api_client.get("/api/v1/facilities", params={"id_hotel": UNKNOWN_ID}).status_code == 404
    assert (
        api_client.get(
            "/api/v1/facilities", params={"id_tipo_instalacion": UNKNOWN_ID}
        ).status_code
        == 404
    )
    assert api_client.get("/api/v1/facilities", params={"limit": 0}).status_code == 422
    assert api_client.get("/api/v1/facilities", params={"offset": -1}).status_code == 422

    assert api_client.patch(f"/api/v1/facilities/{facility_id}", json={}).status_code == 422
    assert (
        api_client.patch(f"/api/v1/facilities/{facility_id}", json={"nombre": None}).status_code
        == 422
    )
    assert (
        api_client.patch(
            f"/api/v1/facilities/{facility_id}", json={"id_hotel": UNKNOWN_ID}
        ).status_code
        == 422
    )
    assert (
        api_client.patch(
            f"/api/v1/facilities/{facility_id}", json={"id_tipo_instalacion": UNKNOWN_ID}
        ).status_code
        == 422
    )
    assert (
        api_client.patch(f"/api/v1/facilities/{facility_id}", json={"capacidad": 0}).status_code
        == 422
    )
    assert (
        api_client.patch(f"/api/v1/facilities/{UNKNOWN_ID}", json={"ubicacion": "X"}).status_code
        == 404
    )

    patch_conflict = api_client.patch(
        f"/api/v1/facilities/{facility_id}",
        json={"id_hotel": 2, "nombre": name},
    )
    assert patch_conflict.status_code == 409

    patched = api_client.patch(
        f"/api/v1/facilities/{facility_id}",
        json={
            "id_hotel": 2,
            "nombre": f"{name} Movida",
            "ubicacion": None,
            "capacidad": None,
        },
    )
    assert patched.status_code == 200, patched.text
    patched_data = patched.json()
    assert patched_data["id_hotel"] == 2
    assert patched_data["hotel_nombre"] == "HotelManager Lisboa Alfama"
    assert patched_data["ubicacion"] is None
    assert patched_data["capacidad"] is None

    # La instalación 6 tiene equipamiento e incidencias en los datos de ejemplo.
    assert api_client.delete("/api/v1/facilities/6").status_code == 409

    assert api_client.delete(f"/api/v1/facilities/{other_id}").status_code == 204
    assert api_client.get(f"/api/v1/facilities/{other_id}").status_code == 404

    assert api_client.delete(f"/api/v1/facilities/{facility_id}").status_code == 204
    assert api_client.get(f"/api/v1/facilities/{facility_id}").status_code == 404
    assert api_client.delete(f"/api/v1/facilities/{facility_id}").status_code == 404


# ---------------------------------------------------------------------------
# Tipos de equipamiento
# ---------------------------------------------------------------------------


def test_equipment_types_crud_search_and_conflicts(api_client):
    suffix = _suffix()
    name = f"Equipo {suffix}"

    created = api_client.post("/api/v1/equipment/types", json={"nombre": f"  {name}  "})
    assert created.status_code == 201, created.text
    type_id = created.json()["id_tipo_equipamiento"]
    assert created.json()["nombre"] == name

    assert api_client.post("/api/v1/equipment/types", json={"nombre": name}).status_code == 409
    assert api_client.get(f"/api/v1/equipment/types/{type_id}").json() == {
        "id_tipo_equipamiento": type_id,
        "nombre": name,
    }

    search = api_client.get("/api/v1/equipment/types", params={"q": suffix})
    assert [item["id_tipo_equipamiento"] for item in search.json()] == [type_id]

    page1 = api_client.get("/api/v1/equipment/types", params={"limit": 2, "offset": 0}).json()
    page2 = api_client.get("/api/v1/equipment/types", params={"limit": 2, "offset": 2}).json()
    assert {item["id_tipo_equipamiento"] for item in page1}.isdisjoint(
        {item["id_tipo_equipamiento"] for item in page2}
    )

    updated = api_client.patch(
        f"/api/v1/equipment/types/{type_id}", json={"nombre": f"{name} Plus"}
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["nombre"] == f"{name} Plus"
    assert (
        api_client.patch(
            f"/api/v1/equipment/types/{type_id}", json={"nombre": "Televisor"}
        ).status_code
        == 409
    )
    assert api_client.patch(f"/api/v1/equipment/types/{type_id}", json={}).status_code == 422
    assert (
        api_client.patch(f"/api/v1/equipment/types/{type_id}", json={"nombre": None}).status_code
        == 422
    )

    for payload in ({"nombre": "   "}, {"nombre": "x" * 81}, {"nombre": "Valido", "extra": 1}, {}):
        assert api_client.post("/api/v1/equipment/types", json=payload).status_code == 422

    assert api_client.get(f"/api/v1/equipment/types/{UNKNOWN_ID}").status_code == 404
    assert (
        api_client.patch(
            f"/api/v1/equipment/types/{UNKNOWN_ID}", json={"nombre": "Nuevo"}
        ).status_code
        == 404
    )
    assert api_client.delete(f"/api/v1/equipment/types/{UNKNOWN_ID}").status_code == 404

    # El tipo 4 (Cinta de correr) tiene equipos en los datos de ejemplo.
    assert api_client.delete("/api/v1/equipment/types/4").status_code == 409

    assert api_client.delete(f"/api/v1/equipment/types/{type_id}").status_code == 204
    assert api_client.get(f"/api/v1/equipment/types/{type_id}").status_code == 404
    assert api_client.delete(f"/api/v1/equipment/types/{type_id}").status_code == 404


# ---------------------------------------------------------------------------
# Equipamiento
# ---------------------------------------------------------------------------


def test_equipment_crud_location_exclusivity_and_filters(api_client):
    suffix = _suffix()
    serial = f"SN-{suffix}"

    def payload(**changes):
        base = {
            "id_tipo_equipamiento": 1,
            "id_habitacion": 2,
            "nombre": f"Equipo {suffix}",
            "marca": "MarcaX",
            "modelo": "ModeloX",
            "numero_serie": serial,
        }
        base.update(changes)
        return base

    invalid_payloads = [
        payload(id_habitacion=None),
        payload(id_instalacion=2),
        payload(id_tipo_equipamiento=UNKNOWN_ID, id_habitacion=3, numero_serie=f"A-{suffix}"),
        payload(id_habitacion=UNKNOWN_ID, numero_serie=f"B-{suffix}"),
        payload(id_habitacion=None, id_instalacion=UNKNOWN_ID, numero_serie=f"C-{suffix}"),
        payload(estado="ROTO", numero_serie=f"D-{suffix}"),
        payload(nombre="   ", numero_serie=f"E-{suffix}"),
        payload(extra=1, numero_serie=f"F-{suffix}"),
        payload(id_tipo_equipamiento=None, numero_serie=f"G-{suffix}"),
    ]
    for body in invalid_payloads:
        response = api_client.post("/api/v1/equipment", json=body)
        assert response.status_code == 422, (body, response.text)

    created = api_client.post("/api/v1/equipment", json=payload())
    assert created.status_code == 201, created.text
    data = created.json()
    equipment_id = data["id_equipamiento"]
    assert data["id_habitacion"] == 2
    assert data["id_instalacion"] is None
    assert data["id_hotel"] == 1
    assert data["estado"] == "OPERATIVO"
    assert data["tipo_equipamiento_nombre"] == "Aire acondicionado"

    duplicate = api_client.post(
        "/api/v1/equipment", json=payload(id_habitacion=3, nombre="Otro")
    )
    assert duplicate.status_code == 409

    in_facility = api_client.post(
        "/api/v1/equipment",
        json=payload(
            id_habitacion=None,
            id_instalacion=2,
            id_tipo_equipamiento=4,
            nombre=f"Equipo F {suffix}",
            numero_serie=f"SNF-{suffix}",
            estado="EN_REPARACION",
            fecha_adquisicion="2024-05-01",
        ),
    )
    assert in_facility.status_code == 201, in_facility.text
    facility_equipment_id = in_facility.json()["id_equipamiento"]
    assert in_facility.json()["id_instalacion"] == 2
    assert in_facility.json()["id_habitacion"] is None
    assert in_facility.json()["id_hotel"] == 1
    assert in_facility.json()["fecha_adquisicion"] == "2024-05-01"

    assert api_client.get(f"/api/v1/equipment/{equipment_id}").status_code == 200
    assert api_client.get(f"/api/v1/equipment/{UNKNOWN_ID}").status_code == 404

    by_hotel = api_client.get(
        "/api/v1/equipment", params={"id_hotel": 1, "q": suffix}
    ).json()
    assert {item["id_equipamiento"] for item in by_hotel} == {
        equipment_id,
        facility_equipment_id,
    }
    by_type = api_client.get(
        "/api/v1/equipment", params={"id_tipo_equipamiento": 1, "q": serial}
    ).json()
    assert [item["id_equipamiento"] for item in by_type] == [equipment_id]
    by_room = api_client.get("/api/v1/equipment", params={"id_habitacion": 2, "q": serial}).json()
    assert [item["id_equipamiento"] for item in by_room] == [equipment_id]
    by_facility = api_client.get(
        "/api/v1/equipment", params={"id_instalacion": 2, "q": f"SNF-{suffix}"}
    ).json()
    assert [item["id_equipamiento"] for item in by_facility] == [facility_equipment_id]
    by_state = api_client.get(
        "/api/v1/equipment",
        params={"estado": "EN_REPARACION", "id_instalacion": 2, "q": f"SNF-{suffix}"},
    ).json()
    assert [item["id_equipamiento"] for item in by_state] == [facility_equipment_id]

    for params in (
        {"id_hotel": UNKNOWN_ID},
        {"id_tipo_equipamiento": UNKNOWN_ID},
        {"id_instalacion": UNKNOWN_ID},
        {"id_habitacion": UNKNOWN_ID},
    ):
        assert api_client.get("/api/v1/equipment", params=params).status_code == 404
    assert api_client.get("/api/v1/equipment", params={"estado": "ROTO"}).status_code == 422
    assert api_client.get("/api/v1/equipment", params={"limit": 0}).status_code == 422

    assert api_client.patch(f"/api/v1/equipment/{equipment_id}", json={}).status_code == 422
    for body in (
        {"nombre": None},
        {"estado": None},
        {"id_tipo_equipamiento": None},
        {"estado": "ROTO"},
        {"id_tipo_equipamiento": UNKNOWN_ID},
        {"id_instalacion": 2, "id_habitacion": 2},
        {"id_instalacion": None, "id_habitacion": None},
        {"id_habitacion": None},
        {"id_instalacion": UNKNOWN_ID, "id_habitacion": None},
        {"id_habitacion": UNKNOWN_ID},
    ):
        response = api_client.patch(f"/api/v1/equipment/{equipment_id}", json=body)
        assert response.status_code == 422, (body, response.text)
    assert (
        api_client.patch(f"/api/v1/equipment/{UNKNOWN_ID}", json={"nombre": "X"}).status_code
        == 404
    )

    moved_to_facility = api_client.patch(
        f"/api/v1/equipment/{equipment_id}", json={"id_instalacion": 2}
    )
    assert moved_to_facility.status_code == 200, moved_to_facility.text
    assert moved_to_facility.json()["id_instalacion"] == 2
    assert moved_to_facility.json()["id_habitacion"] is None
    assert moved_to_facility.json()["id_hotel"] == 1

    moved_to_room = api_client.patch(
        f"/api/v1/equipment/{equipment_id}", json={"id_habitacion": 6}
    )
    assert moved_to_room.status_code == 200, moved_to_room.text
    assert moved_to_room.json()["id_habitacion"] == 6
    assert moved_to_room.json()["id_instalacion"] is None
    assert moved_to_room.json()["id_hotel"] == 2

    explicit_back = api_client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={"id_instalacion": 8, "id_habitacion": None},
    )
    assert explicit_back.status_code == 200, explicit_back.text
    assert explicit_back.json()["id_instalacion"] == 8
    assert explicit_back.json()["id_habitacion"] is None
    assert explicit_back.json()["id_hotel"] == 1

    # Limpiar la ubicación actual con null deja el equipo sin ubicación: 422.
    assert (
        api_client.patch(
            f"/api/v1/equipment/{equipment_id}", json={"id_instalacion": None}
        ).status_code
        == 422
    )

    changed = api_client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={
            "id_tipo_equipamiento": 2,
            "nombre": f"Equipo renombrado {suffix}",
            "marca": None,
            "modelo": None,
            "numero_serie": f"SN2-{suffix}",
            "fecha_adquisicion": "2025-02-03",
            "estado": "BAJA",
        },
    )
    assert changed.status_code == 200, changed.text
    changed_data = changed.json()
    assert changed_data["tipo_equipamiento_nombre"] == "Televisor"
    assert changed_data["marca"] is None
    assert changed_data["modelo"] is None
    assert changed_data["numero_serie"] == f"SN2-{suffix}"
    assert changed_data["fecha_adquisicion"] == "2025-02-03"
    assert changed_data["estado"] == "BAJA"

    assert (
        api_client.patch(
            f"/api/v1/equipment/{equipment_id}", json={"numero_serie": "FICT-SN-0001"}
        ).status_code
        == 409
    )

    # El equipamiento 1 tiene una incidencia en los datos de ejemplo.
    assert api_client.delete("/api/v1/equipment/1").status_code == 409

    assert api_client.delete(f"/api/v1/equipment/{facility_equipment_id}").status_code == 204
    assert api_client.get(f"/api/v1/equipment/{facility_equipment_id}").status_code == 404
    assert api_client.delete(f"/api/v1/equipment/{equipment_id}").status_code == 204
    assert api_client.delete(f"/api/v1/equipment/{equipment_id}").status_code == 404


# ---------------------------------------------------------------------------
# Incidencias
# ---------------------------------------------------------------------------


def test_incidents_crud_filters_trigger_and_resolution_rules(api_client):
    suffix = _suffix()
    title = f"Incidencia {suffix}"

    invalid_payloads = [
        {"titulo": title},
        {"id_habitacion": 2, "id_instalacion": 2, "titulo": title},
        {"id_habitacion": 2, "id_equipamiento": 1, "titulo": title},
        {"id_habitacion": UNKNOWN_ID, "titulo": title},
        {"id_instalacion": UNKNOWN_ID, "titulo": title},
        {"id_equipamiento": UNKNOWN_ID, "titulo": title},
        {
            "id_habitacion": 2,
            "titulo": title,
            "id_empleado_reporta": UNKNOWN_ID,
        },
        {"id_habitacion": 2, "titulo": "   "},
        {"id_habitacion": 2, "titulo": title, "prioridad": "URGENTE"},
        {"id_habitacion": 2, "titulo": title, "estado": "PENDIENTE"},
        {
            "id_habitacion": 2,
            "titulo": title,
            "estado": "ABIERTA",
            "fecha_resolucion": "2026-12-31T10:00:00Z",
        },
        {
            "id_habitacion": 2,
            "titulo": title,
            "estado": "RESUELTA",
            "fecha_resolucion": "2020-01-01T00:00:00Z",
        },
        {
            "id_habitacion": 2,
            "titulo": title,
            "estado": "RESUELTA",
            "fecha_resolucion": "2026-12-31T10:00:00",
        },
        {"id_habitacion": 2, "titulo": title, "extra": 1},
        {"id_habitacion": 0, "titulo": title},
    ]
    for body in invalid_payloads:
        response = api_client.post("/api/v1/incidents", json=body)
        assert response.status_code == 422, (body, response.text)

    # El empleado 4 pertenece al hotel 2 y la habitación 2 al hotel 1.
    wrong_hotel = _create_incident(
        api_client, title=title, id_empleado_reporta=4, id_habitacion=2
    )
    assert wrong_hotel.status_code == 409
    assert api_client.get("/api/v1/incidents", params={"q": title}).json() == []

    created = _create_incident(
        api_client,
        title=title,
        id_habitacion=2,
        descripcion="Descripción de prueba",
        prioridad="ALTA",
        id_empleado_reporta=1,
    )
    assert created.status_code == 201, created.text
    data = created.json()
    incident_id = data["id_incidencia"]
    assert data["id_habitacion"] == 2
    assert data["id_instalacion"] is None
    assert data["id_equipamiento"] is None
    assert data["id_hotel"] == 1
    assert data["prioridad"] == "ALTA"
    assert data["estado"] == "ABIERTA"
    assert data["id_empleado_reporta"] == 1
    assert data["fecha_reporte"] is not None
    assert data["fecha_resolucion"] is None

    resolved_auto = _create_incident(api_client, title=f"Resuelta {suffix}", estado="RESUELTA")
    assert resolved_auto.status_code == 201, resolved_auto.text
    assert resolved_auto.json()["fecha_resolucion"] is not None
    resolved_auto_id = resolved_auto.json()["id_incidencia"]

    resolved_explicit = _create_incident(
        api_client,
        title=f"Cerrada {suffix}",
        estado="CERRADA",
        fecha_resolucion="2099-01-01T00:00:00Z",
    )
    assert resolved_explicit.status_code == 201, resolved_explicit.text
    resolved_explicit_id = resolved_explicit.json()["id_incidencia"]

    assert api_client.get(f"/api/v1/incidents/{incident_id}").status_code == 200
    assert api_client.get("/api/v1/incidents/1").json()["id_hotel"] == 1
    assert api_client.get(f"/api/v1/incidents/{UNKNOWN_ID}").status_code == 404

    by_text = api_client.get(
        "/api/v1/incidents", params={"q": suffix, "estado": "ABIERTA", "prioridad": "ALTA"}
    )
    assert by_text.status_code == 200
    assert [item["id_incidencia"] for item in by_text.json()] == [incident_id]

    assert [item["id_incidencia"] for item in api_client.get(
        "/api/v1/incidents", params={"q": f"Resuelta {suffix}"}
    ).json()] == [resolved_auto_id]
    assert [item["id_incidencia"] for item in api_client.get(
        "/api/v1/incidents",
        params={"id_habitacion": 2, "id_empleado_reporta": 1, "id_hotel": 1, "q": suffix},
    ).json()] == [incident_id]
    assert [item["id_incidencia"] for item in api_client.get(
        "/api/v1/incidents",
        params={"id_equipamiento": 6, "id_hotel": 3, "q": "Ruido"},
    ).json()] == [2]
    assert [item["id_incidencia"] for item in api_client.get(
        "/api/v1/incidents", params={"id_instalacion": 2, "q": suffix}
    ).json()] == []

    for params in (
        {"id_hotel": UNKNOWN_ID},
        {"id_habitacion": UNKNOWN_ID},
        {"id_instalacion": UNKNOWN_ID},
        {"id_equipamiento": UNKNOWN_ID},
        {"id_empleado_reporta": UNKNOWN_ID},
    ):
        assert api_client.get("/api/v1/incidents", params=params).status_code == 404
    assert api_client.get("/api/v1/incidents", params={"estado": "MAL"}).status_code == 422
    assert api_client.get("/api/v1/incidents", params={"prioridad": "MAL"}).status_code == 422
    assert api_client.get("/api/v1/incidents", params={"limit": 0}).status_code == 422

    assert api_client.patch(f"/api/v1/incidents/{incident_id}", json={}).status_code == 422
    for body in (
        {"titulo": None},
        {"prioridad": None},
        {"estado": None},
        {"estado": "ABIERTA", "fecha_resolucion": "2099-01-01T00:00:00Z"},
        {"fecha_resolucion": "2099-01-01T00:00:00Z"},
        {"id_habitacion": None},
        {"id_instalacion": UNKNOWN_ID, "id_habitacion": None},
        {"id_habitacion": 3, "id_instalacion": 2},
        {"id_empleado_reporta": UNKNOWN_ID},
    ):
        response = api_client.patch(f"/api/v1/incidents/{incident_id}", json=body)
        assert response.status_code == 422, (body, response.text)
    assert (
        api_client.patch(f"/api/v1/incidents/{UNKNOWN_ID}", json={"titulo": "X"}).status_code
        == 404
    )

    # El empleado 4 no pertenece al hotel de la habitación 2: trigger -> 409.
    wrong_report = api_client.patch(
        f"/api/v1/incidents/{incident_id}", json={"id_empleado_reporta": 4}
    )
    assert wrong_report.status_code == 409
    assert api_client.get(f"/api/v1/incidents/{incident_id}").json()["id_empleado_reporta"] == 1

    progressed = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"estado": "EN_PROCESO", "prioridad": "MEDIA", "descripcion": None},
    )
    assert progressed.status_code == 200, progressed.text
    assert progressed.json()["estado"] == "EN_PROCESO"
    assert progressed.json()["prioridad"] == "MEDIA"
    assert progressed.json()["descripcion"] is None
    assert progressed.json()["fecha_resolucion"] is None

    resolved = api_client.patch(f"/api/v1/incidents/{incident_id}", json={"estado": "RESUELTA"})
    assert resolved.status_code == 200, resolved.text
    assert resolved.json()["fecha_resolucion"] is not None

    assert (
        api_client.patch(
            f"/api/v1/incidents/{incident_id}", json={"fecha_resolucion": None}
        ).status_code
        == 422
    )
    assert (
        api_client.patch(
            f"/api/v1/incidents/{incident_id}",
            json={"fecha_resolucion": "2020-01-01T00:00:00Z"},
        ).status_code
        == 422
    )
    closed = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"estado": "CERRADA", "fecha_resolucion": "2099-06-01T12:00:00+02:00"},
    )
    assert closed.status_code == 200, closed.text
    assert closed.json()["estado"] == "CERRADA"
    assert _instant(closed.json()["fecha_resolucion"]) == datetime(
        2099, 6, 1, 10, 0, tzinfo=timezone.utc
    )

    reopened = api_client.patch(
        f"/api/v1/incidents/{incident_id}", json={"estado": "ABIERTA"}
    )
    assert reopened.status_code == 200, reopened.text
    assert reopened.json()["fecha_resolucion"] is None

    # Cambio de elemento afectado dentro del mismo hotel.
    to_facility = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"id_habitacion": None, "id_instalacion": 2},
    )
    assert to_facility.status_code == 200, to_facility.text
    assert to_facility.json()["id_instalacion"] == 2
    assert to_facility.json()["id_habitacion"] is None
    assert to_facility.json()["id_hotel"] == 1

    to_room = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"id_instalacion": None, "id_habitacion": 3},
    )
    assert to_room.status_code == 200, to_room.text
    assert to_room.json()["id_habitacion"] == 3
    assert to_room.json()["id_instalacion"] is None

    # Mover a una instalación de otro hotel con empleado del hotel original -> 409.
    other_hotel = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"id_habitacion": None, "id_instalacion": 5},
    )
    assert other_hotel.status_code == 409
    assert api_client.get(f"/api/v1/incidents/{incident_id}").json()["id_habitacion"] == 3

    moved = api_client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"id_habitacion": None, "id_instalacion": 5, "id_empleado_reporta": None},
    )
    assert moved.status_code == 200, moved.text
    assert moved.json()["id_instalacion"] == 5
    assert moved.json()["id_hotel"] == 3
    assert moved.json()["id_empleado_reporta"] is None

    assert (
        api_client.patch(
            f"/api/v1/incidents/{incident_id}", json={"id_empleado_reporta": 1}
        ).status_code
        == 409
    )
    with_employee = api_client.patch(
        f"/api/v1/incidents/{incident_id}", json={"id_empleado_reporta": 7}
    )
    assert with_employee.status_code == 200, with_employee.text
    assert with_employee.json()["id_empleado_reporta"] == 7

    # La incidencia 1 tiene una intervención en los datos de ejemplo.
    assert api_client.delete("/api/v1/incidents/1").status_code == 409

    for temp_id in (incident_id, resolved_auto_id, resolved_explicit_id):
        assert api_client.delete(f"/api/v1/incidents/{temp_id}").status_code == 204
        assert api_client.get(f"/api/v1/incidents/{temp_id}").status_code == 404
        assert api_client.delete(f"/api/v1/incidents/{temp_id}").status_code == 404


# ---------------------------------------------------------------------------
# Intervenciones y asignaciones
# ---------------------------------------------------------------------------


def test_interventions_crud_assignments_hotel_rule_and_rollback(api_client):
    suffix = _suffix()
    incident = _create_incident(
        api_client, title=f"Base intervención {suffix}", id_habitacion=2
    )
    assert incident.status_code == 201, incident.text
    incident_id = incident.json()["id_incidencia"]

    base = {
        "id_incidencia": incident_id,
        "descripcion_trabajo": f"Trabajo {suffix}",
        "fecha_inicio": "2026-12-01T10:00:00Z",
        "fecha_fin": "2026-12-01T12:00:00Z",
        "resultado": "Pendiente de revisión",
        "empleados": [
            {"id_empleado": 1, "horas_trabajadas": "4.50"},
            {"id_empleado": 2},
        ],
    }

    invalid_payloads = [
        {**base, "id_incidencia": UNKNOWN_ID},
        {**base, "fecha_inicio": "2026-12-01T10:00:00"},
        {**base, "fecha_fin": "2026-12-01T09:00:00Z"},
        {**base, "fecha_fin": "2099-01-01T00:00:00"},
        {**base, "descripcion_trabajo": "   "},
        {**base, "descripcion_trabajo": None},
        {**base, "resultado": "x" * 201},
        {**base, "extra": 1},
        {**base, "empleados": [{"id_empleado": 1}, {"id_empleado": 1}]},
        {**base, "empleados": [{"id_empleado": 1}, {"id_empleado": UNKNOWN_ID}]},
        {**base, "empleados": [{"id_empleado": 1, "horas_trabajadas": -1}]},
        {**base, "empleados": [{"id_empleado": 1, "horas_trabajadas": 1000}]},
        {**base, "empleados": [{"id_empleado": 1, "horas_trabajadas": "1.234"}]},
        {**base, "empleados": [{"id_empleado": 0}]},
        {**base, "empleados": [{"id_empleado": 1, "extra": 1}]},
    ]
    for body in invalid_payloads:
        response = api_client.post("/api/v1/maintenance-interventions", json=body)
        assert response.status_code == 422, (body, response.text)

    # El empleado 4 pertenece al hotel 2 y la incidencia al hotel 1: rollback total.
    failed = api_client.post(
        "/api/v1/maintenance-interventions",
        json={
            **base,
            "descripcion_trabajo": f"Fallida {suffix}",
            "empleados": [{"id_empleado": 1, "horas_trabajadas": 2}, {"id_empleado": 4}],
        },
    )
    assert failed.status_code == 409
    listed_after_failure = api_client.get(
        "/api/v1/maintenance-interventions", params={"id_incidencia": incident_id}
    ).json()
    assert listed_after_failure == []

    created = api_client.post("/api/v1/maintenance-interventions", json=base)
    assert created.status_code == 201, created.text
    data = created.json()
    intervention_id = data["id_intervencion"]
    assert data["id_incidencia"] == incident_id
    assert data["id_hotel"] == 1
    assert data["descripcion_trabajo"] == f"Trabajo {suffix}"
    assert _instant(data["fecha_inicio"]) == datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    assert _instant(data["fecha_fin"]) == datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    assert data["resultado"] == "Pendiente de revisión"
    assert [item["id_empleado"] for item in data["empleados"]] == [1, 2]
    assert _hours(data["empleados"][0]["horas_trabajadas"]) == Decimal("4.5")
    assert data["empleados"][1]["horas_trabajadas"] is None

    assert api_client.get(f"/api/v1/maintenance-interventions/{intervention_id}").status_code == 200
    assert api_client.get(f"/api/v1/maintenance-interventions/{UNKNOWN_ID}").status_code == 404
    seed = api_client.get("/api/v1/maintenance-interventions/1")
    assert seed.status_code == 200
    assert seed.json()["empleados"][0]["id_empleado"] == 3

    by_incident = api_client.get(
        "/api/v1/maintenance-interventions", params={"id_incidencia": incident_id}
    ).json()
    assert [item["id_intervencion"] for item in by_incident] == [intervention_id]
    by_employee = api_client.get(
        "/api/v1/maintenance-interventions",
        params={"id_empleado": 1, "id_hotel": 1, "q": suffix},
    ).json()
    assert [item["id_intervencion"] for item in by_employee] == [intervention_id]
    assert [item["id_empleado"] for item in by_employee[0]["empleados"]] == [1, 2]

    assert [item["id_intervencion"] for item in api_client.get(
        "/api/v1/maintenance-interventions", params={"id_hotel": 3, "id_empleado": 9}
    ).json()] == [2]

    for params in (
        {"id_incidencia": UNKNOWN_ID},
        {"id_empleado": UNKNOWN_ID},
        {"id_hotel": UNKNOWN_ID},
    ):
        assert (
            api_client.get("/api/v1/maintenance-interventions", params=params).status_code == 404
        )
    assert api_client.get("/api/v1/maintenance-interventions", params={"limit": 0}).status_code == 422

    assert (
        api_client.patch(f"/api/v1/maintenance-interventions/{intervention_id}", json={}).status_code
        == 422
    )
    for body in (
        {"descripcion_trabajo": None},
        {"empleados": None},
        {"fecha_fin": "2026-11-30T09:59:59Z"},
        {"fecha_fin": "2099-01-01T00:00:00"},
        {"resultado": "x" * 201},
        {"empleados": [{"id_empleado": 1}, {"id_empleado": 1}]},
        {"empleados": [{"id_empleado": UNKNOWN_ID}]},
        {"extra": 1},
    ):
        response = api_client.patch(
            f"/api/v1/maintenance-interventions/{intervention_id}", json=body
        )
        assert response.status_code == 422, (body, response.text)
    assert (
        api_client.patch(
            f"/api/v1/maintenance-interventions/{UNKNOWN_ID}", json={"resultado": "X"}
        ).status_code
        == 404
    )

    closed = api_client.patch(
        f"/api/v1/maintenance-interventions/{intervention_id}",
        json={"fecha_fin": "2026-12-01T13:00:00Z", "resultado": "Completado"},
    )
    assert closed.status_code == 200, closed.text
    assert closed.json()["resultado"] == "Completado"
    assert _instant(closed.json()["fecha_fin"]) == datetime(
        2026, 12, 1, 13, 0, tzinfo=timezone.utc
    )
    assert [item["id_empleado"] for item in closed.json()["empleados"]] == [1, 2]

    replaced = api_client.patch(
        f"/api/v1/maintenance-interventions/{intervention_id}",
        json={"empleados": [{"id_empleado": 2, "horas_trabajadas": 3}]},
    )
    assert replaced.status_code == 200, replaced.text
    assert [item["id_empleado"] for item in replaced.json()["empleados"]] == [2]
    assert _hours(replaced.json()["empleados"][0]["horas_trabajadas"]) == Decimal("3")

    # Reemplazo con un empleado de otro hotel: rollback conserva la asignación previa.
    bad_replace = api_client.patch(
        f"/api/v1/maintenance-interventions/{intervention_id}",
        json={"empleados": [{"id_empleado": 2}, {"id_empleado": 4}]},
    )
    assert bad_replace.status_code == 409
    after_bad_replace = api_client.get(
        f"/api/v1/maintenance-interventions/{intervention_id}"
    ).json()
    assert [item["id_empleado"] for item in after_bad_replace["empleados"]] == [2]
    assert _hours(after_bad_replace["empleados"][0]["horas_trabajadas"]) == Decimal("3")

    bad_unknown_replace = api_client.patch(
        f"/api/v1/maintenance-interventions/{intervention_id}",
        json={"empleados": [{"id_empleado": UNKNOWN_ID}]},
    )
    assert bad_unknown_replace.status_code == 422
    assert [
        item["id_empleado"]
        for item in api_client.get(
            f"/api/v1/maintenance-interventions/{intervention_id}"
        ).json()["empleados"]
    ] == [2]

    cleared = api_client.patch(
        f"/api/v1/maintenance-interventions/{intervention_id}", json={"empleados": []}
    )
    assert cleared.status_code == 200, cleared.text
    assert cleared.json()["empleados"] == []

    # ---- Asignaciones individuales ----
    base_assign = f"/api/v1/maintenance-interventions/{intervention_id}/employees"
    assert (
        api_client.post(
            f"/api/v1/maintenance-interventions/{UNKNOWN_ID}/employees",
            json={"id_empleado": 1},
        ).status_code
        == 404
    )
    assert api_client.post(base_assign, json={"id_empleado": UNKNOWN_ID}).status_code == 422
    assert api_client.post(base_assign, json={"id_empleado": 0}).status_code == 422
    assert api_client.post(base_assign, json={"id_empleado": 1, "horas_trabajadas": -1}).status_code == 422
    assert api_client.post(base_assign, json={"id_empleado": 1, "extra": 1}).status_code == 422

    added = api_client.post(base_assign, json={"id_empleado": 1, "horas_trabajadas": "2.50"})
    assert added.status_code == 201, added.text
    assert added.json()["id_empleado"] == 1
    assert _hours(added.json()["horas_trabajadas"]) == Decimal("2.5")

    duplicate = api_client.post(base_assign, json={"id_empleado": 1})
    assert duplicate.status_code == 409
    wrong_hotel_add = api_client.post(base_assign, json={"id_empleado": 4})
    assert wrong_hotel_add.status_code == 409
    assert [
        item["id_empleado"]
        for item in api_client.get(
            f"/api/v1/maintenance-interventions/{intervention_id}"
        ).json()["empleados"]
    ] == [1]

    assignment_url = f"{base_assign}/1"
    assert (
        api_client.patch(
            f"/api/v1/maintenance-interventions/{UNKNOWN_ID}/employees/1",
            json={"horas_trabajadas": 1},
        ).status_code
        == 404
    )
    assert api_client.patch(f"{base_assign}/2", json={"horas_trabajadas": 1}).status_code == 404
    assert api_client.patch(assignment_url, json={}).status_code == 422
    assert api_client.patch(assignment_url, json={"horas_trabajadas": -1}).status_code == 422
    assert api_client.patch(assignment_url, json={"horas_trabajadas": 1000}).status_code == 422
    assert api_client.patch(assignment_url, json={"horas_trabajadas": 1, "extra": 1}).status_code == 422

    hours_updated = api_client.patch(assignment_url, json={"horas_trabajadas": "7.25"})
    assert hours_updated.status_code == 200, hours_updated.text
    assert _hours(hours_updated.json()["horas_trabajadas"]) == Decimal("7.25")

    hours_cleared = api_client.patch(assignment_url, json={"horas_trabajadas": None})
    assert hours_cleared.status_code == 200, hours_cleared.text
    assert hours_cleared.json()["horas_trabajadas"] is None

    assert (
        api_client.delete(f"/api/v1/maintenance-interventions/{UNKNOWN_ID}/employees/1").status_code
        == 404
    )
    assert api_client.delete(f"{base_assign}/2").status_code == 404
    removed = api_client.delete(assignment_url)
    assert removed.status_code == 204
    assert api_client.delete(assignment_url).status_code == 404
    assert (
        api_client.get(f"/api/v1/maintenance-interventions/{intervention_id}").json()["empleados"]
        == []
    )

    # ---- Borrado en cascada de asignaciones ----
    assert api_client.post(base_assign, json={"id_empleado": 1}).status_code == 201
    assert api_client.delete(f"/api/v1/maintenance-interventions/{intervention_id}").status_code == 204
    assert api_client.get(f"/api/v1/maintenance-interventions/{intervention_id}").status_code == 404
    assert api_client.delete(f"/api/v1/maintenance-interventions/{intervention_id}").status_code == 404
    assert api_client.delete(assignment_url).status_code == 404
    with pool.connection() as conn:
        remaining = conn.execute(
            "SELECT 1 FROM intervencion_empleado WHERE id_intervencion = %s",
            (intervention_id,),
        ).fetchall()
    assert remaining == []

    assert api_client.delete(f"/api/v1/incidents/{incident_id}").status_code == 204
