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

## 2. Estado verificado en GitHub al 2026-12-05

- Repositorio: charliebeat03/HotelManager.
- La búsqueda de ramas devolvió main; se consultó la página siguiente y no devolvió más ramas.
- La búsqueda de Pull Requests en todos los estados no devolvió resultados.
- El último commit anterior a la iteración documental era dc1b0d6 (2026-12-01 17:51:18 UTC).
- Después se añadieron varios commits documentales propios el 2026-12-05; entre ellos están la guía de continuidad (d30dcdd), la bitácora y el registro de commits.
- No se encontraron entregas de compañeros visibles en ramas o PR en esta revisión.
- Esto no demuestra que hayan trabajado localmente o en otro lugar.
- No modificar ni integrar código de compañeros hasta localizar su rama/PR y revisar el contenido.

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
- No cambiar reglas de negocio PD-01 a PD-08 sin acuerdo documentado.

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
- La CI valida 8 skills locales, 8 perfiles y ambos prompts de compañeros.
- Se verificaron los conteos de objetos principales del esquema.
- Los filtros opcionales que pasaban NULL sin tipo explícito se reescribieron con cláusulas SQL estáticas y parámetros enlazados.
- Se corrigió la semántica 404 para subrecursos de hotel inexistente.
- Se sustituyó `httpx` por `httpx2` en dependencias de desarrollo para el TestClient.

Pendiente:
- Comparación individual de todas las restricciones contra el diccionario.
- Actualización de clientes y otras operaciones aún no implementadas, si el alcance las requiere.
- Skills locales versión 0.1 aún sin evaluación independiente de varios agentes.
- No existe autenticación ni autorización. No desplegar públicamente.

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

**Bloque A: cerrar la auditoría de base de datos**
1. Revisar en detalle diccionario Excel, informe, normalización y diagramas.
2. Comparar cada PK/FK/UNIQUE/CHECK/EXCLUDE/índice contra el diccionario.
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


## 9. Iteración frontend — 2026-12-15

Se recibió y revisó el paquete inicial `HotelManager_frontend.zip`. La copia limpia elimina artefactos temporales de `node_modules`, documenta ejecución con npm y deja el modo mock como predeterminado. Se añadió `frontend/README.md` en la rama `frontend/mock-first-delivery`.

El paquete incluye una primera interfaz React/TypeScript/Vite, pero no equivale todavía al alcance completo solicitado. Hay pantallas de preparación y el adaptador REST no coincide aún con el contrato actual (`VITE_API_BASE_URL` y `/api/v1`). No se debe activar el modo API ni afirmar que existe integración real.

La sesión no pudo adjuntar el ZIP binario al repositorio mediante la conexión GitHub disponible. El código fuente aún no está versionado en GitHub y no se ejecutaron instalación, typecheck ni build. Próximo paso: incorporar los archivos extraídos bajo `frontend/hotelmanager/`, revisar el contrato/OpenAPI, añadir pruebas y verificar el build antes de aceptar la contribución.


## 10. Actualización de continuidad — 2026-12-15

- Rama de trabajo frontend: `frontend/mock-first-delivery`.
- PR abierta: [#1](https://github.com/charliebeat03/HotelManager/pull/1), todavía no fusionada.
- La aplicación inicial está en `frontend/hotelmanager/`. El workflow de frontend del commit `2c8a617e90a5c3c1e4481b233099e589710423b1` terminó correctamente (Actions run 49613719624).
- Se añadió `frontend/hotelmanager/src/api.ts` en el commit `5deec08377769e8d469d5e4eea7cf62d25579ebf`, con tipos y operaciones HTTP existentes bajo `/api/v1`.
- Importante: el cliente REST no está conectado a las vistas; el frontend sigue en modo mock. No activar integración visual hasta implementar estados de carga/error/vacío y verificar llamadas reales.
- Próximo trabajo desbloqueado: conectar las vistas existentes de hoteles y habitaciones a GET real, después clientes y reservas; añadir pruebas. No implementar edición/borrado ni módulos sin endpoint. Mantener autenticación/autorización como bloqueo para producción.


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
