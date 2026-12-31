import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, catalogApi, type ApiRoom, type ApiRoomState, type ApiRoomType } from './api';

const states:ApiRoomState[]=['DISPONIBLE','OCUPADA','LIMPIEZA','MANTENIMIENTO','FUERA_DE_SERVICIO'];
export default function RoomFormModal({hotelId,room,onClose,onSaved}:{hotelId:number;room?:ApiRoom;onClose:()=>void;onSaved:()=>void}){
  const [types,setTypes]=useState<ApiRoomType[]>([]);
  const [typeId,setTypeId]=useState(room?String(room.id_tipo_habitacion):'');
  const [number,setNumber]=useState(room?String(room.numero):'');
  const [floor,setFloor]=useState(room?.piso==null?'':String(room.piso));
  const [state,setState]=useState<ApiRoomState>((room?.estado as ApiRoomState)||'DISPONIBLE');
  const [saving,setSaving]=useState(false);const [loading,setLoading]=useState(true);const [error,setError]=useState('');
  useEffect(()=>{let active=true;catalogApi.roomTypes().then(rows=>{if(active){setTypes(rows);if(!room&&rows[0])setTypeId(String(rows[0].id_tipo_habitacion));}}).catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudieron cargar los tipos de habitación.')}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[room]);
  async function submit(event:React.FormEvent<HTMLFormElement>){event.preventDefault();setSaving(true);setError('');try{
    const payload={id_tipo_habitacion:Number(typeId),numero:number.trim(),piso:floor===''?null:Number(floor),estado:state};
    if(room)await catalogApi.updateRoom(hotelId,room.id_habitacion,payload);else await catalogApi.createRoom(hotelId,payload);
    onSaved();onClose();
  }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo guardar la habitación.')}finally{setSaving(false)}}
  return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="room-form-title" onSubmit={submit}>
    <div className="modal-head"><h2 id="room-form-title">{room?'Editar habitación':'Nueva habitación'}</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading?<p role="status">Cargando tipos…</p>:<>
      <label>Tipo de habitación<select required value={typeId} onChange={e=>setTypeId(e.target.value)}><option value="">Seleccionar tipo</option>{types.map(t=><option key={t.id_tipo_habitacion} value={t.id_tipo_habitacion}>{t.nombre} · {t.capacidad_maxima} huéspedes</option>)}</select></label>
      <div className="form-row"><label>Número<input required maxLength={10} value={number} onChange={e=>setNumber(e.target.value)}/></label><label>Piso<input type="number" value={floor} onChange={e=>setFloor(e.target.value)}/></label></div>
      <label>Estado<select value={state} onChange={e=>setState(e.target.value as ApiRoomState)}>{states.map(s=><option key={s}>{s}</option>)}</select></label>
    </>}
    {error&&<p role="alert" className="no-results">{error}</p>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={loading||saving||types.length===0}>{saving?'Guardando…':'Guardar habitación'}</button></div>
  </form></div>;
}
