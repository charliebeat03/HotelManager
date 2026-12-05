# Estado de implementación

Última revisión documental y de GitHub: **2026-12-05**.

## Integrado en main

- Fuente SQL original preservada como paquete en `database/source/design-sql.tar.gz.b64`, con restaurador `database/restore_reference.py` y documentación de procedencia.
- Skills locales en `.agents/skills/` para líder, base de datos, backend, frontend, UI/UX, QA, seguridad y documentación.
- `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md` establecen lectura obligatoria de las skills y documentación.
- Prompts de los compañeros enlazan sus skills especializadas.
- Workflow `.github/workflows/backend-postgres.yml` ejecuta esquema, datos, consultas, pruebas negativas y pytest con PostgreSQL 16.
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
- No consta que se hayan instalado las dependencias en un entorno de ejecución.
- No consta arranque verificado de FastAPI.
- No consta conexión probada contra PostgreSQL real.
- No consta ejecución del SQL del ZIP ni de los scripts de pruebas.
- Las consultas y nombres de columnas de hotels.py y reservations.py deben cotejarse contra el SQL real.
- La creación de reservas es preliminar; sus reglas de disponibilidad, restricciones y comportamiento concurrente no se consideran validados.
- Se añadió una suite de pruebas unitarias para validar el payload Pydantic de reservas, pero todavía no se ha ejecutado.
- Se añadieron cuatro pruebas para distinguir hotel inexistente (404) de hotel existente con colección vacía. Se ejecutaron en un arnés local aislado con el módulo de endpoint copiado: 4 passed. No es una ejecución de la aplicación completa ni contra PostgreSQL.
- La primera ejecución de CI PostgreSQL todavía debe revisarse.
- No existe autenticación ni autorización.

## Limitaciones del entorno de validación

- No hay `psql`, servidor `postgres` ni Docker disponibles en el contenedor local.
- La instalación de psycopg desde pip no pudo completarse porque el entorno no resolvió el índice de paquetes.
- La verificación PostgreSQL se delega al workflow GitHub Actions añadido; hasta revisar su resultado, el esquema permanece no validado en PostgreSQL.

## Actividad de colaboración revisada el 2026-12-05

- Búsqueda de ramas: solo main; la página siguiente no devolvió más resultados.
- Pull Requests: no se encontraron PR en ningún estado.
- El último commit previo a esta iteración documental era dc1b0d6, del 2026-12-01.
- Los commits posteriores del 2026-12-05 corresponden a la actualización documental realizada por el responsable principal en esta sesión.
- No hay contribuciones de compañeros visibles en ramas o PR. Esto no permite descartar trabajo local no subido.

## En desarrollo / siguiente iteración

1. Recuperar el ZIP original y ejecutar el SQL en PostgreSQL real.
2. Verificar/corregir las consultas y columnas de hoteles y reservas.
3. Configurar entorno, arrancar API y ejecutar la suite unitaria añadida; después ampliar pruebas de integración.
4. Completar personas/clientes y robustecer el ciclo de vida de reservas.
5. Implementar módulos 4 y 5.
6. Integrar módulos 3 y 6 del compañero backend y frontend mediante PR.
7. Definir e implementar autenticación, autorización y roles antes de cualquier despliegue público.

## Advertencia

La API actual no es apta para producción: no tiene autenticación/autorización y no ha sido validada contra PostgreSQL real. El contrato frontend también es provisional hasta cotejarlo con la ejecución real del esquema.
