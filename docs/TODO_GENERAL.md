# TODO general del proyecto HotelManager

> **Estado vigente 2026-12-31:** Etapas 1 y 2 completadas e integradas en main. PR #7 de Nelson y PR #8 de Etapa 2 están fusionados. CI final de Etapa 2: 152 pruebas PostgreSQL, 117 operaciones OpenAPI, frontend typecheck, 5 Vitest y build. Próxima etapa: Etapa 3 (Fases 8–11).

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
- [x] Comparar individualmente PK, FK, UNIQUE y CHECK contra el diccionario; inventariar EXCLUDE e índices. Resultado: 36 PK, 56 FK (64 mapeos compuestos), 28 UNIQUE y 45 CHECK sin discrepancias; 3 EXCLUDE y 39 índices inventariados. Ver `database/design-reference/AUDITORIA_RESTRICCIONES.md`.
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
- [x] Añadir CRUD de tipos de habitación y catálogos de referencia para formularios.
- [x] Añadir lectura y alta inicial de tarifas por hotel/tipo/moneda/fecha (cinco pruebas PostgreSQL en CI aprobadas en PR #3; repetir CI en rama sincronizada).
- [x] Aplicar la vigencia inclusiva y la exclusión de solapamientos ya definida por el SQL original; confirmar reglas adicionales solo si el equipo lo requiere.
- [x] Añadir filtros, paginación y ordenación documentados para tarifas de habitaciones.
- [x] Completar alta/edición de hoteles, habitaciones, monedas por hotel y tarifas; gestionar moneda principal.
- [x] Añadir disponibilidad por fecha y capacidad; bloquear habitaciones fuera de servicio.
- [x] Añadir pruebas de relaciones, capacidad, monedas principales, tarifas solapadas y catálogos de referencia.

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
- [x] Validar capacidad máxima de habitación según decisión PD-06 al crear/asignar huéspedes y en check-in.
- [x] Verificar conflictos de disponibilidad concurrentes en PostgreSQL real con dos conexiones simultáneas.
- [x] Aclarar estados y ciclo de vida de una reserva según las decisiones aprobadas.
- [x] Implementar modificación/cancelación de reservas, confirmación, check-in, check-out y NO_SHOW.
- [x] Resolver y aplicar PD-01 y PD-08: fechas independientes por habitación y sin repetir habitación dentro de una reserva.
- [x] Añadir pruebas de integración de creación, detalle, solapamiento y rollback.
- [x] Añadir prueba concurrente real con dos conexiones intentando reservar la misma habitación; solo una transacción puede confirmarse.
- [x] Revisar códigos HTTP y mensajes de error en los flujos probados; ampliar casos de error por módulo.
- [x] Añadir directorio de personas reutilizable por clientes y huéspedes; vincular persona existente como cliente.
- [x] Añadir gestión de habitaciones/huéspedes y asignaciones en reserva, con límites y transacciones.
- [x] Actualizar `docs/CONTRATO_API_FRONTEND.md` para los módulos 1–4 y validar OpenAPI.

## 5. Backend módulo 3: empleados y organización (compañero backend)

- [x] Implementar departamentos.
- [x] Implementar cargos.
- [x] Implementar empleados.
- [x] Implementar horarios de empleados.
- [x] Validar pertenencia del empleado a hotel y relación cargo/departamento.
- [x] Añadir filtros, paginación y validaciones.
- [x] Añadir schemas, servicios/repositorios y pruebas.
- [x] Documentar endpoints y payloads en `backend/app/modules/employees/README.md`.
- [x] Abrir PR #7 desde el fork de Nelson.
- [x] Revisar e integrar PR #7 en main (merge commit `5f9408945ae5ae6d199e4600bfc23bf292b956d3`); routers incluidos en la API central y OpenAPI actualizado.
- [x] Conectar pantalla inicial de departamentos, cargos, empleados y horarios.

## 6. Backend módulo 4: servicios y tarifas (responsable principal)

- [x] Revisar tablas categoria_servicio, servicio, hotel_servicio, tarifa_servicio, solicitud_servicio.
- [x] Implementar catálogo de categorías y servicios.
- [x] Implementar oferta de servicios por hotel.
- [x] Implementar tarifas y vigencias con control de solapamiento.
- [x] Implementar solicitudes ligadas a reserva, habitación opcional y empleado opcional; capturar snapshot de precio/unidad.
- [x] Definir estados, cancelación y cumplimiento de solicitudes; cobro queda para facturación (Fase 8).
- [x] Añadir pruebas PostgreSQL, documentación API y pantalla de servicios.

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

- [x] Implementar tipos e instalaciones por hotel.
- [x] Implementar tipos de equipamiento.
- [x] Implementar equipamiento ubicado en habitación o instalación.
- [x] Implementar incidencias.
- [x] Implementar intervenciones de mantenimiento.
- [x] Implementar asignación de empleados a intervenciones.
- [x] Validar exclusividad de ubicación y elemento afectado.
- [x] Añadir schemas, servicios/repositorios y pruebas.
- [x] Documentar endpoints y payloads en `backend/app/modules/maintenance/README.md`.
- [x] Abrir PR #7 desde el fork de Nelson.
- [x] Revisar e integrar PR #7 en main (merge commit `5f9408945ae5ae6d199e4600bfc23bf292b956d3`).

## 9. Frontend (compañero frontend)

- [ ] Confirmar framework, estructura y comandos del frontend.
- [ ] Configurar VITE_API_BASE_URL por entorno.
- [ ] Crear cliente HTTP común y manejo central de errores.
- [x] Implementar navegación y layout general.
- [x] Implementar selección de hotel/contexto de hotel en las pantallas operativas.
- [x] Implementar vistas API de hoteles, habitaciones, monedas y tarifas.
- [x] Implementar gestión inicial de clientes/personas y directorio de huéspedes.
- [x] Implementar flujo de reservas multi-habitación, disponibilidad, asignaciones y estados.
- [x] Implementar catálogo, tarifas y solicitudes de servicios.
- [ ] Implementar facturación y pagos (Fase 8).
- [x] Implementar vista inicial de empleados y horarios.
- [ ] Implementar instalaciones, equipos e incidencias (Fase 9).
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

- [x] Integrar módulo 3 y backend del módulo 6 mediante PR #7.
- [x] Integrar frontend API de módulos 1–4 con backend validado.
- [x] Ejecutar suite de Etapa 2 con PostgreSQL 16: 152 pruebas aprobadas y 117 operaciones OpenAPI.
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

- [x] PD-01: fechas independientes por habitación en una reserva.
- [x] PD-02: pagos parciales permitidos; no anticipos ni sobrepagos.
- [x] PD-03: impuestos y tasas fuera de alcance de esta versión.
- [x] PD-04: tipo de cambio manual y explícito según decisión aprobada.
- [x] PD-05: factura emitida inmutable, con anulación/rectificación.
- [x] PD-06: capacidad máxima de habitación no puede excederse.
- [x] PD-07: nóminas/salarios fuera de alcance.
- [x] PD-08: una misma habitación no se repite en una reserva.

También confirmar: reservas entre hoteles, pagos en moneda distinta, varias facturas por reserva, numeración de factura, instalaciones cobrables, clientes persona/empresa, historial de cambios de habitación y contactos múltiples.

## Próxima prioridad recomendada

1. Iniciar Etapa 3 por Fase 8: completar facturación y pagos según PD-02 a PD-05.
2. Continuar Fase 9: completar UI operativa de mantenimiento (el backend de Nelson ya está integrado).
3. Completar Fase 10: dashboard API real, diseño visual integral, responsive, accesibilidad y animaciones justificadas.
4. Ejecutar Fase 11: autenticación, autorización, roles y aislamiento multi-hotel.
5. Mantener pruebas visuales locales en PC para Fase 13; no afirmar que se realizaron por CI.


## Actualización de recuperación frontend y plan de cierre (2026-12-31)

- [x] Inspeccionar PR #1 y confirmar que la rama original tenía 146 commits divergentes, pero 32 archivos de cambio.
- [x] Recuperar selectivamente los 28 archivos funcionales/configuración/documentación propia del frontend en `integration/frontend-recovery`, sin sobrescribir los documentos actuales de main.
- [x] Fusionar PR #4: API inicial de tarifas de habitaciones; CI PostgreSQL run 50831817760 terminó en success.
- [x] Revisar PR #5, aprobar CI Frontend checks (run 52886154588: success) e integrar el frontend recuperado en main (merge commit fbe28ef71d55a3e032dca942b3d2e1db72718695).
- [ ] Corregir el dashboard para que no muestre ni permita mutar datos mock en modo API.
- [ ] Completar los módulos 1 y 2 y conectar sus flujos completos.
- [ ] Completar módulos 3 y 6 con Nelson mediante PR.
- [ ] Completar módulos 4 y 5 tras resolver las decisiones de negocio aplicables.
- [ ] Implementar autenticación, autorización y aislamiento por hotel.
- [ ] Completar integración automatizada, manuales y paquete académico.
- [ ] Ejecutar las pruebas visuales y funcionales locales en PC; no se consideran realizadas por CI.

La hoja de ruta detallada está en `docs/PLAN_MAESTRO_FINALIZACION.md`. Las fases 4–7 ya están cerradas e integradas en main. Dashboard API real, facturación, pantallas de mantenimiento, seguridad y pruebas visuales locales siguen pendientes.


## Etapa 1 — Cimientos y reglas (Fases 0–3)

### Fase 0 — Inventario real
- [x] Confirmar recuperación del frontend (PR #5) y tarifas de habitación (PR #4) en main.
- [x] Cerrar PR #1 y #3 como sustituidos/duplicados, conservando las ramas.
- [x] Crear inventario de las 13 operaciones HTTP actuales.
- [x] Añadir validación del inventario OpenAPI a CI.
- [x] Sincronizar contrato API, README y documentos de continuidad.

### Fase 1 — Decisiones de negocio
- [x] Resolver PD-01 a PD-08 por delegación expresa del responsable.
- [x] Registrar estados y transiciones de reserva, cancelación y NO_SHOW.
- [x] Definir política de facturas, pagos parciales, monedas, cambio, impuestos y numeración.
- [x] Definir capacidad de habitación, asignación de huéspedes, reservas multi-hotel y servicios facturables.
- [x] Registrar impactos y pruebas en `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`.

### Fase 2 — Base de datos y migraciones
- [x] Crear política de migraciones sin modificar la fuente SQL.
- [x] Crear inicializador local seguro que restaura y verifica SHA-256.
- [x] Limitar esquema y seed automáticos a una base recién creada.
- [x] Añadir smoke test CI para primer arranque e idempotencia.
- [x] Obtener CI PostgreSQL verde para el nuevo bootstrap (run 52891725142).
- [x] Confirmar consultas y pruebas negativas en PostgreSQL 16 CI.

### Fase 3 — Infraestructura backend
- [x] Validar configuración, CORS explícito, límites del pool y timeout.
- [x] Integrar ciclo de vida del pool y bootstrap al arranque.
- [x] Añadir logging JSON sin payloads, query strings ni datos personales.
- [x] Responder 500 con mensaje genérico sin exponer excepción/SQL.
- [x] Añadir pruebas de configuración y CORS.
- [x] Obtener CI verde para todas las pruebas y validar apagado del pool incluso si la apertura falla (57 pruebas Python).

**Etapa 1 completada e integrada:** PR #6 fusionado en main mediante squash, commit `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`. CI PostgreSQL y Frontend checks del último SHA terminaron en success. Las pruebas visuales locales quedan reservadas para Fase 13. La siguiente etapa es Etapa 2 (Fases 4–7).


## Cierre de Etapa 2 (2026-12-31)

- [x] PR #7 de Nelson integrado: módulos 3 y 6. Merge commit 5f9408945ae5ae6d199e4600bfc23bf292b956d3.
- [x] PR #8 integrado: módulos 1, 2 y 4, integración central, frontend operativo y documentación.
- [x] Inventario OpenAPI actualizado a 117 operaciones y validador CI en verde.
- [x] Backend PostgreSQL 16: 152 pruebas aprobadas en la ejecución final de Etapa 2.
- [x] Frontend: typecheck, 5 pruebas Vitest y build aprobados.
- [x] Documentación de módulos, contrato API, plan maestro, estado, historial y continuidad actualizados.
- [ ] Pruebas visuales y funcionales en PC: reservadas para Fase 13.
