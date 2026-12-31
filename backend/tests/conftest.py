import secrets

import pytest
from fastapi.testclient import TestClient

from app.db import pool
from app.main import app
from app.modules.auth.service import hash_password


@pytest.fixture(scope="session")
def api_client():
    with TestClient(app) as client:
        test_password = "integration-" + secrets.token_urlsafe(16)
        with pool.connection() as conn:
            user = conn.execute(
                """
                INSERT INTO usuario
                    (nombre, email, password_hash, activo, debe_cambiar_password)
                VALUES ('QA Integration', 'qa@hotelmanager.test', %s, true, false)
                ON CONFLICT (email) DO UPDATE
                SET password_hash = EXCLUDED.password_hash, activo = true
                RETURNING id_usuario
                """,
                (hash_password(test_password),),
            ).fetchone()
            conn.execute("DELETE FROM usuario_hotel WHERE id_usuario = %s", (user["id_usuario"],))
            hotels = conn.execute("SELECT id_hotel FROM hotel ORDER BY id_hotel").fetchall()
            for hotel in hotels:
                conn.execute(
                    """
                    INSERT INTO usuario_hotel (id_usuario, id_hotel, rol, activo)
                    VALUES (%s, %s, 'ADMIN_CADENA', true)
                    """,
                    (user["id_usuario"], hotel["id_hotel"]),
                )

        response = client.post(
            "/api/v1/auth/login",
            json={"email": "qa@hotelmanager.test", "password": test_password},
        )
        assert response.status_code == 200, response.text
        client.headers.update({"Authorization": f"Bearer {response.json()['access_token']}"})
        yield client
