import { useEffect,useState } from 'react';
import { Plus,RefreshCw,Package,ClipboardList } from 'lucide-react';
import { ApiError,hotelApi,reservationApi,serviceApi,type ApiHotel,type ApiReservation,type ApiService,type ApiServiceCategory,type ApiHotelService,type ApiServiceRequest,type ApiServiceRate,type ApiCurrency } from './api';

export default function ServicesPage(){
 const [hotels,setHotels]=useState<ApiHotel[]>([]);const [hotelId,setHotelId]=useState('');
 const [categories,setCategories]=useState<ApiServiceCategory[]>([]);const [services,setServices]=useState<ApiService[]>([]);
 const [offers,setOffers]=useState<ApiHotelService[]>([]);const [rates,setRates]=useState<ApiServiceRate[]>([]);const [currencies,setCurrencies]=useState<ApiCurrency[]>([]);const [requests,setRequests]=useState<ApiServiceRequest[]>([]);const [reservations,setReservations]=useState<ApiReservation[]>([]);
 const [tab,setTab]=useState<'catalog'|'offers'|'requests'>('catalog');
 const [categoryName,setCategoryName]=useState('');const [serviceName,setServiceName]=useState('');const [categoryId,setCategoryId]=useState('');
 const [offerId,setOfferId]=useState('');const [rateService,setRateService]=useState('');const [currencyId,setCurrencyId]=useState('');
 const [unit,setUnit]=useState('UNIDAD');const [price,setPrice]=useState('0.00');const [rateStart,setRateStart]=useState(new Date().toISOString().slice(0,10));
 const [reservationId,setReservationId]=useState('');const [requestService,setRequestService]=useState('');const [quantity,setQuantity]=useState('1');const [notes,setNotes]=useState('');
 const [loading,setLoading]=useState(false);const [saving,setSaving]=useState(false);const [error,setError]=useState('');

 async function load(selected=hotelId){
  setLoading(true);setError('');
  try{
   const hs=hotels.length?hotels:await hotelApi.list({active:true,limit:200,offset:0});setHotels(hs);
   const id=selected||String(hs[0]?.id_hotel??'');if(id)setHotelId(id);
   const [cats,items,res]=await Promise.all([serviceApi.categories(),serviceApi.services(),reservationApi.list({limit:200,offset:0})]);
   setCategories(cats);setServices(items);setReservations(res);
   if(!categoryId&&cats[0])setCategoryId(String(cats[0].id_categoria_servicio));
   if(!rateService&&items[0])setRateService(String(items[0].id_servicio));
   if(!requestService&&items[0])setRequestService(String(items[0].id_servicio));
   if(!offerId&&items[0])setOfferId(String(items[0].id_servicio));
   if(id){
    const [o,rq,rs,cs]=await Promise.all([serviceApi.hotelServices(Number(id)),serviceApi.requests({id_hotel:Number(id)}),serviceApi.rates(Number(id)),hotelApi.currencies(Number(id))]);
    setOffers(o);setRequests(rq);setRates(rs);setCurrencies(cs);
    const main=cs.find(c=>c.es_principal)??cs[0];setCurrencyId(main?String(main.id_moneda):'');
   }
  }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudieron cargar los servicios.')}
  finally{setLoading(false)}
 }
 useEffect(()=>{void load('')},[]);
 async function mutate(action:()=>Promise<unknown>){setSaving(true);setError('');try{await action();await load(hotelId)}catch(cause){setError(cause instanceof ApiError?cause.message:'La operación no se pudo completar.')}finally{setSaving(false)}}
 return <section className="panel table-panel">
  <div className="panel-title"><div><h2>Servicios y tarifas</h2><p>Catálogo general, oferta por hotel y solicitudes ligadas a reservas.</p></div><button className="secondary" onClick={()=>void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
  <div className="table-filters"><label>Hotel<select value={hotelId} onChange={e=>{setHotelId(e.target.value);void load(e.target.value)}}><option value="">Seleccionar hotel</option>{hotels.map(h=><option key={h.id_hotel} value={h.id_hotel}>{h.nombre}</option>)}</select></label></div>
  <div className="tabs" role="tablist"><button className={tab==='catalog'?'tab active':'tab'} onClick={()=>setTab('catalog')}>Catálogo</button><button className={tab==='offers'?'tab active':'tab'} onClick={()=>setTab('offers')}>Oferta y tarifas</button><button className={tab==='requests'?'tab active':'tab'} onClick={()=>setTab('requests')}>Solicitudes</button></div>
  {error&&<p role="alert" className="no-results">{error}</p>}{loading&&<p className="no-results" role="status">Cargando servicios…</p>}
  {tab==='catalog'&&<>
   <div className="split-panels">
    <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>serviceApi.createCategory({nombre:categoryName.trim()})).then(()=>setCategoryName(''))}}>
     <h3><Package size={17}/> Nueva categoría</h3><label>Nombre<input required maxLength={60} value={categoryName} onChange={e=>setCategoryName(e.target.value)}/></label><button className="secondary" disabled={saving}><Plus size={14}/> Crear categoría</button>
    </form>
    <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>serviceApi.createService({id_categoria_servicio:Number(categoryId),nombre:serviceName.trim()})).then(()=>setServiceName(''))}}>
     <h3>Nuevo servicio</h3><label>Categoría<select required value={categoryId} onChange={e=>setCategoryId(e.target.value)}><option value="">Seleccionar</option>{categories.map(c=><option key={c.id_categoria_servicio} value={c.id_categoria_servicio}>{c.nombre}</option>)}</select></label><label>Nombre<input required maxLength={80} value={serviceName} onChange={e=>setServiceName(e.target.value)}/></label><button className="secondary" disabled={saving||!categories.length}><Plus size={14}/> Crear servicio</button>
    </form>
   </div>
   <h3>Categorías</h3><div className="chip-list">{categories.map(c=><span className="chip" key={c.id_categoria_servicio}>{c.nombre}</span>)}</div>
   <h3>Servicios del catálogo</h3><div className="table-wrap"><table><thead><tr><th>Servicio</th><th>Categoría</th><th>Descripción</th></tr></thead><tbody>{services.map(s=><tr key={s.id_servicio}><td>{s.nombre}</td><td>{s.categoria}</td><td>{s.descripcion??'—'}</td></tr>)}</tbody></table></div>
  </>}
  {tab==='offers'&&<>
   {!hotelId?<p className="no-results">Selecciona un hotel para gestionar su oferta.</p>:<>
    <form className="inline-form" onSubmit={e=>{e.preventDefault();void mutate(()=>serviceApi.offerService(Number(hotelId),{id_servicio:Number(offerId),activo:true}))}}>
     <label>Agregar servicio<select required value={offerId} onChange={e=>setOfferId(e.target.value)}><option value="">Seleccionar</option>{services.map(s=><option key={s.id_servicio} value={s.id_servicio}>{s.nombre}</option>)}</select></label><button className="secondary" disabled={saving||!services.length}><Plus size={14}/> Ofrecer en hotel</button>
    </form>
    <h3>Oferta del hotel</h3><div className="table-wrap"><table><thead><tr><th>Servicio</th><th>Estado</th><th>Acción</th></tr></thead><tbody>{offers.map(o=><tr key={o.id_servicio}><td>{o.servicio}</td><td><span className={o.activo?'status good':'status muted'}>{o.activo?'Activo':'Inactivo'}</span></td><td><button className="text-btn" disabled={saving} onClick={()=>void mutate(()=>serviceApi.updateOffer(Number(hotelId),o.id_servicio,{activo:!o.activo}))}>{o.activo?'Desactivar':'Activar'}</button></td></tr>)}</tbody></table></div>
    <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>serviceApi.createRate(Number(hotelId),{id_servicio:Number(rateService),id_moneda:Number(currencyId),unidad_cobro:unit,precio:price,fecha_inicio:rateStart}))}}>
     <h3>Nueva tarifa de servicio</h3><div className="form-row"><label>Servicio<select value={rateService} onChange={e=>setRateService(e.target.value)}>{services.map(s=><option key={s.id_servicio} value={s.id_servicio}>{s.nombre}</option>)}</select></label><label>Moneda<select required value={currencyId} onChange={e=>setCurrencyId(e.target.value)}><option value="">Seleccionar</option>{currencies.map(c=><option key={c.id_moneda} value={c.id_moneda}>{c.codigo_iso} · {c.nombre}</option>)}</select></label></div>
     <div className="form-row"><label>Unidad<select value={unit} onChange={e=>setUnit(e.target.value)}>{['UNIDAD','HORA','PERSONA','KG','VIAJE','DIA'].map(x=><option key={x}>{x}</option>)}</select></label><label>Precio<input type="number" min="0" step="0.01" value={price} onChange={e=>setPrice(e.target.value)}/></label><label>Desde<input type="date" required value={rateStart} onChange={e=>setRateStart(e.target.value)}/></label></div>
     <button className="secondary" disabled={saving||!services.length||!hotelId||!currencies.length}><Plus size={14}/> Guardar tarifa</button>
    </form>
    <h3>Tarifas vigentes e históricas</h3><div className="table-wrap"><table><thead><tr><th>Servicio</th><th>Moneda</th><th>Unidad</th><th>Precio</th><th>Desde</th><th>Hasta</th></tr></thead><tbody>{rates.map(r=><tr key={r.id_tarifa_servicio}><td>{r.servicio}</td><td>{r.codigo_iso}</td><td>{r.unidad_cobro}</td><td>{r.precio}</td><td>{r.fecha_inicio}</td><td>{r.fecha_fin??'Sin fecha final'}</td></tr>)}</tbody></table></div>
   </>}
  </>}
  {tab==='requests'&&<>
   <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>serviceApi.createRequest({id_reserva:Number(reservationId),id_servicio:Number(requestService),cantidad:quantity,observaciones:notes||null})).then(()=>{setReservationId('');setNotes('')})}}>
    <h3><ClipboardList size={17}/> Solicitar servicio</h3><div className="form-row"><label>Reserva<select required value={reservationId} onChange={e=>setReservationId(e.target.value)}><option value="">Seleccionar reserva</option>{reservations.filter(r=>!['CANCELADA','FINALIZADA','NO_SHOW'].includes(r.estado)).map(r=><option key={r.id_reserva} value={r.id_reserva}>{r.codigo_reserva} · {r.hotel}</option>)}</select></label><label>Servicio<select required value={requestService} onChange={e=>setRequestService(e.target.value)}>{services.map(s=><option key={s.id_servicio} value={s.id_servicio}>{s.nombre}</option>)}</select></label><label>Cantidad<input type="number" min="0.01" step="0.01" value={quantity} onChange={e=>setQuantity(e.target.value)}/></label></div>
    <label>Observaciones<input value={notes} onChange={e=>setNotes(e.target.value)}/></label><button className="secondary" disabled={saving||!services.length}><Plus size={14}/> Registrar solicitud</button>
   </form>
   <h3>Solicitudes del hotel</h3><div className="table-wrap"><table><thead><tr><th>Reserva</th><th>Servicio</th><th>Cantidad</th><th>Importe unitario</th><th>Estado</th><th>Acción</th></tr></thead><tbody>{requests.map(r=><tr key={r.id_solicitud_servicio}><td>{r.codigo_reserva}</td><td>{r.servicio}</td><td>{r.cantidad} {r.unidad_cobro}</td><td>{r.precio_unitario_acordado}</td><td><span className="status info">{r.estado}</span></td><td>{r.estado==='SOLICITADO'&&<button className="text-btn" disabled={saving} onClick={()=>void mutate(()=>serviceApi.updateRequest(r.id_solicitud_servicio,{estado:'EN_PROCESO'}))}>Iniciar</button>}{r.estado==='EN_PROCESO'&&<button className="text-btn" disabled={saving} onClick={()=>void mutate(()=>serviceApi.updateRequest(r.id_solicitud_servicio,{estado:'COMPLETADO'}))}>Completar</button>}{['SOLICITADO','EN_PROCESO'].includes(r.estado)&&<button className="text-btn danger" disabled={saving} onClick={()=>void mutate(()=>serviceApi.updateRequest(r.id_solicitud_servicio,{estado:'CANCELADO'}))}>Cancelar</button>}</td></tr>)}</tbody></table></div>
  </>}
 </section>;
}
