# HotelManager Frontend

Aplicación web React + TypeScript + Vite. El modo predeterminado es demostración local (mock); no requiere API ni PostgreSQL para arrancar.

## Requisitos
- Node.js 20 o superior
- npm 10 o superior

## Instalación y ejecución
Desde esta carpeta:

```powershell
npm install
npm run dev
```

Vite mostrará la dirección local (normalmente http://localhost:5173).

## Validaciones
```powershell
npm run typecheck
npm run build
npm run preview
```

## Configuración
Copia `.env.example` a `.env.local` si necesitas cambiar configuración.
- `VITE_DATA_MODE=mock`: modo local, predeterminado.
- `VITE_API_BASE_URL`: base prevista para la futura API; el cliente REST todavía no está conectado a los módulos.

Los datos demo se guardan en localStorage bajo claves `hm.*`. Para reiniciar la demostración, borra los datos del sitio desde el navegador.

## Alcance de esta primera entrega
Incluye navegación responsive, dashboard con métricas derivadas de datos mock, listado y alta de hoteles, inventario resumido y listado de reservas con transición de estado demo. Huéspedes y facturación muestran estados informativos, no CRUD terminado. Los datos son demostrativos y no deben usarse como registros reales.

## Arquitectura e integración
Los datos iniciales y la persistencia están aislados en `src/data.ts`. No se realizan peticiones HTTP desde componentes. Antes de activar una API, implementar adaptadores por recurso conforme al contrato documentado en `../../docs/CONTRATO_API_FRONTEND.md`; no asumir que todas las rutas CRUD existen.

## Seguridad
No hay autenticación ni autorización en esta interfaz. No publicar con información personal real ni considerarla un sistema listo para producción.


## Cliente REST disponible

Se añadió `src/api.ts` como cliente HTTP centralizado y tipado para las rutas que existen en el backend: lectura de hoteles, habitaciones y monedas; lectura y creación de reservas; y lectura, detalle y creación de clientes. Usa `VITE_API_BASE_URL` (por defecto `http://localhost:8000/api/v1`) y normaliza errores de red y respuestas HTTP.

Este cliente es una capa de integración, no significa que las pantallas estén conectadas todavía. La interfaz visible continúa en modo mock y no se debe activar un modo API en la UI hasta conectar los recursos, manejar carga/error/vacío y probarlos contra PostgreSQL. No hay endpoints de edición/eliminación ni autenticación en el contrato actual.


## Vistas conectadas a la API

Con `VITE_DATA_MODE=api`, las secciones Hoteles, Habitaciones, Clientes y Reservas consultan los endpoints disponibles bajo `/api/v1`. Incluyen estados de carga, error, reintento y vacío. El directorio de clientes permite crear clientes persona o empresa mediante `POST /clients`. El alta de hoteles no aparece en modo API porque el backend todavía no tiene ese endpoint. El dashboard sigue mostrando métricas de demostración y lo identifica expresamente. La interfaz de huéspedes, facturación y otros módulos todavía no está integrada.


La sección Reservas permite consultar y crear una reserva inicial de una habitación y un huésped titular usando `POST /reservations`. La API sigue siendo responsable de comprobar las restricciones de integridad y disponibilidad. La UI todavía no ofrece edición, cancelación, asignación múltiple de habitaciones ni vista completa de detalle.


La lista de reservas también permite abrir el detalle de una reserva existente, con sus habitaciones, fechas, precio acordado, huéspedes y observaciones, usando `GET /reservations/{id}`.


En modo API, el directorio de clientes permite abrir el detalle de una persona o empresa. Las vistas de reservas e inventario de habitaciones incluyen un filtro por hotel; los filtros utilizan los parámetros y rutas GET disponibles en la API versionada.


La sección Hoteles permite abrir el detalle de cada establecimiento y consultar las monedas habilitadas mediante los endpoints de detalle y monedas del backend. En modo API se ocultan los filtros globales que pertenecen al conjunto de datos mock; los filtros de habitaciones y reservas operan sobre los endpoints correspondientes.


La vista de Hoteles incluye detalle del establecimiento y consulta de monedas habilitadas. Los filtros por hotel de Habitaciones y Reservas utilizan los recursos GET disponibles. El dashboard permanece identificado como demostración en modo API; no debe interpretarse como información operativa real.


En modo API, el encabezado consulta `/health` y muestra el estado de disponibilidad de la API y PostgreSQL. El indicador permite repetir la comprobación manualmente; no reemplaza la configuración ni las pruebas de conexión del backend.


## Pruebas

Ejecuta `npm test` para correr las pruebas unitarias del cliente API con Vitest. El workflow de GitHub Actions ejecuta `npm install`, `npm run typecheck`, `npm test` y `npm run build`.


## Estado al cierre de Etapa 2

El cliente API y las pantallas operativas se ampliaron para módulos 1–4:
- Hoteles: alta/edición y monedas por hotel.
- Habitaciones: alta/edición, tipos y tarifas.
- Reservas: múltiples habitaciones con fechas independientes, huéspedes, asignaciones y transiciones de estado.
- Personas/huéspedes: directorio y vínculo de persona existente como cliente.
- Servicios: catálogo, oferta por hotel, tarifas y solicitudes.
- Empleados: departamentos, cargos, personal y horarios.

El modo API utiliza los contratos publicados en OpenAPI. Dashboard sigue siendo demostración; facturación/pagos y UI de mantenimiento quedan pendientes de sus fases. No se han realizado pruebas visuales manuales contra PostgreSQL local; se reservan para la Fase 13.

CI frontend de Etapa 2: typecheck, 5 pruebas Vitest y build aprobados.
