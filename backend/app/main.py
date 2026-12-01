from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .db import lifespan_pool
from .api.v1.router import api_router

app = FastAPI(title=settings.app_name, version="0.1.0", description="API del sistema académico HotelManager", lifespan=lambda app: lifespan_pool())
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["Sistema"])
def root():
    return {"name": settings.app_name, "version": app.version, "docs": "/docs"}
