import { useEffect, useMemo, useState } from 'react';
import { CalendarDays, RefreshCw, Search } from 'lucide-react';
import { ApiError, reservationApi, type ApiReservation } from './api';
import ReservationCreateModal from './ReservationCreateModal';
import ReservationDetailsModal from './ReservationDetailsModal';

export default function ReservationsPage() {
  const [items, setItems] = useState<ApiReservation[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [detailId, setDetailId] = useState<number | null>(null);

  async function loadReservations() {
    setLoading(true);
    setError('');
    try {
      setItems(await reservationApi.list({ limit: 200, offset: 0 }));
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'No se pudieron cargar las reservas.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void loadReservations(); }, []);
  const filtered = useMemo(() => items.filter(item =>
    [item.codigo_reserva, item.hotel, item.estado, String(item.id_cliente)].join(' ').toLowerCase().includes(search.toLowerCase()),
  ), [items, search]);

  return <section className="panel table-panel">
    <div className="panel-title">
      <div><h2>Reservas</h2><p>{filtered.length} reservas devueltas por la API</p></div>
      <div><button className="primary" onClick={() => setShowCreate(true)}>Nueva reserva</button> <button className="secondary" onClick={() => void loadReservations()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
    </div>
    <label className="search"><Search size={16}/><input aria-label="Buscar reservas" placeholder="Código, hotel, estado o ID de cliente" value={search} onChange={event => setSearch(event.target.value)}/></label>
    {loading && <p className="no-results" role="status">Cargando reservas…</p>}
    {error && <div className="empty" role="alert"><p>{error}</p><button className="secondary" onClick={() => void loadReservations()}>Reintentar</button></div>}
    {!loading && !error && filtered.length === 0 && <div className="empty"><CalendarDays size={30}/><p>No hay reservas que coincidan con la búsqueda.</p></div>}
    {filtered.length > 0 && <div className="table-wrap"><table>
      <thead><tr><th>Código</th><th>Hotel</th><th>ID cliente</th><th>Moneda</th><th>Fecha de creación</th><th>Estado</th><th>Detalle</th></tr></thead>
      <tbody>{filtered.map(item => <tr key={item.id_reserva}>
        <td className="ref">{item.codigo_reserva}</td><td>{item.hotel}</td><td>{item.id_cliente}</td>
        <td>{item.id_moneda}</td><td>{item.fecha_creacion}</td><td><span className="status info">{item.estado}</span></td>
        <td><button className="text-btn" onClick={() => setDetailId(item.id_reserva)}>Ver detalle</button></td>
      </tr>)}</tbody>
    </table></div>}
  {showCreate && <ReservationCreateModal onClose={() => setShowCreate(false)} onCreated={() => { void loadReservations(); }}/>}
  {detailId !== null && <ReservationDetailsModal id={detailId} onClose={() => setDetailId(null)}/>}
  </section>;
}
