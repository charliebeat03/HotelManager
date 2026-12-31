import { useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { ApiError, healthApi, type ApiHealth } from './api';

export default function ApiHealthIndicator() {
  const [health, setHealth] = useState<ApiHealth | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function check() {
    setLoading(true);
    setError('');
    try {
      setHealth(await healthApi.get());
    } catch (cause) {
      setHealth(null);
      setError(cause instanceof ApiError ? cause.message : 'API no disponible');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void check(); }, []);

  const connected = health?.status === 'ok' && health.database === 'connected';
  const degraded = health?.status === 'degraded' || health?.database === 'unavailable';
  const label = loading ? 'Comprobando API' : connected ? 'API y base de datos conectadas' : degraded ? 'API sin conexión a base de datos' : 'API no disponible';

  return <div className="api-health" aria-live="polite">
    <span className={loading ? 'health-dot pending' : connected ? 'health-dot connected' : 'health-dot disconnected'}/>
    <span>{label}</span>
    {error && <span className="health-error" title={error}>· Error</span>}
    <button type="button" className="icon-btn health-refresh" onClick={() => void check()} disabled={loading} aria-label="Comprobar conexión de API"><RefreshCw size={14}/></button>
  </div>;
}
