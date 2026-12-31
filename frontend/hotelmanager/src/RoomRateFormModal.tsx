import { useEffect,useState } from 'react';
import { X } from 'lucide-react';
import { ApiError,catalogApi,hotelApi,type ApiCurrency,type ApiRoomType } from './api';

export default function RoomRateFormModal({hotelId,onClose,onSaved}:{hotelId:number;onClose:()=>void;onSaved:()=>void}){
 const [types,setTypes]=useState<ApiRoomType[]>([]);const [currencies,setCurrencies]=useState<ApiCurrency[]>([]);
 const [typeId,setTypeId]=useState('');const [currencyId,setCurrencyId]=useState('');
 const [price,setPrice]=useState('0.00');const [start,setStart]=useState('');const [end,setEnd]=useState('');
 const [loading,setLoading]=useState(true);const [saving,setSaving]=useState(false);const [error,setError]=useState('');
 useEffect(()=>{let active=true;Promise.all([catalogApi.roomTypes(),hotelApi.currencies(hotelId)]).then(([t,c])=>{if(!active)return;setTypes(t);setCurrencies(c);if(t[0])setTypeId(String(t[0].id_tipo_habitacion));const main=c.find(x=>x.es_principal)??c[0];if(main)setCurrencyId(String(main.id_moneda));}).catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudieron cargar tipos y monedas.')}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[hotelId]);
 async function submit(e:React.FormEvent<HTMLFormElement>){e.preventDefault();if(end&&end<start){setError('La fecha final no puede ser anterior al inicio.');return}setSaving(true);setError('');try{await catalogApi.createRoomRate(hotelId,{id_tipo_habitacion:Number(typeId),id_moneda:Number(currencyId),precio_noche:price,fecha_inicio:start,fecha_fin:end||null});onSaved();onClose();}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo crear la tarifa.')}finally{setSaving(false)}}
 return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="rate-form-title" onSubmit={submit}>
  <div className="modal-head"><h2 id="rate-form-title">Nueva tarifa de habitación</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
  {loading?<p role="status">Cargando datos…</p>:<>
   <label>Tipo de habitación<select required value={typeId} onChange={e=>setTypeId(e.target.value)}><option value="">Seleccionar tipo</option>{types.map(t=><option key={t.id_tipo_habitacion} value={t.id_tipo_habitacion}>{t.nombre}</option>)}</select></label>
   <label>Moneda<select required value={currencyId} onChange={e=>setCurrencyId(e.target.value)}><option value="">Seleccionar moneda</option>{currencies.map(c=><option key={c.id_moneda} value={c.id_moneda}>{c.codigo_iso} · {c.nombre}</option>)}</select></label>
   <label>Precio por noche<input required type="number" min="0" step="0.01" value={price} onChange={e=>setPrice(e.target.value)}/></label>
   <div className="form-row"><label>Vigente desde<input required type="date" value={start} onChange={e=>setStart(e.target.value)}/></label><label>Vigente hasta<input type="date" min={start||undefined} value={end} onChange={e=>setEnd(e.target.value)}/></label></div>
  </>}
  {error&&<p role="alert" className="no-results">{error}</p>}
  <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={loading||saving||!types.length||!currencies.length}>{saving?'Guardando…':'Crear tarifa'}</button></div>
 </form></div>;
}
