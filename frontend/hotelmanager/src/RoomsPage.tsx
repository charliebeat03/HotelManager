import { useEffect, useState } from 'react';
import { BedDouble, RefreshCw, Plus, Pencil } from 'lucide-react';
import { ApiError, hotelApi, type ApiHotel, type ApiRoom } from './api';
import RoomFormModal from './RoomFormModal';
import RoomTypeFormModal from './RoomTypeFormModal';

type RoomRow=ApiRoom&{hotelName:string;hotelId:number};
export default function RoomsPage(){
  const [rooms,setRooms]=useState<RoomRow[]>([]);
  const [hotels,setHotels]=useState<ApiHotel[]>([]);
  const [hotelId,setHotelId]=useState('');
  const [loading,setLoading]=useState(false);const [error,setError]=useState('');
  const [create,setCreate]=useState(false);const [createType,setCreateType]=useState(false);const [editing,setEditing]=useState<RoomRow|null>(null);

  async function loadRooms(selectedHotel=hotelId){
    setLoading(true);setError('');
    try{
      const hotelRows=await hotelApi.list({active:true,limit:200,offset:0});setHotels(hotelRows);
      const visible=selectedHotel?hotelRows.filter(h=>h.id_hotel===Number(selectedHotel)):hotelRows;
      const grouped=await Promise.all(visible.map(async hotel=>(await hotelApi.rooms(hotel.id_hotel)).map(room=>({...room,hotelName:hotel.nombre,hotelId:hotel.id_hotel}))));
      setRooms(grouped.flat());
    }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cargar el inventario de habitaciones.')}
    finally{setLoading(false)}
  }
  useEffect(()=>{void loadRooms('')},[]);

  const createHotelId=hotelId?Number(hotelId):hotels[0]?.id_hotel;
  return <section className="panel table-panel">
    <div className="panel-title"><div><h2>Inventario de habitaciones</h2><p>{rooms.length} habitaciones devueltas por la API</p></div>
      <div><button className="primary" onClick={()=>setCreate(true)} disabled={!createHotelId}><Plus size={15}/> Nueva habitación</button> <button className="secondary" onClick={()=>setCreateType(true)}><Plus size={15}/> Nuevo tipo</button> <button className="secondary" onClick={()=>void loadRooms()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
    </div>
    <div className="table-filters"><label>Hotel<select value={hotelId} onChange={event=>{setHotelId(event.target.value);void loadRooms(event.target.value)}}><option value="">Todos los hoteles</option>{hotels.map(h=><option key={h.id_hotel} value={h.id_hotel}>{h.nombre}</option>)}</select></label></div>
    {loading&&<p className="no-results" role="status">Cargando habitaciones…</p>}
    {error&&<div className="empty" role="alert"><p>{error}</p><button className="secondary" onClick={()=>void loadRooms()}>Reintentar</button></div>}
    {!loading&&!error&&rooms.length===0&&<div className="empty"><BedDouble size={30}/><p>No hay habitaciones registradas en los hoteles activos.</p></div>}
    {rooms.length>0&&<div className="table-wrap"><table><thead><tr><th>Hotel</th><th>Número</th><th>Tipo</th><th>Piso</th><th>Capacidad</th><th>Estado</th><th>Acción</th></tr></thead>
      <tbody>{rooms.map(room=><tr key={room.id_habitacion}><td>{room.hotelName}</td><td className="ref">{room.numero}</td><td>{room.tipo}</td><td>{room.piso??'—'}</td><td>{room.capacidad_maxima}</td><td><span className="status info">{room.estado}</span></td><td><button className="text-btn" onClick={()=>setEditing(room)}><Pencil size={14}/> Editar</button></td></tr>)}</tbody>
    </table></div>}
    {createType&&<RoomTypeFormModal onClose={()=>setCreateType(false)} onSaved={()=>void loadRooms()}/>}{create&&createHotelId&&<RoomFormModal hotelId={createHotelId} onClose={()=>setCreate(false)} onSaved={()=>void loadRooms()}/>}
    {editing&&<RoomFormModal hotelId={editing.hotelId} room={editing} onClose={()=>setEditing(null)} onSaved={()=>void loadRooms()}/>}
  </section>;
}
