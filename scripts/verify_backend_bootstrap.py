"""Smoke-test first-run backend bootstrap against a disposable PostgreSQL database."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import psycopg  # noqa: E402
from psycopg.conninfo import conninfo_to_dict, make_conninfo  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database_bootstrap import ensure_database_exists  # noqa: E402
from app.db import pool  # noqa: E402
from app.main import app  # noqa: E402


def main() -> None:
    target_name = conninfo_to_dict(settings.database_url)["dbname"]
    admin_conninfo = make_conninfo(
        settings.database_url,
        dbname=settings.database_admin_db,
    )
    with psycopg.connect(admin_conninfo) as admin:
        exists = admin.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (target_name,),
        ).fetchone()
    assert exists is None, "The bootstrap smoke-test database must not exist before first startup"

    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200, response.text
        assert response.json() == {"status": "ok", "database": "connected"}

        with pool.connection() as connection:
            result = connection.execute(
                """
                SELECT
                    (SELECT count(*) FROM information_schema.tables
                     WHERE table_schema='public' AND table_type='BASE TABLE' AND table_name NOT IN ('schema_migrations', 'usuario', 'usuario_hotel', 'sesion_usuario', 'auth_login_attempt', 'hotel_cliente', 'hotel_persona')) AS tables,
                    (SELECT count(*) FROM information_schema.columns
                     WHERE table_schema='public'
                       AND table_name IN (
                           SELECT table_name FROM information_schema.tables
                           WHERE table_schema='public' AND table_type='BASE TABLE' AND table_name NOT IN ('schema_migrations', 'usuario', 'usuario_hotel', 'sesion_usuario', 'auth_login_attempt', 'hotel_cliente', 'hotel_persona')
                       )) AS columns,
                    (SELECT count(*) FROM information_schema.views
                     WHERE table_schema='public') AS views,
                    (SELECT count(*) FROM hotel) AS hotels,
                    (SELECT count(*) FROM schema_migrations WHERE version IN ('0001_financial_integrity.sql', '0002_auth_tenant_isolation.sql')) AS migrations
                """
            ).fetchone()
        assert result["tables"] == 36, result
        assert result["columns"] == 207, result  # 206 reference columns + id_factura_rectificada migration column
        assert result["views"] == 4, result
        assert result["hotels"] > 0, "The first-run bootstrap must load fictitious seed data"
        assert result["migrations"] == 2, result

    # Idempotence: the existing DB is detected and its data remains unchanged.
    assert ensure_database_exists() is False
    with psycopg.connect(settings.database_url) as connection:
        hotels_after_second_check = connection.execute(
            "SELECT count(*) FROM hotel"
        ).fetchone()[0]
    assert hotels_after_second_check == result["hotels"]

    print("OK: first-run bootstrap created the DB, loaded schema and seed, and left an existing DB untouched.")


if __name__ == "__main__":
    main()
