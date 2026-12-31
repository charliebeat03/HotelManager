from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, model_validator
from psycopg import IntegrityError

from ....db import pool

router = APIRouter()


class ReservationRoomInput(BaseModel):
    id_habitacion: int = Field(gt=0)
    fecha_entrada: date
    fecha_salida: date
    precio_noche_acordado: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.fecha_salida <= self.fecha_entrada:
            raise ValueError("fecha_salida debe ser posterior a fecha_entrada")
        return self


class ReservationGuestInput(BaseModel):
    id_persona: int = Field(gt=0)
    es_titular: bool = False


class GuestRoomAssignmentInput(BaseModel):
    id_habitacion: int = Field(gt=0)
    id_persona: int = Field(gt=0)


class ReservationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id_hotel: int = Field(gt=0)
    id_cliente: int = Field(gt=0)
    id_moneda: int = Field(gt=0)
    codigo_reserva: str = Field(min_length=3, max_length=20)
    observaciones: str | None = None
    rooms: list[ReservationRoomInput] = Field(min_length=1)
    guests: list[ReservationGuestInput] = Field(min_length=1)
    assignments: list[GuestRoomAssignmentInput] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_payload(self):
        room_ids = [room.id_habitacion for room in self.rooms]
        guest_ids = [guest.id_persona for guest in self.guests]
        if len(room_ids) != len(set(room_ids)):
            raise ValueError("No se puede repetir una habitación dentro de la misma reserva")
        if len(guest_ids) != len(set(guest_ids)):
            raise ValueError("No se puede repetir una persona como huésped")
        if sum(guest.es_titular for guest in self.guests) > 1:
            raise ValueError("Solo puede existir un huésped titular")
        for assignment in self.assignments:
            if assignment.id_habitacion not in room_ids or assignment.id_persona not in guest_ids:
                raise ValueError("Cada asignación debe referenciar una habitación y un huésped incluidos en la reserva")
        return self


@router.get("")
def list_reservations(hotel_id: int | None = None, status_filter: str | None = Query(default=None, alias="status"), limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    filters = []
    params = []
    if hotel_id is not None:
        filters.append("r.id_hotel=%s")
        params.append(hotel_id)
    if status_filter is not None:
        filters.append("r.estado=%s")
        params.append(status_filter)
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    sql = f"""SELECT r.id_reserva, r.codigo_reserva, r.id_hotel, h.nombre AS hotel,
                     r.id_cliente, r.id_moneda, r.fecha_creacion, r.estado, r.observaciones
              FROM reserva r JOIN hotel h ON h.id_hotel=r.id_hotel
              {where_sql}
              ORDER BY r.fecha_creacion DESC, r.id_reserva DESC LIMIT %s OFFSET %s"""
    params.extend((limit, offset))
    with pool.connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@router.get("/{reservation_id}")
def get_reservation(reservation_id: int):
    header_sql = """SELECT r.id_reserva, r.codigo_reserva, r.id_hotel, h.nombre AS hotel,
                           r.id_cliente, r.id_moneda, r.fecha_creacion, r.estado, r.observaciones
                    FROM reserva r JOIN hotel h ON h.id_hotel=r.id_hotel WHERE r.id_reserva=%s"""
    with pool.connection() as conn:
        header = conn.execute(header_sql, (reservation_id,)).fetchone()
        if header is None:
            raise HTTPException(status_code=404, detail="Reserva no encontrada")
        rooms = conn.execute("""SELECT rh.id_reserva_habitacion, rh.id_habitacion, hab.numero,
                                      rh.fecha_entrada, rh.fecha_salida, rh.precio_noche_acordado,
                                      rh.estado_asignacion
                               FROM reserva_habitacion rh JOIN habitacion hab ON hab.id_habitacion=rh.id_habitacion
                               WHERE rh.id_reserva=%s ORDER BY rh.fecha_entrada""", (reservation_id,)).fetchall()
        guests = conn.execute("""SELECT p.id_persona, p.nombres, p.apellidos, rh.es_titular
                                FROM reserva_huesped rh JOIN persona p ON p.id_persona=rh.id_persona
                                WHERE rh.id_reserva=%s ORDER BY rh.es_titular DESC, p.apellidos""", (reservation_id,)).fetchall()
        assignments = conn.execute("""SELECT id_habitacion, id_persona
                                      FROM asignacion_huesped_habitacion WHERE id_reserva=%s""", (reservation_id,)).fetchall()
    result = dict(header)
    result["rooms"] = [dict(row) for row in rooms]
    result["guests"] = [dict(row) for row in guests]
    result["assignments"] = [dict(row) for row in assignments]
    return result


@router.post("", status_code=status.HTTP_201_CREATED)
def create_reservation(payload: ReservationCreate):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                # La FK compuesta verifica que la moneda esté habilitada en el hotel.
                enabled = conn.execute(
                    "SELECT 1 FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s",
                    (payload.id_hotel, payload.id_moneda),
                ).fetchone()
                if enabled is None:
                    raise HTTPException(status_code=422, detail="La moneda no está habilitada para este hotel")

                # La habitación debe pertenecer al mismo hotel de la reserva.
                room_ids = [room.id_habitacion for room in payload.rooms]
                rows = conn.execute(
                    "SELECT id_habitacion FROM habitacion WHERE id_hotel=%s AND id_habitacion = ANY(%s)",
                    (payload.id_hotel, room_ids),
                ).fetchall()
                if len(rows) != len(room_ids):
                    raise HTTPException(status_code=422, detail="Una o más habitaciones no pertenecen al hotel indicado")

                reservation = conn.execute(
                    """INSERT INTO reserva (id_hotel, id_cliente, id_moneda, codigo_reserva, observaciones)
                       VALUES (%s, %s, %s, %s, %s)
                       RETURNING id_reserva, codigo_reserva, estado, fecha_creacion""",
                    (payload.id_hotel, payload.id_cliente, payload.id_moneda, payload.codigo_reserva, payload.observaciones),
                ).fetchone()
                reservation_id = reservation["id_reserva"]

                for room in payload.rooms:
                    conn.execute(
                        """INSERT INTO reserva_habitacion
                           (id_reserva, id_habitacion, fecha_entrada, fecha_salida, precio_noche_acordado)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (reservation_id, room.id_habitacion, room.fecha_entrada, room.fecha_salida, room.precio_noche_acordado),
                    )

                for guest in payload.guests:
                    conn.execute(
                        "INSERT INTO reserva_huesped (id_reserva, id_persona, es_titular) VALUES (%s, %s, %s)",
                        (reservation_id, guest.id_persona, guest.es_titular),
                    )

                for assignment in payload.assignments:
                    conn.execute(
                        """INSERT INTO asignacion_huesped_habitacion (id_reserva, id_habitacion, id_persona)
                           VALUES (%s, %s, %s)""",
                        (reservation_id, assignment.id_habitacion, assignment.id_persona),
                    )
        return dict(reservation)
    except HTTPException:
        raise
    except IntegrityError as exc:
        # La transacción revierte encabezado y detalles si una regla de BD falla.
        raise HTTPException(status_code=409, detail="La reserva entra en conflicto con una restricción de integridad o disponibilidad") from exc
