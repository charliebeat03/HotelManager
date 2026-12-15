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
