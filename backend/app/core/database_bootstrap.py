from __future__ import annotations

import importlib.util
import logging
import tempfile
from pathlib import Path
from types import ModuleType

import psycopg
from psycopg import errors, sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from .config import settings

logger = logging.getLogger(__name__)

# Stable application-specific advisory lock key. It serializes first startup across
# multiple Uvicorn workers without holding a transaction open during CREATE DATABASE.
_BOOTSTRAP_LOCK_KEY = 7_041_229_031
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_REFERENCE_ARCHIVE = _PROJECT_ROOT / "database" / "source" / "design-sql.tar.gz.b64"


def _database_name() -> str:
    name = conninfo_to_dict(settings.database_url).get("dbname")
    if not name:
        raise RuntimeError("DATABASE_URL debe incluir el nombre de la base de datos")
    if name == settings.database_admin_db:
        raise RuntimeError("DATABASE_URL no puede apuntar a la base administrativa usada para bootstrap")
    return name


def _load_reference_restorer() -> ModuleType:
    script = _PROJECT_ROOT / "database" / "restore_reference.py"
    spec = importlib.util.spec_from_file_location("hotelmanager_reference_restorer", script)
    if spec is None or spec.loader is None:
        raise RuntimeError("No se pudo cargar el restaurador de la fuente SQL de referencia")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _initialize_new_database() -> None:
    if not _REFERENCE_ARCHIVE.is_file():
        raise FileNotFoundError(f"No se encontró el paquete SQL de referencia: {_REFERENCE_ARCHIVE}")

    restorer = _load_reference_restorer()
    with tempfile.TemporaryDirectory(prefix="hotelmanager-bootstrap-") as temporary_directory:
        restored = restorer.restore(_REFERENCE_ARCHIVE, Path(temporary_directory))
        source_by_name = {path.name: path for path in restored}
        schema_sql = source_by_name["hotelmanager.sql"].read_text(encoding="utf-8")
        seed_sql = source_by_name["datos_prueba.sql"].read_text(encoding="utf-8")

        # Trusted, hash-verified project artifacts. They run only against a database
        # created moments ago by this bootstrap operation.
        with psycopg.connect(settings.database_url, autocommit=True) as connection:
            connection.execute(schema_sql, prepare=False)
            connection.execute(seed_sql, prepare=False)

            migration_script = _PROJECT_ROOT / "database" / "apply_migrations.py"
            migration_spec = importlib.util.spec_from_file_location(
                "hotelmanager_migration_runner", migration_script
            )
            if migration_spec is None or migration_spec.loader is None:
                raise RuntimeError("No se pudo cargar el ejecutor de migraciones")
            migration_module = importlib.util.module_from_spec(migration_spec)
            migration_spec.loader.exec_module(migration_module)
            migration_module.apply_migrations(connection)


def ensure_database_exists() -> bool:
    """Create and initialize the configured DB only when it does not already exist.

    Returns True when this call created and initialized the database. Existing
    databases are never modified. Automatic creation is disabled by configuration
    in production and can be disabled for any environment.
    """
    if not settings.auto_create_database:
        return False

    target_name = _database_name()
    admin_conninfo = make_conninfo(
        settings.database_url,
        dbname=settings.database_admin_db,
    )

    with psycopg.connect(admin_conninfo, autocommit=True) as admin:
        admin.execute("SELECT pg_advisory_lock(%s)", (_BOOTSTRAP_LOCK_KEY,))
        try:
            exists = admin.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (target_name,),
            ).fetchone()
            if exists:
                logger.info("PostgreSQL database already exists; bootstrap skipped")
                return False

            logger.info("Creating local PostgreSQL database for first startup")
            admin.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target_name))
            )
            try:
                _initialize_new_database()
            except Exception:
                # This DB was created by this exact invocation and is still protected
                # by the advisory lock. Never drop a pre-existing database.
                try:
                    admin.execute(
                        sql.SQL("DROP DATABASE {}").format(sql.Identifier(target_name))
                    )
                except Exception as cleanup_error:
                    logger.error(
                        "Could not remove incomplete first-run database; error type: %s",
                        type(cleanup_error).__name__,
                    )
                raise
            logger.info("Local PostgreSQL database created and reference schema initialized")
            return True
        except errors.DuplicateDatabase:
            # A database created by an external process is not ours to initialize.
            logger.info("PostgreSQL database was created concurrently; leaving it untouched")
            return False
        except errors.InsufficientPrivilege as exc:
            raise RuntimeError(
                "El usuario PostgreSQL necesita permiso CREATEDB y acceso a la base "
                f"administrativa '{settings.database_admin_db}' para el primer arranque local"
            ) from exc
        finally:
            admin.execute("SELECT pg_advisory_unlock(%s)", (_BOOTSTRAP_LOCK_KEY,))
