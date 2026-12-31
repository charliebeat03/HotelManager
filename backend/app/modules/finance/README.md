# Módulo 5 · Facturación y pagos

## Alcance implementado

- Listado y detalle de facturas con total, importe pagado, saldo pendiente, líneas e historial de pagos.
- Creación y edición de borradores.
- Emisión con numeración oficial global `HM-AAAA-NNNNNN`.
- Anulación conservando el documento histórico.
- Rectificación mediante una nueva factura vinculada a una factura anulada de la misma reserva.
- Registro de pagos parciales manuales, con moneda habilitada y tasa de cambio histórica.
- Anulación de pagos sin borrar ni reescribir los campos del movimiento original.

## Reglas de negocio

- La factura se crea como `BORRADOR` y solo se emite si contiene líneas.
- Cada línea referencia exactamente una estancia (`id_reserva_habitacion`) o una solicitud de servicio (`id_solicitud_servicio`) de la misma reserva.
- La factura emitida y sus líneas son inmutables. La única transición permitida es `EMITIDA → ANULADA`, siempre que no queden pagos aplicados.
- Un pago solo se registra contra factura emitida. Se permiten pagos parciales, no anticipos ni sobrepagos.
- La tasa de cambio expresa moneda de factura por unidad de moneda de pago. En la misma moneda debe ser 1.
- `pago.monto_aplicado` es una columna generada de PostgreSQL a partir de `monto * tasa_cambio`; el backend no la escribe.
- No se calculan impuestos ni se conectan pasarelas de pago. Los pagos son registros manuales.

## Endpoints

- `GET /api/v1/payment-methods`
- `GET /api/v1/invoices`, `GET /api/v1/invoices/{id}`
- `POST /api/v1/invoices`, `PATCH /api/v1/invoices/{id}`
- `POST /api/v1/invoices/{id}/issue`, `POST /api/v1/invoices/{id}/void`
- `POST /api/v1/invoices/{id}/payments`, `POST /api/v1/payments/{id}/void`

## Persistencia y pruebas

La migración `database/migrations/0001_financial_integrity.sql` añade la referencia de rectificación y refuerza triggers de factura, líneas y pagos. La suite PostgreSQL prueba emisión, numeración, inmutabilidad, pago parcial, rechazo de sobrepago y anulación.
