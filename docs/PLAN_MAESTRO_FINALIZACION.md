# HotelManager: plan maestro de finalización y entrega académica

> **Para agentes que ejecuten este plan:** antes de implementar, leer `AGENTS.md`, las skills aplicables de `.agents/skills/` y el contexto de continuidad. Trabajar por tareas pequeñas, con pruebas antes de cambios de comportamiento, revisión de diff y CI verde antes de integrar. No ejecutar todo el plan de una vez: cada fase se inicia cuando sus dependencias estén satisfechas.

**Objetivo:** completar HotelManager como sistema web académico funcional de administración hotelera, con base PostgreSQL, API FastAPI y frontend React, preparado para ejecutarse localmente, probarse visualmente en una PC, demostrarse y entregarse con documentación y evidencias reproducibles.

**Arquitectura:** PostgreSQL es la fuente de persistencia; FastAPI + psycopg 3 expone una API REST versionada en `/api/v1`; React + TypeScript + Vite consume exclusivamente esa API mediante un cliente HTTP común. La aplicación debe poder levantarse en un entorno local con una base de datos local, sin depender de Supabase, servicios cloud, pagos ni despliegues públicos para completar la entrega académica.

**Stack:** PostgreSQL 16 como referencia de CI; Python 3.11+; FastAPI; Pydantic; psycopg 3; pytest; React 18; TypeScript; Vite; npm; Vitest; GitHub Actions.

**Fuentes de alcance:** `README.md`, `AGENTS.md`, `docs/PLAN_TRABAJO_BACKEND.md`, `docs/TODO_GENERAL.md`, `docs/DECISIONES_PENDIENTES.md`, `docs/CONTRATO_API_FRONTEND.md`, `docs/ESTADO_IMPLEMENTACION.md`, `database/README.md`, SQL original restaurable mediante `database/restore_reference.py`, diccionario y auditoría en `database/design-reference/`. Si una regla del informe original contradice una decisión aprobada, conservar el SQL original y aplicar la decisión mediante una migración versionada.

**Estado por etapas al 2026-12-31:** Etapas 1 y 2 completadas e integradas en main. Etapa 1: PR #6, commit `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`. Etapa 2: PR #8 (módulos 1–4, frontend operativo) y PR #7 de Nelson (módulos 3 y 6), ambos integrados. CI final de Etapa 2: backend PostgreSQL 16, 152 pruebas y 117 operaciones OpenAPI; frontend typecheck, 5 pruebas Vitest y build. La siguiente etapa pendiente es Etapa 3 (Fases 8–11).

## Organización en cuatro etapas de ejecución

Las 17 fases se ejecutarán en cuatro etapas consecutivas. No se inicia la etapa siguiente hasta cumplir todos los criterios de salida de la etapa actual, integrar los cambios en `main`, obtener CI verde y actualizar la documentación de continuidad.

| Etapa | Fases incluidas | Objetivo | Estado al 2026-12-31 |
|---|---|---|
| **Etapa 1. Cimientos y reglas** | 0, 1, 2, 3 | Inventario real, decisiones de negocio, base de datos reproducible y backend endurecido. | Completada, PR #6 integrado |
| **Etapa 2. Operación hotelera y servicios** | 4, 5, 6, 7 | Completar módulos 1, 2, 3 y 4 con contratos, pruebas y frontend funcional asociado. | Completada, PR #8 integrado; PR #7 de Nelson integrado |
| **Etapa 3. Finanzas, mantenimiento, experiencia y seguridad** | 8, 9, 10, 11 | Completar facturación/pagos, módulo 6, rediseño profesional integral y seguridad multi-hotel. | Siguiente etapa |
| **Etapa 4. Validación y entrega académica** | 12, 13, 14, 15, 16 | Cinco fases finales: integración y pruebas de sistema; pruebas locales en PC; manuales; exposición; congelación y aceptación final. | Pendiente |

### Puertas de salida por etapa

- **Etapa 1:** las decisiones PD-01 a PD-08 y reglas complementarias están registradas; inventario OpenAPI coincide con routers; PostgreSQL se inicializa de forma segura al primer arranque; configuración, CORS, errores y pool tienen controles y CI; fuente SQL permanece intacta.
- **Etapa 2:** módulos 1 a 4 cumplen su Definition of Done; contribución de Nelson se integra por PR; disponibilidad/reservas y servicios tienen pruebas PostgreSQL; la interfaz cubre los flujos reales sin simulaciones.
- **Etapa 3:** módulos 5 y 6 completos; identidad visual, iconografía y sistema UI aplicados; animaciones justificadas por UX y con reduced-motion; autenticación, autorización y aislamiento por hotel probados.
- **Etapa 4:** CI completa verde; ejecución local real en PC documentada; manual técnico y de usuario listos; exposición y evidencias preparadas; versión etiquetada y checklist de aceptación completo.

La etapa actual solo puede cerrarse después de cumplir el criterio de salida de todas sus fases. Si una validación local requiere la PC del usuario, no se declarará ejecutada en CI: se documentará para la Fase 13 y no se confundirá con una prueba automatizada.

## Restricciones globales

- No crear proyecto Supabase ni exigir servicios alojados; la base de pruebas y demostración será PostgreSQL local.
- Mantener la fuente SQL original intacta; los cambios aprobados de esquema se incorporan como migraciones versionadas en `database/migrations/`.
- Conservar el prefijo `/api/v1` y el stack actual; no migrar de framework sin una razón técnica demostrada.
- No inventar rutas, campos, estados, reglas financieras o restricciones; contrastar cada recurso con SQL, diccionario, OpenAPI y decisiones aprobadas.
- Usar transacciones para escrituras que involucren varias tablas y dejar que PostgreSQL aplique las restricciones declaradas.
- Convención HTTP: 404 recurso inexistente, 409 conflicto de integridad/negocio, 422 entrada inválida; documentar excepciones por endpoint.
- Todas las consultas SQL deben parametrizar valores; los filtros opcionales deben construirse de forma segura.
- Cada módulo backend debe incluir schemas, repositorio/consultas, servicio, router, pruebas y contrato/documentación.
- El frontend no debe presentar operaciones mock como si fueran operaciones reales; el modo API debe usar respuestas del backend y declarar explícitamente cualquier sección aún demostrativa.
- No guardar credenciales, secretos, tokens ni datos personales reales en Git, logs, fixtures públicos o capturas.
- No habilitar acceso administrativo público antes de autenticación, autorización, aislamiento por hotel y revisión de seguridad.
- Las pruebas visuales, de interacción y de navegador se realizarán localmente en una PC; este plan prepara sus casos y criterios, pero no afirma que ya se hayan ejecutado.
- Cada iteración funcional actualiza `docs/TODO_GENERAL.md`, `docs/HISTORIAL_TRABAJO.md`, `docs/ESTADO_IMPLEMENTACION.md`, `docs/CONTEXTO_CONTINUACION.md` y, cuando cambie la API, `docs/CONTRATO_API_FRONTEND.md`.

## Estado de partida confirmado

- La fuente SQL de diseño se conserva empaquetada y restaurable en el repositorio. La CI de PostgreSQL 16 ha ejecutado esquema, datos de prueba, consultas y pruebas negativas.
- La auditoría del modelo registra 36 tablas, 206 atributos, 36 PK, 56 FK, 28 grupos UNIQUE, 45 CHECK, 3 EXCLUDE GiST y 39 índices explícitos. El diccionario coincide en 206/206 atributos.
- El backend inicial tiene salud, hoteles, habitaciones, monedas, clientes persona/empresa y operaciones iniciales de reservas. Se registraron 36 pruebas Python aprobadas en una ejecución anterior de CI.
- La API inicial de tarifas de habitación se fusionó en `main` mediante PR #4 después de que su CI PostgreSQL terminara en `success` (run 50831817760). Incluye GET/POST, filtros, paginación, vigencia y cinco pruebas PostgreSQL.
- La entrega inicial del frontend de Jorge fue recuperada selectivamente y fusionada en `main` mediante PR #5 (merge commit `fbe28ef71d55a3e032dca942b3d2e1db72718695`). Frontend checks run 52886154588 terminó en success: instalación npm, typecheck, 5 pruebas Vitest y build. La ejecución posterior por push a main (run 52886642071) también terminó en success. Incluye React/TypeScript/Vite, modo mock, cliente REST, vistas iniciales de hoteles/habitaciones/clientes/reservas, altas/detalles y workflow frontend.
- La rama original `frontend/mock-first-delivery` tenía historial divergente (146 commits reportados por GitHub), por lo que no se fusionará directamente. Se trasladaron los 28 archivos de frontend a una rama limpia basada en el main actualizado; los documentos antiguos de esa rama se excluyeron.
- El frontend todavía no está probado visualmente en navegador contra PostgreSQL local. El dashboard continúa usando datos de demostración incluso en modo API. Huéspedes, servicios, tarifas en UI, facturación/pagos, empleados, horarios, instalaciones y mantenimiento no son todavía módulos operativos completos.
- No hay autenticación ni autorización. El sistema no está listo para datos reales ni despliegue público.

## Enfoque de entrega y orden

El trabajo se divide en fases que producen incrementos comprobables. Las fases 1–4 preparan la base técnica; las fases 5–10 completan el dominio; las fases 11–13 integran, aseguran y prueban; las fases 14–16 preparan la instalación, exposición y cierre. Algunas tareas de frontend pueden avanzar en paralelo una vez estabilizado el contrato de cada módulo, pero no se marcará un módulo como terminado hasta que backend, UI y pruebas automáticas estén alineados.

---

## Fase 0. Cerrar la recuperación e inventariar el estado real

**Estado de ejecución:** completada. Recuperación frontend y tarifas integradas; inventario de 13 operaciones OpenAPI creado y validado por CI.

**Responsable:** líder del proyecto + IA coordinadora.

1. [x] Revisar PR #5: 28 archivos funcionales recuperados; diff y mergeabilidad revisados; Frontend checks aprobadas.
2. [x] Integrar PR #5 a `main`; cerrar PR #1 como reemplazado con comentario. La rama original se conserva.
3. [x] Confirmar PR #4 fusionado y endpoints de tarifas registrados.
4. [x] Actualizar documentación de estado, historial, continuidad y README.
5. [x] Crear `docs/API_INVENTARIO.md` con las 13 operaciones actuales y añadir un validador OpenAPI a CI.
6. [x] Registrar el estado de recursos y limitaciones en el inventario API y documentación.

**Criterio de salida:** cumplido en cuanto a recuperación, PRs, CI e inventario. Las pruebas visuales siguen correctamente pendientes para la Fase 13.

## Fase 1. Resolver requisitos y decisiones de negocio

**Estado de ejecución:** decisiones PD-01 a PD-08 y reglas complementarias aprobadas por delegación expresa del responsable y registradas en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`.

**Responsable:** líder del proyecto con confirmación del equipo.

Antes de implementar reglas sensibles, resolver y registrar en `docs/DECISIONES_PENDIENTES.md`:

- **PD-01, fechas de reserva:** confirmar si las habitaciones de una reserva comparten fechas o conservan fechas independientes por habitación.
- **PD-02, pagos:** definir anticipos, pagos parciales, sobrepagos, propinas, saldo pendiente, devolución y cancelación.
- **PD-03, impuestos:** decidir si se aplican impuestos/tasas turísticas, su base, porcentaje, redondeo y si varían por hotel/servicio/fecha.
- **PD-04, cambio de moneda:** definir moneda base, tasa registrada por operación, precisión, fecha efectiva y tratamiento histórico. La tasa aplicada a un pago histórico no debe cambiar retroactivamente.
- **PD-05, facturas emitidas:** decidir si una factura emitida es inmutable; definir anulación, nota correctiva o rectificación sin borrar historia.
- **PD-06, capacidad:** definir límite de huéspedes por habitación y excepciones permitidas, si las hay.
- **PD-07, nóminas:** confirmar que salarios/nóminas quedan fuera del alcance, dado que no forman parte del modelo actual.
- **PD-08, tramos:** confirmar si una misma habitación puede aparecer varias veces en una reserva en periodos separados.
- Confirmar además: estados y transiciones de reserva, cancelaciones, check-in/check-out, reservas entre hoteles, numeración de factura, pagos en moneda distinta, varias facturas por reserva, instalaciones cobrables y contactos múltiples.

**Entregable:** tabla de decisiones con responsable, fecha, alternativa elegida, impacto en SQL/API/UI y pruebas que deben añadirse.

**Criterio de salida:** cumplido para el alcance académico actual; no quedan decisiones PD-01 a PD-08 pendientes. Las decisiones están registradas con impacto y pruebas. Cualquier cambio futuro requiere una nueva decisión versionada.

## Fase 2. Consolidar base de datos y estrategia de cambios

**Estado de ejecución:** completada. Restauración SHA-256, esquema, seed, consultas, pruebas negativas y bootstrap de primer arranque/idempotencia aprobados en PostgreSQL 16 CI (run 52891725142). Política de migraciones y guía local documentadas.

**Responsable:** líder + perfil Database Engineer; apoyo de Nelson para sus tablas.

1. Restaurar la referencia con `python database/restore_reference.py` y verificar hashes.
2. Ejecutar el SQL, seed, consultas y pruebas negativas en PostgreSQL 16 CI; documentar el procedimiento local para ejecutarlo en una BD desechable. La validación de la PC del responsable se reserva para la Fase 13. No usar una BD de demostración para pruebas destructivas.
3. Mantener el SQL original de solo lectura. Crear una primera migración/versionado para cualquier cambio necesario, con identificador, descripción, precondiciones y rollback cuando sea seguro.
4. Crear un comando o guía reproducible para crear una base vacía, aplicar referencia, aplicar migraciones y cargar seed.
5. Separar datos de demostración de datos de producción; los seeds deben ser repetibles y no depender de IDs accidentales cuando sea posible.
6. Definir política de índices y consultas: verificar índices existentes antes de crear duplicados; usar EXPLAIN en consultas críticas.
7. Documentar backup y restauración local, incluyendo comprobación de integridad después de restaurar.

**Archivos previstos:** `database/migrations/`, `database/README.md`, `scripts/` para inicialización/validación si procede, workflow PostgreSQL y pruebas.

**Criterio de salida:** cumplido. Bootstrap de primer arranque aprobado en PostgreSQL 16 CI, restaurador verifica SHA-256, esquema y seed se cargan solo en BD recién creada, instrucciones Windows/Linux documentadas, fuente original preservada y migraciones con política reproducible. La prueba visual local de PC se realiza en Fase 13.

## Fase 3. Endurecer infraestructura backend

**Estado de ejecución:** completada. Configuración validada, CORS explícito, errores HTTP/422/500 normalizados, logs JSON sanitizados, pool con cierre probado, bootstrap integrado y paginación acotada en los listados iniciales. CI PostgreSQL run 52891725142 aprobada con 57 pruebas Python.

**Responsable:** líder + Backend Engineer + Security Engineer.

1. Revisar `backend/app/core/config.py`, `backend/app/db.py`, `backend/app/main.py` y `backend/app/api/v1/router.py`.
2. Separar configuración de desarrollo, pruebas y entrega local; validar variables obligatorias al arrancar y evitar valores secretos por defecto.
3. Configurar CORS con orígenes explícitos para desarrollo local; evitar comodines junto a credenciales.
4. Unificar el formato de errores 4xx/422/500 y registrar excepciones inesperadas sin filtrar SQL, credenciales ni datos personales.
5. Añadir logging estructurado y niveles configurables; excluir documentos de identidad, emails, teléfonos, tokens y datos financieros sensibles.
6. Revisar ciclo de vida del pool psycopg: apertura, cierre, fallo de conexión, límites y recuperación.
7. Homogeneizar paginación, filtros, ordenación determinista y límites máximos en todos los listados existentes.
8. Añadir pruebas unitarias de configuración, errores, CORS permitido/denegado y cierre del pool (incluido fallo al abrir).
9. Mantener OpenAPI como contrato verificable, no como documentación manual desconectada del código.

**Criterio de salida:** cumplido. Arranque y apagado previsibles; errores uniformes; configuración local documentada; suite backend verde en CI (57 pruebas).

## Fase 4. Completar módulo 1: hoteles, monedas, habitaciones y tarifas

**Estado al cierre de Etapa 2: COMPLETADA.** CRUD de hoteles, tipos/habitaciones, monedas por hotel, tarifas y disponibilidad; frontend conectado. CI PostgreSQL cubre validaciones, relaciones, unicidad y conflictos de vigencia.

**Responsable:** líder del proyecto.

**Estado existente:** listados/detalles iniciales de hoteles, habitaciones y monedas; GET/POST inicial de tarifas de habitación integrado por PR #4.

1. Revisar los endpoints actuales y cotejar consultas/campos con el SQL.
2. Completar catálogo de categorías/tipos de habitación y operaciones de administración que el diseño y la interfaz necesiten.
3. Añadir operaciones de creación/edición/desactivación de hoteles solo si las tablas y reglas del diseño las soportan; no borrar hoteles con referencias históricas.
4. Completar inventario de habitaciones: alta, edición, cambio de estado y consulta por hotel/tipo/piso/estado.
5. Completar monedas por hotel, moneda principal y reglas de habilitación sin violar índices únicos parciales.
6. Ampliar tarifas: consulta por fecha/tipo/moneda, alta, corrección controlada, historial y vigencia. La actualización no puede eludir `ex_tah_sin_solape`.
7. Añadir schemas Pydantic, capa de servicio/repositorio y errores consistentes.
8. Añadir pruebas para hotel inexistente, colección vacía, IDs cruzados, moneda no habilitada, importes inválidos, fechas límite inclusivas, solapamientos y paginación.
9. Actualizar contrato API y preparar recursos que consumirá la pantalla de tarifas.

**Criterio de salida:** CUMPLIDO. CRUD y consultas de hotel/tipos/habitaciones/monedas/tarifas, disponibilidad, errores 404/409/422 y pruebas PostgreSQL; frontend permite altas/edición y gestión de monedas/tarifas.

## Fase 5. Completar módulo 2: personas, clientes, huéspedes y reservas

**Estado al cierre de Etapa 2: COMPLETADA.** Directorio de personas reutilizable como cliente, reservas multi-habitación con fechas independientes, huéspedes/asignaciones, disponibilidad, capacidad y transiciones confirmación/cancelación/check-in/check-out. UI conectada y pruebas PostgreSQL.

**Responsable:** líder del proyecto.

**Estado existente:** alta/listado/búsqueda/detalle inicial de clientes persona/empresa; GET/POST preliminar de reservas con pruebas de solapamiento y concurrencia.

1. Separar claramente cliente comercial, persona física y huésped; evitar duplicar una persona cuando el modelo permita reutilizarla.
2. Revisar si se necesita un directorio independiente de huéspedes o si la consulta debe construirse a partir de personas vinculadas a reservas.
3. Completar consulta/alta de personas y relaciones cliente-persona/empresa conforme a las restricciones del SQL.
4. Completar disponibilidad de habitaciones por rango de fechas, estado y hotel; no confiar solo en el estado estático de habitación.
5. Resolver PD-01, PD-06 y PD-08 antes de cambiar payloads o restricciones.
6. Implementar el ciclo de vida de reserva: borrador/pendiente, confirmación, cancelación, check-in, estancia y check-out, usando solo estados aprobados.
7. Implementar modificación de reserva, cambios de habitación, asignaciones de huéspedes y cancelación con transacciones y trazabilidad.
8. Verificar que las operaciones concurrentes no puedan confirmar dos reservas incompatibles; conservar y ampliar pruebas de concurrencia PostgreSQL.
9. Definir códigos de reserva únicos y evitar que una repetición de petición cree duplicados cuando la operación pueda reintentarse.
10. Completar filtros, paginación, detalle y búsqueda por código/cliente/hotel/estado/fecha.
11. Añadir pruebas de fechas invertidas, límites de entrada/salida, habitación de otro hotel, capacidad, huésped titular, habitación repetida por tramos, cancelación y rollback.
12. Actualizar el frontend: selector de hotel, disponibilidad real, reserva con una o varias habitaciones según decisiones, huéspedes, detalle, edición/cancelación y estados.

**Criterio de salida:** CUMPLIDO. Recorrido de reserva con una o varias habitaciones y fechas independientes, huésped titular, asignaciones, disponibilidad, capacidad, confirmación, cancelación, check-in y check-out; pruebas PostgreSQL y UI conectada. La validación visual manual queda en Fase 13.

## Fase 6. Completar módulo 3: empleados y organización

**Estado al cierre de Etapa 2: COMPLETADA.** La entrega de Nelson se integró mediante PR #7; los routers están incluidos en `/api/v1`, el inventario OpenAPI los verifica y la pantalla de empleados/organización consume los endpoints.

**Responsable asignado:** Nelson. **Integración:** líder del proyecto.

Tablas: `departamento`, `cargo`, `empleado`, `horario_empleado`.

1. Revisar el SQL, diccionario, FK compuestas, restricciones y campos obligatorios.
2. Implementar departamentos y cargos con consultas, alta, actualización y desactivación donde proceda.
3. Implementar empleados vinculados al hotel, departamento y cargo válidos.
4. Implementar horarios con validación de intervalos, días, fechas y solapamientos si el diseño lo exige.
5. Definir schemas, servicios/repositorios, routers separados y filtros/paginación.
6. Añadir pruebas PostgreSQL de relaciones inválidas, pertenencia a hotel, duplicados, límites y conflictos de horario.
7. Publicar contrato OpenAPI y guía de ejecución; abrir PR propio.
8. El líder revisa SQL, límites de responsabilidad, pruebas, CI, seguridad y diff; integra solo después de aprobación.

**Criterio de salida:** CUMPLIDO. Departamentos, cargos, empleados y horarios utilizables por API, pruebas PostgreSQL y PR #7 integrado en main; frontend operativo inicial.

## Fase 7. Completar módulo 4: servicios y tarifas de servicios

**Estado al cierre de Etapa 2: COMPLETADA.** Catálogo, oferta por hotel, tarifas con vigencia, solicitudes con snapshot de precio/unidad y transiciones; UI API conectada y pruebas PostgreSQL.

**Responsable:** líder del proyecto.

Tablas: `categoria_servicio`, `servicio`, `hotel_servicio`, `tarifa_servicio`, `solicitud_servicio`.

1. Implementar catálogo de categorías y servicios.
2. Gestionar qué servicios ofrece cada hotel, su disponibilidad y sus características.
3. Implementar tarifas por hotel/servicio/moneda y fechas de vigencia, respetando `ex_tas_sin_solape`.
4. Implementar solicitudes de servicio vinculadas a reserva y huésped según las FK del diseño.
5. Definir estados de solicitud, responsable, programación, cumplimiento, cancelación y cobro; no duplicar el estado de la factura.
6. Resolver si servicios se facturan por unidad, cantidad, tiempo o tarifa fija según el diseño confirmado.
7. Añadir pruebas de hotel/servicio incompatibles, huésped ajeno a reserva, tarifa fuera de vigencia, solapamiento, cancelación y transacciones.
8. Añadir pantallas de catálogo, disponibilidad, tarifas y solicitudes; manejar estados de carga/error/vacío y permisos.
9. Documentar endpoints y ejemplos reales de OpenAPI.

**Criterio de salida:** CUMPLIDO. Catálogo de servicios, oferta por hotel, tarifa vigente, solicitud con snapshot de precio/unidad y transiciones completar/cancelar; pruebas PostgreSQL y UI conectada. La emisión/cobro pertenece a Fase 8.

## Fase 8. Completar módulo 5: facturación y pagos

**Responsable:** líder del proyecto. **Bloqueo:** decisiones PD-02, PD-03, PD-04 y PD-05 resueltas.

Tablas: `metodo_pago`, `factura`, `detalle_factura`, `pago`.

1. Revisar estructura, claves, vistas y reglas financieras existentes en SQL.
2. Implementar métodos de pago configurables sin almacenar números de tarjetas ni credenciales financieras.
3. Diseñar emisión de factura a partir de reserva, estancia y servicios; validar que los conceptos facturados existan y no se dupliquen.
4. Definir numeración de factura y unicidad por hotel/periodo conforme a los requisitos académicos y al esquema.
5. Implementar detalle con descripción, cantidad, precio, moneda y totales calculados en servidor. No aceptar totales enviados por frontend como fuente de verdad.
6. Aplicar reglas de impuestos/tasas, redondeo y tipo de cambio aprobadas; conservar la tasa aplicada al pago histórico.
7. Implementar pagos parciales, anticipos, pagos completos, saldo pendiente, sobrepagos o devoluciones solo según las decisiones aprobadas.
8. Implementar anulación/corrección de facturas sin borrar el rastro histórico.
9. Añadir transacciones, bloqueo/consistencia ante pagos concurrentes y auditoría de operaciones financieras.
10. Añadir pruebas de límites monetarios, decimales, redondeo, moneda distinta, saldo, duplicidad, pago concurrente, factura emitida inmutable y rollback.
11. Implementar UI para vista previa, emisión, detalle, registro de pago, historial y estado de saldo. La UI debe explicar errores y no inventar confirmaciones.
12. Crear datos de demostración con facturas y pagos consistentes, sin datos personales reales.

**Criterio de salida:** flujo de factura y pago consistente, verificable y trazable, sin saldos negativos o duplicados no permitidos por las reglas acordadas.

## Fase 9. Completar módulo 6: instalaciones, equipamiento y mantenimiento

**Nota de avance anticipado:** el backend de este módulo ya fue entregado por Nelson e integrado mediante PR #7, con routers, schemas, servicios/repositorios y pruebas PostgreSQL. La Fase 9 no se cierra todavía: en Etapa 3 se completarán revisión integral, seguridad y pantallas de mantenimiento.

**Responsable asignado:** Nelson. **Integración:** líder del proyecto.

Tablas: `tipo_instalacion`, `instalacion`, `tipo_equipamiento`, `equipamiento`, `incidencia`, `intervencion_mantenimiento`, `intervencion_empleado`.

1. Revisar relaciones y reglas de ubicación del equipamiento.
2. Implementar tipos de instalación e instalaciones por hotel.
3. Implementar tipos de equipamiento y equipos ubicados en habitación o instalación, respetando exclusividad de ubicación.
4. Implementar incidencias con descripción, prioridad, estado, fecha, ubicación y responsable según el modelo.
5. Implementar intervenciones de mantenimiento, programación, ejecución, cierre y asignación de empleados.
6. Validar que empleado, habitación, instalación y equipo pertenezcan al mismo hotel cuando corresponda.
7. Añadir pruebas de ubicación doble, relaciones cruzadas, equipo inexistente, intervención cerrada, asignación duplicada y rollback.
8. Implementar pantallas de instalaciones/equipos/incidencias/intervenciones con filtros y estados.
9. Abrir PR y someterlo a revisión técnica/CI antes de integrar.

**Criterio de salida:** se puede registrar una incidencia, asignar una intervención a empleados y equipos/ubicaciones válidos, y cerrar el mantenimiento con historial.

## Fase 10. Completar frontend y experiencia de usuario

**Avance anticipado en Etapa 2:** se conectaron pantallas operativas para hoteles, habitaciones, tarifas, reservas, personas/huéspedes, servicios y empleados; el cliente TypeScript incluye contratos de los módulos 1–4. Dashboard continúa como demostración y facturación/mantenimiento aún no tienen pantallas operativas. La fase permanece abierta para el rediseño integral, consistencia visual, accesibilidad, responsive y animaciones justificadas.

**Responsable:** líder del proyecto, asumiendo la continuación del trabajo frontend recuperado.

1. Estabilizar estructura, estilos y navegación del frontend recuperado. Mantener React + TypeScript + Vite y el cliente HTTP común.
2. Corregir el dashboard para que en modo API consuma datos reales o muestre un estado honesto de módulo no disponible; ocultar botones que muten datos mock en modo API.
3. Mantener modo mock aislado para demostraciones sin backend, pero etiquetar los datos y evitar que parezcan datos reales.
4. Construir navegación coherente por módulos: Dashboard, hoteles, habitaciones/tarifas, reservas, clientes/huéspedes, servicios, facturación/pagos, empleados/horarios e instalaciones/mantenimiento.
5. Implementar CRUD únicamente donde exista contrato API; para operaciones aún no disponibles, mostrar claramente el estado pendiente sin simular guardados.
6. Crear componentes compartidos para tablas, formularios, modales, confirmaciones, alertas, paginación, filtros, estados vacíos y errores.
7. Normalizar fechas, zonas horarias, monedas, decimales y formatos numéricos según backend y configuración.
8. Añadir validación cliente para usabilidad, manteniendo al backend como autoridad final.
9. Asegurar navegación por teclado, etiquetas, foco de diálogos, contraste, mensajes de error y tamaños táctiles.
10. Añadir pruebas Vitest de cliente API y componentes críticos; probar serialización, errores HTTP, fallos de red, filtros y payloads.
11. Añadir una prueba de contrato frontend que compruebe tipos/paths clave contra OpenAPI cuando sea viable.
12. Mantener configuración `.env.example` sin secretos y README actualizado.

**Criterio de salida:** cada pantalla operativa corresponde a un endpoint existente y cada acción informa su resultado real; no quedan controles demo engañosos en modo API.

## Fase 11. Autenticación, autorización y aislamiento por hotel

**Responsable:** líder + Security Engineer. **Bloqueante para uso con información real.**

1. Definir roles mínimos (por ejemplo administrador de cadena, administrador de hotel, recepción, finanzas, mantenimiento) y permisos concretos con el equipo.
2. Definir si los usuarios pertenecen a uno o varios hoteles y cómo se representa el alcance.
3. Elegir un mecanismo de autenticación compatible con el stack local y documentar almacenamiento/rotación de secretos. No introducir proveedor cloud obligatorio.
4. Implementar contraseñas con hash robusto, sesiones/tokens con expiración y cierre de sesión; nunca guardar contraseñas en claro.
5. Implementar dependencias FastAPI para usuario autenticado, rol y hotel permitido.
6. Aplicar autorización en backend para cada operación, no solo ocultar botones en frontend.
7. Aislar datos por hotel en consultas y escrituras; impedir IDOR y acceso cruzado entre hoteles.
8. Proteger operaciones financieras, administrativas y destructivas con permisos explícitos.
9. Añadir límites razonables de intentos, manejo de sesión, CORS estricto y protección de secretos.
10. Añadir pruebas de acceso anónimo, rol insuficiente, usuario de otro hotel, cambio de hotel, token expirado y escalada de privilegios.
11. Crear usuario administrador de demostración mediante un proceso local seguro, con contraseña temporal cambiable y sin credenciales fijas publicadas.

**Criterio de salida:** ningún endpoint administrativo permite acceso anónimo; cada operación se verifica por rol y hotel; las pruebas negativas demuestran aislamiento.

## Fase 12. Integración automatizada y pruebas de sistema

**Responsable:** QA Engineer + líder.

1. Mantener workflow de frontend (npm install, typecheck, Vitest, build).
2. Mantener workflow backend con PostgreSQL 16, restauración, esquema, seed, consultas, restricciones y pytest.
3. Crear pruebas de integración para cada endpoint y sus transacciones.
4. Crear pruebas de sistema que recorran los casos de uso completos:
   - crear/consultar hotel, habitación, moneda y tarifa;
   - registrar cliente/persona;
   - consultar disponibilidad y crear reserva;
   - confirmar, registrar llegada, estancia y salida;
   - solicitar y completar un servicio;
   - emitir factura y registrar uno o varios pagos;
   - registrar incidencia y cerrar mantenimiento;
   - verificar roles y aislamiento entre hoteles.
5. Añadir casos negativos: FK inválida, duplicado, fecha incorrecta, tarifa solapada, habitación no disponible, capacidad excedida, importe inválido, saldo incompatible, usuario sin permiso y hotel ajeno.
6. Mantener prueba de concurrencia real para disponibilidad de habitaciones y operaciones financieras sensibles.
7. Ejecutar suite completa en CI y registrar resultados; no sustituir pruebas reales por mocks cuando se necesita verificar PostgreSQL.
8. Corregir fallos hasta conseguir ejecuciones reproducibles y sin flakes.

**Criterio de salida:** workflows verdes y evidencia de pruebas por módulo y por flujo de extremo a extremo.

## Fase 13. Preparar las pruebas visuales y funcionales locales en PC

**Responsable:** usuario/líder durante la sesión local. La IA prepara checklist, datos y guía, pero no declara estas pruebas ejecutadas.

**Preparación técnica:**
1. Instalar PostgreSQL local (o usar contenedor Docker local si la PC lo permite); no crear proyecto Supabase.
2. Restaurar esquema, aplicar migraciones y cargar seed de demostración.
3. Configurar `backend/.env` con conexión local y arrancar FastAPI.
4. Configurar `frontend/hotelmanager/.env.local` con `VITE_DATA_MODE=api` y `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`.
5. Ejecutar frontend con npm y abrirlo en navegador.
6. Verificar el indicador de salud y revisar OpenAPI en `/docs`.

**Matriz visual/manual:**
- Dashboard: datos reales, métricas, gráficos, ausencia de acciones mock en modo API.
- Hoteles: lista, detalle, monedas, formularios y validación.
- Habitaciones/tarifas: filtros, disponibilidad, vigencias, límites y conflictos.
- Clientes/huéspedes: persona, empresa, búsqueda, detalle y reutilización de personas.
- Reservas: creación, disponibilidad, detalle, modificación, cancelación, check-in y check-out.
- Servicios: catálogo, tarifas, solicitud, estado, cancelación y relación con reserva.
- Facturación/pagos: vista previa, emisión, pagos parciales, saldo, historial y errores.
- Empleados: departamentos, cargos, empleados y horarios.
- Mantenimiento: instalaciones, equipos, incidencias, intervenciones y asignaciones.
- Seguridad: login, cierre de sesión, permisos y aislamiento entre hoteles.
- Estados generales: carga, vacío, error, reintento, éxito, confirmación y mensajes accesibles.

**Resoluciones a revisar:** monitor 1366×768 y 1920×1080; ventana tablet aproximada 768 px; móvil 360–390 px. Comprobar que tablas tengan desplazamiento horizontal controlado, formularios no se corten, modales sean utilizables, navegación móvil abra/cierre y no existan desbordamientos.

**Pruebas funcionales manuales:** ejecutar los recorridos principales con datos de prueba; repetir cada operación después de refrescar; comprobar persistencia real en PostgreSQL; comprobar que los errores no dejan escrituras parciales; verificar que los cambios de una cuenta no aparezcan en otra sin permiso.

**Evidencias:** capturas de pantallas representativas, checklist con resultado, fecha y observaciones; registrar errores con pasos de reproducción y corregirlos antes de cerrar.

**Criterio de salida:** checklist manual completado en una PC real, capturas organizadas y defectos críticos/correctos documentados. Esta fase queda pendiente hasta que el usuario realice la sesión local.

## Fase 14. Documentación técnica y manuales

**Responsable:** Documentation Engineer + líder.

1. Actualizar README raíz con requisitos, arquitectura, estado, comandos y límites.
2. Crear manual de instalación local desde cero para Windows y, si es necesario, Linux.
3. Crear manual de configuración: PostgreSQL, variables backend, variables frontend, puertos y solución de errores comunes.
4. Crear manual de usuario por rol y módulo, con pasos, reglas y capturas tomadas de la versión final.
5. Documentar modelo de datos: ERD, diccionario, PK/FK/UNIQUE/CHECK/EXCLUDE, índices, funciones, triggers y migraciones.
6. Documentar API por módulo, ejemplos request/response, errores, filtros y paginación.
7. Documentar seguridad, roles, permisos, aislamiento, secretos y backup/restauración.
8. Mantener decisiones de negocio y limitaciones visibles; no describir placeholders como funciones terminadas.
9. Añadir guía de diagnóstico: backend no arranca, PostgreSQL no conecta, frontend no encuentra API, CORS, migración fallida y datos demo.
10. Añadir informe de pruebas con enlace a ejecuciones CI y registro de pruebas manuales reales.

**Criterio de salida:** otra persona puede instalar, ejecutar, probar y usar el sistema siguiendo los documentos sin depender de explicaciones verbales del desarrollador.

## Fase 15. Preparar exposición y paquete académico

**Responsable:** líder y equipo.

1. Preparar resumen del problema que resuelve HotelManager, objetivos y alcance.
2. Explicar arquitectura de tres capas: frontend, API y PostgreSQL.
3. Explicar modelo de datos y relaciones relevantes; mostrar por qué las restricciones y transacciones protegen consistencia.
4. Explicar módulos, responsabilidades del equipo y aportes verificables.
5. Preparar recorrido de demostración con datos de prueba y un flujo completo desde cliente/reserva hasta factura/pago, además de mantenimiento.
6. Preparar demostración de un caso negativo importante: reserva solapada, permiso insuficiente o conflicto de integridad.
7. Preparar capturas/diagramas y guion de exposición; asignar secciones a los integrantes según disponibilidad.
8. Preparar paquete de entrega con código fuente, documentación, scripts, migraciones, datos de demostración y evidencias de pruebas.
9. No incluir secretos, credenciales reales, archivos locales privados ni datos personales reales.
10. Verificar que el guion coincide con el producto final y con lo que realmente funciona.

**Criterio de salida:** exposición ensayable y paquete académico íntegro, reproducible y coherente con el repositorio.

## Fase 16. Congelar versión y aceptación final

**Responsable:** líder del proyecto.

1. Revisar TODO y cerrar solo tareas demostradas.
2. Revisar todas las decisiones pendientes; ninguna puede afectar a un flujo presentado como terminado.
3. Ejecutar desde cero la guía de instalación en una base local limpia.
4. Ejecutar workflows completos de backend y frontend.
5. Ejecutar pruebas manuales locales y confirmar evidencias.
6. Revisar seguridad, secretos, logs, permisos, aislamiento y datos de demostración.
7. Revisar documentación, enlaces, diagramas y manuales.
8. Revisar diff final, dependencias y archivos innecesarios.
9. Crear tag de versión académica, por ejemplo `v1.0.0-academic`, solo después de cumplir los criterios.
10. Registrar SHA del commit, tag, fecha, resultados de CI y limitaciones conocidas en `docs/ESTADO_IMPLEMENTACION.md`.

**Criterio de salida final:** instalación reproducible, backend y frontend arrancan localmente, PostgreSQL conserva los datos, módulos incluidos funcionan de extremo a extremo, CI está verde, pruebas manuales están documentadas, seguridad mínima está aplicada y el paquete de exposición/entrega está completo.

---

## Distribución de responsabilidades

| Área | Responsable principal | Revisión/integración |
|---|---|---|
| Base de datos, infraestructura, módulos 1 y 2 | Líder del proyecto | QA + Database Engineer |
| Módulo 3: empleados y organización | Nelson | Líder + QA |
| Módulo 4: servicios y tarifas | Líder del proyecto | QA |
| Módulo 5: facturación y pagos | Líder del proyecto | QA + Security |
| Módulo 6: instalaciones y mantenimiento | Nelson | Líder + QA |
| Frontend completo | Líder del proyecto, partiendo de la entrega recuperada de Jorge | Frontend Engineer + UI/UX + QA |
| Seguridad, integración y documentación | Líder del proyecto | Security + Documentation + QA |
| Pruebas visuales/manuales en PC | Usuario/equipo | Checklist y soporte de IA |

Cada colaborador trabaja en rama propia y abre PR. No editar los archivos centrales compartidos sin coordinar. Cada PR debe incluir propósito, alcance, endpoints, migraciones, pruebas, resultados, limitaciones y documentación actualizada.

## Puertas de calidad obligatorias

1. **Antes de implementar:** revisar fuentes, decisión de negocio y contrato.
2. **Antes de integrar:** diff revisado, CI verde, pruebas del módulo y sin archivos ajenos.
3. **Antes de conectar UI:** OpenAPI y backend probados; la UI no inventa rutas.
4. **Antes de probar localmente:** instrucciones y seed reproducibles.
5. **Antes de exponer:** flujo completo y seguridad básica demostrados.
6. **Antes de entregar:** instalación limpia, CI verde, manuales y evidencias.

## Cinco riesgos que deben recibir pruebas específicas

- **Concurrencia y fechas límite:** dos reservas simultáneas para la misma habitación y reservas que empiezan/terminan justo en los límites de una estancia.
- **Relaciones cruzadas entre hoteles:** cliente, habitación, moneda, servicio, empleado, equipo o instalación con un ID válido pero perteneciente a un hotel no autorizado.
- **Dinero y precisión:** importes con más decimales, redondeo, cambio de moneda, pagos parciales, sobrepagos y saldo exactamente cero.
- **Operaciones repetidas:** doble clic/reintento de alta de reserva, emisión de factura, pago o solicitud de servicio que podría duplicar registros.
- **Datos históricos y cancelaciones:** cancelar o corregir una operación ya relacionada con factura, pago, huésped o mantenimiento sin borrar información que deba conservarse.

## Definition of Done por módulo

Un módulo solo se considera terminado cuando:
- el alcance coincide con el diseño SQL y las decisiones aprobadas;
- schemas, servicios/repositorios y endpoints están implementados;
- errores, permisos y transacciones están definidos;
- existen pruebas unitarias y PostgreSQL de casos positivos y negativos;
- OpenAPI y contrato frontend están actualizados;
- la pantalla usa API real y tiene estados de carga/error/vacío;
- CI pasa y el PR está integrado;
- el manual y TODO reflejan el estado real;
- las pruebas visuales/manuales locales se marcan por separado, solo cuando se ejecuten.

## Próximo orden de ejecución recomendado

1. [x] Cerrar Etapa 1: PR #6 integrado en main.
2. [x] Cerrar Etapa 2: PR #8 integrado en main; PR #7 de Nelson integrado; CI backend (152 pruebas y 117 operaciones OpenAPI) y frontend (typecheck, 5 Vitest, build) en success.
3. Iniciar Etapa 3 por Fase 8: facturación y pagos, aplicando PD-02 a PD-05 ya aprobadas.
4. Continuar Fase 9: completar pantallas y validación integral del backend de mantenimiento entregado anticipadamente.
5. Completar Fase 10: dashboard API real, UI de facturación/mantenimiento, sistema visual profesional, responsive, accesibilidad y animaciones justificadas.
6. Completar Fase 11: autenticación, roles, permisos y aislamiento multi-hotel; no exponer el sistema públicamente antes de ello.
7. Mantener pruebas visuales locales en la PC para la Fase 13; no simular su ejecución en CI.
Este plan es una hoja de ruta viva: al cambiar una decisión o descubrir una restricción real, se actualiza aquí y en los documentos de estado antes de continuar con código.
