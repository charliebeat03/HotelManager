# Estado de implementación

Última revisión documental y de GitHub: **2026-12-05**.

## Integrado en main

- Fuente SQL original preservada como paquete en `database/source/design-sql.tar.gz.b64`, con restaurador `database/restore_reference.py` y documentación de procedencia.
- Skills locales en `.agents/skills/` para líder, base de datos, backend, frontend, UI/UX, QA, seguridad y documentación.
- `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md` establecen lectura obligatoria de las skills y documentación.
- Prompts de los compañeros enlazan sus skills especializadas.
- Workflow `.github/workflows/backend-postgres.yml` ejecutó con éxito esquema, datos, consultas, pruebas negativas y pytest con PostgreSQL 16.
- El paquete SQL restaurado pasó la verificación SHA-256 de sus seis archivos.
- La CI verificó 36 tablas, 206 columnas de tablas base, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- Se corrigió el comportamiento de habitaciones/monedas por hotel inexistente: debe devolver 404, diferenciándolo de un hotel válido sin registros.

- Estructura inicial FastAPI y configuración por variables de entorno.
- Pool PostgreSQL compartido con filas como diccionarios.
- Endpoint de salud.
- Lecturas iniciales de hoteles, habitaciones, monedas y reservas.
- Creación preliminar de reservas con habitaciones, huéspedes y asignaciones dentro de una transacción.
- Documentación inicial de ejecución, contrato frontend, decisiones pendientes y reparto de trabajo.
- Lista maestra TODO, historial de trabajo y guía de continuidad.

## Estado de validación

- Los archivos de backend y documentación existen en main.
- GitHub Actions instaló dependencias, levantó PostgreSQL 16 y ejecutó el esquema, datos, consultas y pruebas negativas con éxito.
- La suite Python más reciente ejecutó 19 pruebas y todas pasaron.
- TestClient comprobó lifespan, health/database connection, listados de hoteles/habitaciones/monedas/reservas, creación y detalle de reserva, exclusión de fechas solapadas y rollback de escritura parcial.
- Se añadieron pruebas de metadatos para los conteos 36 tablas, 206 columnas, 56 FK, 8 funciones, 8 triggers y 4 vistas.
- Se corrigió el filtro opcional con NULL sin tipo explícito en hoteles, habitaciones y reservas, construyendo cláusulas SQL estáticas según filtros presentes y manteniendo parámetros para valores.
- Se corrigió 404 en subrecursos de hotel inexistente.
- La ejecución de TestClient mostró una advertencia deprecada: Starlette recomienda `httpx2` en lugar de `httpx`; no afectó al resultado de las pruebas y queda pendiente de resolver.
- No se ha probado concurrencia simultánea real con dos conexiones independientes; la restricción EXCLUDE sí se verificó con dos reservas secuenciales solapadas.
- No existe autenticación ni autorización.

## Limitaciones del entorno de validación

- No hay `psql`, servidor `postgres` ni Docker disponibles en el contenedor local. La validación PostgreSQL se ejecuta en GitHub Actions.
- La suite pasa en CI con Python 3.12 y PostgreSQL 16; el contenedor local no pudo instalar psycopg por falta de resolución de red.

## Actividad de colaboración revisada el 2026-12-05

- Búsqueda de ramas: solo main; la página siguiente no devolvió más resultados.
- Pull Requests: no se encontraron PR en ningún estado.
- El último commit previo a esta iteración documental era dc1b0d6, del 2026-12-01.
- Los commits posteriores del 2026-12-05 corresponden a la actualización documental realizada por el responsable principal en esta sesión.
- No hay contribuciones de compañeros visibles en ramas o PR. Esto no permite descartar trabajo local no subido.

## En desarrollo / siguiente iteración

1. Revisar la última ejecución CI después del ajuste de rutas del restaurador.
2. Añadir prueba de concurrencia real para dos solicitudes simultáneas sobre la misma habitación.
3. Ampliar reglas de filtros/paginación y modelos de respuesta.
4. Completar personas/clientes y robustecer el ciclo de vida de reservas.
5. Implementar módulos 4 y 5.
6. Integrar módulos 3 y 6 del compañero backend y frontend mediante PR.
7. Definir e implementar autenticación, autorización y roles antes de cualquier despliegue público.

## Advertencia

La API actual no es apta para producción: no tiene autenticación/autorización y no ha sido validada contra PostgreSQL real. El contrato frontend también es provisional hasta cotejarlo con la ejecución real del esquema.
