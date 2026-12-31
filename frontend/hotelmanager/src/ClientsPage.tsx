import { useEffect, useState } from 'react';
import { Search, RefreshCw, Building2, UserRound } from 'lucide-react';
import { ApiError, clientApi, type ApiClient } from './api';
import ClientCreateModal from './ClientCreateModal';
import ClientDetailsModal from './ClientDetailsModal';

export default function ClientsPage() {
  const [items, setItems] = useState<ApiClient[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [detailId, setDetailId] = useState<number | null>(null);
  const apiEnabled = import.meta.env.VITE_DATA_MODE === 'api';

  async function loadClients(term = search) {
    setLoading(true);
    setError('');
    try {
      const result = await clientApi.list({ q: term.trim() || undefined, limit: 100, offset: 0 });
      setItems(result);
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el directorio de clientes.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (apiEnabled) void loadClients('');
  }, [apiEnabled]);

  if (!apiEnabled) {
    return <section className="panel empty">
      <UserRound size={34}/>
      <h2>Directorio de clientes</h2>
      <p>Esta vista consulta el endpoint real de clientes. Para utilizarla, configura VITE_DATA_MODE=api y VITE_API_BASE_URL en el entorno local.</p>
    </section>;
  }

  return <section className="panel table-panel">
    <div className="panel-title">
      <div><h2>Directorio de clientes</h2><p>{items.length} registros cargados desde la API</p></div>
      <div><button className="primary" onClick={() => setShowCreate(true)}>Nuevo cliente</button> <button className="secondary" onClick={() => void loadClients()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
    </div>
    <form className="search" onSubmit={event => { event.preventDefault(); void loadClients(); }}>
      <Search size={16}/>
      <input aria-label="Buscar clientes" placeholder="Nombre, documento o empresa" value={search} onChange={event => setSearch(event.target.value)}/>
      <button className="text-btn" type="submit">Buscar</button>
    </form>
    {loading && <p className="no-results" role="status">Cargando clientes…</p>}
    {error && <div className="empty" role="alert"><p>{error}</p><button className="secondary" onClick={() => void loadClients()}>Reintentar</button></div>}
    {!loading && !error && items.length === 0 && <p className="no-results">No hay clientes para mostrar.</p>}
    {items.length > 0 && <div className="table-wrap"><table>
      <thead><tr><th>Tipo</th><th>Nombre / Razón social</th><th>Documento / Identificador</th><th>Email</th><th>Teléfono</th><th>Registro</th><th>Detalle</th></tr></thead>
      <tbody>{items.map(client => <tr key={client.id_cliente}>
        <td><span className="status info">{client.tipo_cliente}</span></td>
        <td>{client.persona ? `${client.persona.nombres} ${client.persona.apellidos}` : <><Building2 size={14}/> {client.empresa?.razon_social ?? '—'}</>}</td>
        <td>{client.persona?.numero_documento ?? client.empresa?.identificador_fiscal ?? '—'}</td>
        <td>{client.persona?.email ?? client.empresa?.email ?? '—'}</td>
        <td>{client.persona?.telefono ?? client.empresa?.telefono ?? '—'}</td>
        <td>{client.fecha_registro}</td>
        <td><button className="text-btn" onClick={() => setDetailId(client.id_cliente)}>Ver detalle</button></td>
      </tr>)}</tbody>
    </table></div>}
  {showCreate && <ClientCreateModal onClose={() => setShowCreate(false)} onCreated={() => { void loadClients(''); }}/>}
  {detailId !== null && <ClientDetailsModal id={detailId} onClose={() => setDetailId(null)}/ >}
  </section>;
}
