import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, reservationApi, type ApiReservationDetail } from './api';

export default function ReservationDetailsModal({ id, onClose }: { id: number; onClose: () => void }) {
  const [item, setItem] = useState<ApiReservationDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    reservationApi.detail(id)
      .then(result => { if (active) setItem(result); })
      .catch(cause => { if (active) setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el detalle de la reserva.'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id]);

  return <div className="modal-backdrop" role="presentation"><section className="modal" role="dialog" aria-modal="true" aria-labelledby="reservation-detail-title">
    <div className="modal-head"><h2 id="reservation-detail-title">Detalle de reserva</h2><button className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading && <p role="status">Cargando detalle…</p>}
    {error && <p role="alert" className="no-results">{error}</p>}
    {item && <>
      <p><b>{item.codigo_reserva}</b> · {item.hotel}</p>
      <p>Estado: <span className="status info">{item.estado}</span></p>
      <p>Cliente #{item.id_cliente} · Moneda #{item.id_moneda} · Creada: {item.fecha_creacion}</p>
      <h3>Habitaciones</h3>
      <div className="table-wrap"><table><thead><tr><th>Número</th><th>Entrada</th><th>Salida</th><th>Precio/noche</th><th>Estado</th></tr></thead>
        <tbody>{item.rooms.map(room=><tr key={room.id_reserva_habitacion}><td>{room.numero}</td><td>{room.fecha_entrada}</td><td>{room.fecha_salida}</td><td>{room.precio_noche_acordado}</td><td>{room.estado_asignacion}</td></tr>)}</tbody>
      </table></div>
      <h3>Huéspedes</h3>
      <ul>{item.guests.map(guest=><li key={guest.id_persona}>{guest.nombres} {guest.apellidos}{guest.es_titular?' · Titular':''}</li>)}</ul>
      {item.observaciones && <p>Observaciones: {item.observaciones}</p>}
    </>}
    <div className="modal-actions"><button className="secondary" onClick={onClose}>Cerrar</button></div>
  </section></div>;
}
