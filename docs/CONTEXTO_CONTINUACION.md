# Contexto de continuidad para nuevas conversaciones e IAs

**Proyecto:** HotelManager  
**Repositorio oficial:** https://github.com/charliebeat03/HotelManager  
**Rama de integración:** main  
**Idioma de documentación y coordinación:** español.

Este documento es el punto de entrada para cualquier nueva conversación o IA que continúe el proyecto. Debe leerse antes de modificar código. No asumir que una tarea está terminada solo porque aparezca descrita aquí: comprobar GitHub y actualizar este documento después de cada iteración.

## 1. Lectura obligatoria al comenzar

Leer en este orden:

1. AGENTS.md: reglas obligatorias para cualquier IA.
2. README.md: resumen del proyecto y reparto de responsabilidades.
3. docs/CONTEXTO_CONTINUACION.md: este documento.
4. docs/HISTORIAL_TRABAJO.md: qué se ha hecho y cuándo.
5. docs/TODO_GENERAL.md: tareas pendientes globales.
6. docs/ESTADO_IMPLEMENTACION.md: estado real del backend.
7. docs/PLAN_TRABAJO_BACKEND.md: límites de módulos y reglas de integración.
8. docs/DECISIONES_PENDIENTES.md: reglas de negocio no confirmadas.
9. docs/CONTRATO_API_FRONTEND.md: contrato y endpoints actuales.
10. docs/architecture/BACKEND_BASELINE_DESIGN.md: arquitectura de agentes y backend.
11. docs/agent-profiles/README.md y `.agents/skills/README.md`: roles y skills.
12. La skill especializada bajo `.agents/skills/` y el perfil bajo `docs/agent-profiles/` para la tarea.
13. backend/README.md y database/README.md.
14. Código actual de los archivos que se vayan a modificar.

Si se trabaja en los módulos del compañero backend, leer también docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md y los README de cada módulo. Si se trabaja en frontend, leer docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md. Todo PR debe completar .github/pull_request_template.md.

## 2. Estado histórico verificado en GitHub al 2026-12-21 (superado por las actualizaciones 2026-12-31)

- Repositorio: charliebeat03/HotelManager.
- En esa fecha se encontró el PR #1 de frontend, rama `frontend/mock-first-delivery`, autor `jorge2207jdk`; posteriormente fue recuperado selectivamente mediante PR #5 y cerrado como reemplazado.
- El PR incluye 32 archivos frontend y workflow. El run [49618186206](https://github.com/charliebeat03/HotelManager/actions/runs/49618186206) finalizó correctamente; declara 5 pruebas Vitest, typecheck y build aprobados.
- La revisión estática de parches representativos encontró la estructura React + TypeScript + Vite, cliente API y vistas de hoteles, habitaciones, clientes y reservas. Faltan pruebas manuales de navegador contra PostgreSQL activo y validación de teclado/foco.
- Ese estado fue superado: PR #5 frontend y PR #4 tarifas están integrados en main.
- Nelson tiene asignados módulos 3 y 6; debe trabajar en rama propia y PR. Jorge queda temporalmente fuera de la planificación activa; el responsable principal asume la continuidad del frontend.
- No asumir que una entrega está integrada solo porque exista un PR; revisar y probar antes de fusionar.

## 3. Arquitectura y decisiones técnicas actuales

- Base de datos objetivo: PostgreSQL.
- Backend elegido: Python 3.11+ con FastAPI y psycopg 3.
- API REST versionada bajo /api/v1.
- OpenAPI interactivo en /docs.
- Pool de conexiones compartido en backend/app/db.py.
- Configuración mediante variables de entorno en backend/app/core/config.py.
- Frontend debe usar VITE_API_BASE_URL.
- La fuente SQL original y scripts de validación están preservados en `database/source/design-sql.tar.gz.b64`; restaurar con `python database/restore_reference.py`.
- El SQL se ejecutó con éxito en PostgreSQL 16 de GitHub Actions. La CI corrió esquema, seed, consultas, pruebas negativas y 36 pruebas Python.
- La CI verifica 36 tablas, 206 columnas, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- El paquete de referencia tiene manifiesto SHA-256; la copia restaurada se valida antes de ejecutar.
- `database/design-reference/VALIDACION_DICCIONARIO.md` registra la comparación del diccionario: 206/206 atributos y tipos/tamaños coinciden; SQL, DBML y Mermaid tienen 36 tablas; quedan por revisar restricciones individualmente.
- PD-01 a PD-08 están resueltas y documentadas en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`; cualquier cambio requiere una nueva decisión versionada.

## 4. Reparto de responsabilidades

### Responsable principal

- Infraestructura común del backend.
- Módulo 1: hoteles, monedas, habitaciones y tarifas.
- Módulo 2: personas, clientes y reservas.
- Módulo 4: servicios y tarifas.
- Módulo 5: facturación y pagos.
- Integración, pruebas globales, seguridad y documentación.

### Compañero backend

- Módulo 3: departamentos, cargos, empleados y horarios.
- Módulo 6: instalaciones, equipamiento, incidencias y mantenimiento.
- Debe trabajar en rama propia y entregar PR hacia main.
- No debe modificar infraestructura compartida ni SQL central sin coordinación.

### Compañero frontend

- Interfaz y consumo de la API bajo /api/v1.
- Debe basarse en OpenAPI y el contrato publicado, sin inventar campos.
- Debe entregar cambios mediante PR.

## 5. Estado funcional real, no sobrestimar

En main hay estructura FastAPI, configuración, pool PostgreSQL, health check, lecturas de hoteles/habitaciones/monedas/reservas y clientes, creación transaccional de reservas y alta inicial de clientes persona/empresa.

Validación registrada en GitHub Actions:
- PostgreSQL 16: esquema, datos de prueba, consultas y pruebas negativas finalizaron correctamente.
- 36 pruebas Python pasaron en GitHub Actions run [47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329).
- TestClient comprobó arranque/lifespan, conexión health, consultas de hoteles/habitaciones/monedas/reservas, creación/detalle de reserva, rechazo de solapamiento y rollback de escritura parcial.
- El módulo de clientes incluye schemas Pydantic, repository, service, GET listado/búsqueda, GET detalle y POST persona/empresa, con respuestas tipadas.
- Se probaron creación, búsqueda, detalle, duplicados de documento/identificador, rollback por FK y rechazo de habitaciones de otro hotel.
- Prueba concurrente: dos conexiones intentan reservar la misma habitación/fechas; solo una tiene éxito y la otra recibe 409.
- La CI valida 11 skills locales, 8 perfiles y ambos prompts de compañeros.
- Se verificaron los conteos de objetos principales del esquema.
- Los filtros opcionales que pasaban NULL sin tipo explícito se reescribieron con cláusulas SQL estáticas y parámetros enlazados.
- Se corrigió la semántica 404 para subrecursos de hotel inexistente.
- Se sustituyó `httpx` por `httpx2` en dependencias de desarrollo para el TestClient.

Pendiente:
- Implementar módulos pendientes 3–6 y ampliar el ciclo de reservas.
- Actualización de clientes y otras operaciones aún no implementadas, si el alcance las requiere.
- Implementar autenticación, autorización y aislamiento por hotel antes de exponer la aplicación.
- No existe autenticación ni autorización todavía. No desplegar públicamente.

La CI valida el alcance probado, no convierte el backend completo en producto terminado. La API todavía no está lista para producción.

## 6. Reglas para cada iteración

1. Antes de programar, comprobar ramas, PR y commits recientes para detectar trabajo nuevo de compañeros.
2. Leer TODO e historial y seleccionar el siguiente bloque coherente.
3. Inspeccionar el código actual y la documentación fuente antes de modificar.
4. No inventar columnas ni reglas del esquema.
5. Preferir cambios pequeños y comprobables.
6. Añadir o actualizar pruebas con cada funcionalidad.
7. No marcar una tarea como completada sin evidencia.
8. Actualizar docs/TODO_GENERAL.md, docs/ESTADO_IMPLEMENTACION.md, docs/HISTORIAL_TRABAJO.md y este documento cuando corresponda.
9. Mantener el contrato frontend sincronizado con endpoints reales.
10. Registrar commit, rama y PR creados.
11. No fusionar PR de compañeros sin revisión.
12. Al terminar, escribir exactamente qué debe hacerse a continuación.

## 7. Próxima secuencia recomendada

**Estado de equipo actualizado el 2026-12-21**
- Responsable principal: módulos 1, 2, 4 y 5, frontend asumido temporalmente, integración y seguridad.
- Nelson: módulos 3 y 6, rama propia y PR.
- Jorge: no disponible temporalmente. PR #1 frontend pendiente de revisión; no integrado.

**Bloque A: cerrar la auditoría de base de datos**
1. Revisar en detalle diccionario Excel, informe, normalización y diagramas.
2. Comparar cada PK/FK/UNIQUE/CHECK/EXCLUDE/índice contra el diccionario. (PK/FK/UNIQUE/CHECK comparados; EXCLUDE e índices inventariados; revisar sus pruebas funcionales específicas.)
3. Revisar la última ejecución CI después de cambios del restaurador.
4. Añadir prueba de concurrencia simultánea y revisar funciones/triggers financieros.

**Bloque B: completar módulos 1 y 2**
1. Implementar tarifas de habitaciones y disponibilidad.
2. Completar ciclo de vida de reservas, cancelación y auditoría.
3. Añadir actualización de clientes solo si el alcance académico lo requiere.
4. Mantener tests PostgreSQL y contrato OpenAPI actualizados.

**Bloque C: completar el producto**
1. Completar reservas y ciclo de vida.
2. Servicios y tarifas.
3. Facturación y pagos.
4. Seguridad y roles.
5. Integración de módulos 3 y 6 y del frontend.

## 8. Instrucción para la IA que retome el trabajo

No te limites a proponer. Continúa ejecutando el siguiente trabajo que esté desbloqueado, usando las herramientas disponibles para inspeccionar y actualizar el repositorio. Antes de cada iteración, vuelve a revisar si los compañeros subieron ramas o PR. No sobrescribas trabajo ajeno. Mantén documentación y TODO sincronizados. Informa claramente qué cambiaste, qué pruebas ejecutaste, qué no pudiste verificar y cuál es el siguiente paso.


## Actualización de continuidad: tarifas de habitaciones (2026-12-21)

- PR #2 de auditoría documental está integrado en `main`; su documento `database/design-reference/AUDITORIA_RESTRICCIONES.md` ya forma parte de la rama principal.
- PR #3 original (`feat/room-rates-api`) tiene CI PostgreSQL aprobado (run 50828044475), pero quedó divergente después de PR #2: 10 commits ahead, 1 behind, `mergeable=false`.
- Para evitar integrar documentación obsoleta, se creó `feat/room-rates-api-sync` desde el `main` actualizado y se re-aplicó la implementación de tarifas, sus cinco pruebas, el router y la documentación.
- La rama sincronizada todavía requiere CI propio. No fusionar hasta verificar el resultado y revisar el diff.
- El PR #1 frontend continúa abierto/en borrador, no integrado.


## 2026-12-31: recuperación frontend y plan maestro

- PR #4 (tarifas de habitaciones) quedó fusionado en main mediante squash; commit de merge: `a5640182de0bc2d228ee77b4ae12fabbce0e8e70`. CI PostgreSQL run 50831817760: success.
- PR #1 de Jorge sigue siendo una fuente de recuperación, pero su rama `frontend/mock-first-delivery` presenta divergencia de 146 commits y no se fusiona directamente.
- Se creó `integration/frontend-recovery` desde main y se copiaron selectivamente los 28 archivos de frontend, sin traer los cuatro documentos obsoletos de la rama original.
- PR #5: https://github.com/charliebeat03/HotelManager/pull/5. La CI Frontend checks run 52886154588 terminó en success (npm install, typecheck, 5 Vitest y build). PR #5 fue fusionado en main mediante squash: commit `fbe28ef71d55a3e032dca942b3d2e1db72718695`.
- El plan detallado de cierre, con módulos, responsabilidades, decisiones pendientes, seguridad, pruebas locales, documentación y exposición, está en `docs/PLAN_MAESTRO_FINALIZACION.md`.
- El usuario indicó que las pruebas visuales y de funcionamiento en navegador se realizarán localmente en una PC. Preparar checklist y datos, pero no crear proyecto Supabase ni servicios cloud.
- PR #1 quedó cerrado como reemplazado por PR #5; PR #3 quedó cerrado como duplicado de PR #4. La ejecución push de main 52886642071 también terminó en success (instalación, typecheck, 5 Vitest y build). Después iniciar la Fase 1 del plan: resolver decisiones de negocio que bloqueen el siguiente módulo.


## Etapa 1 — continuidad actualizada (2026-12-31)

**Rama activa:** `stage/01-foundation`, creada desde main.  
**PR de la Etapa 1:** pendiente de abrir/revisar cuando el conjunto esté listo.  
**Main base:** `ee6cf1a8376ac6279478b97c0c8273fd5b52e77d` al iniciar esta etapa.

### Distribución de fases
- Etapa 1: fases 0–3 (cimientos y reglas).
- Etapa 2: fases 4–7 (módulos 1–4).
- Etapa 3: fases 8–11 (módulos 5–6, frontend y seguridad).
- Etapa 4: fases 12–16 (integración, pruebas locales, manuales, exposición y aceptación).

### Decisiones ya aprobadas
PD-01 a PD-08 y reglas complementarias se encuentran en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`. No volver a preguntarlas salvo que aparezca una contradicción real o cambie el alcance.

### Skills nuevas
- `.agents/skills/hotelmanager-domain-rules/SKILL.md`
- `.agents/skills/hotelmanager-validation-engineer/SKILL.md`
- `.agents/skills/hotelmanager-local-runtime-engineer/SKILL.md`

El pack cuenta con 11 skills; `scripts/validate_agent_assets.py` comprueba que se encuentren enlazadas a AGENTS, perfiles y prompts.

### Implementación de la Etapa 1
- Inventario API: `docs/API_INVENTARIO.md` (13 operaciones) y `scripts/validate_api_inventory.py`.
- Registro de migraciones: `database/migrations/README.md`.
- Guía bootstrap local: `docs/database/INICIALIZACION_LOCAL_Y_MIGRACIONES.md`.
- Bootstrap runtime: `backend/app/core/database_bootstrap.py`, integrado al lifespan.
- Configuración: `backend/app/core/config.py`; pool: `backend/app/db.py`; app/CORS/logging/500: `backend/app/main.py`.
- Smoke test real PostgreSQL: `scripts/verify_backend_bootstrap.py`, invocado desde `.github/workflows/backend-postgres.yml`.
- Tests añadidos: `backend/tests/test_runtime_config.py` y `backend/tests/test_database_bootstrap_unit.py`.

### Reglas importantes del bootstrap
- En desarrollo/test, el backend comprueba si la BD existe. Si no existe, la crea, verifica hashes de la referencia, aplica esquema y seed.
- Solo inicializa una base creada por esa misma operación; una existente no se borra, trunca ni reinicializa.
- Requiere usuario con CREATEDB y acceso a base administrativa `postgres`.
- Producción exige `AUTO_CREATE_DATABASE=false`.
- No crear Supabase ni servicios cloud.

### Estado de verificación
La rama está en construcción. No afirmar CI verde hasta revisar el run de PR. Las pruebas visuales locales se realizarán en la PC del responsable en Fase 13. Al cerrar la Etapa 1, integrar todo en main, actualizar el SHA y solo entonces iniciar Etapa 2.
