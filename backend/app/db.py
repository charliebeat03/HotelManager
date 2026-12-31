from contextlib import asynccontextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .core.config import settings
from .core.database_bootstrap import ensure_database_exists

pool = ConnectionPool(
    conninfo=settings.database_url,
    min_size=settings.db_pool_min_size,
    max_size=settings.db_pool_max_size,
    timeout=settings.db_pool_timeout_seconds,
    kwargs={"row_factory": dict_row},
    open=False,
)


@asynccontextmanager
async def lifespan_pool():
    ensure_database_exists()
    try:
        pool.open(wait=True, timeout=settings.db_pool_timeout_seconds)
        yield
    finally:
        pool.close()
