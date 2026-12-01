# Base de datos de referencia HotelManager

Este documento resume el ZIP de diseño recibido del equipo. No sustituye al SQL, al diccionario de datos ni a los diagramas originales.

## Magnitud del modelo entregado

- 36 tablas.
- 206 atributos documentados en el diccionario Excel.
- 56 claves foráneas.
- 8 funciones y 8 triggers PL/pgSQL.
- 4 vistas.
- 39 índices.
- Restricciones PK, FK, UNIQUE, CHECK y EXCLUDE.
- Extensión PostgreSQL requerida: `btree_gist`.

El informe adjunto presenta el modelo como normalizado hasta 3FN y justifica dependencias y copias históricas de precios. El checklist del propio ZIP advierte que el script no se ha ejecutado todavía en un servidor PostgreSQL real. Por tanto, no se debe presentar esa validación de motor como completada.

## Organización de tablas por módulo

| Módulo | Área | Tablas |
|---|---|---|
| 1 | Hoteles, monedas y habitaciones | pais, ciudad, categoria_hotel, hotel, moneda, hotel_moneda, tipo_habitacion, habitacion, tarifa_habitacion |
| 2 | Personas, clientes y reservas | persona, empresa, cliente, reserva, reserva_habitacion, reserva_huesped, asignacion_huesped_habitacion |
| 3 | Empleados y organización | departamento, cargo, empleado, horario_empleado |
| 4 | Servicios y tarifas | categoria_servicio, servicio, hotel_servicio, tarifa_servicio, solicitud_servicio |
| 5 | Facturación y pagos | metodo_pago, factura, detalle_factura, pago |
| 6 | Instalaciones, equipamiento y mantenimiento | tipo_instalacion, instalacion, tipo_equipamiento, equipamiento, incidencia, intervencion_mantenimiento, intervencion_empleado |

## Reglas estructurales destacadas del modelo

- Una reserva referencia un hotel y una moneda habilitada para ese hotel.
- Una reserva puede contener varias habitaciones y varios huéspedes.
- Fechas y precio pactado se guardan en la línea reserva-habitación.
- La disponibilidad de una habitación se protege con una restricción EXCLUDE de rangos de fechas.
- La asignación de huéspedes a habitaciones se resuelve con una tabla puente.
- Las monedas y servicios disponibles se controlan por hotel mediante tablas intermedias y claves foráneas compuestas.
- Los totales y saldos de factura se calculan en una vista; no se almacenan como datos independientes.
- Los precios pactados en reservas, solicitudes y facturas son históricos intencionales, no copias accidentales de tarifas actuales.

## Decisiones aún no confirmadas

Las ocho decisiones PD-01 a PD-08 están enumeradas en `docs/DECISIONES_PENDIENTES.md`. No asumir las alternativas codificadas en el SQL como acuerdos definitivos.

## Fuente de verdad

El ZIP `HotelManager_Diseno_Base_Datos.zip` entregado al equipo contiene `hotelmanager.sql`, `datos_prueba.sql`, `consultas_prueba.sql`, `pruebas_restricciones.sql`, el diccionario y los diagramas. Hasta que se incorpore íntegramente al repositorio, conservar ese ZIP sin modificar y copiar el SQL exacto al entorno local para ejecutar la validación PostgreSQL.
