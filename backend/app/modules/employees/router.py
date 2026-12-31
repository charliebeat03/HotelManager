from fastapi import APIRouter

from .routers import departments, employees, positions, schedules

router = APIRouter()
router.include_router(departments.router)
router.include_router(positions.router)
router.include_router(employees.router)
router.include_router(schedules.router)
