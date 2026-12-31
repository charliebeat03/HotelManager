import { useEffect, useMemo, useState } from 'react';
import { Activity, BedDouble, Bell, Building2, CalendarDays, ChevronDown, CircleDollarSign, LayoutDashboard, Menu, Plus, Search, Users, X, Package, Wrench, LogOut } from 'lucide-react';
import ClientsPage from './ClientsPage';
import RoomsPage from './RoomsPage';
import HotelsPage from './HotelsPage';
import ReservationsPage from './ReservationsPage';
import TariffsPage from './TariffsPage';
import PeoplePage from './PeoplePage';
import ServicesPage from './ServicesPage';
import EmployeesPage from './EmployeesPage';
import MaintenancePage from './MaintenancePage';
import BillingPage from './BillingPage';
import DashboardPage from './DashboardPage';
import LoginPage from './LoginPage';
import PasswordChangePage from './PasswordChangePage';
import { authApi, type ApiAuthSession } from './api';
import ApiHealthIndicator from './ApiHealthIndicator';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { getHotels, getReservations, saveHotels, saveReservations, type Reservation } from './data';

type Section='Dashboard'|'Hoteles'|'Habitaciones'|'Tarifas'|'Reservas'|'Clientes'|'Huéspedes'|'Servicios'|'Empleados'|'Facturación'|'Mantenimiento';
const nav:{label:Section;icon:typeof LayoutDashboard}[]=[
 {label:'Dashboard',icon:LayoutDashboard},{label:'Hoteles',icon:Building2},{label:'Habitaciones',icon:BedDouble},{label:'Tarifas',icon:CircleDollarSign},
 {label:'Reservas',icon:CalendarDays},{label:'Clientes',icon:Users},{label:'Huéspedes',icon:Users},{label:'Servicios',icon:Package},{label:'Empleados',icon:Users},{label:'Mantenimiento',icon:Wrench},{label:'Facturación',icon:CircleDollarSign}
];
const money=(n:number)=>new Intl.NumberFormat('es-ES',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
export default function App(){
 const [section,setSection]=useState<Section>('Dashboard'),[hotels,setHotels]=useState(getHotels),[reservations,setReservations]=useState(getReservations);
 const [query,setQuery]=useState(''),[hotelFilter,setHotelFilter]=useState('Todos'),[menu,setMenu]=useState(false),[modal,setModal]=useState(false);
 const [hotelName,setHotelName]=useState(''),[city,setCity]=useState('');
 const apiMode=import.meta.env.VITE_DATA_MODE==='api';
 const [authSession,setAuthSession]=useState<ApiAuthSession|null>(null),[authLoading,setAuthLoading]=useState(true);
 useEffect(()=>{
  if(!apiMode){setAuthLoading(false);return;}
  const token=typeof window!=='undefined'?window.sessionStorage.getItem('hotelmanager_access_token'):null;
  if(!token){setAuthLoading(false);return;}
  let active=true;
  authApi.me().then(session=>{if(active)setAuthSession(session);}).catch(()=>{authApi.clearToken();if(active)setAuthSession(null);}).finally(()=>{if(active)setAuthLoading(false);});
  return ()=>{active=false;};
 },[apiMode]);
 const visibleNav=useMemo(()=>{
  const role=authSession?.selected_hotel.rol;
  if(!apiMode||!role||role==='ADMIN_CADENA'||role==='ADMIN_HOTEL')return nav;
  const allowed:Record<string,Section[]> = {
   RECEPCION:['Dashboard','Reservas','Clientes','Huéspedes','Servicios'],
   FINANZAS:['Dashboard','Reservas','Facturación'],
   MANTENIMIENTO:['Dashboard','Mantenimiento'],
  };
  return nav.filter(item=>(allowed[role]||['Dashboard']).includes(item.label));
 },[apiMode,authSession?.selected_hotel.rol]);
 useEffect(()=>{if(!visibleNav.some(item=>item.label===section))setSection('Dashboard');},[visibleNav,section]);
 const filtered=useMemo(()=>reservations.filter(r=>(hotelFilter==='Todos'||r.hotel===hotelFilter)&&[r.id,r.guest,r.hotel].join(' ').toLowerCase().includes(query.toLowerCase())),[reservations,hotelFilter,query]);
 const occupied=hotels.reduce((n,h)=>n+Math.round(h.rooms*h.occupancy/100),0), rooms=hotels.reduce((n,h)=>n+h.rooms,0);
 const revenue=reservations.filter(r=>!['Cancelada','Pendiente'].includes(r.status)).reduce((n,r)=>n+r.amount,0);
 function addHotel(e:React.FormEvent){e.preventDefault();if(!hotelName.trim()||!city.trim())return;const next=[...hotels,{id:'HT-'+String(Date.now()).slice(-5),name:hotelName.trim(),city:city.trim(),rooms:0,occupancy:0,status:'Operativo' as const}];setHotels(next);saveHotels(next);setHotelName('');setCity('');setModal(false);}
 function changeStatus(r:Reservation){const next=reservations.map(x=>x.id===r.id?{...x,status:(x.status==='Pendiente'?'Confirmada':x.status==='Confirmada'?'En curso':'Finalizada') as Reservation['status']}:x);setReservations(next);saveReservations(next);}
 async function switchHotel(id:number){try{const selected=await authApi.switchHotel(id);setAuthSession(current=>current?{...current,selected_hotel:selected}:current);}catch{/* The API error is surfaced by the next session refresh. */}}
 async function logout(){try{await authApi.logout();}catch{authApi.clearToken();}setAuthSession(null);}
 if(apiMode&&authLoading)return <main className="auth-screen"><section className="auth-card"><div className="empty">Verificando sesión segura…</div></section></main>;
 if(apiMode&&!authSession)return <LoginPage onLogin={setAuthSession}/>;
 if(apiMode&&authSession?.user.debe_cambiar_password)return <PasswordChangePage onComplete={setAuthSession}/>;
 return <div className="shell">
  <aside className={menu?'sidebar open':'sidebar'}><div className="brand"><span className="brand-mark"><Building2 size={21}/></span><span>hotel<span className="brand-light">manager</span><small>HOSPITALITY PLATFORM</small></span><button className="icon-btn mobile-close" onClick={()=>setMenu(false)} aria-label="Cerrar menú"><X/></button></div>
   <div className="workspace"><span className="workspace-dot"/> {authSession?.selected_hotel.hotel || 'Cadena hotelera'} <ChevronDown size={15}/></div>
   <div className="nav-caption">GENERAL</div><nav>{visibleNav.map(item=><button key={item.label} className={section===item.label?'nav-item active':'nav-item'} onClick={()=>{setSection(item.label);setMenu(false)}}><item.icon size={18}/>{item.label}</button>)}</nav>
   <div className="sidebar-bottom"><div className="help-card"><span>¿Necesitas ayuda?</span><small>Consulta la guía de operaciones.</small></div><div className="user"><div className="avatar">{authSession?.user.nombre.split(/\s+/).map(part=>part[0]).slice(0,2).join('').toUpperCase() || 'JA'}</div><div><b>{authSession?.user.nombre || 'Administrador'}</b><small>{authSession?.selected_hotel.rol || 'Gestión de cadena'}</small></div><ChevronDown size={15}/></div></div>
  </aside>
  {menu&&<button className="scrim" onClick={()=>setMenu(false)} aria-label="Cerrar navegación"/>}
  <main className="main"><header className="topbar"><button className="icon-btn mobile-menu" onClick={()=>setMenu(true)} aria-label="Abrir menú"><Menu/></button><div className="crumb">Workspace <span>/</span> <b>{section}</b></div><div className="top-actions">{apiMode && <ApiHealthIndicator/>}{apiMode && authSession && authSession.memberships.length>1 && <select className="hotel-switch" aria-label="Cambiar hotel" value={authSession.selected_hotel.id_hotel} onChange={e=>void switchHotel(Number(e.target.value))}>{authSession.memberships.map(m=><option key={m.id_hotel} value={m.id_hotel}>{m.hotel}</option>)}</select>}{!apiMode && <label className="search"><Search size={16}/><input placeholder="Buscar reservas..." value={query} onChange={e=>setQuery(e.target.value)}/><kbd>⌘ K</kbd></label>}<button className="icon-btn notification" aria-label="Notificaciones"><Bell size={19}/><i/></button>{apiMode&&<button className="icon-btn" onClick={()=>void logout()} aria-label="Cerrar sesión" title="Cerrar sesión"><LogOut size={18}/></button>}<div className="avatar">{authSession?.user.nombre.split(/\s+/).map(part=>part[0]).slice(0,2).join('').toUpperCase() || 'JA'}</div></div></header>
   <div className="content"><div className="page-heading"><div><div className="eyebrow">VISIÓN GENERAL · DICIEMBRE 2026</div><h1>{section==='Dashboard'?'Resumen de operaciones':section}</h1><p>Administra tu cadena hotelera desde un solo lugar.</p></div><div className="heading-actions">{!apiMode && <><select value={hotelFilter} onChange={e=>setHotelFilter(e.target.value)} aria-label="Filtrar por hotel"><option>Todos</option>{hotels.map(h=><option key={h.id}>{h.name}</option>)}</select><button className="primary" onClick={()=>section==='Hoteles'?setModal(true):setSection('Reservas')}><Plus size={17}/>{section==='Hoteles'?'Nuevo hotel':'Nueva reserva'}</button></>}</div></div>
   {section==='Dashboard'&&(apiMode?<DashboardPage/>:<><div className="metrics"><Metric label="Hoteles activos" value={String(hotels.filter(h=>h.status==='Operativo').length)} note="En la cadena" icon={<Building2/>}/><Metric label="Habitaciones" value={rooms.toLocaleString('es-ES')} note={occupied+' ocupadas estimadas'} icon={<BedDouble/>}/><Metric label="Ocupación media" value={rooms?Math.round(occupied/rooms*100)+'%':'0%'} note="Según inventario" icon={<Activity/>}/><Metric label="Ingresos registrados" value={money(revenue)} note="Reservas no pendientes" icon={<CircleDollarSign/>}/></div><div className="dashboard-grid"><section className="panel chart-panel"><div className="panel-title"><div><h2>Actividad de reservas</h2><p>Volumen de reservas por mes</p></div><span className="period">Últimos 6 meses</span></div><div className="chart"><ResponsiveContainer width="100%" height="100%"><BarChart data={[{month:'Jul',value:38},{month:'Ago',value:52},{month:'Sep',value:45},{month:'Oct',value:67},{month:'Nov',value:58},{month:'Dic',value:76}]}><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf0f4"/><XAxis dataKey="month" axisLine={false} tickLine={false}/><YAxis axisLine={false} tickLine={false}/><Tooltip/><Bar dataKey="value" fill="#1e9b9a" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div></section><section className="panel"><div className="panel-title"><div><h2>Ocupación por hotel</h2><p>Porcentaje de habitaciones</p></div></div>{hotels.map(h=><div className="occupancy" key={h.id}><div><b>{h.name}</b><span>{h.occupancy}%</span></div><div className="track"><i style={{width:h.occupancy+'%'}}/></div></div>)}</section></div><section className="panel table-panel"><div className="panel-title"><div><h2>Próximas llegadas</h2><p>Reservas que requieren seguimiento</p></div><button className="text-btn" onClick={()=>setSection('Reservas')}>Ver todas →</button></div><ReservationTable rows={filtered.slice(0,4)} onStatus={changeStatus}/></section></>)}
   {section==='Hoteles'&&(apiMode?<HotelsPage/>:<section className="panel table-panel"><div className="panel-title"><div><h2>Establecimientos</h2><p>{hotels.length} hoteles registrados</p></div></div><div className="hotel-grid">{hotels.map(h=><article className="hotel-card" key={h.id}><div className="hotel-symbol"><Building2/></div><span className={h.status==='Operativo'?'status good':'status warn'}>{h.status}</span><h3>{h.name}</h3><p>{h.city}</p><div className="hotel-foot"><span>{h.rooms} habitaciones</span><b>{h.occupancy}% ocupación</b></div></article>)}</div></section>)}
   {section==='Reservas'&&(apiMode?<ReservationsPage/>:<section className="panel table-panel"><div className="panel-title"><div><h2>Reservas</h2><p>Seguimiento de estancias y estados</p></div><span className="period">{filtered.length} resultados</span></div><ReservationTable rows={filtered} onStatus={changeStatus}/></section>)}
   {section==='Habitaciones'&&(apiMode?<RoomsPage/>:<section className="panel table-panel"><div className="panel-title"><div><h2>Inventario de habitaciones</h2><p>Resumen por establecimiento</p></div></div><div className="hotel-grid">{hotels.map(h=><article className="hotel-card" key={h.id}><div className="hotel-symbol"><BedDouble/></div><h3>{h.name}</h3><p>{h.city}</p><div className="hotel-foot"><span>{h.rooms} habitaciones</span><b>{Math.round(h.rooms*h.occupancy/100)} ocupadas</b></div></article>)}</div></section>)}
   {section==='Clientes'&&<ClientsPage/>}
   {section==='Huéspedes'&&(apiMode?<PeoplePage/>:<section className="panel empty"><Users size={34}/><h2>Directorio de huéspedes</h2><p>Vista de demostración sin persistencia.</p></section>)}
   {section==='Tarifas'&&(apiMode?<TariffsPage/>:<section className="panel empty"><CircleDollarSign size={34}/><h2>Tarifas</h2><p>Activa el modo API para administrar tarifas reales.</p></section>)}
   {section==='Servicios'&&(apiMode?<ServicesPage/>:<section className="panel empty"><Package size={34}/><h2>Servicios</h2><p>Vista de demostración sin persistencia.</p></section>)}
   {section==='Empleados'&&(apiMode?<EmployeesPage/>:<section className="panel empty"><Users size={34}/><h2>Empleados</h2><p>Vista de demostración sin persistencia.</p></section>)}
   {section==='Facturación'&&(apiMode?<BillingPage/>:<section className="panel empty"><CircleDollarSign size={34}/><h2>Facturación y pagos</h2><p>Activa el modo API para registrar facturas y pagos reales.</p></section>)}
   {section==='Mantenimiento'&&(apiMode?<MaintenancePage/>:<section className="panel empty"><Wrench size={34}/><h2>Mantenimiento</h2><p>Activa el modo API para gestionar instalaciones, equipos e incidencias.</p></section>)}
   <footer>HotelManager <span>•</span> {apiMode?'Modo API · '+(authSession?.selected_hotel.hotel || 'Sesión activa'):'Entorno de demostración · Los cambios se guardan en este navegador.'}</footer></div>
  </main>
  {modal&&<div className="modal-backdrop" role="presentation"><form className="modal" onSubmit={addHotel}><div className="modal-head"><h2>Registrar hotel</h2><button type="button" className="icon-btn" onClick={()=>setModal(false)} aria-label="Cerrar"><X/></button></div><label>Nombre del establecimiento<input required value={hotelName} onChange={e=>setHotelName(e.target.value)} placeholder="Ej. Hotel Mirador"/></label><label>Ciudad<input required value={city} onChange={e=>setCity(e.target.value)} placeholder="Ciudad"/></label><div className="modal-actions"><button type="button" className="secondary" onClick={()=>setModal(false)}>Cancelar</button><button className="primary">Guardar hotel</button></div></form></div>}
 </div>;
}
function Metric({label,value,note,icon}:{label:string;value:string;note:string;icon:React.ReactNode}){return <section className="metric"><div className="metric-top"><span>{label}</span><i>{icon}</i></div><strong>{value}</strong><small>{note}</small></section>}
function ReservationTable({rows,onStatus}:{rows:Reservation[];onStatus:(r:Reservation)=>void}){return <div className="table-wrap"><table><thead><tr><th>Localizador</th><th>Huésped</th><th>Hotel</th><th>Entrada</th><th>Salida</th><th>Estado</th><th>Importe</th><th>Acción</th></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td className="ref">{r.id}</td><td>{r.guest}</td><td>{r.hotel}</td><td>{r.checkIn}</td><td>{r.checkOut}</td><td><span className={'status '+(r.status==='Confirmada'?'good':r.status==='En curso'?'info':r.status==='Pendiente'?'warn':'muted')}>{r.status}</span></td><td>{money(r.amount)}</td><td><button className="text-btn" onClick={()=>onStatus(r)}>Avanzar estado</button></td></tr>)}</tbody></table>{rows.length===0&&<p className="no-results">No se encontraron reservas.</p>}</div>}