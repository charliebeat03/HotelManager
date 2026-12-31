from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.modules.maintenance.schemas import (
    EquipmentCreate,
    EquipmentTypeCreate,
    EquipmentTypeUpdate,
    EquipmentUpdate,
    FacilityCreate,
    FacilityTypeCreate,
    FacilityTypeUpdate,
    FacilityUpdate,
    IncidentCreate,
    IncidentUpdate,
    InterventionCreate,
    InterventionEmployeeCreate,
    InterventionEmployeeUpdate,
    InterventionUpdate,
)


def equipment_payload(**changes):
    payload = {
        "id_tipo_equipamiento": 1,
        "id_habitacion": 2,
        "nombre": "Aire acondicionado",
    }
    payload.update(changes)
    return payload


def incident_payload(**changes):
    payload = {
        "id_habitacion": 2,
        "titulo": "Fuga de agua",
        "prioridad": "ALTA",
    }
    payload.update(changes)
    return payload


def intervention_payload(**changes):
    payload = {
        "id_incidencia": 1,
        "descripcion_trabajo": "Revisión general",
        "fecha_inicio": "2026-12-01T10:00:00Z",
        "empleados": [{"id_empleado": 1, "horas_trabajadas": "4.50"}],
    }
    payload.update(changes)
    return payload


# ---------------------------------------------------------------------------
# Tipos y catálogos
# ---------------------------------------------------------------------------


def test_facility_type_schemas_strip_whitespace_and_reject_invalid_payloads():
    created = FacilityTypeCreate.model_validate({"nombre": "  Spa  "})
    assert created.nombre == "Spa"

    for payload in ({"nombre": "   "}, {"nombre": "x" * 61}, {"nombre": "Spa", "extra": 1}, {}):
        with pytest.raises(ValidationError):
            FacilityTypeCreate.model_validate(payload)

    with pytest.raises(ValidationError):
        FacilityTypeUpdate.model_validate({})
    with pytest.raises(ValidationError):
        FacilityTypeUpdate.model_validate({"nombre": None})
    assert FacilityTypeUpdate.model_validate({"nombre": "Spa"}).nombre == "Spa"


def test_equipment_type_schemas_validate_name():
    assert EquipmentTypeCreate.model_validate({"nombre": " Ascensor "}).nombre == "Ascensor"
    with pytest.raises(ValidationError):
        EquipmentTypeCreate.model_validate({"nombre": " "})
    with pytest.raises(ValidationError):
        EquipmentTypeCreate.model_validate({"nombre": "x" * 81})
    with pytest.raises(ValidationError):
        EquipmentTypeUpdate.model_validate({})
    with pytest.raises(ValidationError):
        EquipmentTypeUpdate.model_validate({"nombre": None})


def test_facility_create_validates_capacity_and_lengths():
    payload = FacilityCreate.model_validate(
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": " Restaurante ", "capacidad": 40}
    )
    assert payload.nombre == "Restaurante"
    assert payload.capacidad == 40

    for changes in (
        {"capacidad": 0},
        {"capacidad": -1},
        {"capacidad": 32768},
        {"id_hotel": 0},
        {"id_tipo_instalacion": 0},
        {"nombre": "   "},
        {"nombre": "x" * 101},
        {"ubicacion": "x" * 101},
        {"extra": 1},
    ):
        with pytest.raises(ValidationError):
            FacilityCreate.model_validate(
                {
                    "id_hotel": 1,
                    "id_tipo_instalacion": 1,
                    "nombre": "Restaurante",
                    **changes,
                }
            )

    assert FacilityCreate.model_validate(
        {"id_hotel": 1, "id_tipo_instalacion": 1, "nombre": "Restaurante", "capacidad": None}
    ).capacidad is None


def test_facility_update_requires_fields_and_rejects_null_required():
    update = FacilityUpdate.model_validate({"ubicacion": None, "capacidad": None})
    assert update.ubicacion is None and update.capacidad is None

    with pytest.raises(ValidationError):
        FacilityUpdate.model_validate({})
    for field in ("id_hotel", "id_tipo_instalacion", "nombre"):
        with pytest.raises(ValidationError):
            FacilityUpdate.model_validate({field: None})


# ---------------------------------------------------------------------------
# Equipamiento
# ---------------------------------------------------------------------------


def test_equipment_create_accepts_room_or_facility_location():
    in_room = EquipmentCreate.model_validate(equipment_payload())
    assert in_room.id_habitacion == 2 and in_room.id_instalacion is None
    assert in_room.estado == "OPERATIVO"

    in_facility = EquipmentCreate.model_validate(
        equipment_payload(id_habitacion=None, id_instalacion=8, estado="EN_REPARACION")
    )
    assert in_facility.id_instalacion == 8 and in_facility.id_habitacion is None
    assert in_facility.estado == "EN_REPARACION"


@pytest.mark.parametrize(
    "changes",
    [
        {"id_habitacion": None, "id_instalacion": None},
        {"id_instalacion": 8},
        {"id_tipo_equipamiento": 0},
        {"id_instalacion": 0},
        {"id_habitacion": 0},
        {"nombre": "   "},
        {"nombre": "x" * 101},
        {"marca": "x" * 61},
        {"modelo": "x" * 61},
        {"numero_serie": "x" * 61},
        {"estado": "ROTO"},
        {"fecha_adquisicion": "2026-13-01"},
        {"extra": 1},
        {"id_tipo_equipamiento": None},
        {"nombre": None},
    ],
)
def test_equipment_create_rejects_invalid_payloads(changes):
    with pytest.raises(ValidationError):
        EquipmentCreate.model_validate(equipment_payload(**changes))


def test_equipment_create_requires_exactly_one_location():
    base = equipment_payload()
    no_location = {**base, "id_habitacion": None}
    with pytest.raises(ValidationError, match="instalación o en una habitación"):
        EquipmentCreate.model_validate(no_location)
    both = {**base, "id_instalacion": 8}
    with pytest.raises(ValidationError, match="instalación o en una habitación"):
        EquipmentCreate.model_validate(both)


def test_equipment_update_allows_clearing_optional_fields_and_null_location():
    update = EquipmentUpdate.model_validate(
        {"marca": None, "modelo": None, "numero_serie": None, "id_instalacion": None}
    )
    assert update.marca is None and update.id_instalacion is None
    assert update.fecha_adquisicion is None and "fecha_adquisicion" not in update.model_fields_set

    with pytest.raises(ValidationError):
        EquipmentUpdate.model_validate({})
    for field in ("id_tipo_equipamiento", "nombre", "estado"):
        with pytest.raises(ValidationError):
            EquipmentUpdate.model_validate({field: None})
    with pytest.raises(ValidationError):
        EquipmentUpdate.model_validate({"estado": "ROTO"})


# ---------------------------------------------------------------------------
# Incidencias
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "location",
    [
        {"id_habitacion": 2},
        {"id_instalacion": 2},
        {"id_equipamiento": 3},
    ],
)
def test_incident_create_accepts_single_affected_element(location):
    payload = incident_payload(id_habitacion=None)
    payload.update(location)
    created = IncidentCreate.model_validate(payload)
    assert created.prioridad == "ALTA"
    assert created.estado == "ABIERTA"
    assert created.fecha_resolucion is None


def test_incident_create_requires_exactly_one_affected_element():
    without = incident_payload(id_habitacion=None)
    with pytest.raises(ValidationError, match="exactamente un elemento"):
        IncidentCreate.model_validate(without)
    with pytest.raises(ValidationError, match="exactamente un elemento"):
        IncidentCreate.model_validate(incident_payload(id_instalacion=2))
    with pytest.raises(ValidationError, match="exactamente un elemento"):
        IncidentCreate.model_validate(incident_payload(id_equipamiento=3))


def test_incident_create_validates_resolution_consistency_and_types():
    resolved = IncidentCreate.model_validate(
        incident_payload(
            estado="RESUELTA", fecha_resolucion="2026-12-31T12:00:00+00:00"
        )
    )
    assert resolved.fecha_resolucion == datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
    assert resolved.fecha_resolucion.tzinfo is not None

    with pytest.raises(ValidationError):
        IncidentCreate.model_validate(
            incident_payload(estado="ABIERTA", fecha_resolucion="2026-12-31T12:00:00Z")
        )
    with pytest.raises(ValidationError):
        IncidentCreate.model_validate(
            incident_payload(estado="RESUELTA", fecha_resolucion="2026-12-31T12:00:00")
        )
    for changes in (
        {"titulo": "   "},
        {"titulo": "x" * 151},
        {"prioridad": "URGENTE"},
        {"estado": "PENDIENTE"},
        {"id_empleado_reporta": 0},
        {"extra": 1},
    ):
        with pytest.raises(ValidationError):
            IncidentCreate.model_validate(incident_payload(**changes))
    # El estado resuelto sin fecha se completa en el servicio, no en el schema.
    assert IncidentCreate.model_validate(incident_payload(estado="CERRADA")).fecha_resolucion is None


def test_incident_update_allows_clearing_nullable_fields_but_not_required():
    update = IncidentUpdate.model_validate(
        {
            "id_habitacion": None,
            "id_instalacion": 2,
            "id_empleado_reporta": None,
            "fecha_resolucion": None,
            "descripcion": None,
        }
    )
    assert update.id_habitacion is None
    assert update.id_instalacion == 2
    assert "fecha_resolucion" in update.model_fields_set

    with pytest.raises(ValidationError):
        IncidentUpdate.model_validate({})
    for field in ("titulo", "prioridad", "estado"):
        with pytest.raises(ValidationError):
            IncidentUpdate.model_validate({field: None})
    with pytest.raises(ValidationError):
        IncidentUpdate.model_validate(
            {"estado": "ABIERTA", "fecha_resolucion": "2026-12-31T12:00:00Z"}
        )


# ---------------------------------------------------------------------------
# Intervenciones
# ---------------------------------------------------------------------------


def test_intervention_create_validates_dates_and_employees():
    created = InterventionCreate.model_validate(
        intervention_payload(
            fecha_fin="2026-12-01T12:00:00Z",
            empleados=[
                {"id_empleado": 1, "horas_trabajadas": "4.50"},
                {"id_empleado": 2},
            ],
        )
    )
    assert created.fecha_fin > created.fecha_inicio
    assert created.empleados[0].horas_trabajadas == Decimal("4.50")
    assert created.empleados[1].horas_trabajadas is None

    with pytest.raises(ValidationError):
        InterventionCreate.model_validate(
            intervention_payload(fecha_fin="2026-12-01T09:59:59Z")
        )
    with pytest.raises(ValidationError):
        InterventionCreate.model_validate(
            intervention_payload(fecha_inicio="2026-12-01T10:00:00")
        )
    with pytest.raises(ValidationError):
        InterventionCreate.model_validate(intervention_payload(fecha_fin="2027-01-01T00:00:00"))
    with pytest.raises(ValidationError, match="más de una vez"):
        InterventionCreate.model_validate(
            intervention_payload(
                empleados=[{"id_empleado": 1}, {"id_empleado": 1, "horas_trabajadas": 2}]
            )
        )
    with pytest.raises(ValidationError):
        InterventionCreate.model_validate(intervention_payload(empleados=[{"id_empleado": 0}]))


@pytest.mark.parametrize(
    "hours",
    ["-0.01", "999.999", "1000", "1.234", "abc"],
)
def test_intervention_hours_bounds(hours):
    with pytest.raises(ValidationError):
        InterventionEmployeeCreate.model_validate({"id_empleado": 1, "horas_trabajadas": hours})


def test_intervention_hours_accepts_valid_decimal_and_null():
    assert (
        InterventionEmployeeCreate.model_validate(
            {"id_empleado": 1, "horas_trabajadas": "999.99"}
        ).horas_trabajadas
        == Decimal("999.99")
    )
    assert (
        InterventionEmployeeCreate.model_validate({"id_empleado": 1}).horas_trabajadas is None
    )
    updated = InterventionEmployeeUpdate.model_validate({"horas_trabajadas": None})
    assert updated.horas_trabajadas is None
    with pytest.raises(ValidationError):
        InterventionEmployeeUpdate.model_validate({})
    with pytest.raises(ValidationError):
        InterventionEmployeeUpdate.model_validate({"horas_trabajadas": -1})
    with pytest.raises(ValidationError):
        InterventionEmployeeCreate.model_validate({"id_empleado": 1, "extra": 1})


def test_intervention_update_requires_fields_and_rejects_null_required():
    update = InterventionUpdate.model_validate(
        {"fecha_fin": None, "resultado": None, "empleados": []}
    )
    assert update.fecha_fin is None
    assert update.empleados == []

    with pytest.raises(ValidationError):
        InterventionUpdate.model_validate({})
    for field in ("descripcion_trabajo", "empleados"):
        with pytest.raises(ValidationError):
            InterventionUpdate.model_validate({field: None})
    with pytest.raises(ValidationError):
        InterventionUpdate.model_validate({"empleados": [{"id_empleado": 1}, {"id_empleado": 1}]})
