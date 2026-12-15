import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, clientApi, type ApiClient } from './api';

export default function ClientDetailsModal({ id, onClose }: { id: number; onClose: () => void }) {
  const [client, setClient] = useState<ApiClient | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    clientApi.detail(id)
      .then(result => { if (active) setClient(result); })
      .catch(cause => { if (active) setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el cliente.'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id]);

  const person = client?.persona;
  const company = client?.empresa;
  return <div className="modal-backdrop" role="presentation"><section className="modal" role="dialog" aria-modal="true" aria-labelledby="client-detail-title">
    <div className="modal-head"><h2 id="client-detail-title">Detalle del cliente</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading && <p role="status">Cargando información del cliente…</p>}
    {error && <div role="alert" className="empty"><p>{error}</p><button className="secondary" onClick={() => { setLoading(true); setError(''); clientApi.detail(id).then(setClient).catch(cause => setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el cliente.')).finally(() => setLoading(false)); }}>Reintentar</button></div>}
    {client && <>
      <p><span className="status info">{client.tipo_cliente}</span> · Registro #{client.id_cliente}</p>
      {person && <>
        <h3>{person.nombres} {person.apellidos}</h3>
        <dl className="detail-grid">
          <div><dt>Documento</dt><dd>{person.tipo_documento} · {person.numero_documento}</dd></div>
          <div><dt>Fecha de nacimiento</dt><dd>{person.fecha_nacimiento ?? 'No registrada'}</dd></div>
          <div><dt>País de nacionalidad (ID)</dt><dd>{person.id_pais_nacionalidad ?? 'No registrado'}</dd></div>
          <div><dt>Email</dt><dd>{person.email ?? 'No registrado'}</dd></div>
          <div><dt>Teléfono</dt><dd>{person.telefono ?? 'No registrado'}</dd></div>
        </dl>
      </>}
      {company && <>
        <h3>{company.razon_social}</h3>
        <dl className="detail-grid">
          <div><dt>Identificador fiscal</dt><dd>{company.identificador_fiscal}</dd></div>
          <div><dt>Email</dt><dd>{company.email ?? 'No registrado'}</dd></div>
          <div><dt>Teléfono</dt><dd>{company.telefono ?? 'No registrado'}</dd></div>
          <div><dt>Dirección</dt><dd>{company.direccion ?? 'No registrada'}</dd></div>
          <div><dt>Ciudad (ID)</dt><dd>{company.id_ciudad ?? 'No registrada'}</dd></div>
        </dl>
      </>}
      <p className="detail-muted">Fecha de registro: {client.fecha_registro}</p>
    </>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cerrar</button></div>
  </section></div>;
}
