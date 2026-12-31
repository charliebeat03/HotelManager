from pydantic import ValidationError
import pytest

from app.modules.catalog.schemas import (
    HotelCreate, HotelUpdate, RoomTypeCreate, RoomTypeUpdate,
    RoomCreate, RoomUpdate, HotelCurrencyCreate, HotelCurrencyUpdate, RoomRateUpdate,
)


def test_hotel_schemas_validate_required_fields_and_email():
    valid = HotelCreate.model_validate({
        "nombre": "Hotel de prueba", "id_ciudad": 1, "id_categoria_hotel": 1,
        "direccion": "Calle 1", "email": "hotel@example.org",
    })
    assert valid.activo is True
    with pytest.raises(ValidationError):
        HotelCreate.model_validate({
            "nombre": "Hotel", "id_ciudad": 1, "id_categoria_hotel": 1,
            "direccion": "Calle", "email": "incorrecto",
        })
    with pytest.raises(ValidationError):
        HotelUpdate.model_validate({})
    with pytest.raises(ValidationError):
        HotelUpdate.model_validate({"id_ciudad": None})


def test_room_type_and_room_schemas_enforce_database_ranges():
    assert RoomTypeCreate.model_validate({"nombre": "Suite", "capacidad_maxima": 4}).capacidad_maxima == 4
    with pytest.raises(ValidationError):
        RoomTypeCreate.model_validate({"nombre": "Suite", "capacidad_maxima": 0})
    with pytest.raises(ValidationError):
        RoomTypeUpdate.model_validate({})
    with pytest.raises(ValidationError):
        RoomCreate.model_validate({"id_tipo_habitacion": 1, "numero": "A" * 11})
    with pytest.raises(ValidationError):
        RoomUpdate.model_validate({"estado": "RESERVADA"})


def test_currency_and_rate_patch_schemas_are_strict():
    assert HotelCurrencyCreate.model_validate({"id_moneda": 1}).es_principal is False
    with pytest.raises(ValidationError):
        HotelCurrencyUpdate.model_validate({})
    assert RoomRateUpdate.model_validate({"fecha_fin": None}).fecha_fin is None
    with pytest.raises(ValidationError):
        RoomRateUpdate.model_validate({"precio_noche": "-1.00"})
