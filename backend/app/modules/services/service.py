from datetime import date
from psycopg import IntegrityError

from . import repository as repo
from .errors import ServiceError, integrity_error

_FALLBACK = "La operación entra en conflicto con una regla de integridad o de negocio."
CATEGORY_ERRORS = {
    "uq_cas_nombre": "Ya existe una categoría de servicio con ese nombre.",
    "fk_ser_cas": "No se puede eliminar la categoría porque tiene servicios asociados.",
}
SERVICE_ERRORS = {
    "uq_ser_nombre": "Ya existe un servicio con ese nombre.",
    "fk_ser_cas": "La categoría indicada no existe.",
    "fk_hos_ser": "No se puede eliminar el servicio porque está ofrecido por un hotel.",
    "fk_sol_ser": "No se puede eliminar el servicio porque tiene solicitudes registradas.",
}
OFFER_ERRORS = {
    "fk_hos_hot": "El hotel indicado no existe.",
    "fk_hos_ser": "El servicio indicado no existe.",
    "fk_hos_ins": "La instalación no pertenece al hotel indicado.",
    "fk_tas_hos": "No se puede retirar un servicio que tiene tarifas registradas.",
}
RATE_ERRORS = {
    "fk_tas_hom": "La moneda no está habilitada para el hotel.",
    "fk_tas_hos": "El servicio no está ofrecido por el hotel.",
    "ck_tas_precio": "El precio no puede ser negativo.",
    "ck_tas_unidad_cobro": "La unidad de cobro no es válida.",
    "ck_tas_vigencia": "El rango de vigencia no es válido.",
    "ex_tas_sin_solape": "La tarifa se solapa con otra vigencia del mismo servicio y moneda.",
}
REQUEST_ERRORS = {
    "fk_sol_res": "La reserva indicada no existe.",
    "fk_sol_ser": "El servicio indicado no existe.",
    "fk_sol_rha": "La habitación no pertenece a la reserva indicada.",
    "fk_sol_epl": "El empleado indicado no existe.",
    "ck_sol_cantidad": "La cantidad debe ser mayor que cero.",
    "ck_sol_precio_unitario_acordado": "El precio acordado no puede ser negativo.",
    "ck_sol_unidad_cobro": "La unidad de cobro no es válida.",
    "ck_sol_estado": "El estado de solicitud no es válido.",
}
_ALLOWED_REQUEST_STATES = {
    "SOLICITADO": {"EN_PROCESO", "CANCELADO"},
    "EN_PROCESO": {"COMPLETADO", "CANCELADO"},
    "COMPLETADO": set(),
    "CANCELADO": set(),
}


def _translate(exc, mapping):
    return integrity_error(exc, mapping, _FALLBACK)


# ---------------------------------------------------------------------------
# Categorías y catálogo
# ---------------------------------------------------------------------------

def list_categories(conn, q, limit, offset):
    return repo.list_categories(conn, q, limit, offset)


def get_category(conn, category_id):
    row = repo.get_category(conn, category_id)
    if row is None:
        raise ServiceError(404, "Categoría de servicio no encontrada")
    return row


def create_category(conn, payload):
    try:
        with conn.transaction():
            return repo.insert_category(conn, payload.model_dump())
    except IntegrityError as exc:
        raise _translate(exc, CATEGORY_ERRORS) from exc


def update_category(conn, category_id, payload):
    try:
        with conn.transaction():
            row = repo.update_category(conn, category_id, payload.model_dump(exclude_unset=True))
            if row is None:
                raise ServiceError(404, "Categoría de servicio no encontrada")
            return row
    except IntegrityError as exc:
        raise _translate(exc, CATEGORY_ERRORS) from exc


def delete_category(conn, category_id):
    try:
        with conn.transaction():
            if not repo.delete_category(conn, category_id):
                raise ServiceError(404, "Categoría de servicio no encontrada")
    except IntegrityError as exc:
        raise _translate(exc, CATEGORY_ERRORS) from exc


def list_services(conn, category_id, q, limit, offset):
    if category_id is not None and not repo.exists_category(conn, category_id):
        raise ServiceError(404, "Categoría de servicio no encontrada")
    return repo.list_services(conn, category_id, q, limit, offset)


def get_service(conn, service_id):
    row = repo.get_service(conn, service_id)
    if row is None:
        raise ServiceError(404, "Servicio no encontrado")
    return row


def create_service(conn, payload):
    if not repo.exists_category(conn, payload.id_categoria_servicio):
        raise ServiceError(422, "La categoría de servicio indicada no existe")
    try:
        with conn.transaction():
            return repo.insert_service(conn, payload.model_dump())
    except IntegrityError as exc:
        raise _translate(exc, SERVICE_ERRORS) from exc


def update_service(conn, service_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    if "id_categoria_servicio" in changes and not repo.exists_category(conn, changes["id_categoria_servicio"]):
        raise ServiceError(422, "La categoría de servicio indicada no existe")
    try:
        with conn.transaction():
            row = repo.update_service(conn, service_id, changes)
            if row is None:
                raise ServiceError(404, "Servicio no encontrado")
            return row
    except IntegrityError as exc:
        raise _translate(exc, SERVICE_ERRORS) from exc


def delete_service(conn, service_id):
    try:
        with conn.transaction():
            if not repo.delete_service(conn, service_id):
                raise ServiceError(404, "Servicio no encontrado")
    except IntegrityError as exc:
        raise _translate(exc, SERVICE_ERRORS) from exc


# ---------------------------------------------------------------------------
# Oferta de servicios por hotel
# ---------------------------------------------------------------------------

def list_hotel_services(conn, hotel_id, active, limit, offset):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    return repo.list_hotel_services(conn, hotel_id, active, limit, offset)


def get_hotel_service(conn, hotel_id, service_id):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    row = repo.get_hotel_service(conn, hotel_id, service_id)
    if row is None:
        raise ServiceError(404, "El hotel no ofrece ese servicio")
    return row


def _validate_offer(conn, hotel_id, service_id, facility_id):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if not repo.exists_service(conn, service_id):
        raise ServiceError(422, "El servicio indicado no existe")
    if facility_id is not None and not repo.exists_facility_for_hotel(conn, facility_id, hotel_id):
        raise ServiceError(422, "La instalación indicada no pertenece al hotel")


def create_hotel_service(conn, hotel_id, payload):
    _validate_offer(conn, hotel_id, payload.id_servicio, payload.id_instalacion)
    try:
        with conn.transaction():
            return repo.upsert_hotel_service(conn, hotel_id, payload.model_dump())
    except IntegrityError as exc:
        raise _translate(exc, OFFER_ERRORS) from exc


def update_hotel_service(conn, hotel_id, service_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    current = get_hotel_service(conn, hotel_id, service_id)
    if "id_instalacion" in changes and changes["id_instalacion"] is not None:
        if not repo.exists_facility_for_hotel(conn, changes["id_instalacion"], hotel_id):
            raise ServiceError(422, "La instalación indicada no pertenece al hotel")
    try:
        with conn.transaction():
            row = repo.update_hotel_service(conn, hotel_id, service_id, changes)
            if row is None:
                raise ServiceError(404, "El hotel no ofrece ese servicio")
            return row
    except IntegrityError as exc:
        raise _translate(exc, OFFER_ERRORS) from exc


def delete_hotel_service(conn, hotel_id, service_id):
    get_hotel_service(conn, hotel_id, service_id)
    try:
        with conn.transaction():
            if not repo.delete_hotel_service(conn, hotel_id, service_id):
                raise ServiceError(404, "El hotel no ofrece ese servicio")
    except IntegrityError as exc:
        raise _translate(exc, OFFER_ERRORS) from exc


# ---------------------------------------------------------------------------
# Tarifas de servicios
# ---------------------------------------------------------------------------

def list_rates(conn, hotel_id, service_id, currency_id, valid_on, limit, offset):
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if service_id is not None and not repo.exists_service(conn, service_id):
        raise ServiceError(404, "Servicio no encontrado")
    if currency_id is not None and not repo.exists_currency(conn, currency_id):
        raise ServiceError(404, "Moneda no encontrada")
    return repo.list_rates(conn, hotel_id, service_id, currency_id, valid_on, limit, offset)


def create_rate(conn, hotel_id, payload):
    data = payload.model_dump()
    if not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if not repo.exists_service(conn, data["id_servicio"]):
        raise ServiceError(422, "Servicio inexistente")
    if not repo.exists_currency(conn, data["id_moneda"]):
        raise ServiceError(422, "Moneda inexistente")
    if repo.get_hotel_service(conn, hotel_id, data["id_servicio"]) is None:
        raise ServiceError(422, "El hotel todavía no tiene configurado ese servicio")
    enabled = conn.execute(
        "SELECT 1 FROM hotel_moneda WHERE id_hotel=%s AND id_moneda=%s",
        (hotel_id, data["id_moneda"]),
    ).fetchone()
    if enabled is None:
        raise ServiceError(422, "La moneda no está habilitada para este hotel")
    try:
        with conn.transaction():
            return dict(repo.insert_rate(conn, hotel_id, data))
    except IntegrityError as exc:
        raise _translate(exc, RATE_ERRORS) from exc


# ---------------------------------------------------------------------------
# Solicitudes de servicios
# ---------------------------------------------------------------------------

def list_requests(conn, hotel_id, reservation_id, state, limit, offset):
    if hotel_id is not None and not repo.exists_hotel(conn, hotel_id):
        raise ServiceError(404, "Hotel no encontrado")
    if reservation_id is not None:
        reservation = conn.execute("SELECT 1 FROM reserva WHERE id_reserva=%s", (reservation_id,)).fetchone()
        if reservation is None:
            raise ServiceError(404, "Reserva no encontrada")
    return repo.list_requests(conn, hotel_id, reservation_id, state, limit, offset)


def get_request(conn, request_id):
    row = repo.get_request(conn, request_id)
    if row is None:
        raise ServiceError(404, "Solicitud de servicio no encontrada")
    return row


def create_request(conn, payload):
    data = payload.model_dump()
    try:
        with conn.transaction():
            reservation = repo.get_reservation_context(conn, data["id_reserva"])
            if reservation is None:
                raise ServiceError(422, "La reserva indicada no existe")
            if reservation["estado"] in {"CANCELADA", "FINALIZADA", "NO_SHOW"}:
                raise ServiceError(409, "No se pueden solicitar servicios para una reserva cerrada")
            offer = repo.get_hotel_service(conn, reservation["id_hotel"], data["id_servicio"])
            if offer is None or not offer["activo"]:
                raise ServiceError(409, "El servicio no está disponible para el hotel de la reserva")
            today = conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
            rate = repo.get_active_rate(
                conn, reservation["id_hotel"], data["id_servicio"], reservation["id_moneda"], today
            )
            if rate is None:
                raise ServiceError(409, "No existe una tarifa vigente para el servicio en la moneda de la reserva")
            if data.get("id_habitacion") is not None:
                room = conn.execute(
                    "SELECT 1 FROM reserva_habitacion WHERE id_reserva=%s AND id_habitacion=%s AND estado_asignacion='ACTIVA'",
                    (data["id_reserva"], data["id_habitacion"]),
                ).fetchone()
                if room is None:
                    raise ServiceError(422, "La habitación no pertenece a la reserva o no está activa")
            if data.get("id_empleado") is not None:
                employee = conn.execute(
                    "SELECT 1 FROM empleado WHERE id_empleado=%s AND id_hotel=%s AND fecha_baja IS NULL",
                    (data["id_empleado"], reservation["id_hotel"]),
                ).fetchone()
                if employee is None:
                    raise ServiceError(422, "El empleado no pertenece al hotel o está dado de baja")
            data["unidad_cobro"] = rate["unidad_cobro"]
            data["precio_unitario_acordado"] = rate["precio"]
            return repo.insert_request(conn, data)
    except IntegrityError as exc:
        raise _translate(exc, REQUEST_ERRORS) from exc


def update_request(conn, request_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            current = conn.execute(
                "SELECT x.estado,x.id_reserva,r.id_hotel FROM solicitud_servicio x JOIN reserva r USING (id_reserva) WHERE x.id_solicitud_servicio=%s FOR UPDATE OF x",
                (request_id,),
            ).fetchone()
            if current is None:
                raise ServiceError(404, "Solicitud de servicio no encontrada")
            if current["estado"] != "SOLICITADO":
                if not (current["estado"] == "EN_PROCESO" and set(changes) == {"estado"}):
                    raise ServiceError(409, "Solo se puede editar una solicitud mientras está SOLICITADO")
            if "estado" in changes:
                target = changes["estado"]
                if target not in _ALLOWED_REQUEST_STATES[current["estado"]]:
                    raise ServiceError(409, f"Transición no permitida: {current['estado']} → {target}")
            if "id_habitacion" in changes and changes["id_habitacion"] is not None:
                room = conn.execute(
                    "SELECT 1 FROM reserva_habitacion WHERE id_reserva=%s AND id_habitacion=%s AND estado_asignacion='ACTIVA'",
                    (current["id_reserva"], changes["id_habitacion"]),
                ).fetchone()
                if room is None:
                    raise ServiceError(422, "La habitación no pertenece a la reserva o no está activa")
            if "id_empleado" in changes and changes["id_empleado"] is not None:
                employee = conn.execute(
                    "SELECT 1 FROM empleado WHERE id_empleado=%s AND id_hotel=%s AND fecha_baja IS NULL",
                    (changes["id_empleado"], current["id_hotel"]),
                ).fetchone()
                if employee is None:
                    raise ServiceError(422, "El empleado no pertenece al hotel o está dado de baja")
            row = repo.update_request(conn, request_id, changes)
            if row is None:
                raise ServiceError(404, "Solicitud de servicio no encontrada")
            return row
    except IntegrityError as exc:
        raise _translate(exc, REQUEST_ERRORS) from exc
