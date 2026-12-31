# Módulo 3: Empleados y organización

Implementación del módulo 3 sobre las tablas `departamento`, `cargo`, `empleado` y
`horario_empleado` del esquema original. Usa el pool compartido `app.db.pool`
(`dict_row`), SQL parametrizado con `%s`, transacciones de psycopg 3 y FastAPI.

No modifica `backend/app/main.py`, `backend/app/db.py`, `backend/app/core/config.py`,
`backend/app/api/v1/router.py` ni el SQL central.

## Estructura

| Archivo | Responsabilidad |
|---|---|
| `schemas.py` | Modelos Pydantic de entrada/salida, con `extra="forbid"`, longitudes máximas del SQL y validaciones de fechas/horas. |
| `repository.py` | Consultas SQL parametrizadas, filtros, paginación determinista e inserciones/actualizaciones con lista blanca de columnas. |
| `service.py` | Reglas de negocio, comprobación de referencias, transacciones y traducción de errores de integridad a 409. |
| `errors.py` | `ServiceError` y traducción de `IntegrityError` por nombre de restricción. |
| `routers/*.py` | Routers HTTP por recurso; usan `pool.connection()` y devuelven 404/409/422/204. |
| `router.py` | Agrupa los cuatro routers del módulo. |

Pruebas: `backend/tests/test_employees_schemas.py` y
`backend/tests/test_employees_api_integration.py` (PostgreSQL real).

## Prefijos y operaciones

Todos los recursos exponen `GET` (lista), `POST` (alta), `GET /{id}`, `PATCH /{id}`
(actualización parcial) y `DELETE /{id}`:

| Recurso | Prefijo | Identificador |
|---|---|---|
| Departamentos | `/api/v1/departments` | `id_departamento` (`department_id` en la ruta) |
| Cargos | `/api/v1/positions` | `id_cargo` (`position_id` en la ruta) |
| Empleados | `/api/v1/employees` | `id_empleado` (`employee_id` en la ruta) |
| Horarios | `/api/v1/employee-schedules` | `id_horario_empleado` (`schedule_id` en la ruta) |

Los routers están definidos sin el prefijo `/api/v1`; ese prefijo lo aporta el router
central al integrarlos (ver más abajo).

## Listados, filtros y paginación

Todos los listados devuelven un array JSON, aceptan `limit` (1–200, por defecto 50) y
`offset` (≥ 0, por defecto 0), y tienen orden determinista:

| Listado | Filtros | Orden |
|---|---|---|
| `GET /departments` | `q` (nombre o descripción, `ILIKE`) | `nombre`, `id_departamento` |
| `GET /positions` | `id_departamento`, `q` (nombre o descripción) | `nombre`, `id_cargo` |
| `GET /employees` | `id_hotel`, `id_departamento`, `id_cargo`, `activo` (`true`=sin `fecha_baja`, `false`=con `fecha_baja`), `q` (código, nombres, apellidos o nombre del cargo) | `apellidos`, `nombres`, `id_empleado` |
| `GET /employee-schedules` | `id_empleado`, `dia_semana` (1–7), `vigente_en` (fecha incluida en `[vigente_desde, vigente_hasta]`; `vigente_hasta` nulo = sin fin) | `id_empleado`, `dia_semana`, `hora_inicio`, `vigente_desde DESC`, `id_horario_empleado` |

Los filtros por referencia (`id_hotel`, `id_departamento`, `id_cargo`, `id_empleado`)
responden **404** si el recurso filtrado no existe.

## Payloads

### Departamentos (`DepartmentCreate` / `DepartmentUpdate` / `DepartmentRead`)

- Alta: `nombre` (obligatorio, 1–80, se recorta), `descripcion` (opcional, texto o `null`).
- PATCH: al menos un campo; `nombre` no admite `null`; `descripcion: null` la limpia.
- Respuesta: `id_departamento`, `nombre`, `descripcion`.

### Cargos (`PositionCreate` / `PositionUpdate` / `PositionRead`)

- Alta: `id_departamento` (> 0), `nombre` (1–80), `descripcion` opcional.
- PATCH: al menos un campo; `id_departamento` y `nombre` no admiten `null`;
  `descripcion: null` la limpia.
- Respuesta: `id_cargo`, `id_departamento`, `departamento_nombre`, `nombre`,
  `descripcion`.

### Empleados (`EmployeeCreate` / `EmployeeUpdate` / `EmployeeRead`)

- Alta: `id_persona` (> 0), `id_hotel` (> 0), `id_cargo` (> 0), `codigo_empleado`
  (1–20), `fecha_contratacion` (`YYYY-MM-DD`), `fecha_baja` opcional (`null` permitido).
- PATCH: al menos un campo; `id_persona`, `id_hotel`, `id_cargo`, `codigo_empleado` y
  `fecha_contratacion` no admiten `null`; `fecha_baja: null` la limpia (reactivación).
- Validación: `fecha_baja >= fecha_contratacion` (en alta por Pydantic; en PATCH se
  comprueba contra el valor resultante).
- Respuesta: `id_empleado`, `id_persona`, `nombres`, `apellidos`, `id_hotel`,
  `hotel_nombre`, `id_cargo`, `cargo_nombre`, `id_departamento`,
  `departamento_nombre`, `codigo_empleado`, `fecha_contratacion`, `fecha_baja`.

### Horarios (`ScheduleCreate` / `ScheduleUpdate` / `ScheduleRead`)

- Alta: `id_empleado` (> 0), `dia_semana` (1–7), `hora_inicio` y `hora_fin` (`HH:MM`
  o `HH:MM:SS`), `vigente_desde` (fecha), `vigente_hasta` opcional.
- PATCH: al menos un campo; `id_empleado`, `dia_semana`, `hora_inicio`, `hora_fin` y
  `vigente_desde` no admiten `null`; `vigente_hasta: null` la limpia.
- Validaciones: `hora_inicio <> hora_fin` (se permiten turnos nocturnos, p. ej.
  22:00–06:00, porque el esquema no exige `hora_fin > hora_inicio`);
  `vigente_hasta >= vigente_desde`.
- Respuesta: `id_horario_empleado`, `id_empleado`, `dia_semana`, `hora_inicio`,
  `hora_fin`, `vigente_desde`, `vigente_hasta`.

## Códigos HTTP y errores

- **200**: lectura, listado o actualización correcta.
- **201**: alta correcta.
- **204**: borrado correcto (sin cuerpo).
- **422**: payload inválido (campos extra, longitudes, rangos, fechas/horas, tipos),
  parámetros de ruta/consulta inválidos, o referencia inexistente en el cuerpo
  (`id_departamento`, `id_persona`, `id_hotel`, `id_cargo`, `id_empleado`).
- **404**: recurso solicitado inexistente o filtro de referencia inexistente.
- **409**: conflicto de unicidad o de integridad:
  - departamento duplicado (`uq_dep_nombre`);
  - cargo duplicado en el mismo departamento (`uq_car_departamento_nombre`);
  - empleado con persona o código ya usados (`uq_epl_id_persona`,
    `uq_epl_codigo_empleado`);
  - horario duplicado para empleado/día/hora de inicio/vigencia desde
    (`uq_hor_empleado_dia_semana_hora_inicio_vigente_desde`);
  - borrado restringido por FK: departamento con cargos (`fk_car_dep`), cargo con
    empleados (`fk_epl_car`), empleado referenciado por incidencias, intervenciones,
    pagos o solicitudes de servicio (`fk_inc_epl`, `fk_ine_epl`, `fk_pag_epl`,
    `fk_sol_epl`).

El borrado de un empleado elimina en cascada sus horarios (`fk_hor_epl ON DELETE
CASCADE`), por lo que responde 204; el resto de referencias bloquean el borrado con 409.

Reglas ya garantizadas por PostgreSQL que el servicio no duplica: PK, FK, UNIQUE,
CHECK y `ON DELETE`; los errores de integridad no previstos se traducen a 409 con
mensaje genérico.

## Integración en el router central (tarea del responsable de main)

El archivo `backend/app/api/v1/router.py` no se modificó en esta rama. Para exponer
el módulo bajo `/api/v1`, aplicar este cambio:

```python
from app.modules.employees.router import router as employees_router

api_router.include_router(employees_router)
```

Los routers del módulo ya declaran sus prefijos (`/departments`, `/positions`,
`/employees`, `/employee-schedules`) y etiquetas OpenAPI, por lo que no necesitan
`prefix` ni `tags` adicionales. Tras integrarlo hay que actualizar también:

1. `scripts/validate_api_inventory.py`: añadir las 20 operaciones nuevas del módulo
   (`EXPECTED`).
2. `docs/API_INVENTARIO.md`: pasar los endpoints del módulo 3 a "Implementado" y
   actualizar el total de operaciones.
3. `docs/CONTRATO_API_FRONTEND.md`: documentar los contratos de este README.

Las pruebas de integración montan el router del módulo directamente en `app`
(`app.include_router(employees_router, prefix="/api/v1")`) solo dentro del test,
para no depender de la edición del router central.

## Pruebas

Con PostgreSQL real (por ejemplo la BD local de pruebas configurada en el README del
backend):

```powershell
cd backend
$env:DATABASE_URL = "postgresql://postgres@127.0.0.1:5432/hotelmanager_test"
$env:APP_ENV = "test"
$env:AUTO_CREATE_DATABASE = "true"
python -m pytest -q tests/test_employees_schemas.py tests/test_employees_api_integration.py
```

- `test_employees_schemas.py`: validaciones Pydantic (recorte de espacios, campos
  extra, nulos en PATCH, fechas, horas, turnos nocturnos).
- `test_employees_api_integration.py`: CRUD, búsqueda, filtros, paginación, 404/409/422,
  conflicto departamento-cargo, empleado de hotel, borrado restringido y cascada de
  horarios, todo contra PostgreSQL 16.

## Limitaciones

- No hay autenticación, autorización ni aislamiento por hotel; estos endpoints son
  administrativos y no deben exponerse públicamente hasta implementar seguridad.
- No se gestionan nóminas/salarios (PD-07).
- La pertenencia de un empleado a un hotel es un dato del empleado (`id_hotel`); el
  cargo pertenece a un departamento y no se restringe por hotel porque el esquema no
  lo exige.
