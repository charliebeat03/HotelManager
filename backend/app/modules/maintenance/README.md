# Módulo 6: Instalaciones, equipamiento y mantenimiento

Implementación del módulo 6 sobre las tablas `tipo_instalacion`, `instalacion`,
`tipo_equipamiento`, `equipamiento`, `incidencia`,
`intervencion_mantenimiento` e `intervencion_empleado` del esquema original. Usa el
pool compartido `app.db.pool` (`dict_row`), SQL parametrizado con `%s`, transacciones
de psycopg 3 y FastAPI.

No modifica `backend/app/main.py`, `backend/app/db.py`, `backend/app/core/config.py`,
`backend/app/api/v1/router.py` ni el SQL central.

## Estructura

| Archivo | Responsabilidad |
|---|---|
| `schemas.py` | Modelos Pydantic de entrada/salida, con `extra="forbid"`, longitudes del SQL, literales de estado/prioridad y validaciones de ubicación/elemento afectado/fechas/horas. |
| `repository.py` | Consultas SQL parametrizadas, filtros, paginación, vistas `v_incidencia_hotel`, y operaciones de `intervencion_empleado`. |
| `service.py` | Reglas de negocio, comprobación de referencias, transacciones (intervención + asignaciones), transición estado/fecha de resolución y traducción de errores de integridad/triggers a 409. |
| `errors.py` | `ServiceError` y traducción de `IntegrityError` por restricción o SQLSTATE `23514` de triggers. |
| `routers/*.py` | Routers por recurso; los de tipos se registran antes que los de recursos con `{id}` para que `/facilities/types` y `/equipment/types` no se interpreten como identificadores. |
| `router.py` | Agrupa los seis routers del módulo. |

Pruebas: `backend/tests/test_maintenance_schemas.py` y
`backend/tests/test_maintenance_api_integration.py` (PostgreSQL real).

## Endpoints

| Método y ruta | Descripción |
|---|---|
| `GET/POST /api/v1/facilities/types` | Listado y alta de tipos de instalación |
| `GET/PATCH/DELETE /api/v1/facilities/types/{facility_type_id}` | Detalle, edición y borrado |
| `GET/POST /api/v1/facilities` | Listado y alta de instalaciones |
| `GET/PATCH/DELETE /api/v1/facilities/{facility_id}` | Detalle, edición y borrado |
| `GET/POST /api/v1/equipment/types` | Listado y alta de tipos de equipamiento |
| `GET/PATCH/DELETE /api/v1/equipment/types/{equipment_type_id}` | Detalle, edición y borrado |
| `GET/POST /api/v1/equipment` | Listado y alta de equipamiento |
| `GET/PATCH/DELETE /api/v1/equipment/{equipment_id}` | Detalle, edición y borrado |
| `GET/POST /api/v1/incidents` | Listado y alta de incidencias |
| `GET/PATCH/DELETE /api/v1/incidents/{incident_id}` | Detalle, edición y borrado |
| `GET/POST /api/v1/maintenance-interventions` | Listado y alta de intervenciones (con empleados) |
| `GET/PATCH/DELETE /api/v1/maintenance-interventions/{intervention_id}` | Detalle, edición y borrado |
| `POST /api/v1/maintenance-interventions/{intervention_id}/employees` | Asigna un empleado a la intervención |
| `PATCH /api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}` | Actualiza `horas_trabajadas` de la asignación |
| `DELETE /api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}` | Quita la asignación |

Los routers están definidos sin el prefijo `/api/v1`; ese prefijo lo aporta el router
central al integrarlos (ver más abajo).

## Listados, filtros y paginación

Todos los listados devuelven un array JSON, aceptan `limit` (1–200, por defecto 50) y
`offset` (≥ 0, por defecto 0), y tienen orden determinista:

| Listado | Filtros | Orden |
|---|---|---|
| `GET /facilities/types` | `q` (nombre) | `nombre`, `id_tipo_instalacion` |
| `GET /facilities` | `id_hotel`, `id_tipo_instalacion`, `q` (nombre o ubicación) | `id_hotel`, `nombre`, `id_instalacion` |
| `GET /equipment/types` | `q` (nombre) | `nombre`, `id_tipo_equipamiento` |
| `GET /equipment` | `id_hotel` (hotel deducido de la ubicación), `id_tipo_equipamiento`, `id_instalacion`, `id_habitacion`, `estado`, `q` (nombre, marca, modelo o número de serie) | `nombre`, `id_equipamiento` |
| `GET /incidents` | `estado`, `prioridad`, `id_habitacion`, `id_instalacion`, `id_equipamiento`, `id_empleado_reporta`, `id_hotel` (vía `v_incidencia_hotel`), `q` (título o descripción) | `fecha_reporte DESC`, `id_incidencia DESC` |
| `GET /maintenance-interventions` | `id_incidencia`, `id_empleado`, `id_hotel` (hotel de la incidencia), `q` (descripción del trabajo o resultado) | `fecha_inicio DESC`, `id_intervencion DESC` |

Los filtros por referencia inexistente responden **404**; los valores inválidos de
`estado`/`prioridad`/paginación responden **422**.

## Payloads y reglas

### Tipos de instalación y de equipamiento

- Alta: `nombre` (obligatorio, recortado; máx. 60 para instalación y 80 para
  equipamiento). PATCH: solo `nombre`, no nulo.
- Respuesta: `id_tipo_instalacion`/`id_tipo_equipamiento` y `nombre`.

### Instalaciones (`FacilityCreate` / `FacilityUpdate` / `FacilityRead`)

- Alta: `id_hotel`, `id_tipo_instalacion`, `nombre` (1–100), `ubicacion` (opcional,
  máx. 100), `capacidad` (opcional, entero 1–32767, `smallint` del SQL).
- PATCH: parcial; `id_hotel`, `id_tipo_instalacion` y `nombre` no admiten `null`;
  `ubicacion` y `capacidad` sí se pueden limpiar con `null`.
- Respuesta: `id_instalacion`, `id_hotel`, `hotel_nombre`, `id_tipo_instalacion`,
  `tipo_instalacion_nombre`, `nombre`, `ubicacion`, `capacidad`.

### Equipamiento (`EquipmentCreate` / `EquipmentUpdate` / `EquipmentRead`)

- Alta: `id_tipo_equipamiento`, `nombre` (1–100), `marca`, `modelo`, `numero_serie`
  (opcionales, máx. 60), `fecha_adquisicion` (opcional), `estado` (por defecto
  `OPERATIVO`; permitidos `OPERATIVO`, `EN_REPARACION`, `BAJA`), y **exactamente uno**
  de `id_instalacion` o `id_habitacion`.
- PATCH: parcial; `id_tipo_equipamiento`, `nombre` y `estado` no admiten `null`; los
  campos opcionales sí. En ubicación:
  - enviar una ubicación no nula mueve el equipo a ella y limpia la otra;
  - enviar ambas claves con valores no nulos → 422;
  - dejar el equipo sin ubicación (ambas `null`, o anular la única ubicación actual) → 422.
- Respuesta: `id_equipamiento`, `id_tipo_equipamiento`, `tipo_equipamiento_nombre`,
  `id_instalacion`, `id_habitacion`, `id_hotel` (deducido de la ubicación), `nombre`,
  `marca`, `modelo`, `numero_serie`, `fecha_adquisicion`, `estado`.

### Incidencias (`IncidentCreate` / `IncidentUpdate` / `IncidentRead`)

- Alta: **exactamente uno** de `id_habitacion`, `id_instalacion`, `id_equipamiento`;
  `titulo` (1–150), `descripcion` opcional, `prioridad` (`BAJA`, `MEDIA`, `ALTA`,
  `CRITICA`; por defecto `MEDIA`), `estado` (`ABIERTA`, `EN_PROCESO`, `RESUELTA`,
  `CERRADA`; por defecto `ABIERTA`), `id_empleado_reporta` opcional y
  `fecha_resolucion` opcional (datetime con zona horaria).
- `fecha_reporte` la asigna el servidor en el alta (UTC actual); no se acepta en el
  payload.
- PATCH: parcial; `titulo`, `prioridad` y `estado` no admiten `null`. El elemento
  afectado se puede cambiar anulando el actual y asignando otro en la misma petición
  (siempre debe quedar exactamente uno).
- Coherencia estado/fecha de resolución (`ck_inc_estado_fecha`, `ck_inc_resolucion`):
  - `RESUELTA` y `CERRADA` exigen `fecha_resolucion`. Si al crear o al cambiar a uno
    de esos estados no se envía fecha, se registra el instante actual; si se envía una
    fecha anterior a `fecha_reporte`, responde 422.
  - En estados no resueltos no se admite `fecha_resolucion` no nula (422).
  - Al pasar de un estado resuelto a uno no resuelto se limpia `fecha_resolucion`
    automáticamente; enviar `fecha_resolucion: null` mientras el estado es resuelto
    responde 422.
- Respuesta: `id_incidencia`, `id_habitacion`, `id_instalacion`, `id_equipamiento`,
  `id_hotel` (hotel del elemento afectado, vía `v_incidencia_hotel`), `titulo`,
  `descripcion`, `prioridad`, `estado`, `id_empleado_reporta`, `fecha_reporte`,
  `fecha_resolucion`.

### Intervenciones (`InterventionCreate` / `InterventionUpdate` / `InterventionRead`)

- Alta: `id_incidencia`, `descripcion_trabajo` (obligatoria, no vacía),
  `fecha_inicio` (datetime con zona horaria), `fecha_fin` opcional
  (`>= fecha_inicio`), `resultado` opcional (máx. 200) y `empleados` opcional (lista
  de `{id_empleado, horas_trabajadas?}`).
- `horas_trabajadas`: decimal `numeric(5,2)`, entre 0 y 999.99, máximo 2 decimales;
  `null` permitido. Se serializa como cadena decimal en JSON.
- No se permiten empleados repetidos en la lista (422).
- La intervención y sus asignaciones se insertan en una sola transacción: si falla
  cualquier asignación (por ejemplo, empleado de otro hotel), se revierte todo.
- PATCH: parcial; `descripcion_trabajo` y `empleados` no admiten `null`;
  `fecha_fin` se valida contra el `fecha_inicio` existente; `fecha_inicio` no se
  modifica por API. Enviar `empleados` reemplaza la lista completa de asignaciones de
  forma atómica (`[]` las elimina); si el reemplazo falla se conservan las anteriores.
- Respuesta: `id_intervencion`, `id_incidencia`, `id_hotel` (hotel de la incidencia),
  `descripcion_trabajo`, `fecha_inicio`, `fecha_fin`, `resultado`, `empleados` (lista
  ordenada por `id_empleado` con `id_empleado` y `horas_trabajadas`).

### Asignaciones individuales

- `POST .../employees`: `{id_empleado, horas_trabajadas?}` → 201 con
  `{id_empleado, horas_trabajadas}`.
- `PATCH .../employees/{employee_id}`: exige `horas_trabajadas` en el cuerpo (admite
  `null` para limpiar las horas) → 200 con la asignación.
- `DELETE .../employees/{employee_id}` → 204.
- 404 si la intervención o la asignación no existe; 422 si el empleado no existe o
  las horas son inválidas; 409 si el empleado ya está asignado o pertenece a otro
  hotel.

## Códigos HTTP y errores

- **200/201/204**: lectura, alta y borrado correctos.
- **422**: payload o parámetros inválidos; referencias inexistentes en el cuerpo
  (`id_hotel`, `id_tipo_instalacion`, `id_tipo_equipamiento`, `id_instalacion`,
  `id_habitacion`, `id_equipamiento`, `id_incidencia`, `id_empleado`); doble
  ubicación de equipamiento o equipamiento sin ubicación; incidencia sin elemento
  afectado o con más de uno; fechas/horas incoherentes.
- **404**: recurso solicitado o filtro de referencia inexistente.
- **409**:
  - unicidad: tipo de instalación (`uq_tin_nombre`), instalación por hotel
    (`uq_ins_hotel_nombre`), tipo de equipamiento (`uq_tie_nombre`), número de serie
    de equipamiento (`uq_equ_numero_serie`), asignación duplicada (`pk_ine`);
  - borrado restringido por FK: tipo de instalación con instalaciones (`fk_ins_tin`),
    instalación con equipamiento/incidencias/servicios de hotel (`fk_equ_ins`,
    `fk_inc_ins`, `fk_hos_ins`), tipo de equipamiento con equipos (`fk_equ_tie`),
    equipamiento con incidencias (`fk_inc_equ`), incidencia con intervenciones
    (`fk_int_inc`); el borrado de una intervención elimina en cascada sus
    asignaciones (`fk_ine_int`);
  - triggers de dominio (`check_violation` → 409): el empleado que reporta una
    incidencia debe pertenecer al hotel del elemento afectado
    (`fn_incidencia_validar`), y todo empleado asignado a una intervención debe
    pertenecer al hotel de la incidencia (`fn_interv_empleado_validar`).

## Integración en el router central (tarea del responsable de main)

El archivo `backend/app/api/v1/router.py` no se modificó en esta rama. Para exponer
el módulo bajo `/api/v1`, aplicar este cambio:

```python
from app.modules.maintenance.router import router as maintenance_router

api_router.include_router(maintenance_router)
```

Los routers del módulo ya declaran sus prefijos (`/facilities/types`, `/facilities`,
`/equipment/types`, `/equipment`, `/incidents`, `/maintenance-interventions`) y
etiquetas OpenAPI; internamente los routers de tipos se registran antes que los de
recurso para evitar colisiones de ruta. No hace falta pasar `prefix` ni `tags` al
incluirlos. Tras integrarlo hay que actualizar también:

1. `scripts/validate_api_inventory.py`: añadir las 33 operaciones nuevas del módulo
   (`EXPECTED`).
2. `docs/API_INVENTARIO.md`: pasar los endpoints del módulo 6 a "Implementado" y
   actualizar el total de operaciones.
3. `docs/CONTRATO_API_FRONTEND.md`: documentar los contratos de este README.

Las pruebas de integración montan el router del módulo directamente en `app`
(`app.include_router(maintenance_router, prefix="/api/v1")`) solo dentro del test,
para no depender de la edición del router central.

## Pruebas

Con PostgreSQL real (por ejemplo la BD local de pruebas configurada en el README del
backend):

```powershell
cd backend
$env:DATABASE_URL = "postgresql://postgres@127.0.0.1:5432/hotelmanager_test"
$env:APP_ENV = "test"
$env:AUTO_CREATE_DATABASE = "true"
python -m pytest -q tests/test_maintenance_schemas.py tests/test_maintenance_api_integration.py
```

- `test_maintenance_schemas.py`: validaciones Pydantic (ubicación exclusiva, elemento
  afectado único, estados/prioridades, fechas con zona horaria, horas decimales,
  empleados duplicados, PATCH parcial y nulos).
- `test_maintenance_api_integration.py`: CRUD, búsqueda, filtros, paginación,
  404/409/422, unicidad, borrados restringidos, triggers de pertenencia a hotel,
  transición estado/fecha de resolución, movimiento de equipamiento entre ubicaciones,
  reemplazo de empleados y rollback transaccional de intervenciones y asignaciones,
  contra PostgreSQL 16.

## Limitaciones

- No hay autenticación, autorización ni aislamiento por hotel; estos endpoints son
  administrativos y no deben exponerse públicamente hasta implementar seguridad.
- `fecha_reporte` de incidencias es siempre el instante del alta (no se puede registrar
  una incidencia con fecha de reporte histórica); por ello una incidencia creada ya
  resuelta solo admite `fecha_resolucion` igual o posterior al alta.
- `fecha_inicio` de una intervención no es editable por API; solo `fecha_fin`,
  `resultado`, `descripcion_trabajo` y `empleados`.
- Las horas trabajadas se devuelven como cadena decimal (`"4.50"`) por la
  serialización de `Decimal` de Pydantic.
- No se cambia automáticamente el estado de la incidencia ni el estado del
  equipamiento al cerrar una intervención, porque el esquema no define esa regla.
