from fastapi import APIRouter

from .routers import hotel_inventory, hotels, room_types, lookups

router = APIRouter()
router.include_router(hotels.router)
router.include_router(room_types.router)
router.include_router(hotel_inventory.router)
router.include_router(lookups.router)
