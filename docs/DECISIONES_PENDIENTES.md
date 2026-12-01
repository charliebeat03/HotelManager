# Decisiones de negocio pendientes de confirmación

Estas alternativas aparecen en el informe de diseño entregado. El backend no debe tratarlas como decisiones confirmadas.

| ID | Tema | Alternativa actualmente codificada en el SQL | Pendiente de confirmar |
|---|---|---|---|
| PD-01 | Fechas de habitaciones en una reserva | Fechas por habitación | Si todas deben compartir fechas |
| PD-02 | Pagos, anticipos, sobrepagos y propinas | No sobrepasar saldo; factura debe estar emitida | Política definitiva de cobros y anticipos |
| PD-03 | Impuestos y tasas turísticas | No modelados | Si se aplican y cómo se calculan |
| PD-04 | Tipo de cambio | Tasa manual registrada en cada pago | Fuente y política histórica |
| PD-05 | Facturas emitidas | No hay bloqueo de inmutabilidad en BD | Si se prohíbe editar una factura emitida |
| PD-06 | Capacidad de habitación | Validación prevista en aplicación | Confirmar regla y excepciones |
| PD-07 | Nóminas y salarios | Fuera del alcance del esquema | Confirmar que quedan fuera del proyecto |
| PD-08 | Repetir habitación en varios tramos de una reserva | UNIQUE reserva-habitación, no permite repetir | Confirmar si se necesitan tramos separados |

Importante: que una alternativa esté codificada en `schema.sql` no significa que el equipo haya aprobado la regla. Registrar acuerdos antes de cambiar SQL o lógica de aplicación.
