from fastapi import APIRouter

from .endpoints import clients, dashboard, health, hotels, reservations, room_rates
from ...modules.employees.router import router as employees_router
from ...modules.maintenance.router import router as maintenance_router
from ...modules.services.router import router as services_router
from ...modules.catalog.router import router as catalog_router
from ...modules.people.router import router as people_router
from ...modules.finance.router import router as finance_router
from ...modules.auth.router import router as auth_router

api_router = APIRouter()
api_router.include_router(health.router, tags=["Sistema"])
api_router.include_router(auth_router)
api_router.include_router(dashboard.router)
api_router.include_router(hotels.router, prefix="/hotels", tags=["Hoteles y catálogo"])
api_router.include_router(room_rates.router, prefix="/hotels", tags=["Tarifas de habitaciones"])
api_router.include_router(reservations.router, prefix="/reservations", tags=["Reservas"])
api_router.include_router(clients.router, prefix="/clients", tags=["Clientes y personas"])
# Los módulos agrupan sus propios routers y prefijos; no añadir prefijos aquí.
api_router.include_router(employees_router)
api_router.include_router(maintenance_router)
api_router.include_router(services_router)
api_router.include_router(catalog_router)
api_router.include_router(people_router)
api_router.include_router(finance_router)
