# Fuente original del diseño PostgreSQL

Este directorio conserva una copia empaquetada de los artefactos SQL originales adjuntos por el responsable del proyecto el 2026-12-05.

El paquete contiene:
- `hotelmanager.sql`
- `datos_prueba.sql`
- `consultas_prueba.sql`
- `pruebas_restricciones.sql`
- `README.md`
- `Checklist_Validacion.md`

La fuente se almacena comprimida y codificada en `design-sql.tar.gz.b64` para conservar los bytes originales mediante la API de contenidos de GitHub. Para restaurarla:

```bash
python database/restore_reference.py
```

Los archivos restaurados aparecen en `database/source/restored/`. No editar estos archivos restaurados como si fueran migraciones. El SQL de referencia debe permanecer intacto; los cambios aprobados se versionarán por separado en `database/migrations/`.

**Importante:** el README original declara que el esquema no se ejecutó en PostgreSQL real. La incorporación al repositorio no cambia ese estado de validación. Ejecutar esquema, datos, consultas y pruebas negativas en una base PostgreSQL desechable.


## Diccionario y modelos de diseño

Consulta `database/design-reference/VALIDACION_DICCIONARIO.md` para los resultados de comparación del diccionario Excel, SQL, DBML y Mermaid. Los nombres, tipos y tamaños de los 206 atributos coinciden. La comparación individual de restricciones queda pendiente.
