import { useEffect, useState } from 'react';
import { BedDouble, RefreshCw } from 'lucide-react';
import { ApiError, hotelApi, type ApiHotel, type ApiRoom } from './api';

type RoomRow = ApiRoom & { hotelName: string };
export default function RoomsPage() {
  const [rooms, setRooms] = useState<RoomRow[]>([]);
  const [hotels, setHotels] = useState<ApiHotel[]>([]);
  const [hotelId, setHotelId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function loadRooms(selectedHotel = hotelId) {
    setLoading(true);
    setError('');
    try {
      const hotels = await hotelApi.list({ active: true, limit: 200, offset: 0 });
      setHotels(hotels);
      const visibleHotels = selectedHotel ? hotels.filter(hotel => hotel.id_hotel === Number(selectedHotel)) : hotels;
      const grouped = await Promise.all(visibleHotels.map(async hotel =>
        (await hotelApi.rooms(hotel.id_hotel)).map(room => ({ ...room, hotelName: hotel.nombre })),
      ));
      setRooms(grouped.flat());
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'No se pudo cargar el inventario de habitaciones.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void loadRooms(''); }, []);

  return <section className="panel table-panel">
    <div className="panel-title">
      <div><h2>Inventario de habitaciones</h2><p>{rooms.length} habitaciones devueltas por la API</p></div>
      <button className="secondary" onClick={() => void loadRooms()} disabled={loading}><RefreshCw size={15}/> Actualizar</button>
    </div>
    <div className="table-filters"><label>Hotel<select value={hotelId} onChange={event => { setHotelId(event.target.value); void loadRooms(event.target.value); }}><option value="">Todos los hoteles</option>{hotels.map(hotel => <option key={hotel.id_hotel} value={hotel.id_hotel}>{hotel.nombre}</option>)}</select></label></div>
    {loading && <p className="no-results" role="status">Cargando habitaciones…</p>}
    {error && <div className="empty" role="alert"><p>{error}</p><button className="secondary" onClick={() => void loadRooms()}>Reintentar</button></div>}
    {!loading && !error && rooms.length === 0 && <div className="empty"><BedDouble size={30}/><p>No hay habitaciones registradas en los hoteles activos.</p></div>}
    {rooms.length > 0 && <div className="table-wrap"><table>
      <thead><tr><th>Hotel</th><th>Número</th><th>Tipo</th><th>Piso</th><th>Capacidad</th><th>Estado</th></tr></thead>
      <tbody>{rooms.map(room => <tr key={room.id_habitacion}>
        <td>{room.hotelName}</td><td className="ref">{room.numero}</td><td>{room.tipo}</td>
        <td>{room.piso ?? '—'}</td><td>{room.capacidad_maxima}</td>
        <td><span className="status info">{room.estado}</span></td>
      </tr>)}</tbody>
    </table></div>}
  </section>;
}
