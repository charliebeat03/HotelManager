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

**Validación actualizada:** el README dentro del paquete original conserva su texto histórico. El workflow `.github/workflows/backend-postgres.yml` ejecuta el SQL, seed, consultas y pruebas negativas sobre PostgreSQL 16 en CI. El arranque local del backend también aplica esquema y seed únicamente cuando acaba de crear una base inexistente. No se ha afirmado una prueba local en la PC del usuario.


## Diccionario y modelos de diseño

Consulta `database/design-reference/VALIDACION_DICCIONARIO.md` para los resultados de comparación del diccionario Excel, SQL, DBML y Mermaid. Los nombres, tipos y tamaños de los 206 atributos coinciden. La comparación individual de restricciones queda pendiente.
