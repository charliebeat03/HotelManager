# Registro de decisiones de negocio (todas resueltas)

**Estado: resueltas**

Las decisiones PD-01 a PD-08 fueron delegadas expresamente a la IA coordinadora por el responsable del proyecto el 2026-12-31. Las alternativas elegidas, sus impactos y pruebas se documentan en:

- `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`

No queda ninguna de las ocho decisiones pendiente. El documento aprobado es la fuente operativa para los módulos que se implementen a continuación.

| ID | Tema | Estado | Decisión |
|---|---|---|---|
| PD-01 | Fechas por habitación | Resuelta | Independientes por habitación |
| PD-02 | Anticipos, pagos parciales, sobrepagos, propinas y devoluciones | Resuelta | Parciales permitidos; solo factura emitida; sin sobrepago ni propina; anulaciones conservan historial; reembolsos fuera de alcance |
| PD-03 | Impuestos y tasas turísticas | Resuelta | Fuera del alcance; total igual a suma de líneas |
| PD-04 | Tipo de cambio | Resuelta | Manual por pago, unidades de moneda de factura por unidad de moneda de pago; histórico |
| PD-05 | Inmutabilidad de facturas emitidas | Resuelta | Inmutables; anulación y reemisión trazable |
| PD-06 | Capacidad de habitación | Resuelta | Capacidad máxima estricta, sin excepciones por edad |
| PD-07 | Nóminas y salarios | Resuelta | Fuera del alcance |
| PD-08 | Repetir habitación en una reserva | Resuelta | No; periodos separados requieren reservas distintas |

Las reglas complementarias de estados, cancelaciones, check-in/out, hoteles, numeración de facturas, facturas múltiples, monedas, instalaciones facturables y contactos están en el mismo registro de decisiones.

## Control de cambios

Una nueva necesidad no modifica silenciosamente estas decisiones. Debe añadirse una decisión sustitutiva con fecha, responsable, impacto en SQL/API/UI y pruebas requeridas. Los cambios estructurales se implementarán mediante migraciones, nunca editando el SQL original.
