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
- [ ] Probar las skills con agentes independientes y registrar resultados.
- [ ] Revisar el resultado de la primera ejecución de GitHub Actions PostgreSQL.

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
- [ ] Recuperar el ZIP completo de diseño (diagramas, diccionario Excel, informe) como artefacto de referencia del equipo si se decide versionarlo.
- [ ] Ejecutar el SQL original en PostgreSQL real y registrar versión y resultado.
- [ ] Revisar el SQL original completo, datos de prueba, pruebas negativas, diccionario y diagramas.
- [ ] Crear una instancia/base PostgreSQL vacía para validación.
- [ ] Instalar/verificar la extensión btree_gist.
- [ ] Ejecutar hotelmanager.sql con detención ante el primer error.
- [ ] Registrar versión de PostgreSQL, entorno y resultado de ejecución.
- [ ] Ejecutar datos_prueba.sql.
- [ ] Ejecutar consultas_prueba.sql y guardar resultados.
- [ ] Ejecutar pruebas_restricciones.sql y comprobar cada restricción.
- [ ] Comparar tablas, columnas, PK, FK, UNIQUE, CHECK, EXCLUDE, índices, vistas, funciones y triggers contra el diccionario.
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
- [ ] Verificar arranque real de la aplicación en Python 3.11+.
- [ ] Verificar conexión real contra PostgreSQL validado.
- [ ] Revisar CORS para desarrollo y despliegue.
- [ ] Añadir manejo uniforme de errores y respuestas.
- [ ] Añadir logging estructurado sin exponer secretos ni datos sensibles.
- [ ] Añadir configuración separada development/test/production.
- [ ] Añadir límites de paginación y validación coherentes en todos los listados.
- [ ] Añadir pruebas automatizadas de configuración, pool y health.
- [x] Añadir dependencias de desarrollo y pruebas unitarias de validación del payload de reservas.
- [ ] Ejecutar las pruebas unitarias y registrar el resultado.
- [ ] Añadir CI para ejecutar lint/tests en cada PR.

## 3. Backend módulo 1: hoteles, monedas y habitaciones

- [x] Endpoint inicial de listado de hoteles.
- [x] Endpoint inicial de detalle de hotel.
- [x] Endpoint inicial de habitaciones por hotel.
- [x] Endpoint inicial de monedas habilitadas por hotel.
- [ ] Verificar todos los nombres de columnas y joins contra el SQL ejecutado.
- [ ] Añadir validación de existencia del hotel en listados dependientes cuando corresponda.
- [ ] Añadir CRUD de categorías/tipos de habitación si el alcance de la interfaz lo requiere.
- [ ] Añadir lectura de tarifas de habitación por hotel/tipo/fecha.
- [ ] Definir reglas de vigencia y solapamiento de tarifas con el equipo.
- [ ] Añadir filtros, paginación y ordenación documentados.
- [ ] Añadir pruebas unitarias e integración.

## 4. Backend módulo 2: personas, clientes y reservas

- [x] Endpoint inicial de listado de reservas.
- [x] Endpoint inicial de detalle de reserva con habitaciones, huéspedes y asignaciones.
- [x] Modelo Pydantic preliminar para crear reserva.
- [x] Endpoint preliminar de creación transaccional de reserva y detalles.
- [ ] Verificar cada tabla, columna, FK y restricción asumida por reservations.py contra el SQL real.
- [ ] Verificar reglas de cliente persona/empresa y creación/selección de persona.
- [ ] Implementar CRUD/búsqueda de personas y clientes.
- [ ] Validar titularidad, asignaciones huésped-habitación y duplicados.
- [ ] Validar capacidad máxima de habitación según decisión PD-06.
- [ ] Verificar conflictos de disponibilidad concurrentes en PostgreSQL real.
- [ ] Aclarar estados y ciclo de vida de una reserva.
- [ ] Implementar modificación/cancelación de reservas con reglas auditables.
- [ ] Resolver decisiones PD-01 y PD-08 antes de cambiar el modelo de fechas/tramos.
- [ ] Añadir pruebas de integración y concurrencia para reservas.
- [ ] Revisar códigos HTTP y mensajes de error.
- [ ] Actualizar contrato frontend cuando los endpoints estén validados.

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
