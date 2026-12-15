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


## 2026-12-15: recepción y revisión del paquete inicial de frontend

- Se recibió `HotelManager_frontend.zip` desde la conversación y se verificó su integridad.
- El ZIP original contiene 21 entradas, de las cuales 2 son artefactos temporales bajo `node_modules/.tmp`; se excluyeron esos artefactos en una copia limpia.
- Se identificó React 18, TypeScript, Vite, React Router, Lucide y Recharts; el paquete contiene 19 archivos fuente/configuración tras la limpieza.
- Se revisó el alcance: pantallas iniciales para dashboard, hoteles, habitaciones, calendario, reservas, huéspedes, clientes, empleados, servicios, tarifas, facturación, pagos y monedas. Varias secciones del menú usan pantallas de preparación y no constituyen CRUD terminado.
- Se ajustó el README de la copia limpia para usar npm, documentar las limitaciones y dejar claro que la integración API aún no está implementada.
- Se detectó que el adaptador original usaba `VITE_API_URL` y recursos CRUD genéricos que no coinciden con el contrato REST actual (`VITE_API_BASE_URL`, `/api/v1`). La copia limpia reserva la variable correcta y evita presentar el modo API como terminado.
- Se confirmó que el repositorio ya tiene backend FastAPI/PostgreSQL y que la rama de integración es `main`; se comprobó permiso de escritura. La rama de trabajo es `frontend/mock-first-delivery`.
- Se añadió `frontend/README.md` con el alcance, limitaciones y pasos de integración.
- **Limitación de publicación:** la conexión GitHub disponible en esta sesión permite crear/actualizar archivos de texto y objetos Git, pero no proporciona carga binaria directa del ZIP adjunto. Por ello, el código fuente no se declara publicado en esta iteración. La copia limpia se entrega por separado para que pueda incorporarse como archivos en la siguiente operación.
- No se ejecutó `npm install`, `npm run typecheck` ni `npm run build`; no se declara compilación verificada.


### Verificación adicional de entorno — 2026-12-15

- Se inspeccionó la copia limpia extraída en un entorno Linux con Node.js `v22.16.0` y npm `10.9.2`.
- Se intentó `npm install --ignore-scripts --no-audit --no-fund --offline` para comprobar si las dependencias estaban disponibles en caché. Resultado: falló con `ENOTCACHED` al solicitar `@types/react`; el entorno no tiene esa dependencia en caché y no permite resolverla sin acceso al registro.
- Este resultado no indica un defecto del código fuente ni reproduce exactamente la red de la computadora del usuario. `npm install`, `npm run typecheck` y `npm run build` siguen pendientes en un entorno con acceso al registro.


## 2026-12-15: base frontend y cliente REST tipado

- Se creó la aplicación inicial React + TypeScript + Vite bajo `frontend/hotelmanager/` en la rama `frontend/mock-first-delivery`.
- Se corrigieron importaciones TypeScript sin uso que impedían la comprobación estática.
- El workflow de frontend terminó correctamente en GitHub Actions: run [49613719624](https://github.com/charliebeat03/HotelManager/actions/runs/49613719624), commit `2c8a617e90a5c3c1e4481b233099e589710423b1`.
- Se añadió `frontend/hotelmanager/src/api.ts` (commit `5deec08377769e8d469d5e4eea7cf62d25579ebf`) con cliente HTTP centralizado, tipos alineados con los endpoints actuales y manejo de errores de red/HTTP.
- La nueva capa REST no está conectada a los componentes. La interfaz permanece en modo demostración con localStorage; no se han probado llamadas reales desde navegador contra PostgreSQL.
- La PR #1 sigue abierta y sin fusionar. Próxima tarea: integrar de forma incremental hoteles/habitaciones/clientes/reservas, sin simular operaciones ausentes y con pruebas de estados de carga, error y vacío.


- Verificación posterior: GitHub Actions run [49614092832](https://github.com/charliebeat03/HotelManager/actions/runs/49614092832), disparado por el commit del cliente REST `5deec08377769e8d469d5e4eea7cf62d25579ebf`, terminó con `success`. Confirma typecheck y build del cliente tipado; no confirma integración en navegador ni conexión con PostgreSQL.


- Se añadió `src/ClientsPage.tsx` y se incorporó la sección Clientes al menú. En modo API consulta `GET /clients` con búsqueda y estados de carga, error, reintento y vacío; en modo mock informa cómo habilitar la consulta real. No se simula alta ni edición. Commit: `eabbd8add481bb55d9392d72b66b8e0401fb5fa8` (vista) y `c3431c95ea2fa66a5866ae367754f10983de4dec` (navegación). La CI correspondiente sigue en ejecución al momento de esta nota.


## Frontend API views — 2026-12-15

- Se añadieron vistas de consulta reales para hoteles (`HotelsPage.tsx`), habitaciones (`RoomsPage.tsx`), clientes (`ClientsPage.tsx`) y reservas (`ReservationsPage.tsx`). Se conectan al cliente HTTP centralizado y contemplan carga, error, reintento y estados vacíos.
- Las secciones de hoteles, habitaciones y reservas cambian a esas vistas solo con `VITE_DATA_MODE=api`; en modo mock conservan la demostración local. Clientes consulta API en modo API y muestra instrucciones cuando sigue en mock.
- Se ocultó el alta local de hotel cuando se activa API porque el backend aún no ofrece `POST /hotels`. El dashboard sigue siendo demo y ahora lo advierte explícitamente en modo API.
- CI detectó `apiMode` no declarado al introducir las primeras vistas; el error se corrigió en el commit `5d84bd3c296ec3915b2a72764b88371a96a21193`. La verificación del commit corregido y de cambios posteriores está en curso; no declarar verde hasta revisar el run final.
- Todavía no se han probado las vistas desde navegador contra un servidor FastAPI/PostgreSQL activo. No hay formularios de creación/edición para reservas/clientes y no se simulan operaciones ausentes.


- Se añadió formulario real de alta de clientes para persona y empresa mediante `POST /api/v1/clients`, alineado con los modelos Pydantic del backend. El formulario valida campos requeridos en cliente, permite email/teléfono opcionales, presenta errores de API y actualiza el listado tras una creación exitosa. Archivos: `src/ClientCreateModal.tsx` y `src/ClientsPage.tsx`. La compilación de esta última incorporación está pendiente de CI.


- Verificación final del formulario de alta de clientes y del frontend en su estado actual: GitHub Actions run [49615018137](https://github.com/charliebeat03/HotelManager/actions/runs/49615018137), commit `e2fb811c50be373c9851802a77c7e87e4779e824`; `npm install`, `npm run typecheck` y `npm run build` finalizaron correctamente. Esto verifica compilación, no una integración de navegador con una API activa.


- Se añadió creación de reservas desde la interfaz mediante `POST /api/v1/reservations`. El formulario carga hoteles activos, habitaciones y monedas habilitadas, y clientes persona; crea una reserva inicial de una habitación y un huésped titular, con fechas, precio acordado y observaciones opcionales. La disponibilidad y las restricciones finales siguen siendo validadas por el backend/PostgreSQL; no se implementan reglas no confirmadas de reservas multi-habitación.
- GitHub Actions run [49615273372](https://github.com/charliebeat03/HotelManager/actions/runs/49615273372), commit `1d153475523baf9f6b1064df85de3a1671395278`, completó `npm install`, `npm run typecheck` y `npm run build` correctamente. La vista de reserva y el formulario de alta de clientes pasan typecheck y build; falta prueba funcional en navegador contra backend activo.


- Se incorporó el detalle de reserva: la tabla permite abrir `GET /api/v1/reservations/{id}` y consultar habitaciones, fechas, precio acordado, huéspedes, titular y observaciones. Se tipó la respuesta en `src/api.ts` y se añadieron `ReservationDetailsModal.tsx` y la acción en `ReservationsPage.tsx`. La verificación CI de este cambio está en curso; no se marca aún como validado.


- Corrección y verificación del detalle de reserva: el cliente REST ahora devuelve `ApiReservationDetail` en lugar de un `Record<string, unknown>`. La CI detectó la incompatibilidad de tipos en el primer intento y se corrigió en el commit `788ead2bb99ed798857f03c8474a353f7045b6c3`. GitHub Actions run [49615675866](https://github.com/charliebeat03/HotelManager/actions/runs/49615675866) finalizó con `success`; `npm install`, `npm run typecheck` y `npm run build` pasaron.


- Iteración frontend adicional: se añadió `ClientDetailsModal.tsx` para consultar el detalle de una persona o empresa mediante `GET /api/v1/clients/{id}`. `ClientsPage.tsx` incorpora la acción «Ver detalle» y presenta los campos disponibles en el contrato. El formulario de reintento recupera el detalle desde el mismo endpoint.
- Se añadió filtro por hotel en `ReservationsPage.tsx`, usando `GET /api/v1/hotels` para poblar el selector y `GET /api/v1/reservations?hotel_id=...` al seleccionar un establecimiento. También se añadió filtro por hotel al inventario de `RoomsPage.tsx`; consulta habitaciones únicamente de los hoteles activos seleccionados o de todos si no se filtra.
- Archivos de esta iteración: `src/ClientDetailsModal.tsx`, `src/ClientsPage.tsx`, `src/ReservationsPage.tsx`, `src/RoomsPage.tsx`, `src/styles.css`. La vista de detalle de clientes pasó typecheck y build en Actions run [49616503646](https://github.com/charliebeat03/HotelManager/actions/runs/49616503646). Los filtros por hotel están incluidos en Actions run [49616606017](https://github.com/charliebeat03/HotelManager/actions/runs/49616606017), aún en ejecución al registrar esta nota.


- Verificación final de esta iteración: GitHub Actions run [49616642727](https://github.com/charliebeat03/HotelManager/actions/runs/49616642727), commit `e56d2d437e2a69079c55ada8f14b5f0fc46f9bb5`, terminó con `success`. Los pasos `npm install`, `npm run typecheck` y `npm run build` completaron correctamente. Esto valida instalación, tipos y compilación; no sustituye pruebas de interacción en navegador ni una prueba conectada a PostgreSQL real.


- Se completó la vista de detalle del hotel: `HotelDetailsModal.tsx` consulta `GET /api/v1/hotels/{id}` y `GET /api/v1/hotels/{id}/currencies`, mostrando datos de contacto, ubicación, categoría, fecha de apertura, estado y monedas habilitadas. `HotelsPage.tsx` incorpora la acción «Ver detalle y monedas». `api.ts` define el tipo `ApiHotelDetail` con los campos del endpoint de detalle.
- En modo API se ocultaron los controles globales que solo filtraban datos mock; cada vista conectada mantiene sus propios filtros respaldados por la API. Cambio en `src/App.tsx`.
- La primera ejecución de CI para el modal falló porque la acción aún no estaba renderizada en el JSX; se corrigió en commit `559f7cc0d15fa1ee397a724c329f75ac9322a07e`. GitHub Actions run [49617025920](https://github.com/charliebeat03/HotelManager/actions/runs/49617025920) terminó con `success`: `npm install`, `npm run typecheck` y `npm run build` pasaron.
- Esta evidencia cubre instalación, chequeo estático y compilación. Sigue pendiente la prueba funcional desde navegador contra una API conectada a PostgreSQL y pruebas automatizadas de componentes/E2E.


- La vista de hoteles ya abre el modal de detalle desde cada tarjeta. El modal consulta detalle y monedas habilitadas. La CI inicial de esa pantalla detectó que el modal no estaba insertado en el JSX; se corrigió y el commit `559f7cc0d15fa1ee397a724c329f75ac9322a07e` pasó en GitHub Actions run [49617025920](https://github.com/charliebeat03/HotelManager/actions/runs/49617025920): instalación, typecheck y build correctos.
- En modo API se ocultan el buscador y selector globales que operaban sobre datos mock; las pantallas de habitaciones y reservas presentan sus filtros propios conectados a la API.


- Mejora de accesibilidad en los cinco diálogos del frontend: formularios y vistas de detalle ahora declaran `role="dialog"`, `aria-modal="true"` y una relación `aria-labelledby` con su título. Archivos: `ClientCreateModal.tsx`, `ReservationCreateModal.tsx`, `ReservationDetailsModal.tsx`, `ClientDetailsModal.tsx` y `HotelDetailsModal.tsx`.
- GitHub Actions run [49617421854](https://github.com/charliebeat03/HotelManager/actions/runs/49617421854), commit `e7e5c9b1e9c58568d0a0674e0e536afd693440c5`, terminó con `success`: `npm install`, `npm run typecheck` y `npm run build` pasaron. Esto no reemplaza una revisión de teclado/foco en navegador, que sigue pendiente.


- Se incorporó un indicador de salud de la API en el encabezado cuando la aplicación usa modo API. Consume `GET /api/v1/health` y distingue API/base de datos conectadas, API degradada y API no disponible; incluye comprobación manual. La respuesta tipada sigue el endpoint real `backend/app/api/v1/endpoints/health.py`. Archivos: `src/api.ts`, `src/ApiHealthIndicator.tsx`, `src/App.tsx`, `src/styles.css`.
- GitHub Actions run [49617726174](https://github.com/charliebeat03/HotelManager/actions/runs/49617726174), commit `0a2efdcf794a13a0809be72b511dd0eec82b111e`, terminó con `success`: instalación, typecheck y build completados. No es una prueba de conexión real con PostgreSQL; el endpoint se probará funcionalmente cuando se ejecute el backend con una base configurada.


- Se incorporó Vitest y una suite inicial de pruebas unitarias para el cliente HTTP (`src/api.test.ts`): ruta versionada del health check, serialización del filtro de hotel, envío JSON de alta de cliente, propagación de errores 422 y manejo de fallos de red. El workflow `frontend-check.yml` ejecuta ahora `npm test` entre typecheck y build.
- La primera CI detectó una incompatibilidad de tipos Vite duplicados al importar `defineConfig` desde `vitest/config`; se corrigió manteniendo `defineConfig` desde `vite` y la configuración predeterminada de Vitest. El run [49618186206](https://github.com/charliebeat03/HotelManager/actions/runs/49618186206), commit `6c687482f300bca62b10db8b3d53eaf570b72a9d`, terminó con `success`: instalación, typecheck, 5 pruebas unitarias y build.
