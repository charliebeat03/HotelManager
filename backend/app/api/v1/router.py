from fastapi import APIRouter
from .endpoints import health, hotels, reservations

api_router = APIRouter()
api_router.include_router(health.router, tags=["Sistema"])
api_router.include_router(hotels.router, prefix="/hotels", tags=["Hoteles y catálogo"])
api_router.include_router(reservations.router, prefix="/reservations", tags=["Reservas"])
