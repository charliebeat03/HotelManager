# Auditoría individual de restricciones del diseño PostgreSQL

**Fecha de revisión:** 2026-12-21  
**Fuente:** paquete original `HotelManager_Diseno_Base_Datos.zip`, especialmente `hotelmanager.sql` y `Diccionario_Datos.xlsx`.  
**Alcance:** comparación estática individual del SQL fuente contra el diccionario. Esta auditoría no sustituye la ejecución PostgreSQL, que ya se valida por separado en CI.

## Resultado

| Elemento | SQL | Diccionario | Resultado |
|---|---:|---:|---|
| Tablas | 36 | 36 | Coinciden |
| Columnas | 206 | 206 | Coinciden en nombre, tipo y tamaño |
| Claves primarias | 36 restricciones | 36 grupos | Coinciden |
| Claves foráneas | 56 restricciones | 64 mapeos de columnas | Coinciden al expandir claves compuestas |
| UNIQUE | 28 restricciones | 28 grupos | Coinciden, incluidas las compuestas |
| CHECK | 45 restricciones | 59 referencias de expresiones en el diccionario | Coinciden al separar las expresiones múltiples por punto y coma |
| EXCLUDE | 3 restricciones | No existe un campo equivalente completo en el diccionario de atributos | Revisadas en el SQL |
| Índices explícitos | 39 | Sin catálogo completo de índices en la hoja de atributos | Inventariados en el SQL |

## Claves primarias

Se encontraron 36 restricciones PRIMARY KEY, una por cada tabla. El diccionario identifica las columnas de clave primaria correspondientes. No se detectaron diferencias.

## Claves foráneas

Se encontraron 56 restricciones FOREIGN KEY. Algunas son compuestas y por eso se expanden a 64 mapeos columna origen/columna referenciada al compararlas con el diccionario.

Se compararon tabla origen, columna origen, tabla destino y columna destino. Los 64 mapeos coinciden. Se preservan especialmente las relaciones compuestas que garantizan contexto de hotel o pertenencia a la misma reserva:

- `tarifa_habitacion(id_hotel, id_moneda)` → `hotel_moneda(id_hotel, id_moneda)`.
- `reserva(id_hotel, id_moneda)` → `hotel_moneda(id_hotel, id_moneda)`.
- `hotel_servicio(id_instalacion, id_hotel)` → `instalacion(id_instalacion, id_hotel)`.
- `tarifa_servicio(id_hotel, id_servicio)` → `hotel_servicio(id_hotel, id_servicio)`.
- `tarifa_servicio(id_hotel, id_moneda)` → `hotel_moneda(id_hotel, id_moneda)`.
- `solicitud_servicio(id_reserva, id_habitacion)` → `reserva_habitacion(id_reserva, id_habitacion)`.
- Las dos referencias compuestas de `asignacion_huesped_habitacion`, que garantizan que habitación y persona pertenezcan a la reserva indicada.

La comparación de columnas referenciadas no evalúa por sí sola las acciones ON DELETE/ON UPDATE. Estas acciones quedan preservadas en el SQL original y deben considerarse al implementar operaciones de borrado.

## Restricciones UNIQUE

Se encontraron 28 restricciones UNIQUE. Los 28 grupos de columnas coinciden exactamente con los grupos simples y compuestos declarados en el diccionario. También se revisaron las restricciones compuestas de `instalacion`, incluida la clave candidata `(id_instalacion, id_hotel)`.

## Restricciones CHECK

Se encontraron 45 restricciones CHECK en el SQL. El diccionario contiene 59 referencias de expresiones porque algunas restricciones afectan a más de un atributo o se documentan en más de una fila. Se separaron las expresiones agrupadas por punto y coma y se compararon normalizando espacios y paréntesis exteriores. No se detectaron expresiones ausentes o discrepantes.

Entre las reglas relevantes se encuentran estados permitidos, formatos ISO, precios no negativos, fechas válidas, exactamente una ubicación para equipamiento y exactamente un elemento afectado por incidencia.

## Restricciones EXCLUDE

El SQL define tres exclusiones GiST:

1. `ex_tah_sin_solape`: evita vigencias de tarifas de habitación solapadas para la misma combinación hotel/tipo de habitación/moneda. Utiliza rango de fechas inclusivo `[]`.
2. `ex_rha_sin_solape`: evita reservas activas solapadas para la misma habitación. Utiliza rango semiabierto `[)`, de modo que una salida puede coincidir con la siguiente entrada.
3. `ex_tas_sin_solape`: evita vigencias de tarifas de servicios solapadas para la misma combinación hotel/servicio/moneda. Utiliza rango inclusivo `[]`.

Estas restricciones requieren PostgreSQL y `btree_gist`; SQLite no sirve como evidencia equivalente.

## Índices explícitos

El SQL contiene 39 índices explícitos: 37 `CREATE INDEX` y 2 `CREATE UNIQUE INDEX`. Los dos índices únicos parciales son importantes:

- `ux_hom_id_hotel`: como máximo una moneda principal por hotel (`WHERE es_principal`).
- `ux_rhu_id_reserva`: como máximo un huésped titular por reserva (`WHERE es_titular`).

También se inventariaron los índices parciales para equipamiento, incidencias, solicitudes, detalles de factura y pagos. La hoja de atributos del diccionario no ofrece una matriz completa para comparar expresiones, predicados y orden de todos los índices, por lo que no se afirma una comparación índice-por-índice contra esa hoja.

## Limitaciones y próximos pasos

- Esta revisión es estática y reproducible sobre los archivos del ZIP; la ejecución funcional del esquema se comprueba en GitHub Actions con PostgreSQL 16.
- No se modificó el SQL original ni se generaron migraciones.
- No se revisaron aquí, uno por uno, los cuerpos de todas las funciones y triggers.
- El siguiente paso es añadir pruebas específicas de las tres exclusiones GiST y de los dos índices únicos parciales, además de revisar las funciones/triggers relacionados con facturación y pagos.
- Las decisiones PD-01 a PD-08 siguen pendientes de confirmación del equipo.

## Reproducción

La comparación se realizó con Python leyendo directamente `hotelmanager.sql` y la hoja `Diccionario` de `Diccionario_Datos.xlsx` dentro del ZIP original. Se usaron los conteos y comparaciones indicados en la tabla; no se editó ni reserializó ninguno de los archivos fuente.
