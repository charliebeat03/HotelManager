from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.modules.services.schemas import (
    CategoryCreate, CategoryUpdate, ServiceCreate, ServiceUpdate,
    HotelServiceCreate, HotelServiceUpdate, ServiceRateCreate,
    ServiceRequestCreate, ServiceRequestUpdate,
)


def test_category_and_service_schemas_are_strict_and_trim_text():
    assert CategoryCreate.model_validate({"nombre": "  Spa  "}).nombre == "Spa"
    with pytest.raises(ValidationError):
        CategoryCreate.model_validate({"nombre": " "})
    with pytest.raises(ValidationError):
        CategoryCreate.model_validate({"nombre": "x" * 61})
    with pytest.raises(ValidationError):
        CategoryUpdate.model_validate({})
    with pytest.raises(ValidationError):
        CategoryUpdate.model_validate({"nombre": None})
    with pytest.raises(ValidationError):
        ServiceCreate.model_validate({"id_categoria_servicio": 0, "nombre": "Masaje"})
    with pytest.raises(ValidationError):
        ServiceUpdate.model_validate({"id_categoria_servicio": None})


def test_hotel_service_payloads_allow_only_valid_reference_shapes():
    assert HotelServiceCreate.model_validate({"id_servicio": 1}).activo is True
    assert HotelServiceUpdate.model_validate({"id_instalacion": None}).id_instalacion is None
    with pytest.raises(ValidationError):
        HotelServiceUpdate.model_validate({})


def test_service_rate_validates_amount_and_inclusive_range():
    payload = ServiceRateCreate.model_validate({
        "id_servicio": 1, "id_moneda": 1, "unidad_cobro": "HORA",
        "precio": "12.50", "fecha_inicio": "2026-01-01", "fecha_fin": "2026-01-31",
    })
    assert payload.precio == Decimal("12.50")
    with pytest.raises(ValidationError):
        ServiceRateCreate.model_validate({
            "id_servicio": 1, "id_moneda": 1, "unidad_cobro": "HORA",
            "precio": "-1", "fecha_inicio": "2026-01-01",
        })
    with pytest.raises(ValidationError):
        ServiceRateCreate.model_validate({
            "id_servicio": 1, "id_moneda": 1, "unidad_cobro": "INVALID",
            "precio": "1", "fecha_inicio": "2026-01-01",
        })
    with pytest.raises(ValidationError):
        ServiceRateCreate.model_validate({
            "id_servicio": 1, "id_moneda": 1, "unidad_cobro": "HORA",
            "precio": "1", "fecha_inicio": "2026-02-01", "fecha_fin": "2026-01-01",
        })


def test_service_request_payloads_validate_quantity_and_state():
    assert ServiceRequestCreate.model_validate({"id_reserva": 1, "id_servicio": 1}).cantidad == Decimal("1.00")
    with pytest.raises(ValidationError):
        ServiceRequestCreate.model_validate({"id_reserva": 1, "id_servicio": 1, "cantidad": 0})
    with pytest.raises(ValidationError):
        ServiceRequestUpdate.model_validate({})
    with pytest.raises(ValidationError):
        ServiceRequestUpdate.model_validate({"estado": "PAGADO"})
    with pytest.raises(ValidationError):
        ServiceRequestUpdate.model_validate({"cantidad": None})
