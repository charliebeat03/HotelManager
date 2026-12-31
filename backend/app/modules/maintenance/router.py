from fastapi import APIRouter

from .routers import (
    equipment,
    equipment_types,
    facility_types,
    facilities,
    incidents,
    interventions,
)

router = APIRouter()
# Los routers de tipos se registran antes para que `/facilities/types` y
# `/equipment/types` no se interpreten como identificadores numéricos.
router.include_router(facility_types.router)
router.include_router(facilities.router)
router.include_router(equipment_types.router)
router.include_router(equipment.router)
router.include_router(incidents.router)
router.include_router(interventions.router)
