from fastapi import APIRouter
from .endpoints import clients, health, hotels, reservations, room_rates

api_router = APIRouter()
api_router.include_router(health.router, tags=["Sistema"])
api_router.include_router(hotels.router, prefix="/hotels", tags=["Hoteles y catálogo"])
api_router.include_router(room_rates.router, prefix="/hotels", tags=["Tarifas de habitaciones"])
api_router.include_router(reservations.router, prefix="/reservations", tags=["Reservas"])
api_router.include_router(clients.router, prefix="/clients", tags=["Clientes y personas"])
