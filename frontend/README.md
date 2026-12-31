# Frontend HotelManager

Entrega inicial recuperada selectivamente desde la rama de Jorge `frontend/mock-first-delivery` e integrada en `main` mediante PR #5 (merge commit `fbe28ef71d55a3e032dca942b3d2e1db72718695`). La rama original tenía historial divergente y no se fusionó directamente.

## Estado de integración

- Código fuente React + TypeScript + Vite recuperado en `frontend/hotelmanager/`.
- Incluye modo mock, cliente REST tipado, vistas iniciales conectadas a la API para hoteles, habitaciones, clientes y reservas, y pruebas unitarias Vitest.
- PR #5 está fusionado. Frontend checks run 52886154588 terminó en success: instalación, typecheck, 5 pruebas Vitest y build.
- Las pruebas visuales y de navegador contra PostgreSQL local quedan pendientes para ejecutarse en una PC. No se han realizado en esta iteración.

## Ejecución

Requiere Node.js 20 o superior y npm 10 o superior.

Desde `frontend/hotelmanager/`:

```powershell
npm install
npm run dev
npm run typecheck
npm test
npm run build
```

El modo predeterminado es mock. Para consumir el backend local, copiar `.env.example` a `.env.local` y configurar:

```dotenv
VITE_DATA_MODE=api
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

El backend y PostgreSQL deben estar arrancados localmente. No requiere Supabase ni una base de datos alojada.

## Alcance y limitaciones actuales

- Operaciones API iniciales: consulta de hoteles, habitaciones, monedas, clientes y reservas; alta/detalle de clientes; alta/detalle inicial de reservas; detalle de hotel; estado de salud de API.
- El dashboard aún utiliza datos mock incluso en modo API. No interpretar sus métricas como datos reales.
- Huéspedes, servicios, tarifas en interfaz, facturación/pagos, empleados/horarios e instalaciones/mantenimiento todavía no son módulos operativos completos.
- No existe autenticación ni autorización; no utilizar con datos reales ni exponer públicamente.

La hoja de ruta completa está en `../docs/PLAN_MAESTRO_FINALIZACION.md`.
