from datetime import date, time

import pytest
from pydantic import ValidationError

from app.modules.employees.schemas import (
    DepartmentCreate,
    DepartmentUpdate,
    EmployeeCreate,
    EmployeeUpdate,
    PositionCreate,
    PositionUpdate,
    ScheduleCreate,
    ScheduleUpdate,
)


def valid_employee_payload():
    return {
        "id_persona": 8,
        "id_hotel": 1,
        "id_cargo": 1,
        "codigo_empleado": "EMP-TEST-001",
        "fecha_contratacion": "2025-01-15",
    }


def valid_schedule_payload():
    return {
        "id_empleado": 1,
        "dia_semana": 6,
        "hora_inicio": "09:00",
        "hora_fin": "17:00",
        "vigente_desde": "2026-01-01",
    }


def test_department_create_strips_whitespace_and_rejects_blank_or_long_names():
    payload = DepartmentCreate.model_validate({"nombre": "  Calidad  ", "descripcion": "  Control "})
    assert payload.nombre == "Calidad"
    assert payload.descripcion == "Control"

    with pytest.raises(ValidationError):
        DepartmentCreate.model_validate({"nombre": "   "})
    with pytest.raises(ValidationError):
        DepartmentCreate.model_validate({"nombre": "x" * 81})
    with pytest.raises(ValidationError):
        DepartmentCreate.model_validate({"nombre": "Calidad", "campo_extra": 1})


def test_department_update_requires_fields_and_rejects_null_name():
    update = DepartmentUpdate.model_validate({"descripcion": None})
    assert "descripcion" in update.model_fields_set
    assert update.descripcion is None

    with pytest.raises(ValidationError):
        DepartmentUpdate.model_validate({})
    with pytest.raises(ValidationError):
        DepartmentUpdate.model_validate({"nombre": None})


def test_position_create_rejects_non_positive_department():
    with pytest.raises(ValidationError):
        PositionCreate.model_validate({"id_departamento": 0, "nombre": "Recepcionista"})

    payload = PositionCreate.model_validate({"id_departamento": 1, "nombre": " Recepcionista "})
    assert payload.nombre == "Recepcionista"


def test_position_update_rejects_null_required_fields_and_empty_patch():
    with pytest.raises(ValidationError):
        PositionUpdate.model_validate({})
    with pytest.raises(ValidationError):
        PositionUpdate.model_validate({"id_departamento": None})
    with pytest.raises(ValidationError):
        PositionUpdate.model_validate({"nombre": None})

    update = PositionUpdate.model_validate({"descripcion": None})
    assert update.descripcion is None


def test_employee_create_accepts_valid_payload():
    payload = EmployeeCreate.model_validate(valid_employee_payload())
    assert payload.fecha_contratacion == date(2025, 1, 15)
    assert payload.fecha_baja is None


@pytest.mark.parametrize(
    "changes",
    [
        {"id_persona": 0},
        {"id_hotel": -1},
        {"id_cargo": 0},
        {"codigo_empleado": "   "},
        {"codigo_empleado": "x" * 21},
        {"fecha_baja": "2025-01-14"},
        {"campo_extra": "no permitido"},
    ],
)
def test_employee_create_rejects_invalid_fields(changes):
    payload = {**valid_employee_payload(), **changes}
    with pytest.raises(ValidationError):
        EmployeeCreate.model_validate(payload)


def test_employee_create_allows_fecha_baja_equal_to_contratacion():
    payload = EmployeeCreate.model_validate({**valid_employee_payload(), "fecha_baja": "2025-01-15"})
    assert payload.fecha_baja == payload.fecha_contratacion


def test_employee_update_supports_clearing_fecha_baja_only():
    update = EmployeeUpdate.model_validate({"fecha_baja": None})
    assert "fecha_baja" in update.model_fields_set
    assert update.fecha_baja is None

    with pytest.raises(ValidationError):
        EmployeeUpdate.model_validate({"id_hotel": None})
    with pytest.raises(ValidationError):
        EmployeeUpdate.model_validate({"fecha_contratacion": None})
    with pytest.raises(ValidationError):
        EmployeeUpdate.model_validate({})


def test_schedule_create_accepts_valid_payload_and_overnight_shift():
    payload = ScheduleCreate.model_validate(valid_schedule_payload())
    assert payload.hora_inicio == time(9, 0)
    assert payload.hora_fin == time(17, 0)

    overnight = ScheduleCreate.model_validate(
        {**valid_schedule_payload(), "hora_inicio": "22:00", "hora_fin": "06:00"}
    )
    assert overnight.hora_fin < overnight.hora_inicio


@pytest.mark.parametrize(
    "changes",
    [
        {"id_empleado": 0},
        {"dia_semana": 0},
        {"dia_semana": 8},
        {"hora_fin": "09:00"},
        {"vigente_hasta": "2025-12-31"},
        {"campo_extra": 1},
    ],
)
def test_schedule_create_rejects_invalid_fields(changes):
    with pytest.raises(ValidationError):
        ScheduleCreate.model_validate({**valid_schedule_payload(), **changes})


def test_schedule_update_rejects_null_required_fields_and_empty_patch():
    with pytest.raises(ValidationError):
        ScheduleUpdate.model_validate({})
    for field in ("id_empleado", "dia_semana", "hora_inicio", "hora_fin", "vigente_desde"):
        with pytest.raises(ValidationError):
            ScheduleUpdate.model_validate({field: None})

    update = ScheduleUpdate.model_validate({"vigente_hasta": None})
    assert update.vigente_hasta is None
