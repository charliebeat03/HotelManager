from fastapi import APIRouter, HTTPException, Path, Query, status

from ...db import pool
from . import service
from .schemas import PersonCreate, PersonRead, PersonUpdate
from ..catalog.errors import ServiceError

router=APIRouter(prefix="/people",tags=["Personas y huéspedes"])


def _raise(exc):
    raise HTTPException(status_code=exc.status_code,detail=exc.detail) from exc


@router.get("",response_model=list[PersonRead])
def list_people(q:str|None=Query(None,max_length=120),limit:int=Query(50,ge=1,le=200),offset:int=Query(0,ge=0)):
    with pool.connection() as conn: return service.list_people(conn,q,limit,offset)


@router.get("/{person_id}",response_model=PersonRead)
def get_person(person_id:int=Path(gt=0)):
    try:
        with pool.connection() as conn: return service.get_person(conn,person_id)
    except ServiceError as exc: _raise(exc)


@router.post("",status_code=status.HTTP_201_CREATED,response_model=PersonRead)
def create_person(payload:PersonCreate):
    try:
        with pool.connection() as conn: return service.create_person(conn,payload)
    except ServiceError as exc: _raise(exc)


@router.patch("/{person_id}",response_model=PersonRead)
def update_person(payload:PersonUpdate,person_id:int=Path(gt=0)):
    try:
        with pool.connection() as conn: return service.update_person(conn,person_id,payload)
    except ServiceError as exc: _raise(exc)
