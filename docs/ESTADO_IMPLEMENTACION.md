# Estado de implementación

Última revisión documental y de GitHub: **2026-12-05**.

## Integrado en main

- Fuente SQL original preservada como paquete en `database/source/design-sql.tar.gz.b64`, con restaurador `database/restore_reference.py` y documentación de procedencia.
- Skills locales en `.agents/skills/` para líder, base de datos, backend, frontend, UI/UX, QA, seguridad y documentación.
- `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md` establecen lectura obligatoria de las skills y documentación.
- Prompts de los compañeros enlazan sus skills especializadas.
- Workflow `.github/workflows/backend-postgres.yml` ejecutó con éxito esquema, datos, consultas, pruebas negativas y pytest con PostgreSQL 16.
- El paquete SQL restaurado pasó la verificación SHA-256 de sus seis archivos.
- La CI verificó 36 tablas, 206 columnas de tablas base, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- El diccionario Excel y SQL coinciden en 206/206 nombres de atributos y tipos/tamaños. SQL, DBML y Mermaid coinciden en sus 36 tablas; DBML declara 56 referencias. Informe en `database/design-reference/VALIDACION_DICCIONARIO.md`.
- Se corrigió el comportamiento de habitaciones/monedas por hotel inexistente: debe devolver 404, diferenciándolo de un hotel válido sin registros.

- Estructura inicial FastAPI y configuración por variables de entorno.
- Pool PostgreSQL compartido con filas como diccionarios.
- Endpoint de salud.
- Lecturas iniciales de hoteles, habitaciones, monedas y reservas.
- Creación preliminar de reservas con habitaciones, huéspedes y asignaciones dentro de una transacción.
- Documentación inicial de ejecución, contrato frontend, decisiones pendientes y reparto de trabajo.
- Lista maestra TODO, historial de trabajo y guía de continuidad.

## Estado de validación

- Los archivos de backend y documentación existen en main.
- GitHub Actions instaló dependencias, levantó PostgreSQL 16 y ejecutó el esquema, datos, consultas y pruebas negativas con éxito.
- La suite Python más reciente ejecutó 36 pruebas y todas pasaron (GitHub Actions run [47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329), commit `1c589cd7`).
- TestClient comprobó lifespan, health/database connection, listados de hoteles/habitaciones/monedas/reservas, creación y detalle de reserva, exclusión de fechas solapadas, rollback de escritura parcial y rechazo de habitación de otro hotel.
- Se implementó módulo inicial de clientes: schemas Pydantic, repository, service, GET listado/búsqueda, GET detalle y POST para persona o empresa, con transacción y respuestas tipadas.
- Se probaron creación, búsqueda, detalle, duplicado de documento/identificador y rollback cuando falla FK de nacionalidad.
- Se ejecutó una prueba concurrente con dos conexiones sobre la misma habitación/fechas: una reserva se confirma y la otra recibe 409; no hay doble reserva.
- La CI valida estructuralmente 8 skills, 8 perfiles de agente y los dos prompts de compañeros.
- Se añadieron pruebas de metadatos para los conteos 36 tablas, 206 columnas, 56 FK, 8 funciones, 8 triggers y 4 vistas.
- Se corrigió el filtro opcional con NULL sin tipo explícito en hoteles, habitaciones y reservas, construyendo cláusulas SQL estáticas según filtros presentes y manteniendo parámetros para valores.
- Se corrigió 404 en subrecursos de hotel inexistente.
- Se sustituyó `httpx` por `httpx2` en dependencias de desarrollo para evitar la advertencia de Starlette TestClient.
- Se probó concurrencia simultánea real con dos conexiones independientes: una reserva se confirmó y la segunda fue rechazada con 409 por la restricción EXCLUDE.
- No existe autenticación ni autorización.

## Limitaciones del entorno de validación

- La skill pack local y los perfiles de agentes están en versión 0.1. Se validan estructuralmente en CI y se aplicaron en esta iteración, pero todavía no se han sometido a pruebas independientes con varios agentes reales.
- La ejecución CI comprobada: [GitHub Actions 47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329).

- No hay `psql`, servidor `postgres` ni Docker disponibles en el contenedor local. La validación PostgreSQL se ejecuta en GitHub Actions.
- La suite pasa en CI con Python 3.12 y PostgreSQL 16; el contenedor local no pudo instalar psycopg por falta de resolución de red.

## Actividad de colaboración revisada el 2026-12-05

- Búsqueda de ramas: solo main; la página siguiente no devolvió más resultados.
- Pull Requests: no se encontraron PR en ningún estado.
- El último commit previo a esta iteración documental era dc1b0d6, del 2026-12-01.
- Los commits posteriores del 2026-12-05 corresponden a la actualización documental realizada por el responsable principal en esta sesión.
- No hay contribuciones de compañeros visibles en ramas o PR. Esto no permite descartar trabajo local no subido.

## En desarrollo / siguiente iteración

1. Ampliar filtros/paginación y pruebas de validación de parámetros.
2. Completar actualización de clientes si el alcance académico la exige; no exponer borrado sin revisar FK RESTRICT.
3. Robustecer ciclo de vida de reservas, cancelación y auditoría.
4. Implementar módulos 4 y 5 (servicios, tarifas, facturación y pagos) después de revisar las reglas pendientes.
5. Integrar módulos 3 y 6 del compañero backend y frontend mediante PR.
6. Definir e implementar autenticación, autorización y roles antes de cualquier despliegue público.

## Advertencia

La API actual no es apta para producción: no tiene autenticación/autorización. La base de datos y los flujos cubiertos por la CI sí se validaron contra PostgreSQL 16; los módulos y operaciones aún no implementados siguen fuera de esa validación. El contrato frontend es válido solo para los endpoints descritos y comprobados; el resto sigue siendo provisional.


## Frontend — revisión del paquete recibido el 2026-12-15

- Paquete inicial recibido y ZIP comprobado íntegro.
- Se identificó React 18 + TypeScript + Vite; modo mock con `localStorage` como base de demostración.
- Se revisó el contenido y se preparó una copia limpia que elimina `node_modules/.tmp` y cambia las instrucciones de instalación a npm.
- El alcance visual es parcial: incluye pantallas de varios módulos, pero departamentos, cargos, horarios, mantenimiento, perfil y preferencias no son CRUD completos.
- El adaptador REST no está integrado con el contrato real. El contrato vigente usa `VITE_API_BASE_URL` y rutas versionadas `/api/v1`; el adaptador genérico original no debe activarse.
- Se creó `frontend/README.md` en la rama `frontend/mock-first-delivery`.
- El ZIP binario todavía no está dentro del repositorio; no se debe considerar el frontend integrado ni compilado.
- Pendiente: incorporar archivos fuente extraídos, alinear servicios con OpenAPI, añadir pruebas y ejecutar instalación/typecheck/build en un entorno con acceso a npm.


### Verificación de instalación local del paquete — 2026-12-15

- Entorno de revisión: Node.js `v22.16.0`, npm `10.9.2`.
- Comando ejecutado: `npm install --ignore-scripts --no-audit --no-fund --offline`.
- Resultado: `ENOTCACHED` para `@types/react`; la caché local no contiene las dependencias. No se pudo completar instalación ni ejecutar typecheck/build. No interpretar este fallo de conectividad/caché como fallo de compilación.


## Frontend — actualización del 2026-12-15

- La rama `frontend/mock-first-delivery` contiene una aplicación inicial React 18 + TypeScript + Vite, navegación responsive, dashboard demo, alta local de hoteles y listado demo de reservas.
- GitHub Actions run [49613719624](https://github.com/charliebeat03/HotelManager/actions/runs/49613719624), asociado al commit `2c8a617e90a5c3c1e4481b233099e589710423b1`, finalizó con `success` para el workflow de frontend (typecheck y build).
- Se añadió `frontend/hotelmanager/src/api.ts` en el commit `5deec08377769e8d469d5e4eea7cf62d25579ebf`. Centraliza fetch, errores HTTP/red y tipos de respuesta para hoteles, habitaciones, monedas, reservas y clientes, usando `VITE_API_BASE_URL` y rutas `/api/v1`.
- El cliente REST todavía no está conectado a las vistas. La UI sigue usando mock/localStorage; no se afirma integración funcional con PostgreSQL.
- Huéspedes, facturación/pagos, tarifas, servicios, empleados y mantenimiento no están implementados como módulos operativos. No hay autenticación/autorización y el sistema no es apto para despliegue público.
- PR #1 permanece abierto para revisión: https://github.com/charliebeat03/HotelManager/pull/1. No se ha fusionado.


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
