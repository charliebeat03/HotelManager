# Decisiones de negocio aprobadas para HotelManager

**Fecha:** 2026-12-31  
**Autoridad:** responsable del proyecto delegó expresamente en la IA coordinadora la elección de las mejores alternativas para resolver las decisiones pendientes durante las etapas.  
**Alcance:** decisiones PD-01 a PD-08 y reglas complementarias necesarias para planificar los módulos.  
**Estado:** aprobadas para guiar la implementación. No implican que todas las reglas ya estén implementadas.

## Principios

- La fuente SQL original permanece intacta.
- La API y el frontend no pueden contradecir las reglas declaradas aquí.
- Las reglas que exigen consistencia ante concurrencia deben terminar protegidas también por PostgreSQL, mediante migraciones versionadas cuando el modelo original no sea suficiente.
- Ningún flujo debe simular éxito si su backend aún no existe.

## Decisiones PD-01 a PD-08

| ID | Decisión adoptada | Motivo y efecto |
|---|---|---|
| PD-01 | Las fechas son independientes por habitación dentro de una reserva. | El modelo guarda entrada/salida en cada fila de `reserva_habitacion`. Permite viajes grupales con estancias diferentes sin duplicar reservas. |
| PD-02 | Se permiten pagos parciales sobre facturas emitidas. No se permiten anticipos antes de emitir factura, sobrepagos ni propinas dentro del pago. Un pago aplicado se registra en moneda habilitada para el hotel y no puede superar el saldo. Un pago incorrecto se conserva y se marca `ANULADO`; no se borra. Los reembolsos monetarios quedan fuera del alcance académico inicial y se documentan como limitación. | Coincide con `fn_pago_validar`, que bloquea la factura, exige `EMITIDA` y evita superar el total. La tabla admite estados `APLICADO/ANULADO`. |
| PD-03 | No se calculan impuestos ni tasas turísticas en esta versión. | El esquema no modela impuestos. El total facturado es la suma redondeada de sus líneas. La interfaz no mostrará porcentajes ficticios ni desgloses fiscales inventados. |
| PD-04 | El tipo de cambio es manual por pago, histórico e inmutable después de registrar el pago. `tasa_cambio` expresa unidades de la moneda de la factura por cada unidad de la moneda del pago; `monto_aplicado = round(monto * tasa_cambio, 2)`. Si ambas monedas coinciden, la tasa debe ser 1. | Respeta el cálculo almacenado en `pago.monto_aplicado`, la precisión de 8 decimales y el trigger existente. No se consulta ningún servicio externo de cambio. |
| PD-05 | Una factura `EMITIDA` no se edita ni se eliminan sus líneas. Para corregirla se anula conservando el documento y se emite una nueva factura rectificada con trazabilidad. Solo se podrá anular si no quedan pagos aplicados; los pagos erróneos deben anularse explícitamente primero. Una factura `BORRADOR` sí se puede editar. | Evita reescribir historia financiera. Requiere validación backend y protección PostgreSQL adicional porque el SQL original no implementa inmutabilidad completa. La migración `0001_financial_integrity.sql` añade `id_factura_rectificada`, numeración HM-AAAA-NNNNNN y triggers de inmutabilidad. |
| PD-06 | La capacidad máxima de cada habitación es el límite absoluto de huéspedes asignados. No se permiten excepciones por edad en esta versión. Un huésped se asigna como máximo a una habitación de la misma reserva. Se pueden mantener huéspedes aún sin habitación asignada durante la preparación, pero no completar check-in hasta asignarlos; la suma por habitación nunca supera `capacidad_maxima`. | Usa la capacidad declarada en `tipo_habitacion` y mantiene la asignación verificable. Requiere validación transaccional y protección contra concurrencia al completar la asignación/check-in. |
| PD-07 | Nóminas, salarios, pagos a empleados y cálculo de turnos salariales quedan fuera del alcance. El módulo 3 gestiona organización, empleados y horarios, no nómina. | Mantiene el alcance en las 36 tablas existentes. |
| PD-08 | Una habitación solo puede aparecer una vez dentro de una reserva. Si se necesita reservar la misma habitación en dos periodos separados, se crean reservas distintas. | Coincide con `uq_rha_reserva_habitacion`; evita cambiar la granularidad del modelo. |

## Reglas complementarias

### Reservas

- Una reserva pertenece a un único hotel. Todas sus habitaciones, servicios y empleados relacionados deben pertenecer a ese hotel; se preservan FKs compuestas y triggers.
- Estados permitidos por el SQL: `PENDIENTE`, `CONFIRMADA`, `EN_CURSO`, `FINALIZADA`, `CANCELADA`, `NO_SHOW`.
- Transiciones: `PENDIENTE → CONFIRMADA/CANCELADA`; `CONFIRMADA → EN_CURSO/CANCELADA/NO_SHOW`; `EN_CURSO → FINALIZADA`. `FINALIZADA`, `CANCELADA` y `NO_SHOW` son terminales.
- Cancelar o marcar `NO_SHOW` libera las habitaciones mediante el trigger del esquema.
- No se permite check-in anticipado ni check-out posterior a la fecha de salida sin una nueva reserva/ajuste autorizado. El estado de la reserva representa el ciclo global; la tabla original no registra timestamps individuales de check-in/out.
- No se permiten reservas que mezclen habitaciones de hoteles distintos.

### Facturación y cobros

- La moneda de la factura es la moneda elegida en la reserva.
- Una reserva puede tener varias facturas, por eventos o periodos de facturación separados.
- La numeración es generada por el backend/BD, global y única, con formato legible `HM-AAAA-000001`; no la introduce libremente el usuario. La secuencia no se reinicia por hotel.
- Se factura alojamiento y solicitudes de servicios. Instalaciones y equipamiento no son conceptos facturables independientes en esta versión.
- Los detalles de factura solo pueden referenciar una estancia o una solicitud de servicio de la misma reserva.
- Una empresa o persona tiene un solo contacto principal (email/teléfono) en el modelo actual. Contactos múltiples quedan fuera de alcance.
- No hay pagos online ni integración con pasarelas. Los pagos se registran manualmente por personal autorizado.

### Alcance y casos no cubiertos

- No se gestionan reembolsos, propinas, impuestos, nóminas, multi-contacto, reservas entre hoteles ni cobros independientes por instalaciones/equipos.
- No se cambia el SQL de referencia. Los refuerzos de inmutabilidad, capacidad, numeración y validaciones concurrentes se implementarán en migraciones versionadas y pruebas PostgreSQL en sus módulos correspondientes.
- Si una futura exigencia académica requiere alguno de estos elementos, se registrará como cambio de alcance antes de implementarlo.

## Trazabilidad y pruebas obligatorias

- PD-01: dos habitaciones de una reserva con periodos diferentes, fechas de salida/entrada contiguas y rechazo de rango inválido.
- PD-02: factura no emitida, pago parcial, pago exacto del saldo, sobrepago, pago concurrente, moneda no habilitada y anulación de pago.
- PD-03: total igual a suma de líneas redondeadas; ninguna tasa/impuesto inventado en UI/API.
- PD-04: misma moneda exige tasa 1; moneda distinta usa la orientación documentada; precisión y redondeo; historial no cambia.
- PD-05: modificación de borrador permitida; modificación de factura emitida/líneas rechazada; anulación con pagos activos rechazada; anulación tras anular pagos permitida; reemisión trazable.
- PD-06: capacidad exacta permitida; un huésped por encima rechazada; huésped asignado a dos habitaciones rechazada; concurrencia y check-in incompleto rechazados.
- PD-07: no existen endpoints ni tablas de nómina.
- PD-08: habitación duplicada en una reserva rechazada; misma habitación en reservas distintas con fechas no solapadas permitida.

## Revisión

Estas decisiones son una base académica deliberadamente acotada. Cualquier cambio posterior requiere una nueva decisión versionada, con análisis de impacto y pruebas.
