# Frontend HotelManager — paquete inicial recibido

El paquete de trabajo recibido se identifica como `HotelManager_frontend_limpio.zip`. La versión limpia excluye artefactos temporales de `node_modules`, conserva React + TypeScript + Vite y usa npm en las instrucciones de instalación.

## Incorporación pendiente

El archivo ZIP debe quedar en esta carpeta como `HotelManager_frontend.zip` y luego extraerse aquí para que el código quede versionado como `frontend/hotelmanager/`. En esta iteración se prepara el punto de integración y no se afirma que el código fuente esté ya incorporado: la conexión GitHub disponible permite operaciones Git de texto, pero no ofrece una operación de carga de archivos binarios desde el adjunto de esta conversación.

## Alcance observado en el paquete

- React 18, TypeScript, Vite, React Router, Lucide y Recharts.
- Modo de demostración basado en `localStorage`.
- Pantallas iniciales para dashboard, hoteles, habitaciones, calendario, reservas, huéspedes, clientes, empleados, servicios, tarifas, facturación, pagos y monedas.
- Secciones de departamentos, cargos, horarios, mantenimiento, perfil y preferencias aún no implementadas como CRUD completo.
- El adaptador API es un punto de partida y no está integrado con el contrato REST actual.

## Ejecución local

Requiere Node.js 20 o superior. No requiere pnpm.

```powershell
npm install
npm run dev
npm run build
npm run preview
```

El modo predeterminado es mock. No activar modo API hasta adaptar y probar cada recurso contra `docs/CONTRATO_API_FRONTEND.md` y OpenAPI. No hay autenticación ni autorización en el backend; no desplegar como sistema administrativo público.

## Siguiente trabajo de integración

1. Incorporar el código fuente extraído bajo `frontend/hotelmanager/`.
2. Alinear el cliente REST con `VITE_API_BASE_URL=http://localhost:8000/api/v1` y solo con endpoints documentados.
3. Mantener el modo mock independiente y probar persistencia, CRUD y reglas de reservas.
4. Añadir pruebas de componentes y flujos.
5. Ejecutar `npm install`, `npm run typecheck` y `npm run build` en un entorno con acceso al registro npm.
6. Actualizar el contrato, TODO e historial con los endpoints realmente consumidos.
