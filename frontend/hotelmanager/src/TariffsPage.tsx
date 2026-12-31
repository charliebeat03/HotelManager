import { useEffect,useState } from 'react';
import { Plus,RefreshCw,Save } from 'lucide-react';
import { ApiError,catalogApi,hotelApi,type ApiHotel,type ApiRoomRate,type ApiRoomType,type ApiCurrency } from './api';
import RoomRateFormModal from './RoomRateFormModal';

export default function TariffsPage(){
 const [hotels,setHotels]=useState<ApiHotel[]>([]);const [hotelId,setHotelId]=useState('');
 const [rates,setRates]=useState<ApiRoomRate[]>([]);const [types,setTypes]=useState<ApiRoomType[]>([]);const [currencies,setCurrencies]=useState<ApiCurrency[]>([]);
 const today=new Date().toISOString().slice(0,10);\n const [drafts,setDrafts]=useState<Record<number,string>>({});const [loading,setLoading]=useState(false);const [saving,setSaving]=useState<number|null>(null);
 const [error,setError]=useState('');const [creating,setCreating]=useState(false);
 async function load(selected=hotelId){
  setLoading(true);setError('');
  try{
   const hs=hotels.length?hotels:await hotelApi.list({active:true,limit:200,offset:0});
   setHotels(hs);const id=selected||String(hs[0]?.id_hotel??'');if(!id){setRates([]);return}
   setHotelId(id);
   const [rs,ts,cs]=await Promise.all([catalogApi.roomRates(Number(id)),catalogApi.roomTypes(),hotelApi.currencies(Number(id))]);
   setRates(rs);setTypes(ts);setCurrencies(cs);setDrafts(Object.fromEntries(rs.map(r=>[r.id_tarifa_habitacion,r.precio_noche])));
  }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudieron cargar las tarifas.')}
  finally{setLoading(false)}
 }
 useEffect(()=>{void load('')},[]);
 async function save(rate:ApiRoomRate){
  setSaving(rate.id_tarifa_habitacion);setError('');
  try{await catalogApi.updateRoomRate(Number(hotelId),rate.id_tarifa_habitacion,{precio_noche:drafts[rate.id_tarifa_habitacion]});await load(hotelId);}
  catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo actualizar la tarifa.')}
  finally{setSaving(null)}
 }
 return <section className="panel table-panel">
  <div className="panel-title"><div><h2>Tarifas de habitaciones</h2><p>{rates.length} tarifas del hotel · solo se corrigen tramos futuros</p></div><div><button className="primary" disabled={!hotelId} onClick={()=>setCreating(true)}><Plus size={15}/> Nueva tarifa</button> <button className="secondary" onClick={()=>void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div></div>
  <div className="table-filters"><label>Hotel<select value={hotelId} onChange={e=>{setHotelId(e.target.value);void load(e.target.value)}}><option value="">Seleccionar hotel</option>{hotels.map(h=><option key={h.id_hotel} value={h.id_hotel}>{h.nombre}</option>)}</select></label></div>
  {loading&&<p className="no-results" role="status">Cargando tarifas…</p>}{error&&<p role="alert" className="no-results">{error}</p>}
  {!loading&&!error&&rates.length===0&&<div className="empty"><p>No hay tarifas registradas para este hotel.</p></div>}
  {rates.length>0&&<div className="table-wrap"><table><thead><tr><th>Tipo de habitación</th><th>Moneda</th><th>Precio/noche</th><th>Desde</th><th>Hasta</th><th>Acción</th></tr></thead><tbody>{rates.map(rate=><tr key={rate.id_tarifa_habitacion}>
   <td>{types.find(t=>t.id_tipo_habitacion===rate.id_tipo_habitacion)?.nombre??('Tipo #'+rate.id_tipo_habitacion)}</td>
   <td>{currencies.find(c=>c.id_moneda===rate.id_moneda)?.codigo_iso??('Moneda #'+rate.id_moneda)}</td>
   <td><input className="table-input" aria-label="Precio por noche" type="number" min="0" step="0.01" disabled={rate.fecha_inicio<=today} value={drafts[rate.id_tarifa_habitacion]??rate.precio_noche} onChange={e=>setDrafts(current=>({...current,[rate.id_tarifa_habitacion]:e.target.value}))}/></td>
   <td>{rate.fecha_inicio}</td><td>{rate.fecha_fin??'Sin fecha final'}</td>
   <td><button className="text-btn" disabled={saving===rate.id_tarifa_habitacion||rate.fecha_inicio<=today} onClick={()=>void save(rate)}><Save size={14}/> Guardar precio</button></td>
  </tr>)}</tbody></table></div>}
  {creating&&<RoomRateFormModal hotelId={Number(hotelId)} onClose={()=>setCreating(false)} onSaved={()=>void load(hotelId)}/>}
 </section>;
}
