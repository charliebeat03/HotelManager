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
- Próximos bloques: validar SQL y endpoints existentes, pruebas, completar personas/clientes y reservas, después módulos 4 y 5.

### Compañero backend: dos módulos reservados

**Módulo 3: Empleados y organización**

Tablas: departamento, cargo, empleado, horario_empleado.

Responsabilidades: CRUD, validación de cargo/departamento, pertenencia del empleado a un hotel, horarios y filtros. Prefijo propuesto: /api/v1/employees, /api/v1/departments, /api/v1/positions, /api/v1/employee-schedules.

**Módulo 6: Instalaciones, equipamiento y mantenimiento**

Tablas: tipo_instalacion, instalacion, tipo_equipamiento, equipamiento, incidencia, intervencion_mantenimiento, intervencion_empleado.

Responsabilidades: CRUD, ubicación exclusiva de equipamiento, registro de incidencias, intervenciones y asignación de empleados. Prefijo propuesto: /api/v1/facilities, /api/v1/equipment, /api/v1/incidents, /api/v1/maintenance-interventions.

El compañero debe trabajar en archivos separados bajo backend/app/modules/employees/ y backend/app/modules/maintenance/ o en una rama propia. No debe modificar app/main.py, app/db.py, core/config.py, api/v1/router.py ni el SQL central sin coordinar. Integración por PR.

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
