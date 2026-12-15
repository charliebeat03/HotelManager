import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, hotelApi, type ApiCurrency, type ApiHotelDetail } from './api';

export default function HotelDetailsModal({ id, onClose }: { id: number; onClose: () => void }) {
  const [hotel, setHotel] = useState<ApiHotelDetail | null>(null);
  const [currencies, setCurrencies] = useState<ApiCurrency[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    Promise.all([hotelApi.detail(id), hotelApi.currencies(id)])
      .then(([hotelData, currencyData]) => {
        if (!active) return;
        setHotel(hotelData);
        setCurrencies(currencyData);
      })
      .catch(cause => { if (active) setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el detalle del hotel.'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id]);

  return <div className="modal-backdrop" role="presentation"><section className="modal" role="dialog" aria-modal="true" aria-labelledby="hotel-detail-title">
    <div className="modal-head"><h2 id="hotel-detail-title">Detalle del hotel</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading && <p role="status">Cargando información del hotel…</p>}
    {error && <div role="alert" className="empty"><p>{error}</p><button className="secondary" onClick={onClose}>Cerrar</button></div>}
    {hotel && <>
      <h3>{hotel.nombre}</h3>
      <dl className="detail-grid">
        <div><dt>Dirección</dt><dd>{hotel.direccion}</dd></div>
        <div><dt>Ciudad y país</dt><dd>{hotel.ciudad}, {hotel.pais}</dd></div>
        <div><dt>Código postal</dt><dd>{hotel.codigo_postal ?? 'No registrado'}</dd></div>
        <div><dt>Teléfono</dt><dd>{hotel.telefono ?? 'No registrado'}</dd></div>
        <div><dt>Email</dt><dd>{hotel.email ?? 'No registrado'}</dd></div>
        <div><dt>Categoría</dt><dd>{hotel.categoria} · {hotel.estrellas} estrellas</dd></div>
        <div><dt>Fecha de apertura</dt><dd>{hotel.fecha_apertura ?? 'No registrada'}</dd></div>
        <div><dt>Estado</dt><dd>{hotel.activo ? 'Activo' : 'Inactivo'}</dd></div>
      </dl>
      <h3>Monedas habilitadas</h3>
      {currencies.length ? <div className="table-wrap"><table><thead><tr><th>Moneda</th><th>Símbolo</th><th>Decimales</th><th>Uso</th></tr></thead><tbody>{currencies.map(currency=><tr key={currency.id_moneda}><td>{currency.codigo_iso} · {currency.nombre}</td><td>{currency.simbolo}</td><td>{currency.decimales}</td><td>{currency.es_principal?'Principal':'Adicional'}</td></tr>)}</tbody></table></div> : <p className="no-results">No hay monedas habilitadas para este hotel.</p>}
    </>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cerrar</button></div>
  </section></div>;
}
