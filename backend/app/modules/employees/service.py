from psycopg import IntegrityError

from . import repository as repo
from .errors import ServiceError, translate_integrity_error

_INTEGRITY_FALLBACK = (
    "La operación entra en conflicto con una restricción de integridad de la base de datos."
)

_DEPARTMENT_CONSTRAINTS = {
    "uq_dep_nombre": "Ya existe un departamento con ese nombre.",
    "fk_car_dep": "No se puede eliminar el departamento porque tiene cargos asociados.",
}

_POSITION_CONSTRAINTS = {
    "uq_car_departamento_nombre": "Ya existe un cargo con ese nombre en el departamento.",
    "fk_car_dep": "El departamento indicado no existe.",
    "fk_epl_car": "No se puede eliminar el cargo porque tiene empleados asociados.",
}

_EMPLOYEE_CONSTRAINTS = {
    "uq_epl_id_persona": "Ya existe un empleado asociado a esa persona.",
    "uq_epl_codigo_empleado": "Ya existe un empleado con ese código.",
    "fk_epl_per": "La persona indicada no existe.",
    "fk_epl_hot": "El hotel indicado no existe.",
    "fk_epl_car": "El cargo indicado no existe.",
    "ck_epl_baja": "fecha_baja no puede ser anterior a fecha_contratacion.",
    "fk_inc_epl": "No se puede eliminar el empleado porque tiene incidencias o intervenciones asociadas.",
    "fk_ine_epl": "No se puede eliminar el empleado porque tiene incidencias o intervenciones asociadas.",
    "fk_pag_epl": "No se puede eliminar el empleado porque tiene pagos asociados.",
    "fk_sol_epl": "No se puede eliminar el empleado porque tiene solicitudes de servicio asociadas.",
}

_SCHEDULE_CONSTRAINTS = {
    "uq_hor_empleado_dia_semana_hora_inicio_vigente_desde": (
        "Ya existe un horario para ese empleado con el mismo día, hora de inicio y vigencia desde."
    ),
    "fk_hor_epl": "El empleado indicado no existe.",
    "ck_hor_dia_semana": "dia_semana debe estar entre 1 y 7.",
    "ck_hor_horas": "hora_inicio y hora_fin no pueden ser iguales.",
    "ck_hor_vigencia": "vigente_hasta no puede ser anterior a vigente_desde.",
}


# ---------------------------------------------------------------------------
# Departamentos
# ---------------------------------------------------------------------------


def list_departments(conn, q, limit, offset):
    return repo.list_departments(conn, q, limit, offset)


def get_department(conn, department_id):
    row = repo.get_department(conn, department_id)
    if row is None:
        raise ServiceError(404, "Departamento no encontrado")
    return row


def create_department(conn, payload):
    try:
        with conn.transaction():
            return repo.insert_department(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _DEPARTMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_department(conn, department_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    try:
        with conn.transaction():
            row = repo.update_department(conn, department_id, changes)
            if row is None:
                raise ServiceError(404, "Departamento no encontrado")
            return row
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _DEPARTMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_department(conn, department_id):
    try:
        with conn.transaction():
            if not repo.delete_department(conn, department_id):
                raise ServiceError(404, "Departamento no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _DEPARTMENT_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Cargos
# ---------------------------------------------------------------------------


def list_positions(conn, id_departamento, q, limit, offset):
    if id_departamento is not None and not repo.exists_department(conn, id_departamento):
        raise ServiceError(404, "Departamento no encontrado")
    return repo.list_positions(conn, id_departamento, q, limit, offset)


def get_position(conn, position_id):
    row = repo.get_position(conn, position_id)
    if row is None:
        raise ServiceError(404, "Cargo no encontrado")
    return row


def create_position(conn, payload):
    if not repo.exists_department(conn, payload.id_departamento):
        raise ServiceError(422, "Departamento inexistente")
    try:
        with conn.transaction():
            return repo.insert_position(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _POSITION_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_position(conn, position_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    if "id_departamento" in changes and not repo.exists_department(conn, changes["id_departamento"]):
        raise ServiceError(422, "Departamento inexistente")
    try:
        with conn.transaction():
            row = repo.update_position(conn, position_id, changes)
            if row is None:
                raise ServiceError(404, "Cargo no encontrado")
            return row
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _POSITION_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_position(conn, position_id):
    try:
        with conn.transaction():
            if not repo.delete_position(conn, position_id):
                raise ServiceError(404, "Cargo no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _POSITION_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Empleados
# ---------------------------------------------------------------------------


def _validate_employee_references(conn, id_persona, id_hotel, id_cargo):
    if id_persona is not None and not repo.exists_person(conn, id_persona):
        raise ServiceError(422, "Persona inexistente")
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(422, "Hotel inexistente")
    if id_cargo is not None and not repo.exists_position(conn, id_cargo):
        raise ServiceError(422, "Cargo inexistente")


def list_employees(conn, id_hotel, id_departamento, id_cargo, activo, q, limit, offset):
    if id_hotel is not None and not repo.exists_hotel(conn, id_hotel):
        raise ServiceError(404, "Hotel no encontrado")
    if id_departamento is not None and not repo.exists_department(conn, id_departamento):
        raise ServiceError(404, "Departamento no encontrado")
    if id_cargo is not None and not repo.exists_position(conn, id_cargo):
        raise ServiceError(404, "Cargo no encontrado")
    return repo.list_employees(conn, id_hotel, id_departamento, id_cargo, activo, q, limit, offset)


def get_employee(conn, employee_id):
    row = repo.get_employee(conn, employee_id)
    if row is None:
        raise ServiceError(404, "Empleado no encontrado")
    return row


def create_employee(conn, payload):
    _validate_employee_references(conn, payload.id_persona, payload.id_hotel, payload.id_cargo)
    try:
        with conn.transaction():
            return repo.insert_employee(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _EMPLOYEE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_employee(conn, employee_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    with conn.transaction():
        current = repo.get_employee(conn, employee_id)
        if current is None:
            raise ServiceError(404, "Empleado no encontrado")

        _validate_employee_references(
            conn,
            changes.get("id_persona"),
            changes.get("id_hotel"),
            changes.get("id_cargo"),
        )

        fecha_contratacion = changes.get("fecha_contratacion", current["fecha_contratacion"])
        fecha_baja = changes.get("fecha_baja", current["fecha_baja"])
        if fecha_baja is not None and fecha_baja < fecha_contratacion:
            raise ServiceError(422, "fecha_baja no puede ser anterior a fecha_contratacion")

        try:
            return repo.update_employee(conn, employee_id, changes)
        except IntegrityError as exc:
            raise translate_integrity_error(exc, _EMPLOYEE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_employee(conn, employee_id):
    try:
        with conn.transaction():
            if not repo.delete_employee(conn, employee_id):
                raise ServiceError(404, "Empleado no encontrado")
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _EMPLOYEE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


# ---------------------------------------------------------------------------
# Horarios de empleados
# ---------------------------------------------------------------------------


def _validate_schedule_values(hora_inicio, hora_fin, vigente_desde, vigente_hasta):
    if hora_inicio == hora_fin:
        raise ServiceError(422, "hora_inicio y hora_fin no pueden ser iguales")
    if vigente_hasta is not None and vigente_hasta < vigente_desde:
        raise ServiceError(422, "vigente_hasta no puede ser anterior a vigente_desde")


def list_schedules(conn, id_empleado, dia_semana, vigente_en, limit, offset):
    if id_empleado is not None and not repo.exists_employee(conn, id_empleado):
        raise ServiceError(404, "Empleado no encontrado")
    return repo.list_schedules(conn, id_empleado, dia_semana, vigente_en, limit, offset)


def get_schedule(conn, schedule_id):
    row = repo.get_schedule(conn, schedule_id)
    if row is None:
        raise ServiceError(404, "Horario no encontrado")
    return row


def create_schedule(conn, payload):
    if not repo.exists_employee(conn, payload.id_empleado):
        raise ServiceError(422, "Empleado inexistente")
    try:
        with conn.transaction():
            return repo.insert_schedule(conn, payload.model_dump())
    except IntegrityError as exc:
        raise translate_integrity_error(exc, _SCHEDULE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def update_schedule(conn, schedule_id, payload):
    changes = payload.model_dump(exclude_unset=True)
    with conn.transaction():
        current = repo.get_schedule(conn, schedule_id)
        if current is None:
            raise ServiceError(404, "Horario no encontrado")

        if "id_empleado" in changes and not repo.exists_employee(conn, changes["id_empleado"]):
            raise ServiceError(422, "Empleado inexistente")

        _validate_schedule_values(
            changes.get("hora_inicio", current["hora_inicio"]),
            changes.get("hora_fin", current["hora_fin"]),
            changes.get("vigente_desde", current["vigente_desde"]),
            changes.get("vigente_hasta", current["vigente_hasta"]),
        )

        try:
            return repo.update_schedule(conn, schedule_id, changes)
        except IntegrityError as exc:
            raise translate_integrity_error(exc, _SCHEDULE_CONSTRAINTS, _INTEGRITY_FALLBACK) from exc


def delete_schedule(conn, schedule_id):
    with conn.transaction():
        if not repo.delete_schedule(conn, schedule_id):
            raise ServiceError(404, "Horario no encontrado")
