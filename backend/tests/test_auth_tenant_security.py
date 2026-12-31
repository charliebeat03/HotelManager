import hashlib
from uuid import uuid4

import pytest

from app.db import pool
from app.modules.auth.service import hash_password


def _create_account(client, role: str, hotel_ids: list[int]):
    email = f"{role.lower()}-{uuid4().hex}@hotelmanager.test"
    password = "test-only-" + uuid4().hex + "A!"
    with pool.connection() as conn:
        user = conn.execute(
            """
            INSERT INTO usuario (nombre, email, password_hash, activo, debe_cambiar_password)
            VALUES (%s, %s, %s, true, false) RETURNING id_usuario
            """,
            (f"QA {role}", email, hash_password(password)),
        ).fetchone()
        for hotel_id in hotel_ids:
            conn.execute(
                "INSERT INTO usuario_hotel (id_usuario, id_hotel, rol, activo) VALUES (%s, %s, %s, true)",
                (user["id_usuario"], hotel_id, role),
            )
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return email, password, response.json()["access_token"]


def test_anonymous_requests_are_rejected(api_client):
    token = api_client.headers.pop("Authorization")
    try:
        response = api_client.get("/api/v1/hotels")
    finally:
        api_client.headers["Authorization"] = token
    assert response.status_code == 401


def test_role_permissions_block_finance_from_maintenance_and_vice_versa(api_client):
    with pool.connection() as conn:
        hotel_id = conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 1").fetchone()["id_hotel"]
    _, _, maintenance_token = _create_account(api_client, "MANTENIMIENTO", [hotel_id])
    denied = api_client.get("/api/v1/invoices", headers={"Authorization": f"Bearer {maintenance_token}"})
    assert denied.status_code == 403
    allowed = api_client.get("/api/v1/incidents", headers={"Authorization": f"Bearer {maintenance_token}"})
    assert allowed.status_code == 200

    _, _, finance_token = _create_account(api_client, "FINANZAS", [hotel_id])
    denied = api_client.post(
        "/api/v1/incidents",
        headers={"Authorization": f"Bearer {finance_token}"},
        json={"id_habitacion": 1, "titulo": "No autorizado"},
    )
    assert denied.status_code == 403


def test_hotel_row_level_security_hides_other_hotels(api_client):
    with pool.connection() as conn:
        hotel_ids = [
            row["id_hotel"]
            for row in conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 2").fetchall()
        ]
    assert len(hotel_ids) == 2
    _, _, token = _create_account(api_client, "RECEPCION", [hotel_ids[0]])
    headers = {"Authorization": f"Bearer {token}"}
    visible = api_client.get("/api/v1/hotels", headers=headers)
    assert visible.status_code == 200, visible.text
    assert {item["id_hotel"] for item in visible.json()} == {hotel_ids[0]}
    hidden = api_client.get(f"/api/v1/hotels/{hotel_ids[1]}", headers=headers)
    assert hidden.status_code == 404


def test_switching_hotel_changes_database_tenant_scope(api_client):
    with pool.connection() as conn:
        hotel_ids = [
            row["id_hotel"]
            for row in conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 2").fetchall()
        ]
    _, _, token = _create_account(api_client, "RECEPCION", hotel_ids)
    headers = {"Authorization": f"Bearer {token}"}
    switched = api_client.post(
        "/api/v1/auth/switch-hotel", headers=headers, json={"id_hotel": hotel_ids[1]}
    )
    assert switched.status_code == 200, switched.text
    visible = api_client.get("/api/v1/hotels", headers=headers)
    assert visible.status_code == 200
    assert {item["id_hotel"] for item in visible.json()} == {hotel_ids[1]}


def test_logout_and_expired_sessions_are_rejected(api_client):
    with pool.connection() as conn:
        hotel_id = conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 1").fetchone()["id_hotel"]
    _, _, token = _create_account(api_client, "FINANZAS", [hotel_id])
    headers = {"Authorization": f"Bearer {token}"}
    logged_out = api_client.post("/api/v1/auth/logout", headers=headers)
    assert logged_out.status_code == 204
    assert api_client.get("/api/v1/auth/me", headers=headers).status_code == 401

    _, _, expired_token = _create_account(api_client, "FINANZAS", [hotel_id])
    with pool.connection() as conn:
        conn.execute(
            "UPDATE sesion_usuario SET creada_en = now() - interval '2 hours', expira_en = now() - interval '1 minute' WHERE token_hash = %s",
            (hashlib.sha256(expired_token.encode("utf-8")).hexdigest(),),
        )
    assert api_client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {expired_token}"}
    ).status_code == 401


def test_password_change_invalidates_old_password(api_client):
    with pool.connection() as conn:
        hotel_id = conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 1").fetchone()["id_hotel"]
    email, password, token = _create_account(api_client, "FINANZAS", [hotel_id])
    headers = {"Authorization": f"Bearer {token}"}
    new_password = "changed-" + uuid4().hex + "A!"
    changed = api_client.post(
        "/api/v1/auth/password",
        headers=headers,
        json={"current_password": password, "new_password": new_password},
    )
    assert changed.status_code == 204
    assert api_client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    ).status_code == 401
    assert api_client.post(
        "/api/v1/auth/login", json={"email": email, "password": new_password}
    ).status_code == 200


def test_application_role_and_tenant_views_enforce_row_security(api_client):
    with pool.connection() as conn:
        role = conn.execute(
            "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'hotelmanager_app'"
        ).fetchone()
        protected = conn.execute(
            """
            SELECT count(*) AS total
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'public' AND c.relkind = 'r'
              AND c.relname IN (
                'hotel','habitacion','reserva','reserva_habitacion','reserva_huesped',
                'asignacion_huesped_habitacion','empleado','horario_empleado',
                'instalacion','equipamiento','incidencia','intervencion_mantenimiento',
                'intervencion_empleado','hotel_moneda','tarifa_habitacion','hotel_servicio',
                'tarifa_servicio','solicitud_servicio','factura','detalle_factura','pago',
                'cliente','persona','empresa','hotel_cliente','hotel_persona'
              )
              AND c.relrowsecurity AND c.relforcerowsecurity
            """
        ).fetchone()["total"]
        secure_views = conn.execute(
            """
            SELECT count(*) AS total
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'public' AND c.relkind = 'v'
              AND c.reloptions @> ARRAY['security_invoker=true']
            """
        ).fetchone()["total"]
    assert role == {"rolsuper": False, "rolbypassrls": False}
    assert protected == 26
    assert secure_views == 4


def test_finance_records_from_another_hotel_are_not_visible(api_client):
    with pool.connection() as conn:
        hotels = [
            row["id_hotel"]
            for row in conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel LIMIT 2").fetchall()
        ]
        other_invoice = conn.execute(
            """
            SELECT f.id_factura
            FROM factura f JOIN reserva r ON r.id_reserva = f.id_reserva
            WHERE r.id_hotel = %s ORDER BY f.id_factura LIMIT 1
            """,
            (hotels[1],),
        ).fetchone()
    if other_invoice is None:
        pytest.skip('La base de prueba no tiene facturas en el segundo hotel.')
    _, _, token = _create_account(api_client, "FINANZAS", [hotels[0]])
    response = api_client.get(
        f"/api/v1/invoices/{other_invoice['id_factura']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404
