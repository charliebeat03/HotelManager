import { useEffect,useState } from 'react';
import { X,Plus,Trash2 } from 'lucide-react';
import { ApiError,clientApi,hotelApi,catalogApi,peopleApi,reservationApi,type ApiClient,type ApiCurrency,type ApiHotel,type ApiPerson,type ApiRoom } from './api';

type RoomEntry={id_habitacion:string;fecha_entrada:string;fecha_salida:string;precio_noche_acordado:string};
type GuestEntry={id_persona:string;es_titular:boolean;id_habitacion:string};
const newRoom=():RoomEntry=>({id_habitacion:'',fecha_entrada:'',fecha_salida:'',precio_noche_acordado:'0.00'});
const newGuest=():GuestEntry=>({id_persona:'',es_titular:false,id_habitacion:''});

export default function ReservationCreateModal({onClose,onCreated}:{onClose:()=>void;onCreated:()=>void}){
 const [hotels,setHotels]=useState<ApiHotel[]>([]);const [clients,setClients]=useState<ApiClient[]>([]);const [people,setPeople]=useState<ApiPerson[]>([]);
 const [rooms,setRooms]=useState<RoomEntry[]>([newRoom()]);const [available,setAvailable]=useState<Record<number,ApiRoom[]>>({});
 const [currencies,setCurrencies]=useState<ApiCurrency[]>([]);const [hotelId,setHotelId]=useState('');const [clientId,setClientId]=useState('');const [currencyId,setCurrencyId]=useState('');
 const [guests,setGuests]=useState<GuestEntry[]>([{...newGuest(),es_titular:true}]);
 const [code,setCode]=useState('');const [notes,setNotes]=useState('');
 const [loading,setLoading]=useState(true);const [saving,setSaving]=useState(false);const [error,setError]=useState('');

 useEffect(()=>{
  let active=true;
  Promise.all([hotelApi.list({active:true,limit:200,offset:0}),clientApi.list({tipo_cliente:'PERSONA',limit:200,offset:0}),peopleApi.list({limit:200,offset:0})])
   .then(([hs,cs,ps])=>{if(!active)return;setHotels(hs);setClients(cs);setPeople(ps);if(hs[0])setHotelId(String(hs[0].id_hotel));})
   .catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudieron cargar los datos necesarios.')})
   .finally(()=>{if(active)setLoading(false)});
  return()=>{active=false};
 },[]);

 useEffect(()=>{
  if(!hotelId){setCurrencies([]);return}
  let active=true;setCurrencyId('');
  hotelApi.currencies(Number(hotelId)).then(rows=>{if(!active)return;setCurrencies(rows);const main=rows.find(c=>c.es_principal)??rows[0];if(main)setCurrencyId(String(main.id_moneda));})
   .catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudieron cargar las monedas del hotel.')});
  return()=>{active=false};
 },[hotelId]);

 useEffect(()=>{
  let active=true;
  const tasks=rooms.map(async(room,index)=>{
   if(!hotelId||!room.fecha_entrada||!room.fecha_salida||room.fecha_salida<=room.fecha_entrada)return [index,[]] as const;
   try{return [index,await catalogApi.availability(Number(hotelId),{fecha_entrada:room.fecha_entrada,fecha_salida:room.fecha_salida,huespedes:1})] as const}
   catch(cause){if(active)setError(cause instanceof ApiError?cause.message:'No se pudo consultar disponibilidad.');return [index,[]] as const}
  });
  Promise.all(tasks).then(rows=>{if(active)setAvailable(Object.fromEntries(rows))});
  return()=>{active=false};
 },[hotelId,rooms]);

 function updateRoom(index:number,changes:Partial<RoomEntry>){
  const current=rooms[index];const reset=Boolean(changes.fecha_entrada||changes.fecha_salida);
  if(reset&&current?.id_habitacion)setGuests(rows=>rows.map(g=>g.id_habitacion===current.id_habitacion?{...g,id_habitacion:''}:g));
  setRooms(rows=>rows.map((room,i)=>i===index?{...room,...changes,id_habitacion:reset?'':(changes.id_habitacion??room.id_habitacion)}:room));
 }
 function updateGuest(index:number,changes:Partial<GuestEntry>){setGuests(current=>current.map((guest,i)=>i===index?{...guest,...changes}:guest))}
 function chooseTitular(index:number){setGuests(current=>current.map((guest,i)=>({...guest,es_titular:i===index})))}

 async function submit(event:React.FormEvent<HTMLFormElement>){
  event.preventDefault();setError('');
  if(!hotelId||!clientId||!currencyId||!code.trim()){setError('Completa hotel, cliente, moneda y código.');return}
  if(rooms.some(r=>!r.id_habitacion||!r.fecha_entrada||!r.fecha_salida||r.fecha_salida<=r.fecha_entrada)){setError('Cada habitación necesita fechas válidas y salida posterior a la entrada.');return}
  if(new Set(rooms.map(r=>r.id_habitacion)).size!==rooms.length){setError('No se puede repetir una habitación en la misma reserva.');return}
  if(!guests.length||guests.some(g=>!g.id_persona)||new Set(guests.map(g=>g.id_persona)).size!==guests.length){setError('Añade huéspedes distintos a la reserva.');return}
  if(guests.filter(g=>g.es_titular).length!==1){setError('Selecciona exactamente un huésped titular.');return}
  const assignments=guests.filter(g=>g.id_habitacion).map(g=>({id_habitacion:Number(g.id_habitacion),id_persona:Number(g.id_persona)}));
  if(new Set(assignments.map(a=>a.id_persona)).size!==assignments.length){setError('Cada huésped solo puede asignarse a una habitación.');return}
  setSaving(true);
  try{
   await reservationApi.create({
    id_hotel:Number(hotelId),id_cliente:Number(clientId),id_moneda:Number(currencyId),codigo_reserva:code.trim(),observaciones:notes.trim()||null,
    rooms:rooms.map(r=>({id_habitacion:Number(r.id_habitacion),fecha_entrada:r.fecha_entrada,fecha_salida:r.fecha_salida,precio_noche_acordado:r.precio_noche_acordado})),
    guests:guests.map(g=>({id_persona:Number(g.id_persona),es_titular:g.es_titular})),assignments,
   });
   onCreated();onClose();
  }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo crear la reserva.')}
  finally{setSaving(false)}
 }

 return <div className="modal-backdrop" role="presentation"><form className="modal wide-modal" role="dialog" aria-modal="true" aria-labelledby="reservation-create-title" onSubmit={submit}>
  <div className="modal-head"><h2 id="reservation-create-title">Nueva reserva</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
  {loading?<p role="status">Cargando hoteles, clientes y personas…</p>:<>
   <div className="form-row"><label>Hotel<select required value={hotelId} onChange={e=>{setHotelId(e.target.value);setRooms([newRoom()])}}><option value="">Seleccionar hotel</option>{hotels.map(h=><option key={h.id_hotel} value={h.id_hotel}>{h.nombre}</option>)}</select></label>
    <label>Cliente responsable<select required value={clientId} onChange={e=>setClientId(e.target.value)}><option value="">Seleccionar cliente</option>{clients.map(c=><option key={c.id_cliente} value={c.id_cliente}>{c.persona?`${c.persona.nombres} ${c.persona.apellidos}`:(c.empresa?.razon_social??`Empresa #${c.id_cliente}`)}</option>)}</select></label></div>
   <div className="form-row"><label>Moneda<select required value={currencyId} onChange={e=>setCurrencyId(e.target.value)}><option value="">Seleccionar moneda</option>{currencies.map(c=><option key={c.id_moneda} value={c.id_moneda}>{c.codigo_iso} · {c.nombre}</option>)}</select></label>
    <label>Código de reserva<input required minLength={3} maxLength={20} value={code} onChange={e=>setCode(e.target.value)} placeholder="HM-2026-0001"/></label></div>
   <div className="section-heading"><h3>Habitaciones y fechas independientes</h3><button type="button" className="text-btn" onClick={()=>setRooms(current=>[...current,newRoom()])}><Plus size={14}/> Añadir habitación</button></div>
   {rooms.map((room,index)=><div className="inline-editor" key={index}>
    <div className="section-heading"><b>Habitación {index+1}</b>{rooms.length>1&&<button type="button" className="text-btn danger" onClick={()=>{const removed=room.id_habitacion;setRooms(current=>current.filter((_,i)=>i!==index));if(removed)setGuests(current=>current.map(g=>g.id_habitacion===removed?{...g,id_habitacion:''}:g));}}><Trash2 size={14}/> Quitar</button>}</div>
    <label>Habitación disponible<select required value={room.id_habitacion} onChange={e=>updateRoom(index,{id_habitacion:e.target.value})} disabled={!room.fecha_entrada||!room.fecha_salida||room.fecha_salida<=room.fecha_entrada}><option value="">Selecciona fechas primero</option>{(available[index]??[]).map(r=><option key={r.id_habitacion} value={r.id_habitacion}>{r.numero} · {r.tipo} · capacidad {r.capacidad_maxima}</option>)}</select></label>
    <div className="form-row"><label>Entrada<input required type="date" value={room.fecha_entrada} onChange={e=>updateRoom(index,{fecha_entrada:e.target.value})}/></label><label>Salida<input required type="date" min={room.fecha_entrada||undefined} value={room.fecha_salida} onChange={e=>updateRoom(index,{fecha_salida:e.target.value})}/></label><label>Precio/noche<input required type="number" min="0" step="0.01" value={room.precio_noche_acordado} onChange={e=>updateRoom(index,{precio_noche_acordado:e.target.value})}/></label></div>
   </div>)}
   <div className="section-heading"><h3>Huéspedes y asignación</h3><button type="button" className="text-btn" onClick={()=>setGuests(current=>[...current,newGuest()])}><Plus size={14}/> Añadir huésped</button></div>
   {guests.map((guest,index)=><div className="form-row guest-row" key={index}>
    <label>Persona<select required value={guest.id_persona} onChange={e=>updateGuest(index,{id_persona:e.target.value})}><option value="">Seleccionar persona</option>{people.map(p=><option key={p.id_persona} value={p.id_persona}>{p.nombres} {p.apellidos} · {p.numero_documento}</option>)}</select></label>
    <label>Habitación asignada<select value={guest.id_habitacion} onChange={e=>updateGuest(index,{id_habitacion:e.target.value})}><option value="">Sin asignar todavía</option>{rooms.filter(r=>r.id_habitacion).map((r,i)=><option key={r.id_habitacion} value={r.id_habitacion}>Habitación {i+1} · #{r.id_habitacion}</option>)}</select></label>
    <label className="check-row"><input type="radio" name="titular" checked={guest.es_titular} onChange={()=>chooseTitular(index)}/> Titular</label>
    {guests.length>1&&<button type="button" className="text-btn danger" onClick={()=>setGuests(current=>current.filter((_,i)=>i!==index))} aria-label="Quitar huésped"><Trash2 size={14}/></button>}
   </div>)}
   <label>Observaciones (opcional)<input value={notes} onChange={e=>setNotes(e.target.value)}/></label>
  </>}
  {error&&<p role="alert" className="no-results">{error}</p>}
  <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={loading||saving||!hotels.length||!clients.length||!people.length||!currencies.length}>{saving?'Guardando…':'Crear reserva'}</button></div>
 </form></div>;
}
