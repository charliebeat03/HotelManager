from psycopg import IntegrityError

from . import repository as repo
from .errors import ServiceError, translate

HOTEL_ERRORS = {
    "uq_hot_nombre": "Ya existe un hotel con ese nombre.",
    "fk_hot_ciu": "La ciudad indicada no existe.",
    "fk_hot_cah": "La categoría de hotel indicada no existe.",
    "ck_hot_email": "El email del hotel no tiene un formato válido.",
}
ROOM_TYPE_ERRORS = {
    "uq_tih_nombre": "Ya existe un tipo de habitación con ese nombre.",
    "ck_tih_capacidad_maxima": "La capacidad máxima debe ser mayor que cero.",
    "fk_hab_tih": "No se puede eliminar el tipo porque tiene habitaciones asociadas.",
    "fk_tah_tih": "No se puede eliminar el tipo porque tiene tarifas registradas.",
}
ROOM_ERRORS = {
    "uq_hab_hotel_numero": "Ya existe una habitación con ese número en el hotel.",
    "fk_hab_hot": "El hotel indicado no existe.",
    "fk_hab_tih": "El tipo de habitación indicado no existe.",
    "ck_hab_estado": "El estado de la habitación no es válido.",
}
CURRENCY_ERRORS = {
    "fk_hom_hot": "El hotel indicado no existe.",
    "fk_hom_mon": "La moneda indicada no existe.",
    "fk_tah_hom": "No se puede deshabilitar la moneda porque tiene tarifas de habitaciones.",
    "fk_res_hom": "No se puede deshabilitar la moneda porque tiene reservas registradas.",
}
RATE_ERRORS = {
    "fk_tah_hom": "La moneda no está habilitada para el hotel.",
    "fk_tah_tih": "El tipo de habitación no existe.",
    "ck_tah_precio_noche": "El precio no puede ser negativo.",
    "ck_tah_vigencia": "El rango de vigencia no es válido.",
    "ex_tah_sin_solape": "La tarifa se solapa con otra vigencia del mismo hotel, tipo y moneda.",
}


def _validate_hotel_refs(conn, city_id=None, category_id=None):
    if city_id is not None and not repo.exists_city(conn, city_id):
        raise ServiceError(422, "La ciudad indicada no existe")
    if category_id is not None and not repo.exists_hotel_category(conn, category_id):
        raise ServiceError(422, "La categoría de hotel indicada no existe")


# ---------------------------------------------------------------------------
# Hoteles
# ---------------------------------------------------------------------------

def create_hotel(conn, payload):
    data = payload.model_dump()
    _validate_hotel_refs(conn, data["id_ciudad"], data["id_categoria_hotel"])
    try:
        with conn.transaction():
            return repo.insert_hotel(conn, data)
    except IntegrityError as exc:
        raise translate(exc, HOTEL_ERRORS) from exc


def update_hotel(conn, hotel_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    _validate_hotel_refs(conn, changes.get("id_ciudad"), changes.get("id_categoria_hotel"))
    try:
        with conn.transaction():
            row = repo.update_hotel(conn, hotel_id, changes)
            if row is None:
                raise ServiceError(404, "Hotel no encontrado")
            return row
    except IntegrityError as exc:
        raise translate(exc, HOTEL_ERRORS) from exc


# ---------------------------------------------------------------------------
# Tipos de habitación
# ---------------------------------------------------------------------------

def list_room_types(conn, q, limit, offset):
    return repo.list_room_types(conn, q, limit, offset)


def get_room_type(conn, type_id):
    row = repo.get_room_type(conn, type_id)
    if row is None:
        raise ServiceError(404, "Tipo de habitación no encontrado")
    return row


def create_room_type(conn, payload):
    try:
        with conn.transaction():
            return repo.insert_room_type(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate(exc, ROOM_TYPE_ERRORS) from exc


def update_room_type(conn, type_id, payload):
    try:
        with conn.transaction():
            row = repo.update_room_type(conn, type_id, payload.model_dump(exclude_unset=True))
            if row is None:
                raise ServiceError(404, "Tipo de habitación no encontrado")
            return row
    except IntegrityError as exc:
        raise translate(exc, ROOM_TYPE_ERRORS) from exc


def delete_room_type(conn, type_id):
    try:
        with conn.transaction():
            if not repo.delete_room_type(conn, type_id):
                raise ServiceError(404, "Tipo de habitación no encontrado")
    except IntegrityError as exc:
        raise translate(exc, ROOM_TYPE_ERRORS) from exc


# ---------------------------------------------------------------------------
# Habitaciones
# ---------------------------------------------------------------------------

def create_room(conn, hotel_id, payload):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if not repo.exists_room_type(conn, payload.id_tipo_habitacion):
        raise ServiceError(422, "El tipo de habitación indicado no existe")
    try:
        with conn.transaction():
            return repo.insert_room(conn, hotel_id, payload.model_dump())
    except IntegrityError as exc:
        raise translate(exc, ROOM_ERRORS) from exc


def update_room(conn, hotel_id, room_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if "id_tipo_habitacion" in changes and not repo.exists_room_type(conn, changes["id_tipo_habitacion"]):
        raise ServiceError(422, "El tipo de habitación indicado no existe")
    try:
        with conn.transaction():
            row = repo.update_room(conn, hotel_id, room_id, changes)
            if row is None:
                raise ServiceError(404, "Habitación no encontrada en el hotel indicado")
            return row
    except IntegrityError as exc:
        raise translate(exc, ROOM_ERRORS) from exc


# ---------------------------------------------------------------------------
# Monedas habilitadas por hotel
# ---------------------------------------------------------------------------

def list_hotel_currencies(conn, hotel_id, limit, offset):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    return repo.list_hotel_currencies(conn, hotel_id, limit, offset)


def enable_hotel_currency(conn, hotel_id, payload):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if not repo.exists_currency(conn, payload.id_moneda):
        raise ServiceError(422, "La moneda indicada no existe")
    try:
        with conn.transaction():
            conn.execute("SELECT id_hotel FROM hotel WHERE id_hotel=%s FOR UPDATE", (hotel_id,))
            data = payload.model_dump()
            if data["es_principal"]:
                conn.execute("UPDATE hotel_moneda SET es_principal=false WHERE id_hotel=%s", (hotel_id,))
            return repo.enable_hotel_currency(conn, hotel_id, data)
    except IntegrityError as exc:
        raise translate(exc, CURRENCY_ERRORS) from exc


def update_hotel_currency(conn, hotel_id, currency_id, payload):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    try:
        with conn.transaction():
            conn.execute("SELECT id_hotel FROM hotel WHERE id_hotel=%s FOR UPDATE", (hotel_id,))
            row = repo.get_hotel_currency(conn, hotel_id, currency_id)
            if row is None:
                raise ServiceError(404, "Moneda no habilitada para el hotel")
            if payload.es_principal:
                conn.execute("UPDATE hotel_moneda SET es_principal=false WHERE id_hotel=%s", (hotel_id,))
            updated = repo.set_primary_currency(conn, hotel_id, currency_id, payload.es_principal)
            return updated
    except IntegrityError as exc:
        raise translate(exc, CURRENCY_ERRORS) from exc


def disable_hotel_currency(conn, hotel_id, currency_id):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    try:
        with conn.transaction():
            conn.execute("SELECT id_hotel FROM hotel WHERE id_hotel=%s FOR UPDATE", (hotel_id,))
            current = repo.get_hotel_currency(conn, hotel_id, currency_id)
            if current is None:
                raise ServiceError(404, "Moneda no habilitada para el hotel")
            if current["es_principal"]:
                raise ServiceError(409, "Asigna otra moneda principal antes de deshabilitar esta moneda")
            if not repo.delete_hotel_currency(conn, hotel_id, currency_id):
                raise ServiceError(404, "Moneda no habilitada para el hotel")
    except IntegrityError as exc:
        raise translate(exc, CURRENCY_ERRORS) from exc


# ---------------------------------------------------------------------------
# Corrección controlada de tarifas de habitaciones
# ---------------------------------------------------------------------------

def update_room_rate(conn, hotel_id, rate_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    try:
        with conn.transaction():
            current = conn.execute(
                """SELECT id_tarifa_habitacion,id_hotel,id_tipo_habitacion,id_moneda,
                          precio_noche,fecha_inicio,fecha_fin
                   FROM tarifa_habitacion WHERE id_hotel=%s AND id_tarifa_habitacion=%s FOR UPDATE""",
                (hotel_id, rate_id),
            ).fetchone()
            if current is None:
                raise ServiceError(404, "Tarifa de habitación no encontrada")
            effective_start = changes.get("fecha_inicio", current["fecha_inicio"])
            effective_end = changes.get("fecha_fin", current["fecha_fin"])
            if effective_end is not None and effective_end < effective_start:
                raise ServiceError(422, "fecha_fin no puede ser anterior a fecha_inicio")
            updated = repo.update_room_rate(conn, hotel_id, rate_id, changes)
            return dict(updated)
    except IntegrityError as exc:
        raise translate(exc, RATE_ERRORS) from exc
