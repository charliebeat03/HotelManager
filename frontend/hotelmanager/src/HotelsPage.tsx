import { useEffect, useState } from 'react';
import { Building2, RefreshCw, Plus, Pencil } from 'lucide-react';
import { ApiError, hotelApi, type ApiHotel } from './api';
import HotelDetailsModal from './HotelDetailsModal';
import HotelFormModal from './HotelFormModal';

export default function HotelsPage() {
  const [hotels,setHotels]=useState<ApiHotel[]>([]);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState('');
  const [detailId,setDetailId]=useState<number|null>(null);
  const [editId,setEditId]=useState<number|null>(null);
  const [creating,setCreating]=useState(false);

  async function loadHotels(){
    setLoading(true);setError('');
    try{setHotels(await hotelApi.list({limit:200,offset:0}));}
    catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudieron cargar los hoteles.');}
    finally{setLoading(false);}
  }
  useEffect(()=>{void loadHotels();},[]);

  return <section className="panel table-panel">
    <div className="panel-title">
      <div><h2>Establecimientos</h2><p>{hotels.length} hoteles registrados en la API</p></div>
      <div><button className="primary" onClick={()=>setCreating(true)}><Plus size={15}/> Nuevo hotel</button> <button className="secondary" onClick={()=>void loadHotels()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
    </div>
    {loading&&<p className="no-results" role="status">Cargando hoteles…</p>}
    {error&&<div className="empty" role="alert"><p>{error}</p><button className="secondary" onClick={()=>void loadHotels()}>Reintentar</button></div>}
    {!loading&&!error&&hotels.length===0&&<div className="empty"><Building2 size={30}/><p>No hay hoteles registrados.</p></div>}
    <div className="hotel-grid">{hotels.map(hotel=><article className="hotel-card" key={hotel.id_hotel}>
      <div className="hotel-symbol"><Building2/></div>
      <span className={hotel.activo?'status good':'status muted'}>{hotel.activo?'Activo':'Inactivo'}</span>
      <h3>{hotel.nombre}</h3><p>{hotel.ciudad}, {hotel.pais}</p>
      <div className="hotel-foot"><span>{hotel.categoria}</span><b>{hotel.estrellas} estrellas</b></div>
      <div className="hotel-actions"><button className="text-btn" onClick={()=>setDetailId(hotel.id_hotel)}>Ver detalle y monedas</button><button className="text-btn" onClick={()=>setEditId(hotel.id_hotel)}><Pencil size={14}/> Editar</button></div>
    </article>)}</div>
    {detailId!==null&&<HotelDetailsModal id={detailId} onClose={()=>setDetailId(null)}/>}
    {creating&&<HotelFormModal onClose={()=>setCreating(false)} onSaved={()=>void loadHotels()}/>}
    {editId!==null&&<HotelFormModal id={editId} onClose={()=>setEditId(null)} onSaved={()=>void loadHotels()}/>}
  </section>;
}
