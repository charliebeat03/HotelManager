from fastapi import APIRouter

from .routers import categories, catalog, hotel_services, rates, requests

router = APIRouter()
router.include_router(categories.router)
router.include_router(catalog.router)
router.include_router(hotel_services.router)
router.include_router(rates.router)
router.include_router(requests.router)
