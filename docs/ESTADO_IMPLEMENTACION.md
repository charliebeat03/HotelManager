# Estado de implementación

Última revisión documental y de GitHub: **2026-12-31**.

## Integrado en main

- Fuente SQL original preservada como paquete en `database/source/design-sql.tar.gz.b64`, con restaurador `database/restore_reference.py` y documentación de procedencia.
- Skills locales en `.agents/skills/` para líder, base de datos, backend, frontend, UI/UX, QA, seguridad y documentación.
- `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md` establecen lectura obligatoria de las skills y documentación.
- Prompts de los compañeros enlazan sus skills especializadas.
- Workflow `.github/workflows/backend-postgres.yml` ejecutó con éxito esquema, datos, consultas, pruebas negativas y pytest con PostgreSQL 16.
- El paquete SQL restaurado pasó la verificación SHA-256 de sus seis archivos.
- La CI verificó 36 tablas, 206 columnas de tablas base, 56 FK, 8 funciones de proyecto, 8 triggers y 4 vistas.
- El diccionario Excel y SQL coinciden en 206/206 nombres de atributos y tipos/tamaños. SQL, DBML y Mermaid coinciden en sus 36 tablas; DBML declara 56 referencias. Informe en `database/design-reference/VALIDACION_DICCIONARIO.md`.
- Auditoría individual adicional: 36 PK, 56 FK (64 mapeos de columnas), 28 UNIQUE y 45 CHECK comparados contra el diccionario sin discrepancias. Se inventariaron 3 EXCLUDE GiST y 39 índices explícitos. Ver `database/design-reference/AUDITORIA_RESTRICCIONES.md`.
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
- La suite Python más reciente ejecutó 36 pruebas y todas pasaron (GitHub Actions run [47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329), commit `1c589cd7`).
- TestClient comprobó lifespan, health/database connection, listados de hoteles/habitaciones/monedas/reservas, creación y detalle de reserva, exclusión de fechas solapadas, rollback de escritura parcial y rechazo de habitación de otro hotel.
- Se implementó módulo inicial de clientes: schemas Pydantic, repository, service, GET listado/búsqueda, GET detalle y POST para persona o empresa, con transacción y respuestas tipadas.
- Se probaron creación, búsqueda, detalle, duplicado de documento/identificador y rollback cuando falla FK de nacionalidad.
- Se ejecutó una prueba concurrente con dos conexiones sobre la misma habitación/fechas: una reserva se confirma y la otra recibe 409; no hay doble reserva.
- La CI valida estructuralmente 8 skills, 8 perfiles de agente y los dos prompts de compañeros.
- Se añadieron pruebas de metadatos para los conteos 36 tablas, 206 columnas, 56 FK, 8 funciones, 8 triggers y 4 vistas.
- Se corrigió el filtro opcional con NULL sin tipo explícito en hoteles, habitaciones y reservas, construyendo cláusulas SQL estáticas según filtros presentes y manteniendo parámetros para valores.
- Se corrigió 404 en subrecursos de hotel inexistente.
- Se sustituyó `httpx` por `httpx2` en dependencias de desarrollo para evitar la advertencia de Starlette TestClient.
- Se probó concurrencia simultánea real con dos conexiones independientes: una reserva se confirmó y la segunda fue rechazada con 409 por la restricción EXCLUDE.
- No existe autenticación ni autorización.

## Limitaciones del entorno de validación

- La skill pack local y los perfiles de agentes están en versión 0.1. Se validan estructuralmente en CI y se aplicaron en esta iteración, pero todavía no se han sometido a pruebas independientes con varios agentes reales.
- La ejecución CI comprobada: [GitHub Actions 47571379329](https://github.com/charliebeat03/HotelManager/actions/runs/47571379329).

- No hay `psql`, servidor `postgres` ni Docker disponibles en el contenedor local. La validación PostgreSQL se ejecuta en GitHub Actions.
- La suite pasa en CI con Python 3.12 y PostgreSQL 16; el contenedor local no pudo instalar psycopg por falta de resolución de red.

## Actividad de colaboración revisada el 2026-12-21

- Se encontró el PR #1 de frontend en `frontend/mock-first-delivery`, abierto y en borrador; no está integrado.
- El PR añade 32 archivos del frontend React/TypeScript/Vite. Su workflow Frontend checks run [49618186206](https://github.com/charliebeat03/HotelManager/actions/runs/49618186206) terminó correctamente; el PR declara 5 pruebas Vitest, typecheck y build aprobados.
- La revisión estática no sustituye una prueba manual en navegador contra backend PostgreSQL activo. El PR sigue pendiente de revisión y no debe considerarse integrado.

## Actividad de colaboración revisada el 2026-12-05

- Búsqueda de ramas: solo main; la página siguiente no devolvió más resultados.
- Pull Requests: no se encontraron PR en ningún estado.
- El último commit previo a esta iteración documental era dc1b0d6, del 2026-12-01.
- Los commits posteriores del 2026-12-05 corresponden a la actualización documental realizada por el responsable principal en esta sesión.
- No hay contribuciones de compañeros visibles en ramas o PR. Esto no permite descartar trabajo local no subido.

## En desarrollo / siguiente iteración

1. Ampliar filtros/paginación y pruebas de validación de parámetros.
2. Completar actualización de clientes si el alcance académico la exige; no exponer borrado sin revisar FK RESTRICT.
3. Robustecer ciclo de vida de reservas, cancelación y auditoría.
4. Implementar módulos 4 y 5 (servicios, tarifas, facturación y pagos) después de revisar las reglas pendientes.
5. Integrar módulos 3 y 6 del compañero backend y frontend mediante PR.
6. Definir e implementar autenticación, autorización y roles antes de cualquier despliegue público.

## Advertencia

La API actual no es apta para producción: no tiene autenticación/autorización. La base de datos y los flujos cubiertos por la CI sí se validaron contra PostgreSQL 16; los módulos y operaciones aún no implementados siguen fuera de esa validación. El contrato frontend es válido solo para los endpoints descritos y comprobados; el resto sigue siendo provisional.


## Implementación en revisión: tarifas de habitaciones

- Rama de integración sincronizada: `feat/room-rates-api-sync` (basada en el `main` actual).
- Endpoints añadidos: `GET` y `POST /api/v1/hotels/{hotel_id}/room-rates`.
- El listado permite filtrar por tipo, moneda y fecha de vigencia, con paginación.
- La creación valida hotel, tipo, moneda habilitada, precio y rango de fechas; usa transacción y traduce conflictos de integridad/solapamiento a HTTP 409.
- Se añadieron cinco pruebas de integración PostgreSQL. El CI del PR #3 original aprobó; esta rama sincronizada debe ejecutar su propio CI.
- No marcar como integrado hasta que la nueva ejecución CI pase y el PR sea fusionado.


## Actualización 2026-12-31: recuperación de frontend y hoja de ruta

- PR #4 fue fusionado en `main`: endpoints GET/POST de tarifas de habitaciones. GitHub Actions run 50831817760 terminó con conclusión `success`.
- Se revisó PR #1 de Jorge. La rama `frontend/mock-first-delivery` está divergente (146 commits reportados) y GitHub indica que no es fusionable directamente. Se conservará como fuente histórica, sin fusionar su historial.
- Se recuperaron selectivamente 28 archivos en la rama limpia `integration/frontend-recovery`, basada en main. PR #5: https://github.com/charliebeat03/HotelManager/pull/5.
- PR #5 incluye modo mock, cliente REST tipado, vistas API iniciales para hoteles, habitaciones, clientes y reservas, indicador de salud, 5 pruebas Vitest y workflow frontend. Su CI Frontend checks (run 52886154588) terminó con conclusión success: npm install, typecheck, Vitest y build correctos.
- Los documentos antiguos de la rama de Jorge se excluyeron para preservar el estado posterior de main. PR #5 se fusionó en main mediante squash; commit fbe28ef71d55a3e032dca942b3d2e1db72718695.
- No se han realizado pruebas visuales ni de navegador contra PostgreSQL local. Se reservan para una PC local según `docs/PLAN_MAESTRO_FINALIZACION.md`.
- Limitaciones conocidas: dashboard demo también en modo API; módulos huéspedes, servicios, facturación/pagos, empleados/horarios e instalaciones/mantenimiento sin cobertura operativa completa; no existe autenticación/autorización.
- No crear Supabase ni infraestructura cloud para esta etapa. El objetivo de prueba y exposición será una instalación local con PostgreSQL.

**Plan maestro:** `docs/PLAN_MAESTRO_FINALIZACION.md`. Este documento define fases, responsables, criterios de salida, pruebas y entregables hasta la exposición académica.


## Confirmación posterior al merge frontend — 2026-12-31

- PR #5 quedó fusionado en main mediante squash. Commit: `fbe28ef71d55a3e032dca942b3d2e1db72718695`.
- GitHub Actions Frontend checks run 52886154588 terminó en success: instalación npm, typecheck, 5 pruebas Vitest y build.
- Tras el merge, GitHub ejecutó Frontend checks por push en main (run 52886642071), también con conclusión success: instalación, typecheck, 5 pruebas Vitest y build.
- PR #1 quedó cerrado como reemplazado por PR #5. PR #3 quedó cerrado como duplicado de la implementación integrada mediante PR #4. Las ramas fuente se conservan.
- El frontend está recuperado e integrado, no terminado: dashboard demo en modo API; faltan módulos y flujos completos, autenticación/autorización y pruebas visuales locales en PC.
- El plan maestro está disponible en `docs/PLAN_MAESTRO_FINALIZACION.md`.


## Etapa 1 completada e integrada — actualización 2026-12-31

- Se creó la rama `stage/01-foundation` desde `main`; PR #6 fue fusionado mediante squash en `main`. Commit integrado: `6cfe0ce1ebbe7ece42e59efa1c7e210976394ad2`.
- Se añadieron tres skills locales: `hotelmanager-domain-rules`, `hotelmanager-validation-engineer` y `hotelmanager-local-runtime-engineer`. Se enlazaron a AGENTS, perfiles, prompts y validador de CI. El pack pasa de 8 a 11 skills.
- Se creó `docs/API_INVENTARIO.md` con 13 operaciones HTTP reales y `scripts/validate_api_inventory.py` para comparar OpenAPI con el inventario.
- Se aprobaron PD-01 a PD-08 por delegación expresa. Registro: `docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md`; el índice `docs/DECISIONES_PENDIENTES.md` refleja que están resueltas.
- Se creó `database/migrations/README.md` y `docs/database/INICIALIZACION_LOCAL_Y_MIGRACIONES.md`.
- Se implementó `backend/app/core/database_bootstrap.py`: en desarrollo/test crea la BD ausente, restaura y verifica los seis SHA-256, aplica esquema y seed solo a esa BD recién creada; usa identificador SQL seguro y advisory lock; nunca toca una BD existente. En producción se exige `AUTO_CREATE_DATABASE=false`.
- Se conectó el bootstrap al lifespan, se parametrizó el pool y se validaron settings/CORS.
- Se añadió logging JSON de solicitudes y errores 500 genéricos sin registrar cuerpos, query strings, SQL ni valores personales.
- Se añadieron pruebas de configuración/bootstrap y un smoke test PostgreSQL de primer arranque e idempotencia. CI del último SHA antes del merge confirmó el conjunto completo en PostgreSQL 16 (run 52892136405): skills, OpenAPI, restauración SHA-256, bootstrap de BD inexistente, seed, esquema, consultas, restricciones y 57 pruebas Python terminaron en success. Frontend checks (run 52892136383) también terminaron en success con typecheck, Vitest y build.
- No se ha ejecutado PostgreSQL local en una PC ni pruebas visuales de frontend. Eso permanece en Fase 13.
