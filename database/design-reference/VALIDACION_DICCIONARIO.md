# Validación cruzada del diccionario y modelos editables

**Fuente:** `HotelManager_Diseno_Base_Datos.zip`, adjuntado el 2026-12-05.  
**Archivo Excel:** `Diccionario_Datos.xlsx`  
**SHA-256 del XLSX original:** `bacbd4157bbf5065b922727cb733bfeced5b483964ac76a44d822afacac731f1` (22 358 bytes).

## Resultado de comparación con el SQL

Se compararon el diccionario, el SQL original y las fuentes editables del modelo:

| Comprobación | Resultado |
|---|---:|
| Filas de atributos del diccionario | 206 |
| Columnas encontradas en tablas SQL | 206 |
| Nombres tabla/atributo coincidentes | 206/206 |
| Tipos de datos y tamaños comparados | 206/206 sin discrepancias |
| Tablas en SQL | 36 |
| Tablas en DBML | 36 |
| Entidades en Mermaid ER | 36 |
| Referencias `Ref:` en DBML | 56 |
| Claves foráneas SQL | 56 |
| Vistas SQL | 4 |
| Funciones de proyecto | 8 |
| Triggers de proyecto | 8 |
| Índices explícitos | 39 (37 `CREATE INDEX` + 2 `CREATE UNIQUE INDEX`) |

No se detectaron tablas o atributos que falten entre SQL y diccionario. Los conjuntos de nombres de tablas coinciden en SQL, DBML y Mermaid. Los tipos y tamaños de los 206 atributos coinciden con el diccionario.

## Qué falta revisar individualmente

- Comparar cada PK compuesta y simple contra el diccionario.
- Comparar cada FK y sus columnas/acciones ON DELETE/ON UPDATE.
- Comparar UNIQUE simples/compuestas.
- Comparar CHECK y EXCLUDE, incluidos rangos y predicados.
- Comparar expresiones de índices, índices parciales y orden.
- Verificar funciones y triggers uno por uno contra reglas funcionales.
- Confirmar que el informe y la normalización 3FN describen la misma versión del SQL.

## Fuentes originales

El ZIP contiene además:
- `Fuentes_Diagramas_Editables/HotelManager.dbml`
- `Fuentes_Diagramas_Editables/HotelManager_ER.mmd`
- fuentes Excalidraw, DOT y SVG de modelos conceptuales, lógicos y físicos.
- `Modelo_Relacional.pdf`, `Normalizacion_3FN.pdf`, `Informe_Diseno_HotelManager.docx` y PDF.

La validación anterior se hizo leyendo estos archivos directamente del ZIP. El SQL operativo y sus scripts se preservan en `database/source/`. Las fuentes DBML/Mermaid y el XLSX original no se han copiado todavía como archivos binarios/textuales separados en el repositorio; si se necesitan para edición directa por los compañeros, incorporarlos en una siguiente iteración sin modificar su contenido.

## Criterio de autoridad

El SQL ejecutado en PostgreSQL es la autoridad para el comportamiento real de la base. El diccionario y los diagramas son documentación de diseño. Si hay discrepancias futuras, no se debe modificar la fuente original; registrar el conflicto y resolverlo mediante migración aprobada.
