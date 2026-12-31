# Plan de trabajo y división del backend

## Arquitectura acordada para esta implementación

- PostgreSQL como motor de persistencia (decisión confirmada en el proyecto).
- FastAPI + psycopg 3 como API REST (elección técnica de implementación).
- Prefijo /api/v1; OpenAPI en /docs.
- Fuente de verdad del diseño: SQL original hotelmanager.sql incluido en el ZIP HotelManager_Diseno_Base_Datos.zip.
- El SQL de referencia se restaura con SHA-256 y se ejecuta en PostgreSQL 16 en CI, incluyendo esquema, seed, consultas y pruebas negativas. La verificación en la PC local del responsable queda para la Fase 13.
- El SQL original completo se conserva empaquetado en `database/source/` y no se modifica. Los cambios futuros van en `database/migrations/`.

## División del equipo

### Responsable principal (esta rama)

- Infraestructura FastAPI, configuración, conexión PostgreSQL y health check.
- Módulo 1: hoteles, monedas, habitaciones y tarifas (lecturas iniciales de hoteles, habitaciones y monedas).
- Módulo 2: personas, clientes y reservas (lecturas iniciales de reservas y creación preliminar transaccional).
- Integración, contratos API, revisión de migraciones y documentación global.
- Etapa 2 implementada: módulos 1, 2 y 4 completados por el responsable; módulos 3 y 6 entregados por Nelson e integrados mediante PR #7. PR #8 agrupa integración final, frontend y documentación.

### Compañero backend: dos módulos reservados

**Módulo 3: Empleados y organización**

Tablas: departamento, cargo, empleado, horario_empleado.

Responsabilidades: CRUD, validación de cargo/departamento, pertenencia del empleado a un hotel, horarios y filtros. Prefijo propuesto: /api/v1/employees, /api/v1/departments, /api/v1/positions, /api/v1/employee-schedules.

**Módulo 6: Instalaciones, equipamiento y mantenimiento**

Tablas: tipo_instalacion, instalacion, tipo_equipamiento, equipamiento, incidencia, intervencion_mantenimiento, intervencion_empleado.

Responsabilidades: CRUD, ubicación exclusiva de equipamiento, registro de incidencias, intervenciones y asignación de empleados. Prefijo propuesto: /api/v1/facilities, /api/v1/equipment, /api/v1/incidents, /api/v1/maintenance-interventions.

Nelson entregó los módulos en su rama y PR #7, fusionado en main el 2026-12-31 (merge commit 5f9408945ae5ae6d199e4600bfc23bf292b956d3). Los routers están integrados en api/v1/router.py; las pruebas PostgreSQL forman parte de CI. El backend del módulo 6 se entregó anticipadamente, aunque su UI corresponde a Fase 9/10.

### Compañero frontend

- Consumir solo /api/v1.
- Configurar URL base mediante variable de entorno VITE_API_BASE_URL (por ejemplo http://localhost:8000/api/v1).
- No inventar campos: usar respuestas reales y OpenAPI de /docs.
- Manejar estados de carga, vacío y error.
- No asumir autenticación hasta que se publique el contrato de seguridad.

## Reglas de colaboración

1. Cada módulo debe incluir router, schemas, servicio/repositorio y pruebas.
2. No duplicar reglas ya implementadas y verificadas por PostgreSQL.
3. Usar transacciones para operaciones que escriban en varias tablas.
4. Errores de validación: HTTP 422; no encontrado: 404; conflicto de negocio: 409.
5. No almacenar totales/saldos derivados; consultar las vistas definidas en PostgreSQL cuando corresponda.
6. Aplicar las decisiones PD-01…PD-08 aprobadas y registradas en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`; no inventar reglas nuevas.
7. Los compañeros deben abrir Pull Requests; revisar antes de integrar.
8. Actualizar docs/TODO_GENERAL.md, docs/HISTORIAL_TRABAJO.md y docs/CONTEXTO_CONTINUACION.md al cerrar iteraciones.


## Estado de la división backend al cierre de Etapa 2 (2026-12-31)

- Módulo 1 (hoteles, habitaciones, monedas y tarifas): completado por el responsable.
- Módulo 2 (personas, clientes, huéspedes y reservas): completado por el responsable.
- Módulo 3 (departamentos, cargos, empleados y horarios): entregado por Nelson e integrado mediante PR #7.
- Módulo 4 (servicios, tarifas y solicitudes): completado por el responsable.
- Módulo 6 (instalaciones, equipamiento y mantenimiento): backend entregado por Nelson e integrado mediante PR #7 antes de la Etapa 3; pantallas y validación integral permanecen en Fase 9/10.
- Evidencia de Etapa 2: 153 pruebas backend PostgreSQL, 117 operaciones OpenAPI y frontend typecheck/5 Vitest/build.
