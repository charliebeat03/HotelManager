# Historial de trabajo del proyecto HotelManager

Registro cronológico de cambios y acuerdos verificables. El historial resume qué se hizo, qué quedó pendiente y qué evidencia existe. Los commits de GitHub son la fuente para revisar el cambio exacto.

## 2026-12-01: base inicial del backend y colaboración

### Trabajo integrado en main

- Se creó la estructura inicial del backend con FastAPI y psycopg 3.
- Se añadió configuración por variables de entorno y ejemplo de configuración.
- Se creó un pool PostgreSQL compartido con dict_row.
- Se añadieron routers y endpoints iniciales para salud, hoteles, habitaciones, monedas y reservas.
- Se añadió la creación transaccional preliminar de reservas, con habitaciones, huéspedes y asignaciones.
- Se documentó el contrato inicial de API para frontend.
- Se definió la división de trabajo: responsable principal (infraestructura, módulos 1, 2, 4 y 5), compañero backend (módulos 3 y 6) y compañero frontend.
- Se creó un prompt para contextualizar a la IA del compañero backend.
- Se documentaron las decisiones PD-01 a PD-08.
- Se eliminó un archivo de esquema incompleto que podía confundirse con el SQL real del diseño.
- Se aclaró que el SQL original sigue en el ZIP y que todavía debe ejecutarse en PostgreSQL real.

### Evidencia en GitHub

- Commit de documentación del modelo: [dc1b0d6](https://github.com/charliebeat03/HotelManager/commit/dc1b0d60641319486e829ee00a0d06367f9faddf).
- Commit de creación transaccional preliminar de reservas: [de63582](https://github.com/charliebeat03/HotelManager/commit/de63582b09fbfcfa17784e93caf4ee938ce2e4a9).
- Commit de configuración de filas PostgreSQL como diccionarios: [80789d7](https://github.com/charliebeat03/HotelManager/commit/80789d71a06908d0a2878abe42ce7a30fb6241a5).
- Commit de eliminación del placeholder de esquema: [89a0ebb](https://github.com/charliebeat03/HotelManager/commit/89a0ebb27b1135ff797a9b8854d0038cd2b6b63b).

### Estado de validación

- Los archivos existen en el repositorio.
- No consta ejecución real del SQL en PostgreSQL.
- No consta instalación de dependencias ni ejecución de pruebas automatizadas.
- No consta prueba de endpoints contra una base de datos real.
- No se debe describir la API como lista para producción.
- El esquema SQL real no está incorporado como archivo validado en el repositorio.

## 2026-12-05: auditoría de colaboración y documentación maestra

### Comprobación de actividad de compañeros

- Se consultaron ramas del repositorio: la búsqueda devolvió únicamente main; se consultó la siguiente página y no devolvió más ramas.
- Se consultaron Pull Requests en todos los estados: no aparecieron resultados.
- La búsqueda de commits devolvió como commit más reciente dc1b0d6, fechado 2026-12-01 17:51:18 UTC.
- Con la evidencia disponible no hay contribuciones de compañeros visibles en ramas o PR del repositorio. Esto no permite concluir si han trabajado localmente o en otro repositorio.

### Auditoría documental

- Se detectó que docs/PLAN_TRABAJO_BACKEND.md mencionaba backend/database/schema.sql como si ya fuera el esquema de referencia derivado del ZIP. Ese archivo no está disponible como esquema validado. Se corrigió el documento para mantener el SQL original del ZIP como fuente hasta su validación e incorporación completa.
- Se verificó que el backend actual sigue siendo preliminar y que las consultas SQL deben cotejarse contra el esquema real.
- Se creó la lista maestra de tareas docs/TODO_GENERAL.md.
- Se creó esta bitácora docs/HISTORIAL_TRABAJO.md.
- Se creó la guía de continuidad docs/CONTEXTO_CONTINUACION.md.
- Se actualizó README.md, backend/README.md, docs/ESTADO_IMPLEMENTACION.md y docs/CONTRATO_API_FRONTEND.md para diferenciar código existente de funcionalidad probada.
- Se creó docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md para que la IA del frontend conozca el contrato provisional y las reglas de trabajo.
- Se creó .github/pull_request_template.md con checklist de alcance, pruebas, integración y documentación.

### Validación

- Se comprobaron ramas y PR mediante GitHub.
- Se leyeron los documentos y archivos de código actuales.
- Se añadieron backend/requirements-dev.txt y backend/tests/test_reservation_schemas.py para probar validaciones Pydantic sin depender de PostgreSQL.
- Se documentó cómo instalar dependencias de desarrollo y ejecutar pytest.
- Las pruebas se escribieron, pero no se ejecutaron en esta sesión; no se afirma que pasen.
- No se modificó la lógica funcional del backend.

### Commits documentales de esta iteración

- Lista maestra TODO: [7b916a5](https://github.com/charliebeat03/HotelManager/commit/7b916a520673321554713e0bafdc87ae0a7dff2a).
- Guía de continuidad: [d30dcdd](https://github.com/charliebeat03/HotelManager/commit/d30dcdd821680dfcfae03046cc1a2fd05f1ffe09).
- Historial y registro de colaboración: [1f08f59](https://github.com/charliebeat03/HotelManager/commit/1f08f59051a60114f7714a22d8c56beea5109e27).
- Prompt IA frontend: [7ed0e34](https://github.com/charliebeat03/HotelManager/commit/7ed0e34f730ce865724093809d8ebf8d53e8ab2e).
- Plantilla de Pull Request: [b6feb96](https://github.com/charliebeat03/HotelManager/commit/b6feb96769c737ae5bba264c786ce62e15c42038).
- También se actualizaron README, estado de implementación, plan de backend, README backend y contrato frontend.

### Commits adicionales de pruebas y documentación

- Dependencias de desarrollo: [6d49d71](https://github.com/charliebeat03/HotelManager/commit/6d49d713e3fd596fcde3d080a4b18840c5c9f7af).
- Pruebas de validación de reservas: [f27e290](https://github.com/charliebeat03/HotelManager/commit/f27e29066ce4aed2c76210f669446a6e7ba6644b).
- Instrucciones de pruebas: [5bf8208](https://github.com/charliebeat03/HotelManager/commit/5bf820877bf9739973a004012d24e45e730878cd).

### Próximo trabajo

1. Recuperar el ZIP y validar el SQL en PostgreSQL real.
2. Cotejar consultas y columnas de hoteles/reservas.
3. Corregir y probar el arranque FastAPI y el pool.
4. Añadir pruebas automatizadas y de integración.
5. Continuar módulos 1 y 2, después módulos 4 y 5.
6. Integrar módulos 3 y 6 y frontend mediante PR.
7. Mantener el TODO, la bitácora y la guía de continuidad al día.

## 2026-12-05: incorporación de fuente SQL, skills especializadas y auditoría backend

### Fuente de diseño recuperada

Se volvió a adjuntar y abrir `HotelManager_Diseno_Base_Datos.zip`. Se inspeccionó el contenido y el SQL fuente:

- `hotelmanager.sql`: 36 tablas y 206 atributos declarados en el README, 56 FK, 8 funciones y triggers, 4 vistas.
- `datos_prueba.sql`, `consultas_prueba.sql` y `pruebas_restricciones.sql`.
- `Diccionario_Datos.xlsx`, informe de diseño, modelo relacional, normalización 3FN y diagramas editables.
- El README/Checklist confirman que no se ejecutó en PostgreSQL real; solo se hicieron verificaciones equivalentes en SQLite/Python.
- El SQL contiene 37 sentencias `CREATE INDEX` y 2 `CREATE UNIQUE INDEX`, total 39. Coincide con README y Checklist; no hay discrepancia en el conteo.

Se preservó el paquete de SQL y notas de validación en `database/source/design-sql.tar.gz.b64`. Se añadió `database/restore_reference.py` y `database/README.md`. La copia de referencia no debe editarse; migraciones futuras van separadas.

### Skills y coordinación de agentes

Se añadieron skills locales portables en `.agents/skills/`:
- project lead (IA principal coordinadora del repositorio).
- database engineer.
- backend engineer.
- frontend engineer.
- UI/UX designer.
- QA engineer.
- security engineer.
- documentation engineer.

Se añadieron `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` y el registro de skills. Los prompts de los compañeros se actualizaron para exigir lectura de las skills correspondientes. Se documentó que las skills de terceros son opcionales y no se presume que estén instaladas en los entornos de los compañeros.

Las skills locales se encuentran en versión 0.1 y todavía requieren pruebas independientes de presión con agentes reales. No se declara ese test completado.

### Diseño y CI

- Diseño de coordinación y backend: `docs/architecture/BACKEND_BASELINE_DESIGN.md`.
- Plan de implementación: `docs/superpowers/plans/2026-12-05-backend-baseline.md`.
- Workflow `.github/workflows/backend-postgres.yml`: PostgreSQL 16, restauración de SQL, esquema, seed, consultas, pruebas negativas y pytest.

### Auditoría y corrección backend

Se comprobó que los nombres y columnas consultados por los endpoints actuales de hoteles y reservas existen en el SQL fuente. No se detectó un nombre de columna incorrecto en esas consultas.

Se detectó un problema de semántica HTTP: `GET /hotels/{id}/rooms` y `GET /hotels/{id}/currencies` devolvían lista vacía tanto para un hotel inexistente como para uno existente sin registros. Se añadió comprobación de existencia para devolver 404 en el primer caso.

Se escribieron cuatro pruebas: 404 en ambas subrutas y lista vacía para hotel existente. Resultado: 4 passed en un arnés local aislado que utilizó una copia del módulo de endpoint y dobles de conexión. No se ejecutó la suite real del repositorio ni PostgreSQL.

### Limitaciones verificadas

- El contenedor no tiene psql, postgres ni Docker.
- La instalación de psycopg desde pip falló por falta de resolución de red.
- La primera ejecución de GitHub Actions debe revisarse; hasta entonces el SQL no se considera validado en PostgreSQL.
- No se afirma que el backend completo arranque ni que las pruebas del repositorio pasen.

### Próximo trabajo

1. Revisar la ejecución de `.github/workflows/backend-postgres.yml` y corregir cualquier error real del SQL/scripts.
2. Verificar la restauración exacta del paquete SQL y añadir hashes SHA-256 al registro de procedencia.
3. Separar schemas Pydantic de los módulos HTTP si facilita probarlos sin importar dependencias de DB.
4. Ampliar pruebas de API con PostgreSQL real: hotel, reserva, rollback, EXCLUDE, trigger de cancelación y concurrencia.
5. Corregir cualquier incompatibilidad demostrada y mantener el contrato frontend sincronizado.
6. Continuar con CRUD de personas/clientes y módulo 1/2; después módulos 4/5.
7. Revisar las skills con los agentes de los compañeros y cerrar huecos reales.

## 2026-12-05: PostgreSQL CI, correcciones de API y módulo inicial de clientes

### Validación real de la base de datos

Se restauró el paquete SQL desde GitHub y se ejecutó en un servicio PostgreSQL 16 de GitHub Actions:
- `hotelmanager.sql`: éxito con `ON_ERROR_STOP=1`.
- `datos_prueba.sql`: éxito.
- `consultas_prueba.sql`: éxito.
- `pruebas_restricciones.sql`: éxito, sin fallos inesperados.
- El restaurador verificó SHA-256 de los seis archivos fuente.
- Se comprobó el catálogo: 36 tablas, 206 columnas de tablas base, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- El conteo de índices se reconcilió: 37 `CREATE INDEX` + 2 `CREATE UNIQUE INDEX` = 39.

### Fallos encontrados y corregidos mediante CI

1. El paquete SQL codificado quedó truncado en el primer intento. La CI lo detectó; se reempaquetó y dividió el contenido correctamente. El restaurador ahora resuelve rutas desde la raíz del repositorio y verifica hashes.
2. `GET /hotels/{id}/rooms` y `GET /hotels/{id}/currencies` no diferenciaban hotel inexistente de colección vacía. Ahora devuelven 404 para hotel inexistente.
3. Filtros opcionales de hoteles, habitaciones y reservas enviaban NULL sin tipo inferible. Se reemplazaron por cláusulas SQL estáticas según filtros presentes y valores parametrizados.
4. La prueba de lectura ejecutó consultas reales de hoteles, habitaciones, monedas y reservas en PostgreSQL.
5. Se añadió prueba de reserva con habitación de otro hotel; la API la rechaza con 422.
6. Se sustituyó `httpx` por `httpx2` para el TestClient de Starlette.

### Módulo 2: clientes persona y empresa

Se diseñó `docs/architecture/CLIENTS_API_DESIGN.md` y se implementó una primera versión por capas:
- `backend/app/schemas/clients.py`: validación Pydantic de persona/empresa, tipos de documento, email y IDs; modelos de respuesta tipados.
- `backend/app/repositories/clients.py`: SQL parametrizado de lectura, búsqueda e inserción.
- `backend/app/services/clients.py`: alta transaccional de persona/empresa y vínculo cliente.
- `backend/app/api/v1/endpoints/clients.py`: GET lista/búsqueda, GET detalle y POST alta.
- Router registrado bajo `/api/v1/clients`.
- Contrato frontend actualizado con ejemplos de request/response.

Pruebas de clientes: creación de persona, creación de empresa, búsqueda, detalle, duplicados y rollback cuando falla FK de nacionalidad.

### Skills y agentes

Se añadieron ocho skills locales y ocho perfiles de agentes especializados. El Project Lead es la IA principal que coordina el repositorio en cada sesión. Se agregaron puentes de instrucciones para AGENTS, Claude y GitHub Copilot. Las skills de terceros recomendadas son opcionales, gratuitas y con licencias MIT o Apache-2.0 verificadas por skill; el contenido no se copia al repo. Las skills locales están en versión 0.1 y falta probarlas con subagentes independientes.

### Evidencia CI final de esta iteración

- Workflow: [GitHub Actions 47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329).
- Commit de código/configuración validado: [1c589cd7](https://github.com/charliebeat03/HotelManager/commit/1c589cd7444cc328ca27b8c78510cd661c5114c0).
- Resultado: **36 pruebas Python aprobadas**, además de esquema, seed, consultas y pruebas negativas PostgreSQL.
- Python 3.12 y PostgreSQL 16.
- Validador de skills: OK, 8 skills, 8 perfiles y ambos prompts enlazados.
- La prueba concurrente con dos conexiones independientes permite solo una reserva y rechaza la otra con 409.

### Commits funcionales relevantes

- Corrección 404 en subrecursos hotel: revisar historial de commits de esta fecha.
- Filtros opcionales sin NULL sin tipo: commits `e2d335` y `ff488` en el historial de main.
- Alta inicial de clientes y capas: [a016f44](https://github.com/charliebeat03/HotelManager/commit/a016f44bae01c21b1f1d8b188dc3fa07fd4d3dea) y [4d150fbd](https://github.com/charliebeat03/HotelManager/commit/4d150fbd6537f21b7afddab93f867f9450da99ed).
- Modelos de respuesta tipados: [a47d9dad](https://github.com/charliebeat03/HotelManager/commit/a47d9dada9c732f383d3fc0c9623e308083f76b0).
- Prueba habitación de otro hotel: [ddebb8bd](https://github.com/charliebeat03/HotelManager/commit/ddebb8bd4fc837c020c91d0ce2318dc395cab697).

### Revisión del diccionario y modelos editables

Se abrió `Diccionario_Datos.xlsx` desde el ZIP y se comparó contra el SQL:
- 206 filas de atributos en el diccionario y 206 columnas SQL.
- 206/206 coincidencias de nombres tabla/atributo.
- 206/206 coincidencias de tipos y tamaños.
- DBML: 36 tablas y 56 referencias; sus nombres de tablas coinciden con SQL.
- Mermaid ER: 36 entidades; sus nombres coinciden con SQL.
- El manifiesto SHA-256 del XLSX original quedó registrado en `database/design-reference/VALIDACION_DICCIONARIO.md`.

No se ha completado todavía la comparación individual de PK/FK/UNIQUE/CHECK/EXCLUDE e índices. El informe, la normalización y los demás diagramas se identificaron en el ZIP, pero no se revisaron en detalle ni se incorporaron como archivos individuales al repositorio.

### Próximo trabajo

1. Añadir prueba de concurrencia real con dos conexiones simultáneas intentando reservar la misma habitación.
2. Revisar el diccionario Excel y comparar individualmente restricciones/índices.
3. Completar tarifas y disponibilidad de habitaciones.
4. Completar ciclo de vida de reservas y cancelación.
5. Continuar módulos 4 y 5 (servicios y facturación/pagos).
6. Revisar PRs de compañeros de módulos 3/6 y frontend.
7. Añadir seguridad y aislamiento por hotel antes de cualquier despliegue público.

## Plantilla para futuras iteraciones

Añadir al inicio una sección nueva con:

- Fecha:
- Objetivo:
- Archivos creados/modificados:
- Cambios funcionales:
- Pruebas ejecutadas y resultado:
- Decisiones tomadas:
- Pendientes/bloqueos:
- Próximo paso:
- Commit/PR:


## 2026-12-21: auditoría individual de restricciones y revisión de entrega frontend

### Auditoría de base de datos

- Se compararon las 36 PK, las 56 FK, los 28 grupos UNIQUE y las 45 CHECK del SQL original con el diccionario Excel.
- Las FK compuestas se expandieron a 64 mapeos de columnas origen/destino; los 64 coinciden.
- Los 28 grupos UNIQUE coinciden exactamente, incluidos los compuestos.
- Las 59 referencias de expresiones CHECK del diccionario se separaron y compararon contra las 45 restricciones SQL; no se detectaron discrepancias.
- Se inventariaron las 3 restricciones EXCLUDE GiST y los 39 índices explícitos, incluidos 2 índices únicos parciales.
- Se añadió `database/design-reference/AUDITORIA_RESTRICCIONES.md` con metodología, resultados y limitaciones.

### Revisión de colaboración/frontend

- Se encontró el PR #1 `feat(frontend): connect HotelManager core screens to REST API`, rama `frontend/mock-first-delivery`, creado por `jorge2207jdk`. Sigue abierto y en borrador, no integrado.
- El PR cambia 32 archivos, añade la aplicación React + TypeScript + Vite, vistas principales, cliente API, pruebas y workflow frontend.
- El workflow Frontend checks run [49618186206](https://github.com/charliebeat03/HotelManager/actions/runs/49618186206) terminó con conclusión `success`; el PR declara 5 pruebas Vitest aprobadas y build/typecheck correctos.
- La revisión estática confirmó que `GET /api/v1/health` sí coincide con el endpoint: el contrato escribe `/health` como ruta relativa a `VITE_API_BASE_URL=/api/v1`. No es un defecto.
- El frontend todavía requiere pruebas manuales de navegador, accesibilidad/foco y conexión a un backend PostgreSQL activo; no se fusionó el PR.
- Se creó la rama propia `docs/audit-db-constraints` para documentar la auditoría sin modificar `main` ni la rama de Jorge.

### Evidencia y límites

- La auditoría estática se realizó directamente sobre el ZIP original adjunto, sin alterar el SQL ni el diccionario.
- No se ejecutó PostgreSQL local en esta iteración; la validación de ejecución permanece respaldada por el workflow PostgreSQL ya registrado.
- El PR frontend no se aceptó ni fusionó: esta iteración solo inspeccionó su metadato, archivos y parches representativos.


## 2026-12-21: sincronización de la implementación de tarifas

- El PR #3 original `feat/room-rates-api` ejecutó el workflow Backend PostgreSQL con conclusión `success` (run 50828044475).
- Tras integrar la auditoría documental PR #2, se comprobó que la rama original había quedado divergente: 10 commits por delante y 1 por detrás de `main`; GitHub indicó `mergeable=false`.
- Para evitar sobrescribir la auditoría ya integrada, se creó `feat/room-rates-api-sync` desde el `main` actualizado y se re-aplicaron los dos archivos funcionales, el router y el contrato/documentación.
- Se conserva intacta la rama original y su PR #3 como referencia; la nueva rama debe pasar CI y revisión antes de abrir/aceptar un PR.


## 2026-12-31: tarifas integradas, recuperación frontend y plan de finalización

- Se comprobó PR #4 (`feat/room-rates-api-sync`): mergeable true y Backend PostgreSQL run 50831817760 en success. Se fusionó mediante squash a main, commit `a5640182de0bc2d228ee77b4ae12fabbce0e8e70`.
- Se revisó PR #1 de Jorge: 32 archivos de cambio, 146 commits reportados como ahead y estado divergente/no fusionable directamente. El diff contenía frontend, workflow y cuatro documentos de estado antiguos.
- Para preservar el main, se creó `integration/frontend-recovery` desde el main actualizado y se trasladaron solo 28 archivos de frontend, configuración, README y CI. No se copiaron documentos obsoletos de la rama de Jorge.
- Se abrió PR #5: https://github.com/charliebeat03/HotelManager/pull/5. Incluye la entrega recuperada; el workflow Frontend checks run 52886154588 quedó queued en la primera consulta. Pendiente revisar conclusión y mergeabilidad antes de integrar.
- Se creó `docs/PLAN_MAESTRO_FINALIZACION.md` con fases, tareas, responsables, criterios de salida, cobertura de pruebas, preparación de pruebas locales en PC y entregables académicos.
- Restricción confirmada para la continuación: no crear Supabase ni exigir infraestructura cloud; las pruebas visuales y funcionales de navegador se realizarán localmente en PC.
- Límites que deben permanecer visibles: dashboard todavía demo en modo API; módulos 3/4/5/6 incompletos; no hay autenticación/autorización; no se han ejecutado pruebas visuales locales.


## 2026-12-31: integración final de la entrega frontend recuperada

- Se consultó el workflow Frontend checks del PR #5, run 52886154588. Resultado success: npm install, npm run typecheck, npm test (5 pruebas) y npm run build completaron correctamente.
- Se revisó el PR #5 (34 archivos finales incluyendo el plan y documentación actualizada); GitHub indicó mergeable true y cero commits detrás de main.
- Se fusionó PR #5 mediante squash. Commit en main: `fbe28ef71d55a3e032dca942b3d2e1db72718695`.
- Se cerró PR #1 como reemplazado por PR #5 y PR #3 como duplicado de PR #4, dejando comentarios explicativos. Las ramas originales permanecen disponibles.
- Se añadió `docs/PLAN_MAESTRO_FINALIZACION.md` y se actualizó README, TODO, estado, contexto y README del frontend.
- GitHub ejecutó workflow Frontend checks por push a main, run 52886642071; terminó en success con instalación, typecheck, 5 pruebas Vitest y build.
- La validación CI no equivale a prueba visual ni funcional en navegador. Esas pruebas se realizarán localmente en PC con PostgreSQL local; no se crea Supabase ni servicio cloud.


## 2026-12-31 — inicio de Etapa 1: cimientos y reglas

- Se revisaron las instrucciones obligatorias, las ocho skills existentes, perfiles, plan maestro y estado GitHub. No había PRs abiertos ni nuevas ramas de contribución de Nelson al iniciar esta etapa.
- Se creó `stage/01-foundation` desde main.
- Se añadieron tres skills especializadas: reglas de negocio, validación transversal y runtime PostgreSQL local; se conectaron a AGENTS, perfiles, prompts y validador.
- Se documentaron las decisiones PD-01…PD-08 y reglas complementarias con impactos y casos de prueba.
- Se añadió el inventario de 13 operaciones HTTP y un script para impedir divergencias entre routers/OpenAPI y documentación.
- Se diseñó la política de migraciones y el procedimiento de primer arranque local.
- Se implementó el bootstrap de PostgreSQL en backend: check, CREATE DATABASE seguro, advisory lock, verificación SHA-256, esquema y seed solo en BD nueva. No toca una BD existente.
- Se endurecieron settings, CORS, pool, logs JSON y respuesta genérica de error inesperado.
- Se añadieron pruebas de configuración, CORS, bootstrap existente y smoke test de primer arranque contra PostgreSQL 16 CI.
- CI PostgreSQL run 52891725142 terminó en success: skills, inventario OpenAPI, restauración SHA-256, bootstrap primer arranque/idempotencia, esquema, seed, consultas, pruebas negativas y 57 pruebas Python.
- Frontend checks run 52891725105 terminó en success: npm install, typecheck, Vitest y build.
- La Etapa 1 está validada técnicamente; el paso final es integrar PR #6 a main y actualizar la continuidad con el SHA resultante.


## 2026-12-31 — cierre e integración de Etapa 1

- PR #6 se fusionó mediante squash en main. Commit integrado: `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`.
- El último SHA del PR obtuvo Backend PostgreSQL validation run 52892136405: success; validación de 11 skills, inventario de 13 operaciones, restauración SHA-256, bootstrap primera ejecución/idempotencia, esquema, seed, consultas, restricciones y 57 pruebas Python.
- Frontend checks run 52892136383: success; instalación npm, typecheck, cinco pruebas Vitest y build.
- Se actualizaron TODO, estado, contexto y plan para reflejar la integración en main.
- Etapa 1 (Fases 0–3) queda cerrada. Próxima etapa: Etapa 2 (Fases 4–7), módulos 1–4.
- Pruebas visuales y funcionales de navegador siguen pendientes para la PC local en Fase 13; no se marcaron como realizadas.


## 2026-12-31: módulos 3 y 6 (empleados y mantenimiento) — entrega del compañero backend

### Objetivo

- Implementar los módulos 3 (empleados y organización) y 6 (instalaciones, equipamiento y mantenimiento) del backend bajo `backend/app/modules/employees/` y `backend/app/modules/maintenance/`, con pruebas unitarias y de integración contra PostgreSQL real, sin modificar infraestructura compartida ni el router central.
- Rama de trabajo: `feat/nelson-employees-maintenance`, creada desde `main` (`acb9d10`).

### Archivos creados/modificados

- Módulo 3 (`backend/app/modules/employees/`): `__init__.py`, `schemas.py`, `repository.py`, `service.py`, `errors.py`, `router.py`, `routers/{__init__,departments,positions,employees,schedules}.py`, `README.md`.
- Módulo 6 (`backend/app/modules/maintenance/`): `__init__.py`, `schemas.py`, `repository.py`, `service.py`, `errors.py`, `router.py`, `routers/{__init__,facility_types,facilities,equipment_types,equipment,incidents,interventions}.py`, `README.md`.
- Pruebas: `backend/tests/test_employees_schemas.py`, `backend/tests/test_employees_api_integration.py`, `backend/tests/test_maintenance_schemas.py`, `backend/tests/test_maintenance_api_integration.py`.
- Documentación: `docs/TODO_GENERAL.md` (secciones 5 y 8 actualizadas) y esta entrada de `docs/HISTORIAL_TRABAJO.md`.
- No se modificaron `backend/app/main.py`, `backend/app/db.py`, `backend/app/core/config.py`, `backend/app/api/v1/router.py`, SQL central ni código de otros módulos.

### Cambios funcionales

- **Módulo 3**: CRUD de `/api/v1/departments`, `/api/v1/positions`, `/api/v1/employees` y `/api/v1/employee-schedules`; filtros `q`, `id_departamento`, `id_hotel`, `id_cargo`, `activo`, `id_empleado`, `dia_semana`, `vigente_en`; paginación `limit`/`offset`; borrado con 409 ante FK restrictivas y cascada de horarios al borrar empleado; validación de relación cargo-departamento, referencias en cuerpo (422), filtros inexistentes (404), duplicados (409) y reglas de fechas/horas.
- **Módulo 6**: CRUD de tipos de instalación (`/api/v1/facilities/types`), instalaciones (`/api/v1/facilities`), tipos de equipamiento (`/api/v1/equipment/types`), equipamiento (`/api/v1/equipment`), incidencias (`/api/v1/incidents`) e intervenciones (`/api/v1/maintenance-interventions`); asignación de empleados con `POST/PATCH/DELETE /api/v1/maintenance-interventions/{id}/employees[/{employee_id}]`.
- **Reglas del módulo 6**: ubicación exclusiva del equipamiento en instalación o habitación (422 si ambas o ninguna; PATCH que mueve y limpia la otra ubicación); incidencia con exactamente un elemento afectado (habitación, instalación o equipamiento); coherencia estado/fecha de resolución con autocompletado/limpieza al transitar entre estados resueltos y no resueltos; `fecha_reporte` asignada por el servidor; intervención y asignaciones en una sola transacción con rollback si un empleado no pertenece al hotel de la incidencia; triggers de PostgreSQL mapeados de `check_violation` a 409; filtros por hotel vía `v_incidencia_hotel` y hotel deducido de la ubicación del equipamiento.
- **Integración**: los routers de cada módulo se integran en el router central con `api_router.include_router(employees_router)` y `api_router.include_router(maintenance_router)` (instrucciones exactas en los README de módulo). Las pruebas montan los routers localmente para no editar `api/v1/router.py`.

### Pruebas ejecutadas y resultado

- Entorno: PostgreSQL 16.10 local (`127.0.0.1:5432`), base `hotelmanager_test` recreada desde cero con bootstrap y seed del proyecto; `APP_ENV=test`, `AUTO_CREATE_DATABASE=true`, `PYTHONPATH=.`.
- `python -m pytest -q tests/test_employees_schemas.py tests/test_employees_api_integration.py`: 28 passed.
- `python -m pytest -q tests/test_maintenance_schemas.py tests/test_maintenance_api_integration.py`: 42 passed.
- Suite completa sobre base recreada: **127 passed** (57 pruebas previas + 70 nuevas).
- Las 70 pruebas nuevas se repitieron sobre la misma base ya usada y volvieron a pasar (70 passed), gracias al uso de sufijos únicos y limpieza de datos temporales.
- Observación: las pruebas previas de reservas/tarifas usan fechas fijas y fallan al repetirse sobre una base con residuos; la suite completa requiere una base limpia. No se modificaron esas pruebas por estar fuera del alcance de esta rama.
- No se ejecutó CI remoto ni la validación de inventario OpenAPI con los routers integrados (pendiente de integración en `main`).

### Decisiones tomadas

- Referencias inexistentes en cuerpos de alta/actualización → 422; filtros o recursos inexistentes en ruta/consulta → 404; conflictos de unicidad, FK restrictivas, duplicados de asignación y triggers de dominio → 409; payload/parámetros inválidos → 422.
- PATCH parcial con lista blanca de campos, rechazo de payload vacío y de `null` en campos no anulables; `null` permitido en campos anulables para limpiarlos.
- En intervenciones, `fecha_inicio` no es editable por API; `empleados` en PATCH reemplaza atómicamente la lista completa.
- En incidencias, el estado resuelto sin fecha usa el instante actual como `fecha_resolucion`; al abandonar el estado resuelto se limpia. No se acopla automáticamente el estado de la incidencia o del equipamiento al cierre de una intervención porque el esquema no lo exige.
- Las horas trabajadas (`numeric(5,2)`) se validan entre 0 y 999.99 con hasta 2 decimales y se serializan como cadena decimal.

### Limitaciones y pendientes

- El push y la apertura del PR se realizaron desde un fork (`Z4P0T3/HotelManager`) porque la cuenta autenticada (`Z4P0T3`) tiene permiso de lectura sobre `charliebeat03/HotelManager`; el PR #7 queda a la espera de revisión y aprobación del responsable de `main`.
- Al integrar los routers en `backend/app/api/v1/router.py` (tarea del responsable de `main`, fuera del alcance de esta rama) hay que actualizar `scripts/validate_api_inventory.py`, `docs/API_INVENTARIO.md` y `docs/CONTRATO_API_FRONTEND.md`; el validador actual espera exactamente las 13 operaciones previas y fallará al añadir las 53 nuevas (20 del módulo 3 y 33 del módulo 6).
- Sin autenticación/autorización ni aislamiento por hotel; los endpoints son administrativos.
- `fecha_reporte` no es histórica; una incidencia creada ya resuelta solo admite resolución igual o posterior al alta.

### Próximo paso

- Revisar y aprobar el PR #7; tras integrarlo en `main`, añadir los routers al router central y actualizar inventario/contrato.

### Commit/PR

- Rama publicada en fork `Z4P0T3/HotelManager`: `feat/nelson-employees-maintenance`.
- Commits: `a09243b` (`feat(employees,maintenance): implementar modulos 3 y 6 con pruebas PostgreSQL`), `1f4127f` (`docs(historial): registrar entrega de modulos 3 y 6`) y el commit de documentación del enlace del PR.
- PR #7 hacia `main`: https://github.com/charliebeat03/HotelManager/pull/7


## 2026-12-31: Etapa 2 — módulos operativos 1–4 y entrega de Nelson

### Integración de Nelson
- Nelson publicó el PR #7 desde el fork Z4P0T3 con los módulos 3 (empleados/organización) y 6 (instalaciones/mantenimiento).
- Se revisó la estructura y el diff: routers, schemas, servicios/repositorios, documentación y pruebas PostgreSQL.
- PR #7 se fusionó en main el 2026-12-31. Merge commit: 5f9408945ae5ae6d199e4600bfc23bf292b956d3.
- La integración central de routers y el inventario OpenAPI se completaron en la rama de Etapa 2. El backend del módulo 6 queda entregado anticipadamente; su UI pertenece a Fase 9/10.

### Módulo 1: hoteles, habitaciones, monedas y tarifas
- Se completó alta/edición de hoteles, catálogos de ciudad/categoría/moneda, tipos de habitación, alta/edición de habitaciones, monedas por hotel y moneda principal.
- Se añadió corrección controlada de tarifas futuras; las tarifas vigentes/históricas son inmutables y deben crearse nuevos tramos para cambios futuros.
- Se añadió disponibilidad por hotel, fechas semiabiertas y capacidad. Las habitaciones fuera de servicio no pueden reservarse.
- Se conectaron pantallas de hoteles, habitaciones y tarifas.

### Módulo 2: personas, clientes, huéspedes y reservas
- Se añadió directorio de personas, edición y vínculo de una persona existente como cliente.
- Se completó creación de reservas multi-habitación con fechas independientes, modificación, gestión de habitaciones/huéspedes, titular, asignaciones y transiciones.
- Check-in exige que todos los huéspedes estén asignados exactamente una vez y que la capacidad máxima no se exceda.
- Se añadieron controles de disponibilidad, habitaciones de otro hotel, fechas, duplicados, estados y capacidad.
- El frontend permite reservar varias habitaciones, consultar disponibilidad por rango, añadir huéspedes y asignar habitación; el detalle permite gestionar asignaciones y estados.

### Módulo 4: servicios y tarifas
- Se implementaron categorías, catálogo, oferta por hotel, tarifas vigentes y solicitudes.
- Las solicitudes capturan unidad y precio de tarifa como snapshot; se validan reserva, hotel, servicio, moneda y estado.
- Se conectó pantalla de catálogo, oferta, tarifas y solicitudes.

### Integración y documentación
- PR #8: https://github.com/charliebeat03/HotelManager/pull/8, rama stage/02-operations-complete, agrupa integración central, módulos 1/2/4, frontend y documentación de Etapa 2.
- El inventario OpenAPI pasó de 13 a 117 operaciones, con validador en CI.
- Se añadieron README por módulo, actualización de contrato API, plan maestro, TODO, estado, contexto de continuidad y README de backend/frontend.
- La fuente SQL original permanece intacta; no se creó proyecto Supabase ni se incorporaron servicios cloud.

### Evidencia de CI en la rama de Etapa 2
- Backend PostgreSQL 16: 153 pruebas aprobadas (run 52979381470).
- Inventario OpenAPI: 117 operaciones verificadas por el validador dentro de CI backend.
- Frontend checks: typecheck, 5 pruebas Vitest y build aprobados (run 52979381571).
- No se realizaron pruebas visuales/manuales en navegador ni contra PostgreSQL local; se reservan para la Fase 13.

### Pendiente después de Etapa 2
- Integrar PR #8 en main y verificar CI post-merge.
- Iniciar Etapa 3: facturación/pagos, UI de mantenimiento, rediseño UX integral y seguridad multi-hotel.
- Mantener dashboard marcado como demo hasta conectar métricas reales.


## Cierre de Etapa 2 integrado en main — 2026-12-31

- PR #8 se fusionó mediante squash en main: https://github.com/charliebeat03/HotelManager/pull/8
- Commit principal: bc0590e2210def1f9695a866f01c36026cac64db — feat(stage-2): completar módulos operativos y frontend.
- PR #7 de Nelson ya estaba integrado en main: merge commit 5f9408945ae5ae6d199e4600bfc23bf292b956d3.
- CI post-merge sobre el SHA principal:
  - Backend PostgreSQL 16, run 52979915908: **153 passed**.
  - Validador OpenAPI: **117 operaciones** coinciden con el inventario.
  - Frontend checks, run 52979915746: typecheck, **5 pruebas Vitest** y build en success.
- La documentación de continuidad y estado se actualizó para reflejar Etapa 2 cerrada y Etapa 3 como siguiente.
- Límites vigentes: facturación/pagos (Fase 8), UI completa de mantenimiento (Fase 9/10), rediseño UX integral y seguridad multi-hotel (Fase 10/11). Pruebas visuales locales quedan en Fase 13.
