from __future__ import annotations

import hashlib
import os
from pathlib import Path

import psycopg

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"
LOCK_KEY = 7_041_229_032


def apply_migrations(connection: psycopg.Connection) -> list[str]:
    """Apply ordered, checksum-verified SQL migrations exactly once."""
    applied: list[str] = []
    with connection.transaction():
        connection.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_KEY,))
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version varchar(120) PRIMARY KEY,
                checksum char(64) NOT NULL,
                applied_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9][0-9]_*.sql")):
            payload = path.read_bytes()
            checksum = hashlib.sha256(payload).hexdigest()
            previous = connection.execute(
                "SELECT checksum FROM schema_migrations WHERE version = %s",
                (path.name,),
            ).fetchone()
            if previous:
                if previous[0] != checksum:
                    raise RuntimeError(
                        f"El checksum de la migración aplicada {path.name} cambió; "
                        "cree una nueva migración correctiva."
                    )
                continue
            connection.execute(payload.decode("utf-8"), prepare=False)
            connection.execute(
                "INSERT INTO schema_migrations (version, checksum) VALUES (%s, %s)",
                (path.name, checksum),
            )
            applied.append(path.name)
    return applied


def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL es obligatorio para aplicar migraciones.")
    with psycopg.connect(database_url) as connection:
        applied = apply_migrations(connection)
    if applied:
        print("Migraciones aplicadas: " + ", ".join(applied))
    else:
        print("Esquema actualizado; no hay migraciones pendientes.")


if __name__ == "__main__":
    main()
