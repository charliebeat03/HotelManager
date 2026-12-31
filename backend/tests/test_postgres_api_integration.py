from uuid import uuid4

import pytest


from app.db import pool


def test_api_lifespan_and_database_health(api_client):
    response = api_client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_hotel_subresources_distinguish_missing_hotel(api_client):
    rooms = api_client.get("/api/v1/hotels/2147483647/rooms")
    currencies = api_client.get("/api/v1/hotels/2147483647/currencies")

    assert rooms.status_code == 404
    assert currencies.status_code == 404


def test_reservation_creation_exclusion_and_transaction_rollback(api_client):
    with pool.connection() as conn:
        source = conn.execute(
            """
            SELECT hm.id_hotel, hm.id_moneda, hab.id_habitacion,
                   (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                   (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona
            FROM hotel_moneda hm
            JOIN habitacion hab ON hab.id_hotel = hm.id_hotel
            ORDER BY hm.id_hotel, hab.id_habitacion
            LIMIT 1
            """
        ).fetchone()

    assert source is not None, "Los datos de prueba deben incluir hotel, moneda y habitación"
    reservation_code = f"TST{uuid4().hex[:16]}"
    payload = {
        "id_hotel": source["id_hotel"],
        "id_cliente": source["id_cliente"],
        "id_moneda": source["id_moneda"],
        "codigo_reserva": reservation_code,
        "observaciones": "Prueba de integración PostgreSQL",
        "rooms": [
            {
                "id_habitacion": source["id_habitacion"],
                "fecha_entrada": "2099-01-01",
                "fecha_salida": "2099-01-03",
                "precio_noche_acordado": "1.00",
            }
        ],
        "guests": [{"id_persona": source["id_persona"], "es_titular": True}],
        "assignments": [
            {
                "id_habitacion": source["id_habitacion"],
                "id_persona": source["id_persona"],
            }
        ],
    }

    created = api_client.post("/api/v1/reservations", json=payload)
    assert created.status_code == 201, created.text
    reservation_id = created.json()["id_reserva"]

    detail = api_client.get(f"/api/v1/reservations/{reservation_id}")
    assert detail.status_code == 200
    assert len(detail.json()["rooms"]) == 1
    assert len(detail.json()["guests"]) == 1
    assert len(detail.json()["assignments"]) == 1

    conflicting_payload = {**payload, "codigo_reserva": f"TST{uuid4().hex[:16]}"}
    conflict = api_client.post("/api/v1/reservations", json=conflicting_payload)
    assert conflict.status_code == 409

    with pool.connection() as conn:
        partial = conn.execute(
            "SELECT count(*) AS total FROM reserva WHERE codigo_reserva=%s",
            (conflicting_payload["codigo_reserva"],),
        ).fetchone()

    assert partial["total"] == 0, "La transacción debe revertir el encabezado si falla la asignación de habitación"


def test_hotel_and_reservation_read_queries_execute_against_postgres(api_client):
    hotels_response = api_client.get("/api/v1/hotels")
    assert hotels_response.status_code == 200, hotels_response.text
    hotels = hotels_response.json()
    assert isinstance(hotels, list)

    if hotels:
        hotel_id = hotels[0]["id_hotel"]
        detail = api_client.get(f"/api/v1/hotels/{hotel_id}")
        rooms = api_client.get(f"/api/v1/hotels/{hotel_id}/rooms")
        currencies = api_client.get(f"/api/v1/hotels/{hotel_id}/currencies")

        assert detail.status_code == 200, detail.text
        assert rooms.status_code == 200, rooms.text
        assert currencies.status_code == 200, currencies.text

    reservations = api_client.get("/api/v1/reservations")
    assert reservations.status_code == 200, reservations.text
    assert isinstance(reservations.json(), list)


def test_postgresql_schema_matches_documented_object_counts():
    with pool.connection() as conn:
        counts = conn.execute(
            """
            SELECT
                (SELECT count(*) FROM information_schema.tables
                 WHERE table_schema='public' AND table_type='BASE TABLE'
                   AND table_name NOT IN ('schema_migrations','usuario','usuario_hotel','sesion_usuario','auth_login_attempt','hotel_cliente','hotel_persona')) AS tables,
                (SELECT count(*) FROM information_schema.columns
                 WHERE table_schema='public'
                   AND table_name IN (
                       SELECT table_name FROM information_schema.tables
                       WHERE table_schema='public' AND table_type='BASE TABLE'
                         AND table_name NOT IN ('schema_migrations','usuario','usuario_hotel','sesion_usuario','auth_login_attempt','hotel_cliente','hotel_persona')
                   )) AS columns,
                (SELECT count(*) FROM information_schema.table_constraints
                 WHERE table_schema='public' AND constraint_type='FOREIGN KEY'
                   AND table_name NOT IN ('usuario_hotel','sesion_usuario','hotel_cliente','hotel_persona')) AS foreign_keys,
                (SELECT count(*) FROM pg_proc p
                 JOIN pg_namespace n ON n.oid=p.pronamespace
                 WHERE n.nspname='public' AND p.proname LIKE 'fn_%') AS functions,
                (SELECT count(*) FROM pg_trigger t
                 JOIN pg_class c ON c.oid=t.tgrelid
                 JOIN pg_namespace n ON n.oid=c.relnamespace
                 WHERE n.nspname='public' AND NOT t.tgisinternal
                   AND t.tgname NOT IN ('trg_hotelmanager_hotel_link','trg_hotelmanager_cliente_link','trg_hotelmanager_persona_link')) AS triggers,
                (SELECT count(*) FROM information_schema.views
                 WHERE table_schema='public') AS views
            """
        ).fetchone()

    assert counts == {
        "tables": 36,
        "columns": 207,
        "foreign_keys": 57,
        "functions": 9,
        "triggers": 9,
        "views": 4,
    }


def test_reservation_rejects_room_from_another_hotel(api_client):
    with pool.connection() as conn:
        source = conn.execute(
            """
            SELECT hm.id_hotel, hm.id_moneda,
                   (SELECT id_habitacion FROM habitacion other_room
                    WHERE other_room.id_hotel <> hm.id_hotel
                    ORDER BY other_room.id_habitacion LIMIT 1) AS foreign_room_id,
                   (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                   (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona
            FROM hotel_moneda hm
            WHERE EXISTS (
                SELECT 1 FROM habitacion other_room
                WHERE other_room.id_hotel <> hm.id_hotel
            )
            ORDER BY hm.id_hotel
            LIMIT 1
            """
        ).fetchone()

    if source is None:
        pytest.skip("Los datos de prueba no incluyen habitaciones en hoteles distintos")

    payload = {
        "id_hotel": source["id_hotel"],
        "id_cliente": source["id_cliente"],
        "id_moneda": source["id_moneda"],
        "codigo_reserva": f"XHOTEL{uuid4().hex[:12]}",
        "rooms": [
            {
                "id_habitacion": source["foreign_room_id"],
                "fecha_entrada": "2099-02-01",
                "fecha_salida": "2099-02-03",
                "precio_noche_acordado": "1.00",
            }
        ],
        "guests": [{"id_persona": source["id_persona"], "es_titular": True}],
        "assignments": [
            {
                "id_habitacion": source["foreign_room_id"],
                "id_persona": source["id_persona"],
            }
        ],
    }

    response = api_client.post("/api/v1/reservations", json=payload)
    assert response.status_code == 422, response.text


def test_concurrent_reservations_for_same_room_allow_only_one(api_client):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from fastapi import HTTPException

    from app.api.v1.endpoints.reservations import ReservationCreate, create_reservation

    with pool.connection() as conn:
        source = conn.execute(
            """
            SELECT hm.id_hotel, hm.id_moneda, hab.id_habitacion,
                   (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                   (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona
            FROM hotel_moneda hm
            JOIN habitacion hab ON hab.id_hotel = hm.id_hotel
            ORDER BY hm.id_hotel, hab.id_habitacion
            LIMIT 1
            """
        ).fetchone()

    assert source is not None
    payloads = []
    for _ in range(2):
        payloads.append(
            ReservationCreate.model_validate(
                {
                    "id_hotel": source["id_hotel"],
                    "id_cliente": source["id_cliente"],
                    "id_moneda": source["id_moneda"],
                    "codigo_reserva": f"RACE{uuid4().hex[:14]}",
                    "rooms": [
                        {
                            "id_habitacion": source["id_habitacion"],
                            "fecha_entrada": "2099-04-01",
                            "fecha_salida": "2099-04-04",
                            "precio_noche_acordado": "1.00",
                        }
                    ],
                    "guests": [{"id_persona": source["id_persona"], "es_titular": True}],
                    "assignments": [
                        {
                            "id_habitacion": source["id_habitacion"],
                            "id_persona": source["id_persona"],
                        }
                    ],
                }
            )
        )

    barrier = Barrier(2)

    def attempt(payload):
        barrier.wait(timeout=10)
        try:
            result = create_reservation(payload)
            return ("created", result)
        except HTTPException as exc:
            return ("rejected", exc.status_code)

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(attempt, payload) for payload in payloads]
        results = [future.result(timeout=30) for future in futures]

    assert sorted(result[0] for result in results) == ["created", "rejected"]
    rejected = next(result for result in results if result[0] == "rejected")
    assert rejected[1] == 409


def test_hotel_subresource_lists_are_bounded_and_validate_room_state(api_client):
    with pool.connection() as conn:
        hotel = conn.execute(
            "SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 1"
        ).fetchone()
    assert hotel is not None

    hotel_id = hotel["id_hotel"]
    rooms = api_client.get(f"/api/v1/hotels/{hotel_id}/rooms?limit=1&offset=0")
    currencies = api_client.get(f"/api/v1/hotels/{hotel_id}/currencies?limit=1&offset=0")
    assert rooms.status_code == 200, rooms.text
    assert currencies.status_code == 200, currencies.text
    assert len(rooms.json()) <= 1
    assert len(currencies.json()) <= 1

    assert api_client.get(f"/api/v1/hotels/{hotel_id}/rooms?limit=201").status_code == 422
    assert api_client.get(f"/api/v1/hotels/{hotel_id}/rooms?state=INVALID").status_code == 422
    assert api_client.get(f"/api/v1/hotels/{hotel_id}/currencies?offset=-1").status_code == 422
