from datetime import date
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Path, status, Response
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
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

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
        assigned_people = [item.id_persona for item in self.assignments]
        if len(room_ids) != len(set(room_ids)):
            raise ValueError("No se puede repetir una habitación dentro de la misma reserva")
        if len(guest_ids) != len(set(guest_ids)):
            raise ValueError("No se puede repetir una persona como huésped")
        if sum(guest.es_titular for guest in self.guests) > 1:
            raise ValueError("Solo puede existir un huésped titular")
        if len(assigned_people) != len(set(assigned_people)):
            raise ValueError("Un huésped solo puede asignarse a una habitación")
        for assignment in self.assignments:
            if assignment.id_habitacion not in room_ids or assignment.id_persona not in guest_ids:
                raise ValueError("Cada asignación debe referenciar una habitación y un huésped incluidos en la reserva")
        return self


class ReservationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id_cliente: int | None = Field(default=None, gt=0)
    id_moneda: int | None = Field(default=None, gt=0)
    observaciones: str | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo para actualizar")
        for field in ("id_cliente", "id_moneda"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} no puede ser null")
        return self


class ReservationStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    estado: Literal["CONFIRMADA", "EN_CURSO", "FINALIZADA", "CANCELADA", "NO_SHOW"]


class ReservationRoomAdd(ReservationRoomInput):
    pass


class ReservationGuestAdd(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id_persona: int = Field(gt=0)
    es_titular: bool = False


class ReservationGuestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    es_titular: bool


class AssignmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id_habitacion: int = Field(gt=0)
    id_persona: int = Field(gt=0)


class AssignmentsReplace(BaseModel):
    model_config = ConfigDict(extra="forbid")
    assignments: list[AssignmentInput] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_unique_people(self):
        people = [item.id_persona for item in self.assignments]
        if len(people) != len(set(people)):
            raise ValueError("Un huésped solo puede asignarse a una habitación")
        if len({(item.id_habitacion, item.id_persona) for item in self.assignments}) != len(self.assignments):
            raise ValueError("No se puede repetir una asignación")
        return self


def _reservation_for_update(conn, reservation_id):
    row = conn.execute(
        "SELECT id_reserva,id_hotel,id_cliente,id_moneda,estado FROM reserva WHERE id_reserva=%s FOR UPDATE",
        (reservation_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Reserva no encontrada")
    return row


def _ensure_pending(reservation):
    if reservation["estado"] != "PENDIENTE":
        raise HTTPException(status_code=409, detail="Solo se puede modificar una reserva PENDIENTE")


def _ensure_assignable(reservation):
    if reservation["estado"] not in {"PENDIENTE", "CONFIRMADA"}:
        raise HTTPException(status_code=409, detail="Solo se pueden cambiar asignaciones antes del check-in")


def _validate_assignment_capacities(conn, reservation_id):
    rows = conn.execute(
        """SELECT rh.id_habitacion,tih.capacidad_maxima,count(ahh.id_persona) AS asignados
           FROM reserva_habitacion rh
           JOIN habitacion hab ON hab.id_habitacion=rh.id_habitacion
           JOIN tipo_habitacion tih ON tih.id_tipo_habitacion=hab.id_tipo_habitacion
           LEFT JOIN asignacion_huesped_habitacion ahh
             ON ahh.id_reserva=rh.id_reserva AND ahh.id_habitacion=rh.id_habitacion
           WHERE rh.id_reserva=%s AND rh.estado_asignacion='ACTIVA'
           GROUP BY rh.id_habitacion,tih.capacidad_maxima""",
        (reservation_id,),
    ).fetchall()
    for row in rows:
        if row["asignados"] > row["capacidad_maxima"]:
            raise HTTPException(status_code=422, detail=f"La habitación {row['id_habitacion']} supera su capacidad máxima de {row['capacidad_maxima']} huéspedes")


@router.get("")
def list_reservations(
    hotel_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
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
def get_reservation(reservation_id: int = Path(gt=0)):
    header_sql = """SELECT r.id_reserva, r.codigo_reserva, r.id_hotel, h.nombre AS hotel,
                           r.id_cliente, r.id_moneda, r.fecha_creacion, r.estado, r.observaciones
                    FROM reserva r JOIN hotel h ON h.id_hotel=r.id_hotel WHERE r.id_reserva=%s"""
    with pool.connection() as conn:
        header = conn.execute(header_sql, (reservation_id,)).fetchone()
        if header is None:
            raise HTTPException(status_code=404, detail="Reserva no encontrada")
        rooms = conn.execute("""SELECT rh.id_reserva_habitacion, rh.id_habitacion, hab.numero,
                                      rh.fecha_entrada, rh.fecha_salida, rh.precio_noche_acordado,
                                      rh.estado_asignacion, tih.capacidad_maxima
                               FROM reserva_habitacion rh
                               JOIN habitacion hab ON hab.id_habitacion=rh.id_habitacion
                               JOIN tipo_habitacion tih ON tih.id_tipo_habitacion=hab.id_tipo_habitacion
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
                enabled = conn.execute(
                    "SELECT 1 FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s",
                    (payload.id_hotel, payload.id_moneda),
                ).fetchone()
                if enabled is None:
                    raise HTTPException(status_code=422, detail="La moneda no está habilitada para este hotel")
                room_ids = [room.id_habitacion for room in payload.rooms]
                rows = conn.execute(
                    """SELECT hab.id_habitacion,tih.capacidad_maxima,hab.estado
                       FROM habitacion hab JOIN tipo_habitacion tih USING (id_tipo_habitacion)
                       WHERE hab.id_hotel=%s AND hab.id_habitacion = ANY(%s) FOR UPDATE OF hab""",
                    (payload.id_hotel, room_ids),
                ).fetchall()
                if len(rows) != len(room_ids):
                    raise HTTPException(status_code=422, detail="Una o más habitaciones no pertenecen al hotel indicado")
                unavailable = [row["id_habitacion"] for row in rows if row["estado"] != "DISPONIBLE"]
                if unavailable:
                    raise HTTPException(status_code=409, detail=f"Las habitaciones no están disponibles para nuevas reservas: {unavailable}")
                capacities = {row["id_habitacion"]: row["capacidad_maxima"] for row in rows}
                for room_id, capacity in capacities.items():
                    assigned = sum(1 for item in payload.assignments if item.id_habitacion == room_id)
                    if assigned > capacity:
                        raise HTTPException(status_code=422, detail=f"La habitación {room_id} supera su capacidad máxima de {capacity} huéspedes")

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
        raise HTTPException(status_code=409, detail="La reserva entra en conflicto con una restricción de integridad o disponibilidad") from exc


@router.patch("/{reservation_id}")
def update_reservation(payload: ReservationUpdate, reservation_id: int = Path(gt=0)):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                if "id_cliente" in changes and conn.execute("SELECT 1 FROM cliente WHERE id_cliente=%s", (changes["id_cliente"],)).fetchone() is None:
                    raise HTTPException(status_code=422, detail="El cliente indicado no existe")
                if "id_moneda" in changes and conn.execute(
                    "SELECT 1 FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s",
                    (reservation["id_hotel"], changes["id_moneda"]),
                ).fetchone() is None:
                    raise HTTPException(status_code=422, detail="La moneda no está habilitada para el hotel")
                cols = [name for name in ("id_cliente", "id_moneda", "observaciones") if name in changes]
                assignments = ", ".join(f"{name}=%s" for name in cols)
                row = conn.execute(
                    f"""UPDATE reserva SET {assignments} WHERE id_reserva=%s
                        RETURNING id_reserva,codigo_reserva,id_hotel,id_cliente,id_moneda,fecha_creacion,estado,observaciones""",
                    [*(changes[name] for name in cols), reservation_id],
                ).fetchone()
                return dict(row)
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="No se pudo actualizar la reserva por un conflicto de integridad") from exc


@router.post("/{reservation_id}/rooms", status_code=status.HTTP_201_CREATED)
def add_reservation_room(payload: ReservationRoomAdd, reservation_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                room = conn.execute(
                    """SELECT hab.id_habitacion,tih.capacidad_maxima,hab.estado FROM habitacion hab
                       JOIN tipo_habitacion tih USING (id_tipo_habitacion)
                       WHERE hab.id_habitacion=%s AND hab.id_hotel=%s FOR UPDATE OF hab""",
                    (payload.id_habitacion, reservation["id_hotel"]),
                ).fetchone()
                if room is None:
                    raise HTTPException(status_code=422, detail="La habitación no pertenece al hotel de la reserva")
                if room["estado"] != "DISPONIBLE":
                    raise HTTPException(status_code=409, detail="La habitación no está disponible para nuevas reservas")
                conn.execute(
                    """INSERT INTO reserva_habitacion
                       (id_reserva,id_habitacion,fecha_entrada,fecha_salida,precio_noche_acordado)
                       VALUES (%s,%s,%s,%s,%s)""",
                    (reservation_id,payload.id_habitacion,payload.fecha_entrada,payload.fecha_salida,payload.precio_noche_acordado),
                )
                return {"id_reserva": reservation_id, "id_habitacion": payload.id_habitacion}
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="La habitación ya está en la reserva o sus fechas entran en conflicto") from exc


@router.delete("/{reservation_id}/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_reservation_room(reservation_id: int = Path(gt=0), room_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                count = conn.execute(
                    "SELECT count(*) AS total FROM reserva_habitacion WHERE id_reserva=%s AND estado_asignacion='ACTIVA'",
                    (reservation_id,),
                ).fetchone()["total"]
                if count <= 1:
                    raise HTTPException(status_code=409, detail="Una reserva debe conservar al menos una habitación activa")
                deleted = conn.execute(
                    "DELETE FROM reserva_habitacion WHERE id_reserva=%s AND id_habitacion=%s RETURNING id_habitacion",
                    (reservation_id,room_id),
                ).fetchone()
                if deleted is None:
                    raise HTTPException(status_code=404, detail="Habitación no encontrada en la reserva")
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="No se puede retirar la habitación por una referencia histórica") from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{reservation_id}/guests", status_code=status.HTTP_201_CREATED)
def add_reservation_guest(payload: ReservationGuestAdd, reservation_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                if conn.execute("SELECT 1 FROM persona WHERE id_persona=%s",(payload.id_persona,)).fetchone() is None:
                    raise HTTPException(status_code=422, detail="La persona indicada no existe")
                if payload.es_titular:
                    conn.execute("UPDATE reserva_huesped SET es_titular=false WHERE id_reserva=%s",(reservation_id,))
                row=conn.execute(
                    """INSERT INTO reserva_huesped (id_reserva,id_persona,es_titular)
                       VALUES (%s,%s,%s) RETURNING id_reserva,id_persona,es_titular""",
                    (reservation_id,payload.id_persona,payload.es_titular),
                ).fetchone()
                return dict(row)
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="La persona ya está incluida como huésped o existe un conflicto") from exc


@router.patch("/{reservation_id}/guests/{person_id}")
def update_reservation_guest(payload: ReservationGuestUpdate, reservation_id: int = Path(gt=0), person_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                current=conn.execute(
                    "SELECT 1 FROM reserva_huesped WHERE id_reserva=%s AND id_persona=%s",
                    (reservation_id,person_id),
                ).fetchone()
                if current is None:
                    raise HTTPException(status_code=404, detail="Huésped no encontrado en la reserva")
                if payload.es_titular:
                    conn.execute("UPDATE reserva_huesped SET es_titular=false WHERE id_reserva=%s",(reservation_id,))
                row=conn.execute(
                    """UPDATE reserva_huesped SET es_titular=%s
                       WHERE id_reserva=%s AND id_persona=%s
                       RETURNING id_reserva,id_persona,es_titular""",
                    (payload.es_titular,reservation_id,person_id),
                ).fetchone()
                return dict(row)
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="No se pudo actualizar el huésped") from exc


@router.delete("/{reservation_id}/guests/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_reservation_guest(reservation_id: int = Path(gt=0), person_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_pending(reservation)
                current=conn.execute(
                    "SELECT es_titular FROM reserva_huesped WHERE id_reserva=%s AND id_persona=%s FOR UPDATE",
                    (reservation_id,person_id),
                ).fetchone()
                if current is None:
                    raise HTTPException(status_code=404, detail="Huésped no encontrado en la reserva")
                count=conn.execute("SELECT count(*) AS total FROM reserva_huesped WHERE id_reserva=%s",(reservation_id,)).fetchone()["total"]
                if count <= 1:
                    raise HTTPException(status_code=409, detail="Una reserva debe conservar al menos un huésped")
                if current["es_titular"]:
                    conn.execute(
                        "UPDATE reserva_huesped SET es_titular=false WHERE id_reserva=%s AND id_persona=%s",
                        (reservation_id,person_id),
                    )
                    conn.execute(
                        """UPDATE reserva_huesped SET es_titular=true
                           WHERE id_reserva=%s AND id_persona=(
                             SELECT id_persona FROM reserva_huesped WHERE id_reserva=%s AND id_persona<>%s
                             ORDER BY id_persona LIMIT 1)""",
                        (reservation_id,reservation_id,person_id),
                    )
                conn.execute("DELETE FROM reserva_huesped WHERE id_reserva=%s AND id_persona=%s",(reservation_id,person_id))
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="No se puede retirar el huésped por una referencia existente") from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{reservation_id}/assignments")
def replace_reservation_assignments(payload: AssignmentsReplace, reservation_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                _ensure_assignable(reservation)
                rooms=conn.execute(
                    "SELECT id_habitacion FROM reserva_habitacion WHERE id_reserva=%s AND estado_asignacion='ACTIVA' FOR UPDATE",
                    (reservation_id,),
                ).fetchall()
                guests=conn.execute("SELECT id_persona FROM reserva_huesped WHERE id_reserva=%s",(reservation_id,)).fetchall()
                room_ids={r["id_habitacion"] for r in rooms}
                guest_ids={g["id_persona"] for g in guests}
                if any(a.id_habitacion not in room_ids or a.id_persona not in guest_ids for a in payload.assignments):
                    raise HTTPException(status_code=422, detail="Cada asignación debe pertenecer a la reserva")
                capacities=conn.execute(
                    """SELECT hab.id_habitacion,tih.capacidad_maxima FROM habitacion hab
                       JOIN tipo_habitacion tih USING (id_tipo_habitacion)
                       WHERE hab.id_habitacion=ANY(%s) ORDER BY hab.id_habitacion FOR UPDATE OF hab""",
                    (list(room_ids),),
                ).fetchall()
                capacity_map={r["id_habitacion"]:r["capacidad_maxima"] for r in capacities}
                for room_id,capacity in capacity_map.items():
                    count=sum(1 for a in payload.assignments if a.id_habitacion==room_id)
                    if count>capacity:
                        raise HTTPException(status_code=422,detail=f"La habitación {room_id} supera su capacidad máxima de {capacity} huéspedes")
                conn.execute("DELETE FROM asignacion_huesped_habitacion WHERE id_reserva=%s",(reservation_id,))
                for assignment in payload.assignments:
                    conn.execute(
                        "INSERT INTO asignacion_huesped_habitacion (id_reserva,id_habitacion,id_persona) VALUES (%s,%s,%s)",
                        (reservation_id,assignment.id_habitacion,assignment.id_persona),
                    )
                return {"id_reserva":reservation_id,"assignments":[a.model_dump() for a in payload.assignments]}
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="No se pudieron guardar las asignaciones") from exc


@router.patch("/{reservation_id}/status")
def update_reservation_status(payload: ReservationStatusUpdate, reservation_id: int = Path(gt=0)):
    transitions = {
        "PENDIENTE": {"CONFIRMADA", "CANCELADA"},
        "CONFIRMADA": {"EN_CURSO", "CANCELADA", "NO_SHOW"},
        "EN_CURSO": {"FINALIZADA"},
        "FINALIZADA": set(), "CANCELADA": set(), "NO_SHOW": set(),
    }
    try:
        with pool.connection() as conn:
            with conn.transaction():
                reservation = _reservation_for_update(conn, reservation_id)
                target=payload.estado
                if target not in transitions[reservation["estado"]]:
                    raise HTTPException(status_code=409, detail=f"Transición no permitida: {reservation['estado']} → {target}")
                if target == "CONFIRMADA":
                    titular_count=conn.execute(
                        "SELECT count(*) AS total FROM reserva_huesped WHERE id_reserva=%s AND es_titular=true",
                        (reservation_id,),
                    ).fetchone()["total"]
                    guest_count=conn.execute(
                        "SELECT count(*) AS total FROM reserva_huesped WHERE id_reserva=%s",
                        (reservation_id,),
                    ).fetchone()["total"]
                    active_room_count=conn.execute(
                        "SELECT count(*) AS total FROM reserva_habitacion WHERE id_reserva=%s AND estado_asignacion='ACTIVA'",
                        (reservation_id,),
                    ).fetchone()["total"]
                    if guest_count==0 or titular_count!=1 or active_room_count==0:
                        raise HTTPException(status_code=409,detail="Para confirmar la reserva se requiere al menos un huésped, exactamente un titular y una habitación activa")
                if target == "EN_CURSO":
                    rooms=conn.execute(
                        """SELECT rh.id_habitacion,rh.fecha_entrada,rh.fecha_salida,tih.capacidad_maxima,hab.estado
                           FROM reserva_habitacion rh JOIN habitacion hab USING (id_habitacion)
                           JOIN tipo_habitacion tih USING (id_tipo_habitacion)
                           WHERE rh.id_reserva=%s AND rh.estado_asignacion='ACTIVA'
                           ORDER BY rh.id_habitacion FOR UPDATE OF hab""",
                        (reservation_id,),
                    ).fetchall()
                    if not rooms:
                        raise HTTPException(status_code=409,detail="La reserva no tiene habitaciones activas")
                    today=conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
                    if any(today < row["fecha_entrada"] for row in rooms):
                        raise HTTPException(status_code=409,detail="No se permite el check-in antes de la fecha de entrada de todas las habitaciones")
                    if any(row["estado"] != "DISPONIBLE" for row in rooms):
                        raise HTTPException(status_code=409,detail="Una o más habitaciones no están disponibles para check-in")
                    guest_count=conn.execute("SELECT count(*) AS total FROM reserva_huesped WHERE id_reserva=%s",(reservation_id,)).fetchone()["total"]
                    assigned_count=conn.execute("SELECT count(DISTINCT id_persona) AS total FROM asignacion_huesped_habitacion WHERE id_reserva=%s",(reservation_id,)).fetchone()["total"]
                    duplicate_assignment=conn.execute(
                        """SELECT 1 FROM asignacion_huesped_habitacion
                           WHERE id_reserva=%s GROUP BY id_persona HAVING count(*)>1 LIMIT 1""",
                        (reservation_id,),
                    ).fetchone()
                    if guest_count == 0 or assigned_count != guest_count or duplicate_assignment is not None:
                        raise HTTPException(status_code=409,detail="Todos los huéspedes deben estar asignados a una sola habitación antes del check-in")
                    _validate_assignment_capacities(conn,reservation_id)
                if target == "FINALIZADA":
                    today=conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
                    last_date=conn.execute(
                        "SELECT min(fecha_salida) AS earliest_checkout FROM reserva_habitacion WHERE id_reserva=%s AND estado_asignacion='ACTIVA'",
                        (reservation_id,),
                    ).fetchone()["earliest_checkout"]
                    if last_date is None or today > last_date:
                        raise HTTPException(status_code=409,detail="No se permite finalizar la reserva después de la fecha de salida acordada")
                if target == "NO_SHOW":
                    first_arrival=conn.execute(
                        "SELECT min(fecha_entrada) AS first_arrival FROM reserva_habitacion WHERE id_reserva=%s AND estado_asignacion='ACTIVA'",
                        (reservation_id,),
                    ).fetchone()["first_arrival"]
                    today=conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
                    if first_arrival is None or today < first_arrival:
                        raise HTTPException(status_code=409,detail="No se puede marcar NO_SHOW antes de la fecha de entrada")
                row=conn.execute(
                    "UPDATE reserva SET estado=%s WHERE id_reserva=%s RETURNING id_reserva,codigo_reserva,estado",
                    (target,reservation_id),
                ).fetchone()
                if target == "EN_CURSO":
                    conn.execute(
                        """UPDATE habitacion SET estado='OCUPADA'
                           WHERE id_habitacion IN (
                             SELECT id_habitacion FROM reserva_habitacion
                             WHERE id_reserva=%s AND estado_asignacion='ACTIVA')""",
                        (reservation_id,),
                    )
                elif target == "FINALIZADA":
                    conn.execute(
                        """UPDATE habitacion SET estado='LIMPIEZA'
                           WHERE id_habitacion IN (
                             SELECT id_habitacion FROM reserva_habitacion
                             WHERE id_reserva=%s AND estado_asignacion='ACTIVA')""",
                        (reservation_id,),
                    )
                return dict(row)
    except HTTPException:
        raise
    except IntegrityError as exc:
        raise HTTPException(status_code=409,detail="La transición entra en conflicto con una regla de integridad") from exc
