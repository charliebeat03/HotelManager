# TODO general del proyecto HotelManager

Este documento es la lista maestra de trabajo. No sustituye los documentos técnicos de cada módulo. Actualizar las casillas al cerrar tareas y registrar decisiones o cambios relevantes en docs/HISTORIAL_TRABAJO.md.

## Cómo interpretar los estados

- [ ] Pendiente.
- [x] Completado y comprobado en el alcance indicado.
- **En curso**: trabajo iniciado, todavía no terminado.
- **Bloqueado**: depende de una decisión, archivo, compañero o entorno externo.

No marcar como completado algo que solo esté escrito o generado: debe existir evidencia de revisión o prueba.

## 0. Organización y control del proyecto

- [x] Crear skills locales para project lead, database, backend, frontend, UI/UX, QA, seguridad y documentación.
- [x] Añadir AGENTS.md y puentes de instrucciones para Claude y GitHub Copilot.
- [x] Enlazar las skills obligatorias en los prompts de los dos compañeros.
- [x] Preservar el paquete SQL de referencia original y utilidad de restauración.
- [x] Añadir workflow CI con servicio PostgreSQL para validar esquema y scripts.
- [x] Añadir validador estructural de skills/perfiles/prompts y ejecutarlo en CI.
- [ ] Probar las skills con agentes independientes y registrar resultados.
- [x] Revisar la ejecución de GitHub Actions PostgreSQL: esquema, seed, consultas, pruebas negativas y 36 pruebas Python aprobadas.

- [x] Crear repositorio y rama principal main.
- [x] Documentar la división de responsabilidades entre los tres integrantes.
- [x] Definir integración de cambios de compañeros mediante Pull Request.
- [x] Crear contrato inicial para el frontend.
- [x] Crear prompt de contexto para la IA del compañero backend.
- [x] Crear prompt de contexto para la IA del compañero frontend.
- [x] Crear plantilla de Pull Request con checklist de pruebas e integración.
- [x] Crear registro histórico y guía de continuidad entre chats.
- [x] Crear esta lista maestra TODO.
- [ ] Confirmar que ambos compañeros aceptaron sus responsabilidades.
- [ ] Recibir los nombres de usuario GitHub de los compañeros y verificar sus permisos.
- [ ] Establecer issues o hitos de GitHub para tareas grandes, si el equipo lo considera útil.
- [ ] Revisar este TODO al cierre de cada iteración.

## 1. Base de datos PostgreSQL

- [x] Preservar en `database/source/` el paquete original SQL y notas de validación.
- [x] Añadir `database/restore_reference.py` para restaurar los archivos originales.
- [ ] Incorporar al repositorio las fuentes DBML/Mermaid y el XLSX original para edición directa por compañeros.
- [ ] Recuperar/archivar el ZIP completo de diseño (diagramas, diccionario, informe y fuentes) si el equipo decide versionarlo.
- [x] Ejecutar el SQL original en PostgreSQL 16 de CI y registrar resultado.
- [x] Inspeccionar el SQL, datos, consultas, pruebas negativas, README y checklist.
- [x] Revisar estructura y contenido del diccionario Excel y fuentes editables DBML/Mermaid.
- [ ] Revisar en detalle el informe, normalización y diagramas PDF/Excalidraw.
- [x] Crear una base PostgreSQL desechable en GitHub Actions.
- [x] Verificar `btree_gist` al ejecutar el esquema original en PostgreSQL 16.
- [x] Ejecutar `hotelmanager.sql` con `ON_ERROR_STOP=1`.
- [x] Registrar ejecución en PostgreSQL 16 sobre GitHub Actions (la imagen usa el tag mayor `postgres:16`; el parche exacto no está fijado).
- [x] Ejecutar `datos_prueba.sql`.
- [x] Ejecutar `consultas_prueba.sql`.
- [x] Ejecutar `pruebas_restricciones.sql`; todas las pruebas negativas finalizaron correctamente.
- [x] Verificar conteos PostgreSQL: 36 tablas, 206 columnas, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- [x] Reconciliar conteo de índices: 37 `CREATE INDEX` + 2 `CREATE UNIQUE INDEX` = 39.
- [x] Comparar los 206 nombres tabla/atributo y tipos/tamaños del diccionario contra el SQL: 206/206 coinciden.
- [x] Comparar conjuntos de tablas SQL/DBML/Mermaid: 36/36 coinciden; DBML declara 56 refs.
- [ ] Comparar individualmente cada PK, FK, UNIQUE, CHECK, EXCLUDE e índice con el diccionario.
- [ ] Resolver discrepancias entre SQL, documentación y consultas del backend.
- [ ] Decidir cómo versionar el esquema validado dentro del repositorio sin perder la trazabilidad del ZIP.
- [ ] Preparar migraciones/versionado de cambios de esquema.
- [ ] Definir estrategia de backup y restauración para demostración/entrega.

## 2. Backend central: infraestructura

- [x] Crear estructura inicial FastAPI.
- [x] Configurar variables de entorno mediante Pydantic Settings.
- [x] Crear pool compartido de psycopg 3 con filas tipo diccionario.
- [x] Crear endpoint de salud.
- [x] Crear router versionado bajo /api/v1.
- [x] Verificar lifespan/arranque FastAPI con TestClient en CI (Python 3.12).
- [x] Verificar conexión PostgreSQL mediante endpoint health y TestClient.
- [ ] Revisar CORS para desarrollo y despliegue.
- [ ] Añadir manejo uniforme de errores y respuestas.
- [ ] Añadir logging estructurado sin exponer secretos ni datos sensibles.
- [ ] Añadir configuración separada development/test/production.
- [ ] Añadir límites de paginación y validación coherentes en todos los listados.
- [x] Añadir prueba de health/conexión y ejecución del pool en integración.
- [ ] Añadir pruebas unitarias específicas de configuración y ciclo de vida del pool.
- [x] Añadir dependencias de desarrollo y pruebas unitarias de validación del payload de reservas.
- [x] Ejecutar la suite Python en CI: 19 passed.
- [x] Añadir CI PostgreSQL que se ejecuta en cambios de backend/base de datos y Pull Requests.

## 3. Backend módulo 1: hoteles, monedas y habitaciones

- [x] Endpoint inicial de listado de hoteles.
- [x] Endpoint inicial de detalle de hotel.
- [x] Endpoint inicial de habitaciones por hotel.
- [x] Endpoint inicial de monedas habilitadas por hotel.
- [x] Ejecutar en PostgreSQL real los listados/detalles de hoteles, habitaciones, monedas y reservas.
- [x] Devolver 404 para hotel inexistente y `[]` para colección vacía de hotel existente.
- [ ] Añadir CRUD de categorías/tipos de habitación si el alcance de la interfaz lo requiere.
- [ ] Añadir lectura de tarifas de habitación por hotel/tipo/fecha.
- [ ] Definir reglas de vigencia y solapamiento de tarifas con el equipo.
- [ ] Añadir filtros, paginación y ordenación documentados.
- [x] Añadir pruebas de lectura de hoteles, reservas y flujo transaccional; ampliar filtros y casos de borde pendientes.

## 4. Backend módulo 2: personas, clientes y reservas

- [x] Endpoint inicial de listado de reservas.
- [x] Endpoint inicial de detalle de reserva con habitaciones, huéspedes y asignaciones.
- [x] Modelo Pydantic preliminar para crear reserva.
- [x] Endpoint preliminar de creación transaccional de reserva y detalles.
- [x] Verificar flujo básico de creación y detalle en PostgreSQL, incluidas FK y EXCLUDE para habitación solapada.
- [x] Documentar regla persona/empresa exclusiva según `ck_cli_un_tipo`.
- [x] Verificar en CI creación de persona/empresa y rollback por FK.
- [x] Implementar alta, listado, búsqueda y detalle inicial de clientes persona/empresa.
- [ ] Implementar actualización y borrado de clientes si el alcance lo requiere; respetar FK RESTRICT.
- [x] Validar duplicados de huéspedes/habitaciones y pertenencia de asignaciones en payload Pydantic.
- [x] Rechazar habitación de otro hotel en reserva.
- [ ] Validar capacidad máxima de habitación según decisión PD-06.
- [x] Verificar conflictos de disponibilidad concurrentes en PostgreSQL real con dos conexiones simultáneas.
- [ ] Aclarar estados y ciclo de vida de una reserva.
- [ ] Implementar modificación/cancelación de reservas con reglas auditables.
- [ ] Resolver decisiones PD-01 y PD-08 antes de cambiar el modelo de fechas/tramos.
- [x] Añadir pruebas de integración de creación, detalle, solapamiento y rollback.
- [x] Añadir prueba concurrente real con dos conexiones intentando reservar la misma habitación; solo una transacción puede confirmarse.
- [x] Revisar códigos HTTP y mensajes de error en los flujos probados; ampliar casos de error por módulo.
- [x] Actualizar `docs/CONTRATO_API_FRONTEND.md` para hoteles, reservas y clientes validados en CI.

## 5. Backend módulo 3: empleados y organización (compañero backend)

- [ ] Implementar departamentos.
- [ ] Implementar cargos.
- [ ] Implementar empleados.
- [ ] Implementar horarios de empleados.
- [ ] Validar pertenencia del empleado a hotel y relación cargo/departamento.
- [ ] Añadir filtros, paginación y validaciones.
- [ ] Añadir schemas, servicios/repositorios y pruebas.
- [ ] Documentar endpoints y payloads.
- [ ] Abrir PR hacia main.
- [ ] Revisar PR y resolver conflictos antes de integrar.

## 6. Backend módulo 4: servicios y tarifas (responsable principal)

- [ ] Revisar tablas categoria_servicio, servicio, hotel_servicio, tarifa_servicio, solicitud_servicio.
- [ ] Implementar catálogo de categorías y servicios.
- [ ] Implementar disponibilidad de servicios por hotel.
- [ ] Implementar tarifas y vigencias.
- [ ] Implementar solicitudes de servicios vinculadas a huésped/reserva.
- [ ] Definir estados, cancelación y cobro de solicitudes.
- [ ] Añadir pruebas y documentación API.

## 7. Backend módulo 5: facturación y pagos (responsable principal)

- [ ] Revisar tablas metodo_pago, factura, detalle_factura, pago.
- [ ] Implementar métodos de pago.
- [ ] Implementar emisión/consulta de facturas y detalles.
- [ ] Implementar registro y consulta de pagos.
- [ ] Definir reglas de anticipos, sobrepagos, propinas y saldos (PD-02).
- [ ] Definir impuestos/tasas (PD-03).
- [ ] Definir tipo de cambio (PD-04).
- [ ] Definir inmutabilidad de factura emitida (PD-05).
- [ ] Definir numeración de facturas y moneda de pagos.
- [ ] Añadir auditoría de operaciones financieras.
- [ ] Añadir pruebas de integridad, redondeo y transacciones.

## 8. Backend módulo 6: instalaciones, equipamiento y mantenimiento (compañero backend)

- [ ] Implementar tipos e instalaciones por hotel.
- [ ] Implementar tipos de equipamiento.
- [ ] Implementar equipamiento ubicado en habitación o instalación.
- [ ] Implementar incidencias.
- [ ] Implementar intervenciones de mantenimiento.
- [ ] Implementar asignación de empleados a intervenciones.
- [ ] Validar exclusividad de ubicación y elemento afectado.
- [ ] Añadir schemas, servicios/repositorios y pruebas.
- [ ] Documentar endpoints y payloads.
- [ ] Abrir PR hacia main.
- [ ] Revisar PR y resolver conflictos antes de integrar.

## 9. Frontend (compañero frontend)

- [ ] Confirmar framework, estructura y comandos del frontend.
- [ ] Configurar VITE_API_BASE_URL por entorno.
- [ ] Crear cliente HTTP común y manejo central de errores.
- [ ] Implementar navegación y layout general.
- [ ] Implementar selección de hotel/contexto de hotel.
- [ ] Implementar vistas de hoteles, habitaciones y monedas.
- [ ] Implementar gestión de clientes/personas.
- [ ] Implementar flujo de reservas y disponibilidad.
- [ ] Implementar servicios y solicitudes.
- [ ] Implementar facturación y pagos.
- [ ] Implementar empleados y horarios.
- [ ] Implementar instalaciones, equipos e incidencias.
- [ ] Implementar estados de carga, vacío, error y confirmación.
- [ ] Mantener nombres de campos compatibles con OpenAPI; no inventar campos.
- [ ] Probar diseño responsive y accesibilidad básica.
- [ ] Añadir pruebas de componentes y flujos principales.
- [ ] Documentar cómo ejecutar y configurar el frontend.
- [ ] Entregar cambios mediante PR.

## 10. Seguridad y auditoría

- [ ] Definir roles y permisos por hotel/cadena.
- [ ] Implementar autenticación.
- [ ] Implementar autorización por rol y alcance de hotel.
- [ ] Proteger endpoints de administración.
- [ ] Gestionar contraseñas/tokens de forma segura.
- [ ] Configurar CORS de producción con orígenes explícitos.
- [ ] Validar límites de peticiones y protección frente a abuso.
- [ ] Registrar auditoría de operaciones críticas.
- [ ] Evitar registrar credenciales, datos de pago o información personal innecesaria.
- [ ] Probar acceso denegado y aislamiento entre hoteles.

## 11. Integración, calidad y entrega

- [ ] Integrar módulos 3 y 6 tras revisión de PR.
- [ ] Integrar frontend con backend validado.
- [ ] Ejecutar suite completa de pruebas con PostgreSQL real.
- [ ] Probar flujos completos: alta cliente, reserva, estancia, servicios, factura y pago.
- [ ] Probar casos negativos y concurrencia.
- [ ] Revisar rendimiento de consultas e índices.
- [ ] Revisar consistencia de documentación OpenAPI.
- [ ] Preparar datos de demostración reproducibles.
- [ ] Preparar manual técnico de instalación.
- [ ] Preparar manual de usuario.
- [ ] Preparar evidencias/capturas para la entrega académica.
- [ ] Realizar revisión final de seguridad y privacidad.
- [ ] Etiquetar versión de entrega y registrar commit/tag final.

## 12. Decisiones de negocio pendientes

Resolver y registrar en docs/DECISIONES_PENDIENTES.md:

- [ ] PD-01: fechas comunes o independientes por habitación en una reserva.
- [ ] PD-02: anticipos, sobrepagos, propinas y política de cobro.
- [ ] PD-03: impuestos y tasas turísticas.
- [ ] PD-04: fuente y política histórica del tipo de cambio.
- [ ] PD-05: inmutabilidad de facturas emitidas.
- [ ] PD-06: capacidad de habitación y excepciones.
- [ ] PD-07: inclusión o exclusión de nóminas/salarios.
- [ ] PD-08: repetir una habitación en distintos tramos de una reserva.

También confirmar: reservas entre hoteles, pagos en moneda distinta, varias facturas por reserva, numeración de factura, instalaciones cobrables, clientes persona/empresa, historial de cambios de habitación y contactos múltiples.

## Próxima prioridad recomendada

1. Conseguir/adjuntar el ZIP original y validar el SQL en PostgreSQL real.
2. Corregir las consultas y contratos backend con el esquema ya ejecutado.
3. Crear pruebas automatizadas y validar el arranque.
4. Completar personas/clientes y reservas.
5. Avanzar servicios y facturación.
6. Integrar por PR los módulos 3 y 6 y el frontend.
7. Implementar seguridad antes de cualquier despliegue público.


## Frontend — paquete inicial recibido (2026-12-15)

- [x] Recibir y revisar la integridad del ZIP inicial del frontend.
- [x] Identificar tecnologías, pantallas incluidas y artefactos temporales que deben excluirse.
- [x] Preparar una guía de integración y ejecución con npm en `frontend/README.md`.
- [ ] Incorporar el código fuente extraído en `frontend/hotelmanager/` (el ZIP binario todavía no se ha podido adjuntar al repositorio desde esta sesión).
- [ ] Ejecutar instalación, typecheck y build en un entorno con acceso al registro npm.
- [ ] Alinear el adaptador API con `VITE_API_BASE_URL` y los endpoints reales del contrato; no usar endpoints CRUD genéricos inventados.
- [ ] Completar CRUD y validaciones de módulos pendientes; mantener explícitos los estados no implementados.
- [ ] Añadir pruebas de interfaz, accesibilidad y responsive.
- [ ] Abrir/revisar PR de integración de código fuente cuando el paquete esté versionado.


### Evidencia de instalación del paquete frontend (2026-12-15)

- [x] Comprobar versiones del entorno de revisión: Node.js 22.16.0 y npm 10.9.2.
- [x] Intentar instalación offline para detectar dependencias disponibles en caché.
- [ ] Repetir `npm install` con acceso funcional a `https://registry.npmjs.org/` (o un mirror confiable accesible).
- [ ] Ejecutar `npm run typecheck` y `npm run build` después de instalar.

Resultado del intento offline: `ENOTCACHED` para `@types/react`; no se pudo validar la compilación.


## Actualización frontend — 2026-12-15

- [x] Publicar la primera aplicación React + TypeScript + Vite en `frontend/hotelmanager/` en la rama `frontend/mock-first-delivery`.
- [x] Añadir CI de frontend para typecheck y build; el commit `2c8a617e90a5c3c1e4481b233099e589710423b1` terminó con GitHub Actions en estado `success` (run 49613719624).
- [x] Añadir cliente HTTP centralizado y tipos TypeScript para los endpoints actualmente existentes en `frontend/hotelmanager/src/api.ts` (commit `5deec08377769e8d469d5e4eea7cf62d25579ebf`).
- [ ] Conectar las vistas de hoteles, habitaciones, reservas y clientes al cliente REST con estados de carga/error/vacío y pruebas de integración.
- [ ] Sustituir los datos mock incompletos por fixtures documentados y ampliar la cobertura de pruebas frontend.
- [ ] Completar CRUD solo donde existan endpoints; documentar en UI las operaciones que todavía no ofrece la API.
- [ ] Completar módulos de huéspedes, tarifas, servicios, facturación/pagos, empleados y mantenimiento cuando sus contratos backend estén disponibles.
- [ ] Implementar autenticación/autorización antes de cualquier despliegue administrativo público.
- [ ] Ejecutar revisión responsive y accesibilidad con evidencia en navegador real.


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
