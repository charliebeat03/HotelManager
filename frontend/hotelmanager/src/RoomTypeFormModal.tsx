import { useState } from 'react';
import { X } from 'lucide-react';
import { ApiError,catalogApi } from './api';

export default function RoomTypeFormModal({onClose,onSaved}:{onClose:()=>void;onSaved:()=>void}){
 const [name,setName]=useState('');const [description,setDescription]=useState('');const [capacity,setCapacity]=useState('2');
 const [saving,setSaving]=useState(false);const [error,setError]=useState('');
 async function submit(e:React.FormEvent<HTMLFormElement>){e.preventDefault();setSaving(true);setError('');try{await catalogApi.createRoomType({nombre:name.trim(),descripcion:description.trim()||null,capacidad_maxima:Number(capacity)});onSaved();onClose()}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo crear el tipo de habitación.')}finally{setSaving(false)}}
 return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="room-type-title" onSubmit={submit}>
  <div className="modal-head"><h2 id="room-type-title">Nuevo tipo de habitación</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
  <label>Nombre<input required maxLength={60} value={name} onChange={e=>setName(e.target.value)}/></label>
  <label>Descripción<textarea rows={3} value={description} onChange={e=>setDescription(e.target.value)}/></label>
  <label>Capacidad máxima<input required type="number" min="1" max="32767" value={capacity} onChange={e=>setCapacity(e.target.value)}/></label>
  {error&&<p role="alert" className="no-results">{error}</p>}
  <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={saving}>{saving?'Guardando…':'Crear tipo'}</button></div>
 </form></div>;
}
