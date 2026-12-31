import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.v1.router import api_router
from .core.config import settings
from .db import lifespan_pool

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with lifespan_pool():
        yield


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="API del sistema académico HotelManager",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type", "X-Requested-With"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Do not log exception text/traceback: psycopg errors can contain SQL values
    # and submitted personal data. The error class is enough for initial diagnosis.
    logger.error(
        "Unhandled API exception",
        extra={
            "request_method": request.method,
            "request_path": request.url.path,
            "exception_type": type(exc).__name__,
        },
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor. Consulte el registro técnico."},
    )


@app.get("/", tags=["Sistema"])
def root():
    return {"name": settings.app_name, "version": app.version, "docs": "/docs"}


app.include_router(api_router, prefix=settings.api_v1_prefix)
