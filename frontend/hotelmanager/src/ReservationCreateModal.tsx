import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, clientApi, hotelApi, reservationApi, type ApiClient, type ApiCurrency, type ApiHotel, type ApiRoom } from './api';

export default function ReservationCreateModal({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [hotels, setHotels] = useState<ApiHotel[]>([]);
  const [clients, setClients] = useState<ApiClient[]>([]);
  const [rooms, setRooms] = useState<ApiRoom[]>([]);
  const [currencies, setCurrencies] = useState<ApiCurrency[]>([]);
  const [hotelId, setHotelId] = useState('');
  const [clientId, setClientId] = useState('');
  const [personId, setPersonId] = useState('');
  const [roomId, setRoomId] = useState('');
  const [currencyId, setCurrencyId] = useState('');
  const [code, setCode] = useState('');
  const [checkIn, setCheckIn] = useState('');
  const [checkOut, setCheckOut] = useState('');
  const [price, setPrice] = useState('0.00');
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    Promise.all([hotelApi.list({ active: true, limit: 200, offset: 0 }), clientApi.list({ tipo_cliente: 'PERSONA', limit: 200, offset: 0 })])
      .then(([hotelRows, clientRows]) => {
        if (!active) return;
        setHotels(hotelRows);
        setClients(clientRows.filter(client => client.persona !== null));
        if (hotelRows[0]) setHotelId(String(hotelRows[0].id_hotel));
      })
      .catch(cause => setError(cause instanceof ApiError ? cause.message : 'No se pudieron cargar los datos necesarios.'))
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!hotelId) { setRooms([]); setCurrencies([]); return; }
    let active = true;
    setRoomId(''); setCurrencyId('');
    Promise.all([hotelApi.rooms(Number(hotelId)), hotelApi.currencies(Number(hotelId))])
      .then(([roomRows, currencyRows]) => {
        if (!active) return;
        setRooms(roomRows);
        setCurrencies(currencyRows);
        if (roomRows[0]) setRoomId(String(roomRows[0].id_habitacion));
        const main = currencyRows.find(currency => currency.es_principal) ?? currencyRows[0];
        if (main) setCurrencyId(String(main.id_moneda));
      })
      .catch(cause => { if (active) setError(cause instanceof ApiError ? cause.message : 'No se pudieron cargar habitaciones y monedas.'); });
    return () => { active = false; };
  }, [hotelId]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!hotelId || !clientId || !personId || !roomId || !currencyId) {
      setError('Completa hotel, cliente, huésped, habitación y moneda.');
      return;
    }
    if (checkOut <= checkIn) {
      setError('La salida debe ser posterior a la entrada.');
      return;
    }
    setSaving(true); setError('');
    try {
      await reservationApi.create({
        id_hotel: Number(hotelId), id_cliente: Number(clientId), id_moneda: Number(currencyId),
        codigo_reserva: code.trim(), observaciones: notes.trim() || null,
        rooms: [{ id_habitacion: Number(roomId), fecha_entrada: checkIn, fecha_salida: checkOut, precio_noche_acordado: price }],
        guests: [{ id_persona: Number(personId), es_titular: true }],
        assignments: [{ id_habitacion: Number(roomId), id_persona: Number(personId) }],
      });
      onCreated(); onClose();
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'No se pudo crear la reserva.');
    } finally { setSaving(false); }
  }

  return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="reservation-create-title" onSubmit={submit}>
    <div className="modal-head"><h2 id="reservation-create-title">Nueva reserva</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading ? <p role="status">Cargando hoteles y clientes…</p> : <>
      <label>Hotel<select required value={hotelId} onChange={event => setHotelId(event.target.value)}><option value="">Seleccionar hotel</option>{hotels.map(hotel => <option key={hotel.id_hotel} value={hotel.id_hotel}>{hotel.nombre}</option>)}</select></label>
      <label>Cliente<select required value={clientId} onChange={event => { const value=event.target.value; setClientId(value); const client=clients.find(item=>item.id_cliente===Number(value)); setPersonId(client?.persona?.id_persona ? String(client.persona.id_persona) : ''); }}><option value="">Seleccionar cliente persona</option>{clients.map(client => <option key={client.id_cliente} value={client.id_cliente}>{client.persona?.nombres} {client.persona?.apellidos}</option>)}</select></label>
      <label>Huésped titular<select required value={personId} onChange={event => setPersonId(event.target.value)}><option value="">Seleccionar huésped</option>{clients.filter(client=>client.persona).map(client=><option key={client.persona!.id_persona} value={client.persona!.id_persona}>{client.persona!.nombres} {client.persona!.apellidos}</option>)}</select></label>
      <label>Habitación<select required value={roomId} onChange={event => setRoomId(event.target.value)}><option value="">Seleccionar habitación</option>{rooms.map(room=><option key={room.id_habitacion} value={room.id_habitacion}>{room.numero} · {room.tipo} · {room.estado}</option>)}</select></label>
      <label>Moneda<select required value={currencyId} onChange={event => setCurrencyId(event.target.value)}><option value="">Seleccionar moneda</option>{currencies.map(currency=><option key={currency.id_moneda} value={currency.id_moneda}>{currency.codigo_iso} · {currency.nombre}</option>)}</select></label>
      <label>Código de reserva<input required minLength={3} maxLength={20} value={code} onChange={event=>setCode(event.target.value)} placeholder="HM-2026-0001"/></label>
      <div className="form-row"><label>Entrada<input required type="date" value={checkIn} onChange={event=>setCheckIn(event.target.value)}/></label><label>Salida<input required type="date" min={checkIn||undefined} value={checkOut} onChange={event=>setCheckOut(event.target.value)}/></label></div>
      <label>Precio por noche<input required type="number" min="0" step="0.01" value={price} onChange={event=>setPrice(event.target.value)}/></label>
      <label>Observaciones (opcional)<input value={notes} onChange={event=>setNotes(event.target.value)}/></label>
    </>}
    {error && <p role="alert" className="no-results">{error}</p>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={loading||saving||hotels.length===0||clients.length===0}>{saving?'Guardando…':'Crear reserva'}</button></div>
  </form></div>;
}
