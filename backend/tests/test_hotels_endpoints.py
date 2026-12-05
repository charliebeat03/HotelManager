from contextlib import contextmanager

import pytest
from fastapi import HTTPException

from app.api.v1.endpoints import hotels


class FakeCursor:
    def __init__(self, one=None, many=None):
        self.one = one
        self.many = many or []

    def fetchone(self):
        return self.one

    def fetchall(self):
        return self.many


class FakeConnection:
    def __init__(self, hotel_exists=True):
        self.hotel_exists = hotel_exists

    def execute(self, query, params=()):
        if "SELECT 1 FROM hotel" in query:
            return FakeCursor(one=(1,) if self.hotel_exists else None)
        return FakeCursor(many=[])


class FakePool:
    def __init__(self, hotel_exists=True):
        self.connection_instance = FakeConnection(hotel_exists)

    @contextmanager
    def connection(self):
        yield self.connection_instance


def test_rooms_returns_404_when_hotel_does_not_exist(monkeypatch):
    monkeypatch.setattr(hotels, "pool", FakePool(hotel_exists=False))

    with pytest.raises(HTTPException) as error:
        hotels.list_hotel_rooms(999)

    assert error.value.status_code == 404


def test_currencies_returns_404_when_hotel_does_not_exist(monkeypatch):
    monkeypatch.setattr(hotels, "pool", FakePool(hotel_exists=False))

    with pytest.raises(HTTPException) as error:
        hotels.list_hotel_currencies(999)

    assert error.value.status_code == 404


def test_empty_rooms_list_is_not_a_missing_hotel(monkeypatch):
    monkeypatch.setattr(hotels, "pool", FakePool(hotel_exists=True))

    assert hotels.list_hotel_rooms(1) == []


def test_empty_currency_list_is_not_a_missing_hotel(monkeypatch):
    monkeypatch.setattr(hotels, "pool", FakePool(hotel_exists=True))

    assert hotels.list_hotel_currencies(1) == []
