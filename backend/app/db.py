from contextlib import asynccontextmanager, contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .core.config import settings
from .core.database_bootstrap import ensure_database_exists
from .modules.auth.context import current_auth_context

_raw_pool = ConnectionPool(
    conninfo=settings.database_url,
    min_size=settings.db_pool_min_size,
    max_size=settings.db_pool_max_size,
    timeout=settings.db_pool_timeout_seconds,
    kwargs={"row_factory": dict_row},
    open=False,
)


class TenantScopedPool:
    """Set the PostgreSQL application role and tenant context on every checkout."""

    def __init__(self, delegate: ConnectionPool):
        self._delegate = delegate

    @contextmanager
    def connection(self, *args, **kwargs):
        with self._delegate.connection(*args, **kwargs) as connection:
            auth = current_auth_context.get()
            if settings.app_env == "test" and auth is None:
                # Existing integration tests run as a chain administrator against the
                # complete synthetic seed. Production never receives this fallback.
                ids = connection.execute(
                    "SELECT COALESCE(string_agg(id_hotel::text, ','), '') AS ids FROM hotel"
                ).fetchone()["ids"]
                role = "ADMIN_CADENA"
                user_id = ""
            elif auth:
                ids = ",".join(str(item) for item in auth.get("hotel_ids", [auth["id_hotel"]]))
                role = str(auth["rol"])
                user_id = str(auth["id_usuario"])
            else:
                ids = ""
                role = ""
                user_id = ""

            connection.execute("SET LOCAL ROLE hotelmanager_app")
            connection.execute(
                """
                SELECT set_config('app.hotel_ids', %s, true),
                       set_config('app.role', %s, true),
                       set_config('app.user_id', %s, true)
                """,
                (ids, role, user_id),
            )
            yield connection

    def __getattr__(self, name):
        return getattr(self._delegate, name)


pool = TenantScopedPool(_raw_pool)


@asynccontextmanager
async def lifespan_pool():
    ensure_database_exists()
    try:
        pool.open(wait=True, timeout=settings.db_pool_timeout_seconds)
        yield
    finally:
        pool.close()
