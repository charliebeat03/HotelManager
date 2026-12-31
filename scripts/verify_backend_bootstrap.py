"""Smoke-test first-run backend bootstrap against a disposable PostgreSQL database."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient  # noqa: E402
from app.db import pool  # noqa: E402
from app.main import app  # noqa: E402


def main() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200, response.text
        assert response.json() == {"status": "ok", "database": "connected"}

        with pool.connection() as connection:
            result = connection.execute(
                """
                SELECT
                    (SELECT count(*) FROM information_schema.tables
                     WHERE table_schema='public' AND table_type='BASE TABLE') AS tables,
                    (SELECT count(*) FROM information_schema.columns
                     WHERE table_schema='public') AS columns,
                    (SELECT count(*) FROM information_schema.views
                     WHERE table_schema='public') AS views
                """
            ).fetchone()
        assert result["tables"] == 36, result
        assert result["columns"] == 206, result
        assert result["views"] == 4, result

    print("OK: first-run bootstrap created the database, loaded schema and seed, and passed health checks.")


if __name__ == "__main__":
    main()
