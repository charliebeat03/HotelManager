from contextlib import asynccontextmanager
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from .core.config import settings

pool = ConnectionPool(
    conninfo=settings.database_url,
    min_size=1,
    max_size=10,
    kwargs={"row_factory": dict_row},
    open=False,
)


@asynccontextmanager
async def lifespan_pool():
    pool.open(wait=True)
    try:
        yield
    finally:
        pool.close()
