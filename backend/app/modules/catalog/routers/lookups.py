from fastapi import APIRouter, Query

from ....db import pool
from .. import repository

router=APIRouter(tags=["Catálogos de referencia"])


@router.get("/cities")
def list_cities(q:str|None=Query(None,max_length=120),limit:int=Query(100,ge=1,le=200),offset:int=Query(0,ge=0)):
    with pool.connection() as conn:
        return repository.list_cities(conn,q,limit,offset)


@router.get("/hotel-categories")
def list_hotel_categories():
    with pool.connection() as conn:
        return repository.list_hotel_categories(conn)


@router.get("/currencies")
def list_currencies(q:str|None=Query(None,max_length=120),limit:int=Query(100,ge=1,le=200),offset:int=Query(0,ge=0)):
    with pool.connection() as conn:
        return repository.list_currencies(conn,q,limit,offset)
