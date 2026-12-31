# Contexto de continuidad para nuevas conversaciones e IAs

**Proyecto:** HotelManager  
**Repositorio oficial:** https://github.com/charliebeat03/HotelManager  
**Rama estable:** main  
**Último merge:** PR #8 de Etapa 2 integrado en main mediante squash, commit `bc0590e2210def1f9695a866f01c36026cac64db`. PR #7 de Nelson ya estaba integrado previamente (commit `5f9408945ae5ae6d199e4600bfc23bf292b956d3`).  
**Etapa actual:** Etapa 2 (Fases 4–7) completada e integrada. La siguiente es Etapa 3 (Fases 8–11).  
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

- Persistencia: PostgreSQL 16 como referencia de CI y motor de ejecución local.
- Backend: Python 3.11+, FastAPI, Pydantic, psycopg 3 y pool compartido.
- API REST versionada bajo `/api/v1`; OpenAPI en `/openapi.json` y Swagger UI en `/docs`.
- Frontend: React 18, TypeScript, Vite y Vitest. Consume la API mediante `VITE_API_BASE_URL`.
- Bootstrap local: en development/test el backend consulta si existe la BD configurada; si no, la crea, restaura la fuente con SHA-256, aplica esquema y seed. Una BD existente nunca se reinicializa. En producción `AUTO_CREATE_DATABASE=false` y `DATABASE_URL` explícita.
- La fuente SQL original permanece inmutable en `database/source/design-sql.tar.gz.b64`; las modificaciones futuras se versionan en `database/migrations/`.
- Skills locales: 11, verificadas por CI y enlazadas a ocho perfiles.
- Inventario API de Etapa 2: 117 operaciones HTTP documentadas y verificadas contra OpenAPI en main.
- Decisiones PD-01 a PD-08 resueltas en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`.
- No crear Supabase ni depender de servicios cloud para la entrega académica.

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

### Integraciones ya realizadas en main

- PR #4: GET/POST inicial de tarifas de habitación; CI PostgreSQL aprobada (run 50831817760).
- PR #5: recuperación selectiva del frontend de Jorge; CI de instalación, typecheck, cinco pruebas Vitest y build aprobada (run 52886154588).
- PR #1 y PR #3 cerrados como reemplazados/duplicados; ramas conservadas.

### Etapa 1 completada e integrada

- PR #6 fusionado en main mediante squash; commit `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`.
- Fases 0–3 ejecutadas: inventario de rutas, decisiones, bootstrap PostgreSQL, migraciones documentadas, hardening backend.
- Skills nuevas: domain rules, validation engineer y local runtime engineer.
- El CI del código Stage 1 aprobó: 57 pruebas Python, inventario OpenAPI, validación de 11 skills, restauración SQL, esquema, seed, consultas, restricciones y smoke test de primer arranque/idempotencia.
- Frontend checks aprobaron typecheck, cinco pruebas Vitest y build.
- La documentación y SHA quedaron actualizados tras el merge. Puede comenzar Etapa 2.

### Limitaciones funcionales reales

- Módulos 1 y 2 solo tienen operaciones iniciales; falta completar disponibilidad, edición, ciclo de reservas, check-in/out y reglas de capacidad.
- PR #7 de Nelson ya está integrado en main: módulos 3 (empleados) y 6 (mantenimiento). La pantalla de empleados/horarios está conectada; mantenimiento aún requiere UI en Fase 9/10.
- Módulos 1, 2 y 4 están implementados en la rama de Etapa 2 y se integrarán mediante PR #8.
- El frontend de Etapa 2 incluye hoteles, habitaciones, tarifas, reservas multi-habitación, clientes/personas/huéspedes, servicios y empleados.
- Facturación/pagos permanece pendiente (Fase 8). El dashboard sigue siendo demostración; facturación y mantenimiento aún no tienen pantallas operativas completas.
- No hay autenticación/autorización ni aislamiento multi-hotel todavía; no exponer públicamente.
- No se han ejecutado pruebas visuales en navegador contra PostgreSQL local. Se harán en la PC en la Fase 13.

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

1. Etapa 2 cerrada: PR #8 integrado en main (commit bc0590e2210def1f9695a866f01c36026cac64db).
2. CI post-merge en main: backend PostgreSQL 16, 153 pruebas y 117 operaciones OpenAPI; frontend typecheck, 5 Vitest y build.
3. Iniciar Etapa 3 por Fase 8: facturación y pagos según PD-02 a PD-05.
4. Continuar Fase 9 con UI de mantenimiento y validación integral del backend ya entregado.
5. Completar Fase 10: dashboard API real, rediseño visual, responsive, accesibilidad y animaciones justificadas.
6. Completar Fase 11: autenticación, roles, permisos y aislamiento por hotel.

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
CI PostgreSQL run 52892136405 terminó en success con 57 pruebas Python; Frontend checks run 52892136383 también terminó en success. PR #6 quedó fusionado en main mediante squash (commit `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`). Las pruebas visuales locales se realizarán en la PC del responsable en Fase 13. La siguiente etapa es Etapa 2 (Fases 4–7).


## Actualización vigente de Etapa 2 (2026-12-31)

- PR #7 de Nelson está fusionado en main (merge commit 5f9408945ae5ae6d199e4600bfc23bf292b956d3). Sus módulos de empleados y mantenimiento ya están en el router central.
- PR #8 contiene la finalización de módulos 1, 2 y 4, las pantallas operativas, los contratos API y documentación de Etapa 2. No considerar Etapa 2 cerrada hasta fusionar PR #8.
- Verificación final en la rama de Etapa 2: backend PostgreSQL 16, 153 pruebas aprobadas y 117 operaciones OpenAPI; frontend typecheck, 5 pruebas Vitest y build aprobados.
- Próxima etapa: Fases 8–11. No crear servicios cloud ni Supabase.
- Pendiente manual: pruebas visuales/funcionales en PC durante Fase 13.


## Cierre verificado de Etapa 2 (2026-12-31)

- PR #7 de Nelson: fusionado en main, commit 5f9408945ae5ae6d199e4600bfc23bf292b956d3.
- PR #8 de Etapa 2: fusionado en main por squash, commit bc0590e2210def1f9695a866f01c36026cac64db.
- CI post-merge en main: backend PostgreSQL 16 con 153 pruebas aprobadas y 117 operaciones OpenAPI; frontend con typecheck, 5 pruebas Vitest y build aprobados.
- Los módulos 1–4 tienen pantallas API operativas iniciales. Dashboard continúa como demostración; facturación y UI completa de mantenimiento quedan para Etapa 3.
- No se han ejecutado pruebas visuales/manuales en PC ni pruebas de aceptación; se reservan para Fases 12–13.
- No hay autenticación, autorización ni aislamiento multi-hotel; no desplegar públicamente.
