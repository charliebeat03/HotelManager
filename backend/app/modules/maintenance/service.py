from datetime import datetime, timezone

from psycopg import IntegrityError

from . import repository as repo
from .errors import ServiceError, translate_integrity_error
from .schemas import RESOLVED_STATUSES

_INTEGRITY_FALLBACK = (
    "La operación entra en conflicto con una restricción de integridad de la base de datos."
)

_SINGLE_LOCATION_MESSAGE = (
    "El equipamiento debe ubicarse en una instalación o en una habitación, no en ambas ni en ninguna."
)
_SINGLE_AFFECTED_MESSAGE = (
    "La incidencia debe afectar a exactamente un elemento: habitación, instalación o equipamiento."
)

_FACILITY_TYPE_CONSTRAINTS = {
    "uq_tin_nombre": "Ya existe un tipo de instalación con ese nombre.",
    "fk_ins_tin": "No se puede eliminar el tipo de instalación porque tiene instalaciones asociadas.",
}

_FACILITY_CONSTRAINTS = {
    "uq_ins_hotel_nombre": "Ya existe una instalación con ese nombre en el hotel.",
    "uq_ins_instalacion_hotel": "Ya existe una instalación con ese identificador en el hotel.",
    "fk_ins_hot": "El hotel indicado no existe.",
    "fk_ins_tin": "El tipo de instalación indicado no existe.",
    "fk_equ_ins": "No se puede eliminar la instalación porque tiene equipamiento asociado.",
    "fk_inc_ins": "No se puede eliminar la instalación porque tiene incidencias asociadas.",
    "fk_hos_ins": "No se puede eliminar la instalación porque está asociada a servicios de hotel.",
    "ck_ins_capacidad": "La capacidad debe ser mayor que cero.",
}

_EQUIPMENT_TYPE_CONSTRAINTS = {
    "uq_tie_nombre": "Ya existe un tipo de equipamiento con ese nombre.",
    "fk_equ_tie": "No se puede eliminar el tipo de equipamiento porque tiene equipos asociados.",
}

_EQUIPMENT_CONSTRAINTS = {
    "uq_equ_numero_serie": "Ya existe un equipamiento con ese número de serie.",
    "fk_equ_tie": "El tipo de equipamiento indicado no existe.",
    "fk_equ_ins": "La instalación indicada no existe.",
    "fk_equ_hab": "La habitación indicada no existe.",
    "ck_equ_estado": "El estado del equipamiento no es válido.",
    "ck_equ_ubicacion": _SINGLE_LOCATION_MESSAGE,
    "fk_inc_equ": "No se puede eliminar el equipamiento porque tiene incidencias asociadas.",
}

_INCIDENT_CONSTRAINTS = {
    "fk_inc_hab": "La habitación indicada no existe.",
    "fk_inc_ins": "La instalación indicada no existe.",
    "fk_inc_equ": "El equipamiento indicado no existe.",
    "fk_inc_epl": "El empleado que reporta no existe.",
    "ck_inc_prioridad": "La prioridad de la incidencia no es válida.",
    "ck_inc_estado": "El estado de la incidencia no es válido.",
    "ck_inc_elemento": _SINGLE_AFFECTED_MESSAGE,
    "ck_inc_resolucion": "fecha_resolucion no puede ser anterior a la fecha de reporte.",
    "ck_inc_estado_fecha": (
        "fecha_resolucion debe informarse si y solo si el estado es RESUELTA o CERRADA."
    ),
    "fk_int_inc": "No se puede eliminar la incidencia porque tiene intervenciones asociadas.",
}
_INCIDENT_CHECK_MESSAGE = (
    "El empleado que reporta debe pertenecer al hotel del elemento afectado."
)

_INTERVENTION_CONSTRAINTS = {
    "fk_int_inc": "La incidencia indicada no existe.",
    "ck_int_fechas": "fecha_fin no puede ser anterior a fecha_inicio.",
    "fk_ine_epl": "El empleado indicado no existe.",
    "ck_ine_horas_trabajadas": "Las horas trabajadas no pueden ser negativas.",
}
_INTERVENTION_CHECK_MESSAGE = (
    "Todos los empleados asignados deben pertenecer al hotel de la incidencia."
)

_ASSIGNMENT_CONSTRAINTS = {
    "pk_ine": "El empleado ya está asignado a la intervención.",
    "fk_ine_int": "La intervención indicada no existe.",
    "fk_ine_epl": "El empleado indicado no existe.",
    "ck_ine_horas_trabajadas": "Las horas trabajadas no pueden ser negativas.",
}


# ---------------------------------------------------------------------------
# Tipos de instalación
# ---------------------------------------------------------------------------


def list_facility_types(conn, q, limit, offset):
    return repo.list_facility_types(conn, q, limit, offset)


def get_facility_type(conn, facility_type_id):
    row = repo.get_facility_type(conn, facility_type_id)
    if row is None:
        raise ServiceError(404, "Tipo de instalación no encontrado")
    return row


def create_facility_type(conn, payload):
    try:
        with conn.transaction():
            return repo.insert_facility_type(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_facility_type(conn, facility_type_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            row = repo.update_facility_type(conn, facility_type_id, changes)
            if row is None:
                raise ServiceError(404, "Tipo de instalación no encontrado")
            return row
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_facility_type(conn, facility_type_id):
    try:
        with conn.transaction():
            if not repo.delete_facility_type(conn, facility_type_id):
                raise ServiceError(404, "Tipo de instalación no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Instalaciones
# ---------------------------------------------------------------------------


def list_facilities(conn, id_hotel, id_tipo_instalacion, q, limit, offset):
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(404, "Hotel no encontrado")
    if id_tipo_instalacion is not None and not repo.exists_facility_type(
        conn, id_tipo_instalacion
    ):
        raise ServiceError(404, "Tipo de instalación no encontrado")
    return repo.list_facilities(conn, id_hotel, id_tipo_instalacion, q, limit, offset)


def get_facility(conn, facility_id):
    row = repo.get_facility(conn, facility_id)
    if row is None:
        raise ServiceError(404, "Instalación no encontrada")
    return row


def _validate_facility_references(conn, id_hotel, id_tipo_instalacion):
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(422, "Hotel inexistente")
    if id_tipo_instalacion is not None and not repo.exists_facility_type(
        conn, id_tipo_instalacion
    ):
        raise ServiceError(422, "Tipo de instalación inexistente")


def create_facility(conn, payload):
    _validate_facility_references(conn, payload.id_hotel, payload.id_tipo_instalacion)
    try:
        with conn.transaction():
            return repo.insert_facility(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_facility(conn, facility_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            if repo.get_facility(conn, facility_id) is None:
                raise ServiceError(404, "Instalación no encontrada")
            _validate_facility_references(
                conn, changes.get("id_hotel"), changes.get("id_tipo_instalacion")
            )
            return repo.update_facility(conn, facility_id, changes)
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_facility(conn, facility_id):
    try:
        with conn.transaction():
            if not repo.delete_facility(conn, facility_id):
                raise ServiceError(404, "Instalación no encontrada")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _FACILITY_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Tipos de equipamiento
# ---------------------------------------------------------------------------


def list_equipment_types(conn, q, limit, offset):
    return repo.list_equipment_types(conn, q, limit, offset)


def get_equipment_type(conn, equipment_type_id):
    row = repo.get_equipment_type(conn, equipment_type_id)
    if row is None:
        raise ServiceError(404, "Tipo de equipamiento no encontrado")
    return row


def create_equipment_type(conn, payload):
    try:
        with conn.transaction():
            return repo.insert_equipment_type(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _EQUIPMENT_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK
        ) from exc


def update_equipment_type(conn, equipment_type_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            row = repo.update_equipment_type(conn, equipment_type_id, changes)
            if row is None:
                raise ServiceError(404, "Tipo de equipamiento no encontrado")
            return row
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _EQUIPMENT_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK
        ) from exc


def delete_equipment_type(conn, equipment_type_id):
    try:
        with conn.transaction():
            if not repo.delete_equipment_type(conn, equipment_type_id):
                raise ServiceError(404, "Tipo de equipamiento no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _EQUIPMENT_TYPE_CONSTRAINTS, _INTEGRITY_FALLBACK
        ) from exc


# ---------------------------------------------------------------------------
# Equipamiento
# ---------------------------------------------------------------------------


def _validate_equipment_location_exists(conn, id_instalacion, id_habitacion):
    if id_instalacion is not None and not repo.exists_facility(conn, id_instalacion):
        raise ServiceError(422, "Instalación inexistente")
    if id_habitacion is not None and not repo.exists_room(conn, id_habitacion):
        raise ServiceError(422, "Habitación inexistente")


def _validate_equipment_type_exists(conn, id_tipo_equipamiento):
    if id_tipo_equipamiento is not None and not repo.exists_equipment_type(
        conn, id_tipo_equipamiento
    ):
        raise ServiceError(422, "Tipo de equipamiento inexistente")


def list_equipment(
    conn,
    id_hotel,
    id_tipo_equipamiento,
    id_instalacion,
    id_habitacion,
    estado,
    q,
    limit,
    offset,
):
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(404, "Hotel no encontrado")
    if id_tipo_equipamiento is not None and not repo.exists_equipment_type(
        conn, id_tipo_equipamiento
    ):
        raise ServiceError(404, "Tipo de equipamiento no encontrado")
    if id_instalacion is not None and not repo.exists_facility(conn, id_instalacion):
        raise ServiceError(404, "Instalación no encontrada")
    if id_habitacion is not None and not repo.exists_room(conn, id_habitacion):
        raise ServiceError(404, "Habitación no encontrada")
    return repo.list_equipment(
        conn,
        id_hotel,
        id_tipo_equipamiento,
        id_instalacion,
        id_habitacion,
        estado,
        q,
        limit,
        offset,
    )


def get_equipment(conn, equipment_id):
    row = repo.get_equipment(conn, equipment_id)
    if row is None:
        raise ServiceError(404, "Equipamiento no encontrado")
    return row


def create_equipment(conn, payload):
    data = payload.model_dump()
    if (data.get("id_instalacion") is None) == (data.get("id_habitacion") is None):
        raise ServiceError(422, _SINGLE_LOCATION_MESSAGE)
    _validate_equipment_type_exists(conn, data["id_tipo_equipamiento"])
    _validate_equipment_location_exists(conn, data.get("id_instalacion"), data.get("id_habitacion"))
    try:
        with conn.transaction():
            return repo.insert_equipment(conn, data)
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _EQUIPMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def _resolve_equipment_location(current, changes):
    """Calcula la ubicación resultante de un PATCH exclusivo.

    Enviar una ubicación no nula mueve el equipo a esa ubicación y limpia la
    otra. Enviar ambas claves con valores no nulos, o dejar el equipo sin
    ubicación, se rechaza con 422.
    """
    has_inst = "id_instalacion" in changes
    has_hab = "id_habitacion" in changes
    if not has_inst and not has_hab:
        return current["id_instalacion"], current["id_habitacion"]

    if has_inst and has_hab:
        inst = changes["id_instalacion"]
        hab = changes["id_habitacion"]
        if inst is not None and hab is not None:
            raise ServiceError(422, _SINGLE_LOCATION_MESSAGE)
        if inst is None and hab is None:
            raise ServiceError(422, _SINGLE_LOCATION_MESSAGE)
        return inst, hab

    inst = changes["id_instalacion"] if has_inst else current["id_instalacion"]
    hab = changes["id_habitacion"] if has_hab else current["id_habitacion"]
    if has_inst and changes["id_instalacion"] is not None:
        hab = None
    if has_hab and changes["id_habitacion"] is not None:
        inst = None

    if (inst is None) == (hab is None):
        raise ServiceError(422, _SINGLE_LOCATION_MESSAGE)
    return inst, hab


def update_equipment(conn, equipment_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            current = repo.get_equipment(conn, equipment_id)
            if current is None:
                raise ServiceError(404, "Equipamiento no encontrado")

            if "id_tipo_equipamiento" in changes:
                _validate_equipment_type_exists(conn, changes["id_tipo_equipamiento"])

            if "id_instalacion" in changes or "id_habitacion" in changes:
                inst, hab = _resolve_equipment_location(current, changes)
                _validate_equipment_location_exists(conn, inst, hab)
                changes["id_instalacion"] = inst
                changes["id_habitacion"] = hab

            return repo.update_equipment(conn, equipment_id, changes)
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _EQUIPMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_equipment(conn, equipment_id):
    try:
        with conn.transaction():
            if not repo.delete_equipment(conn, equipment_id):
                raise ServiceError(404, "Equipamiento no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _EQUIPMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Incidencias
# ---------------------------------------------------------------------------


def list_incidents(
    conn,
    estado,
    prioridad,
    id_habitacion,
    id_instalacion,
    id_equipamiento,
    id_empleado_reporta,
    id_hotel,
    q,
    limit,
    offset,
):
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(404, "Hotel no encontrado")
    if id_habitacion is not None and not repo.exists_room(conn, id_habitacion):
        raise ServiceError(404, "Habitación no encontrada")
    if id_instalacion is not None and not repo.exists_facility(conn, id_instalacion):
        raise ServiceError(404, "Instalación no encontrada")
    if id_equipamiento is not None and not repo.exists_equipment(conn, id_equipamiento):
        raise ServiceError(404, "Equipamiento no encontrado")
    if id_empleado_reporta is not None and not repo.exists_employee(conn, id_empleado_reporta):
        raise ServiceError(404, "Empleado no encontrado")
    return repo.list_incidents(
        conn,
        estado,
        prioridad,
        id_habitacion,
        id_instalacion,
        id_equipamiento,
        id_empleado_reporta,
        id_hotel,
        q,
        limit,
        offset,
    )


def get_incident(conn, incident_id):
    row = repo.get_incident(conn, incident_id)
    if row is None:
        raise ServiceError(404, "Incidencia no encontrada")
    return row


def _validate_incident_affected_exists(conn, id_habitacion, id_instalacion, id_equipamiento):
    if id_habitacion is not None and not repo.exists_room(conn, id_habitacion):
        raise ServiceError(422, "Habitación inexistente")
    if id_instalacion is not None and not repo.exists_facility(conn, id_instalacion):
        raise ServiceError(422, "Instalación inexistente")
    if id_equipamiento is not None and not repo.exists_equipment(conn, id_equipamiento):
        raise ServiceError(422, "Equipamiento inexistente")


def _validate_reporting_employee_exists(conn, employee_id):
    if employee_id is not None and not repo.exists_employee(conn, employee_id):
        raise ServiceError(422, "Empleado que reporta inexistente")


def create_incident(conn, payload):
    data = payload.model_dump()
    if sum(value is not None for value in (
        data.get("id_habitacion"), data.get("id_instalacion"), data.get("id_equipamiento")
    )) != 1:
        raise ServiceError(422, _SINGLE_AFFECTED_MESSAGE)
    _validate_incident_affected_exists(
        conn, data.get("id_habitacion"), data.get("id_instalacion"), data.get("id_equipamiento")
    )
    _validate_reporting_employee_exists(conn, data.get("id_empleado_reporta"))

    report_time = datetime.now(timezone.utc)
    data["fecha_reporte"] = report_time
    if data["estado"] in RESOLVED_STATUSES:
        if data.get("fecha_resolucion") is None:
            data["fecha_resolucion"] = report_time
        elif data["fecha_resolucion"] < report_time:
            raise ServiceError(422, "fecha_resolucion no puede ser anterior a la fecha de reporte")
    elif data.get("fecha_resolucion") is not None:
        raise ServiceError(
            422, "fecha_resolucion solo puede indicarse cuando el estado es RESUELTA o CERRADA"
        )

    try:
        with conn.transaction():
            return repo.insert_incident(conn, data)
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _INCIDENT_CONSTRAINTS, _INTEGRITY_FALLBACK, _INCIDENT_CHECK_MESSAGE
        ) from exc


def update_incident(conn, incident_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            current = repo.get_incident(conn, incident_id)
            if current is None:
                raise ServiceError(404, "Incidencia no encontrada")

            resulting = {
                field: changes[field] if field in changes else current[field]
                for field in ("id_habitacion", "id_instalacion", "id_equipamiento")
            }
            if sum(value is not None for value in resulting.values()) != 1:
                raise ServiceError(422, _SINGLE_AFFECTED_MESSAGE)

            _validate_incident_affected_exists(
                conn,
                changes.get("id_habitacion"),
                changes.get("id_instalacion"),
                changes.get("id_equipamiento"),
            )
            if "id_empleado_reporta" in changes:
                _validate_reporting_employee_exists(conn, changes["id_empleado_reporta"])

            estado = changes.get("estado", current["estado"])
            if estado in RESOLVED_STATUSES:
                if "fecha_resolucion" in changes:
                    fecha_resolucion = changes["fecha_resolucion"]
                    if fecha_resolucion is None:
                        raise ServiceError(
                            422,
                            "fecha_resolucion debe informarse cuando el estado es RESUELTA o CERRADA",
                        )
                else:
                    fecha_resolucion = current["fecha_resolucion"]
                    if fecha_resolucion is None:
                        now = datetime.now(timezone.utc)
                        fecha_resolucion = max(now, current["fecha_reporte"])
                if fecha_resolucion < current["fecha_reporte"]:
                    raise ServiceError(
                        422, "fecha_resolucion no puede ser anterior a la fecha de reporte"
                    )
            else:
                if changes.get("fecha_resolucion") is not None:
                    raise ServiceError(
                        422,
                        "fecha_resolucion solo puede indicarse cuando el estado es RESUELTA o CERRADA",
                    )
                fecha_resolucion = None

            changes["estado"] = estado
            changes["fecha_resolucion"] = fecha_resolucion
            return repo.update_incident(conn, incident_id, changes)
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _INCIDENT_CONSTRAINTS, _INTEGRITY_FALLBACK, _INCIDENT_CHECK_MESSAGE
        ) from exc


def delete_incident(conn, incident_id):
    try:
        with conn.transaction():
            if not repo.delete_incident(conn, incident_id):
                raise ServiceError(404, "Incidencia no encontrada")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _INCIDENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Intervenciones de mantenimiento
# ---------------------------------------------------------------------------


def _attach_employees(conn, rows):
    assignments = repo.assignments_for(conn, [row["id_intervencion"] for row in rows])
    grouped: dict[int, list[dict]] = {}
    for item in assignments:
        grouped.setdefault(item["id_intervencion"], []).append(
            {
                "id_empleado": item["id_empleado"],
                "horas_trabajadas": item["horas_trabajadas"],
            }
        )
    for row in rows:
        row["empleados"] = grouped.get(row["id_intervencion"], [])
    return rows


def _get_intervention_with_employees(conn, intervention_id):
    row = repo.get_intervention(conn, intervention_id)
    if row is None:
        raise ServiceError(404, "Intervención no encontrada")
    row["empleados"] = repo.list_assignments(conn, intervention_id)
    return row


def list_interventions(conn, id_incidencia, id_empleado, id_hotel, q, limit, offset):
    if id_incidencia is not None and not repo.exists_incident(conn, id_incidencia):
        raise ServiceError(404, "Incidencia no encontrada")
    if id_empleado is not None and not repo.exists_employee(conn, id_empleado):
        raise ServiceError(404, "Empleado no encontrado")
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(404, "Hotel no encontrado")
    rows = repo.list_interventions(conn, id_incidencia, id_empleado, id_hotel, q, limit, offset)
    return _attach_employees(conn, rows)


def get_intervention(conn, intervention_id):
    return _get_intervention_with_employees(conn, intervention_id)


def _validate_intervention_employees_exist(conn, empleados):
    for item in empleados:
        if not repo.exists_employee(conn, item["id_empleado"]):
            raise ServiceError(422, "Empleado inexistente")


def create_intervention(conn, payload):
    data = payload.model_dump()
    empleados = data.pop("empleados")
    if not repo.exists_incident(conn, data["id_incidencia"]):
        raise ServiceError(422, "Incidencia inexistente")
    _validate_intervention_employees_exist(conn, empleados)
    if data.get("fecha_fin") is not None and data["fecha_fin"] < data["fecha_inicio"]:
        raise ServiceError(422, "fecha_fin no puede ser anterior a fecha_inicio")
    try:
        with conn.transaction():
            intervention_id = repo.insert_intervention(conn, data)
            for item in empleados:
                repo.insert_assignment(
                    conn, intervention_id, item["id_empleado"], item.get("horas_trabajadas")
                )
            return _get_intervention_with_employees(conn, intervention_id)
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _INTERVENTION_CONSTRAINTS, _INTEGRITY_FALLBACK, _INTERVENTION_CHECK_MESSAGE
        ) from exc


_NOT_PROVIDED = object()


def update_intervention(conn, intervention_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    empleados = changes.pop("empleados", _NOT_PROVIDED)
    try:
        with conn.transaction():
            current = repo.get_intervention(conn, intervention_id)
            if current is None:
                raise ServiceError(404, "Intervención no encontrada")

            if "fecha_fin" in changes and changes["fecha_fin"] is not None:
                if changes["fecha_fin"] < current["fecha_inicio"]:
                    raise ServiceError(422, "fecha_fin no puede ser anterior a fecha_inicio")

            if empleados is not _NOT_PROVIDED:
                _validate_intervention_employees_exist(conn, empleados)
                repo.delete_assignments(conn, intervention_id)
                for item in empleados:
                    repo.insert_assignment(
                        conn, intervention_id, item["id_empleado"], item.get("horas_trabajadas")
                    )

            repo.update_intervention(conn, intervention_id, changes)
            return _get_intervention_with_employees(conn, intervention_id)
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _INTERVENTION_CONSTRAINTS, _INTEGRITY_FALLBACK, _INTERVENTION_CHECK_MESSAGE
        ) from exc


def delete_intervention(conn, intervention_id):
    with conn.transaction():
        if not repo.delete_intervention(conn, intervention_id):
            raise ServiceError(404, "Intervención no encontrada")


def add_intervention_employee(conn, intervention_id, payload):
    try:
        with conn.transaction():
            if not repo.exists_intervention(conn, intervention_id):
                raise ServiceError(404, "Intervención no encontrada")
            if not repo.exists_employee(conn, payload.id_empleado):
                raise ServiceError(422, "Empleado inexistente")
            return repo.insert_assignment(
                conn, intervention_id, payload.id_empleado, payload.horas_trabajadas
            )
    except IntegrityError as exc:
        raise translate_integrity_error(
            exc, _ASSIGNMENT_CONSTRAINTS, _INTEGRITY_FALLBACK, _INTERVENTION_CHECK_MESSAGE
        ) from exc


def update_intervention_employee(conn, intervention_id, employee_id, payload):
    with conn.transaction():
        if not repo.exists_intervention(conn, intervention_id):
            raise ServiceError(404, "Intervención no encontrada")
        row = repo.update_assignment(
            conn, intervention_id, employee_id, payload.horas_trabajadas
        )
        if row is None:
            raise ServiceError(404, "Asignación no encontrada")
        return row


def remove_intervention_employee(conn, intervention_id, employee_id):
    with conn.transaction():
        if not repo.exists_intervention(conn, intervention_id):
            raise ServiceError(404, "Intervención no encontrada")
        if not repo.delete_assignment(conn, intervention_id, employee_id):
            raise ServiceError(404, "Asignación no encontrada")
