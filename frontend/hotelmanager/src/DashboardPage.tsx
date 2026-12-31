import { useCallback, useEffect, useState } from 'react';
import { Activity, AlertTriangle, BedDouble, Building2, CalendarCheck, CircleDollarSign, RefreshCw } from 'lucide-react';
import { dashboardApi, type ApiDashboardSummary } from './api';

export default function DashboardPage() {
  const [data, setData] = useState<ApiDashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const load = useCallback(async () => {
    setLoading(true); setError('');
    try { setData(await dashboardApi.summary()); }
    catch (e) { setError(e instanceof Error ? e.message : 'No se pudo cargar el resumen operativo.'); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { void load(); }, [load]);
  const metrics = data ? [
    { label: 'Hoteles activos', value: String(data.hotels_active), note: 'Establecimientos habilitados', icon: Building2 },
    { label: 'Habitaciones ocupadas', value: `${data.rooms_occupied} / ${data.rooms_total}`, note: 'Ocupación real', icon: BedDouble },
    { label: 'Ocupación', value: `${data.occupancy_percent}%`, note: 'Sobre inventario total', icon: Activity },
    { label: 'Llegadas de hoy', value: String(data.arrivals_today), note: 'Reservas confirmadas', icon: CalendarCheck },
    { label: 'Estancias activas', value: String(data.reservations_in_house), note: 'Huéspedes alojados', icon: Building2 },
    { label: 'Incidencias abiertas', value: String(data.open_incidents), note: 'Requieren seguimiento', icon: AlertTriangle },
  ] : [];
  return <section className="live-dashboard">
    <div className="panel-title dashboard-live-heading"><div><h2>Indicadores en tiempo real</h2><p>Datos consultados directamente desde la base de datos del hotel.</p></div><button className="secondary" onClick={() => void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
    {error && <div className="panel empty" role="alert"><AlertTriangle size={22}/><p>{error}</p><button className="secondary" onClick={() => void load()}>Reintentar</button></div>}
    {loading && !data ? <div className="panel empty">Cargando indicadores reales…</div> : data && <>
      <div className="metrics live-metrics">{metrics.map(item => <section className="metric" key={item.label}><div className="metric-top"><span>{item.label}</span><i><item.icon size={18}/></i></div><strong>{item.value}</strong><small>{item.note}</small></section>)}</div>
      <div className="dashboard-grid">
        <section className="panel"><div className="panel-title"><div><h2>Facturación del mes</h2><p>Importes por moneda, sin mezclar divisas.</p></div><CircleDollarSign size={20}/></div>
          {data.monthly_revenue_by_currency.length ? data.monthly_revenue_by_currency.map(item => <div className="revenue-line" key={item.moneda}><b>{item.moneda}</b><strong>{new Intl.NumberFormat('es-ES',{minimumFractionDigits:2,maximumFractionDigits:2}).format(Number(item.total))}</strong></div>) : <p className="no-results">Todavía no hay pagos aplicados este mes.</p>}
        </section>
        <section className="panel"><div className="panel-title"><div><h2>Estado de reservas</h2><p>Distribución actual</p></div></div>
          <div className="reservation-stat"><span>Pendientes</span><b>{data.reservations_pending}</b></div>
          <div className="reservation-stat"><span>Confirmadas</span><b>{data.reservations_confirmed}</b></div>
          <div className="reservation-stat"><span>En estancia</span><b>{data.reservations_in_house}</b></div>
        </section>
      </div>
      <section className="panel table-panel"><div className="panel-title"><div><h2>Reservas recientes</h2><p>Últimos movimientos registrados.</p></div></div>
        <div className="table-wrap"><table><thead><tr><th>Localizador</th><th>Hotel</th><th>Estado</th><th>Entrada</th><th>Salida</th></tr></thead><tbody>
          {data.recent_reservations.map(item => <tr key={item.id_reserva}><td className="ref">{item.codigo_reserva}</td><td>{item.hotel}</td><td><span className="status info">{item.estado}</span></td><td>{item.proxima_entrada ? new Date(item.proxima_entrada).toLocaleDateString('es-ES') : '—'}</td><td>{item.ultima_salida ? new Date(item.ultima_salida).toLocaleDateString('es-ES') : '—'}</td></tr>)}
        </tbody></table>{data.recent_reservations.length === 0 && <p className="no-results">No hay reservas registradas.</p>}</div>
      </section>
    </>}
  </section>;
}
