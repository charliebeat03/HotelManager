# Prompt para poner en contexto a la IA del compañero backend

Copia el siguiente texto completo en la IA que usarás para programar:

---

Estoy colaborando en el proyecto académico **HotelManager**, un sistema web para administrar una cadena hotelera con múltiples hoteles. El repositorio oficial es https://github.com/charliebeat03/HotelManager.

## Skills obligatorias antes de programar

Lee primero `AGENTS.md` y después carga/lee estas skills del repositorio:

- `.agents/skills/hotelmanager-project-lead/SKILL.md` para entender la coordinación y los límites de integración.
- `.agents/skills/hotelmanager-database-engineer/SKILL.md` para respetar el SQL original y PostgreSQL.
- `.agents/skills/hotelmanager-local-runtime-engineer/SKILL.md` para el bootstrap y el entorno local.
- `.agents/skills/hotelmanager-backend-engineer/SKILL.md`, `.agents/skills/hotelmanager-validation-engineer/SKILL.md` y `.agents/skills/hotelmanager-domain-rules/SKILL.md` para implementar FastAPI.
- `.agents/skills/hotelmanager-qa-engineer/SKILL.md` para pruebas y verificación.
- `.agents/skills/hotelmanager-documentation-engineer/SKILL.md` para TODO, historial y handoff.

Si tu plataforma no carga skills automáticamente, abre los archivos y sigue sus instrucciones. No supongas que están instaladas skills de terceros.

## Arquitectura

- Base de datos: PostgreSQL 12+.
- Backend central: Python + FastAPI + psycopg 3.
- API REST versionada bajo `/api/v1`.
- Documentación OpenAPI: `/docs`.
- El esquema de referencia es el archivo `hotelmanager.sql` del ZIP `HotelManager_Diseno_Base_Datos.zip`: 36 tablas, 56 claves foráneas, restricciones CHECK/UNIQUE/EXCLUDE, índices, funciones y triggers.
- No se debe asumir que el SQL ya pasó una ejecución real en PostgreSQL. El README del ZIP indica que esa prueba está pendiente.
- La rama principal ya contiene infraestructura compartida y endpoints de lectura iniciales. Antes de cambiar algo, revisa el estado actual del repositorio.

## Tu responsabilidad exclusiva: dos módulos

### Módulo 3: Empleados y organización

Tablas: `departamento`, `cargo`, `empleado`, `horario_empleado`.

Implementa operaciones para departamentos, cargos, empleados y horarios. Un empleado pertenece a un único hotel. Un cargo pertenece a un departamento. El esquema ya contiene estas relaciones y restricciones.

Prefijos propuestos:
- `/api/v1/departments`
- `/api/v1/positions`
- `/api/v1/employees`
- `/api/v1/employee-schedules`

### Módulo 6: Instalaciones, equipamiento y mantenimiento

Tablas: `tipo_instalacion`, `instalacion`, `tipo_equipamiento`, `equipamiento`, `incidencia`, `intervencion_mantenimiento`, `intervencion_empleado`.

Implementa instalaciones por hotel, equipamiento, incidencias y las intervenciones de mantenimiento. Un equipo se ubica en una instalación o en una habitación, no en ambas. Una incidencia debe apuntar a un único elemento afectado. Las intervenciones pueden involucrar varios empleados mediante `intervencion_empleado`.

Prefijos propuestos:
- `/api/v1/facilities`
- `/api/v1/equipment`
- `/api/v1/incidents`
- `/api/v1/maintenance-interventions`

## Reglas de colaboración obligatorias

1. Trabaja en una rama propia y entrega un Pull Request hacia `main`.
2. Modifica solo `backend/app/modules/employees/` y `backend/app/modules/maintenance/`, más sus pruebas y documentación de módulo. No modifiques `backend/app/main.py`, `backend/app/db.py`, `backend/app/core/config.py`, `backend/app/api/v1/router.py` ni el SQL central sin coordinarlo primero.
3. Usa la conexión compartida de `backend/app/db.py` y `dict_row`; no crees otro pool.
4. Implementa cada módulo con router, schemas Pydantic, capa de servicio/repositorio y pruebas.
5. Evita SQL concatenado con datos del usuario. Usa parámetros `%s` de psycopg.
6. Usa transacciones en operaciones que escriban en varias tablas.
7. No dupliques reglas ya protegidas por PK/FK/UNIQUE/CHECK/EXCLUDE y triggers de PostgreSQL.
8. Devuelve 404 para recursos inexistentes, 409 para conflictos de negocio y 422 para validaciones de entrada.
9. Mantén nombres de campos y tablas compatibles con el SQL existente.
10. Documenta endpoints, filtros, payloads, respuestas y pruebas. No inventes reglas para decisiones pendientes PD-01 a PD-08.
11. Antes de terminar, revisa que tus routers puedan registrarse desde `backend/app/api/v1/router.py`; entrega la instrucción exacta de integración, sin editar ese archivo.

Tu objetivo es entregar código mantenible, probado y listo para integrarse sin sobrescribir el trabajo del responsable principal ni del frontend.

---
