import { useEffect,useState } from 'react';
import { Plus,RefreshCw,Search,UserRound,Link2 } from 'lucide-react';
import { ApiError,clientApi,peopleApi,type ApiPerson } from './api';

export default function PeoplePage(){
 const [items,setItems]=useState<ApiPerson[]>([]);const [search,setSearch]=useState('');
 const [loading,setLoading]=useState(false);const [saving,setSaving]=useState(false);const [error,setError]=useState('');
 const [creating,setCreating]=useState(false);const [form,setForm]=useState({nombres:'',apellidos:'',tipo_documento:'PASAPORTE',numero_documento:'',email:'',telefono:''});
 async function load(q=''){setLoading(true);setError('');try{setItems(await peopleApi.list({q:q.trim()||undefined,limit:200,offset:0}))}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cargar el directorio de personas.')}finally{setLoading(false)}}
 useEffect(()=>{void load('')},[]);
 async function create(event:React.FormEvent<HTMLFormElement>){event.preventDefault();setSaving(true);setError('');try{await peopleApi.create({...form,email:form.email||null,telefono:form.telefono||null,tipo_documento:form.tipo_documento as 'DNI'|'PASAPORTE'|'NIE'|'CARNE_IDENTIDAD'|'OTRO'});setCreating(false);setForm({nombres:'',apellidos:'',tipo_documento:'PASAPORTE',numero_documento:'',email:'',telefono:''});await load(search)}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo registrar la persona.')}finally{setSaving(false)}}
 async function link(person:ApiPerson){setError('');try{await clientApi.fromPerson(person.id_persona);setError('Persona vinculada como cliente correctamente.')}catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo vincular como cliente.')}}
 return <section className="panel table-panel">
  <div className="panel-title"><div><h2>Personas y huéspedes</h2><p>{items.length} personas registradas · un solo registro para clientes y huéspedes</p></div><div><button className="primary" onClick={()=>setCreating(v=>!v)}><Plus size={15}/> Nueva persona</button><button className="secondary" onClick={()=>void load(search)} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div></div>
  <form className="search" onSubmit={e=>{e.preventDefault();void load(search)}}><Search size={16}/><input aria-label="Buscar personas" placeholder="Nombre, documento o email" value={search} onChange={e=>setSearch(e.target.value)}/><button className="text-btn">Buscar</button></form>
  {creating&&<form className="inline-editor" onSubmit={create}>
    <h3>Registrar persona</h3><div className="form-row"><label>Nombres<input required maxLength={100} value={form.nombres} onChange={e=>setForm(v=>({...v,nombres:e.target.value}))}/></label><label>Apellidos<input required maxLength={100} value={form.apellidos} onChange={e=>setForm(v=>({...v,apellidos:e.target.value}))}/></label></div>
    <div className="form-row"><label>Tipo de documento<select value={form.tipo_documento} onChange={e=>setForm(v=>({...v,tipo_documento:e.target.value}))}><option>PASAPORTE</option><option>DNI</option><option>NIE</option><option>CARNE_IDENTIDAD</option><option>OTRO</option></select></label><label>Número<input required maxLength={30} value={form.numero_documento} onChange={e=>setForm(v=>({...v,numero_documento:e.target.value}))}/></label></div>
    <div className="form-row"><label>Email<input type="email" value={form.email} onChange={e=>setForm(v=>({...v,email:e.target.value}))}/></label><label>Teléfono<input value={form.telefono} onChange={e=>setForm(v=>({...v,telefono:e.target.value}))}/></label></div>
    <div className="modal-actions"><button type="button" className="secondary" onClick={()=>setCreating(false)}>Cancelar</button><button className="primary" disabled={saving}>{saving?'Guardando…':'Guardar persona'}</button></div>
  </form>}
  {error&&<p role="status" className="no-results">{error}</p>}{loading&&<p className="no-results" role="status">Cargando personas…</p>}
  {!loading&&!error&&items.length===0&&<div className="empty"><UserRound size={30}/><p>No hay personas que coincidan.</p></div>}
  {items.length>0&&<div className="table-wrap"><table><thead><tr><th>Nombre</th><th>Documento</th><th>Email</th><th>Teléfono</th><th>Acción</th></tr></thead><tbody>{items.map(person=><tr key={person.id_persona}>
    <td>{person.nombres} {person.apellidos}</td><td>{person.tipo_documento} · {person.numero_documento}</td><td>{person.email??'—'}</td><td>{person.telefono??'—'}</td>
    <td><button className="text-btn" onClick={()=>void link(person)}><Link2 size={14}/> Vincular cliente</button></td>
  </tr>)}</tbody></table></div>}
 </section>;
}
