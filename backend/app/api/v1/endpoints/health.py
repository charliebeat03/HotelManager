from fastapi import APIRouter
from ....db import pool

router = APIRouter()


@router.get("/health", summary="Estado de la API y PostgreSQL")
def health_check():
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "database": "connected"}
    except Exception:
        return {"status": "degraded", "database": "unavailable"}
