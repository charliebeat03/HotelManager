from copy import deepcopy

import pytest
from pydantic import ValidationError

from app.api.v1.endpoints.reservations import ReservationCreate


@pytest.fixture
def valid_reservation_payload():
    return {
        "id_hotel": 1,
        "id_cliente": 1,
        "id_moneda": 1,
        "codigo_reserva": "HM-2026-0001",
        "observaciones": "Llegada por la tarde",
        "rooms": [
            {
                "id_habitacion": 101,
                "fecha_entrada": "2026-12-10",
                "fecha_salida": "2026-12-13",
                "precio_noche_acordado": "85.00",
            }
        ],
        "guests": [
            {"id_persona": 12, "es_titular": True},
            {"id_persona": 13, "es_titular": False},
        ],
        "assignments": [
            {"id_habitacion": 101, "id_persona": 12},
            {"id_habitacion": 101, "id_persona": 13},
        ],
    }


def test_accepts_valid_reservation_payload(valid_reservation_payload):
    reservation = ReservationCreate.model_validate(valid_reservation_payload)

    assert reservation.id_hotel == 1
    assert len(reservation.rooms) == 1
    assert len(reservation.guests) == 2
    assert len(reservation.assignments) == 2


def test_rejects_room_with_departure_before_or_equal_to_arrival(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["rooms"][0]["fecha_salida"] = "2026-12-10"

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)


def test_rejects_duplicate_room_ids(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["rooms"].append(
        {
            "id_habitacion": 101,
            "fecha_entrada": "2026-12-15",
            "fecha_salida": "2026-12-17",
            "precio_noche_acordado": "90.00",
        }
    )

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)


def test_rejects_duplicate_guest_ids(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["guests"].append({"id_persona": 12, "es_titular": False})

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)


def test_rejects_more_than_one_primary_guest(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["guests"][1]["es_titular"] = True

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)


@pytest.mark.parametrize(
    "assignment",
    [
        {"id_habitacion": 999, "id_persona": 12},
        {"id_habitacion": 101, "id_persona": 999},
    ],
)
def test_rejects_assignment_outside_reservation(valid_reservation_payload, assignment):
    payload = deepcopy(valid_reservation_payload)
    payload["assignments"].append(assignment)

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)


@pytest.mark.parametrize("field", ["id_hotel", "id_cliente", "id_moneda"])
def test_rejects_non_positive_foreign_ids(valid_reservation_payload, field):
    payload = deepcopy(valid_reservation_payload)
    payload[field] = 0

    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)

def test_accepts_independent_dates_for_different_rooms(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["rooms"].append({
        "id_habitacion": 102,
        "fecha_entrada": "2026-12-15",
        "fecha_salida": "2026-12-18",
        "precio_noche_acordado": "95.00",
    })
    reservation = ReservationCreate.model_validate(payload)
    assert reservation.rooms[0].fecha_entrada != reservation.rooms[1].fecha_entrada


def test_rejects_guest_assigned_to_more_than_one_room(valid_reservation_payload):
    payload = deepcopy(valid_reservation_payload)
    payload["rooms"].append({
        "id_habitacion": 102,
        "fecha_entrada": "2026-12-15",
        "fecha_salida": "2026-12-18",
        "precio_noche_acordado": "95.00",
    })
    payload["assignments"] = [
        {"id_habitacion": 101, "id_persona": 12},
        {"id_habitacion": 102, "id_persona": 12},
    ]
    with pytest.raises(ValidationError):
        ReservationCreate.model_validate(payload)
