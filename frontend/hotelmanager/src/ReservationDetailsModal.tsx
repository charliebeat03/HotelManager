import { useEffect,useState } from 'react';
import { X,CheckCircle,LogIn,LogOut,Ban,UserX,Save } from 'lucide-react';
import { ApiError,reservationApi,reservationLifecycleApi,type ApiReservationDetail } from './api';

export default function ReservationDetailsModal({id,onClose}:{id:number;onClose:()=>void}){
 const [item,setItem]=useState<ApiReservationDetail|null>(null);const [notes,setNotes]=useState('');const [assignments,setAssignments]=useState<{id_habitacion:number;id_persona:number}[]>([]);
 const [loading,setLoading]=useState(true);const [busy,setBusy]=useState(false);const [error,setError]=useState('');
 async function load(){setError('');try{const row=await reservationApi.detail(id);setItem(row);setNotes(row.observaciones??'');setAssignments(row.assignments)}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cargar el detalle de la reserva.')}finally{setLoading(false)}}
 useEffect(()=>{void load()},[id]);
 async function changeStatus(state:'CONFIRMADA'|'EN_CURSO'|'FINALIZADA'|'CANCELADA'|'NO_SHOW'){
  const labels:{[key:string]:string}={CONFIRMADA:'confirmar',EN_CURSO:'registrar el check-in',FINALIZADA:'registrar el check-out',CANCELADA:'cancelar',NO_SHOW:'marcar como no presentada'};
  if((state==='CANCELADA'||state==='NO_SHOW')&&!window.confirm('¿Confirmas '+labels[state]+' esta reserva?'))return;
  setBusy(true);setError('');try{await reservationLifecycleApi.updateStatus(id,state);await load()}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cambiar el estado de la reserva.')}finally{setBusy(false)}
 }
 async function saveAssignments(){setBusy(true);setError('');try{await reservationLifecycleApi.replaceAssignments(id,assignments);await load()}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudieron guardar las asignaciones.')}finally{setBusy(false)}}\n async function saveNotes(event:React.FormEvent<HTMLFormElement>){event.preventDefault();setBusy(true);setError('');try{await reservationLifecycleApi.update(id,{observaciones:notes.trim()||null});await load()}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudieron guardar las observaciones.')}finally{setBusy(false)}}
 const state=item?.estado;
 return <div className="modal-backdrop" role="presentation"><section className="modal wide-modal" role="dialog" aria-modal="true" aria-labelledby="reservation-detail-title">
  <div className="modal-head"><h2 id="reservation-detail-title">Detalle de reserva</h2><button className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
  {loading&&<p role="status">Cargando detalle…</p>}{error&&<p role="alert" className="no-results">{error}</p>}
  {item&&<>
   <div className="detail-header"><div><b>{item.codigo_reserva}</b><p>{item.hotel}</p></div><span className="status info">{item.estado}</span></div>
   <p>Cliente #{item.id_cliente} · Moneda #{item.id_moneda} · Creada: {item.fecha_creacion}</p>
   <div className="action-strip">
    {state==='PENDIENTE'&&<><button className="primary" disabled={busy} onClick={()=>void changeStatus('CONFIRMADA')}><CheckCircle size={14}/> Confirmar</button><button className="secondary" disabled={busy} onClick={()=>void changeStatus('CANCELADA')}><Ban size={14}/> Cancelar</button></>}
    {state==='CONFIRMADA'&&<><button className="primary" disabled={busy} onClick={()=>void changeStatus('EN_CURSO')}><LogIn size={14}/> Check-in</button><button className="secondary" disabled={busy} onClick={()=>void changeStatus('NO_SHOW')}><UserX size={14}/> No show</button><button className="secondary" disabled={busy} onClick={()=>void changeStatus('CANCELADA')}><Ban size={14}/> Cancelar</button></>}
    {state==='EN_CURSO'&&<button className="primary" disabled={busy} onClick={()=>void changeStatus('FINALIZADA')}><LogOut size={14}/> Check-out</button>}
   </div>
   <h3>Habitaciones</h3>
   <div className="table-wrap"><table><thead><tr><th>Número</th><th>Entrada</th><th>Salida</th><th>Precio/noche</th><th>Estado</th></tr></thead><tbody>{item.rooms.map(room=><tr key={room.id_reserva_habitacion}><td>{room.numero}</td><td>{room.fecha_entrada}</td><td>{room.fecha_salida}</td><td>{room.precio_noche_acordado}</td><td>{room.estado_asignacion}</td></tr>)}</tbody></table></div>
   <h3>Huéspedes y asignaciones</h3><div className="table-wrap"><table><thead><tr><th>Persona</th><th>Rol</th><th>Habitación</th></tr></thead><tbody>{item.guests.map(guest=><tr key={guest.id_persona}><td>{guest.nombres} {guest.apellidos}</td><td>{guest.es_titular?'Titular':'Acompañante'}</td><td><select aria-label={`Habitación de ${guest.nombres}`} disabled={!['PENDIENTE','CONFIRMADA'].includes(state??'')} value={assignments.find(a=>a.id_persona===guest.id_persona)?.id_habitacion??''} onChange={e=>setAssignments(current=>[...current.filter(a=>a.id_persona!==guest.id_persona),...(e.target.value?[{id_persona:guest.id_persona,id_habitacion:Number(e.target.value)}]:[])])}><option value="">Sin asignar</option>{item.rooms.filter(room=>room.estado_asignacion==='ACTIVA').map(room=><option key={room.id_habitacion} value={room.id_habitacion}>Habitación {room.numero}</option>)}</select></td></tr>)}</tbody></table></div>{['PENDIENTE','CONFIRMADA'].includes(state??'')&&<div className="modal-actions"><button className="secondary" disabled={busy} onClick={()=>void saveAssignments()}><Save size={14}/> Guardar asignaciones</button></div>}
   {state==='PENDIENTE'&&<form className="inline-editor" onSubmit={saveNotes}><h3>Observaciones</h3><label>Notas<input value={notes} onChange={e=>setNotes(e.target.value)}/></label><button className="secondary" disabled={busy}><Save size={14}/> Guardar cambios</button></form>}
   {state!=='PENDIENTE'&&item.observaciones&&<p>Observaciones: {item.observaciones}</p>}
  </>}
  <div className="modal-actions"><button className="secondary" onClick={onClose}>Cerrar</button></div>
 </section></div>;
}
