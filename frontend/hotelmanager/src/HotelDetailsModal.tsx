import { useEffect, useState } from 'react';
import { X, Star, Plus, Trash2 } from 'lucide-react';
import { ApiError, catalogApi, hotelApi, referenceApi, type ApiCurrency, type ApiGlobalCurrency, type ApiHotelDetail } from './api';

export default function HotelDetailsModal({id,onClose}:{id:number;onClose:()=>void}){
  const [hotel,setHotel]=useState<ApiHotelDetail|null>(null);
  const [currencies,setCurrencies]=useState<ApiCurrency[]>([]);
  const [allCurrencies,setAllCurrencies]=useState<ApiGlobalCurrency[]>([]);
  const [currencyId,setCurrencyId]=useState('');
  const [loading,setLoading]=useState(true);const [saving,setSaving]=useState(false);const [error,setError]=useState('');

  async function reload(){
    const [hotelData,currencyRows,globalRows]=await Promise.all([hotelApi.detail(id),hotelApi.currencies(id),referenceApi.currencies()]);
    setHotel(hotelData);setCurrencies(currencyRows);setAllCurrencies(globalRows);
    const available=globalRows.find(c=>!currencyRows.some(row=>row.id_moneda===c.id_moneda));
    setCurrencyId(available?String(available.id_moneda):'');
  }
  useEffect(()=>{let active=true;reload().catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudo cargar el detalle del hotel.')}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[id]);

  async function enable(){
    if(!currencyId)return;setSaving(true);setError('');
    try{await catalogApi.enableCurrency(id,{id_moneda:Number(currencyId),es_principal:currencies.length===0});await reload();}
    catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo habilitar la moneda.')}
    finally{setSaving(false)}
  }
  async function makePrimary(currencyId:number){
    setSaving(true);setError('');
    try{await catalogApi.updateCurrency(id,currencyId,true);await reload();}
    catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cambiar la moneda principal.')}
    finally{setSaving(false)}
  }
  async function disable(currencyId:number){
    setSaving(true);setError('');
    try{await catalogApi.disableCurrency(id,currencyId);await reload();}
    catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo deshabilitar la moneda.')}
    finally{setSaving(false)}
  }

  return <div className="modal-backdrop" role="presentation"><section className="modal" role="dialog" aria-modal="true" aria-labelledby="hotel-detail-title">
    <div className="modal-head"><h2 id="hotel-detail-title">Detalle del hotel</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading&&<p role="status">Cargando información del hotel…</p>}
    {error&&<p role="alert" className="no-results">{error}</p>}
    {hotel&&<>
      <h3>{hotel.nombre}</h3>
      <dl className="detail-grid">
        <div><dt>Dirección</dt><dd>{hotel.direccion}</dd></div><div><dt>Ciudad y país</dt><dd>{hotel.ciudad}, {hotel.pais}</dd></div>
        <div><dt>Código postal</dt><dd>{hotel.codigo_postal??'No registrado'}</dd></div><div><dt>Teléfono</dt><dd>{hotel.telefono??'No registrado'}</dd></div>
        <div><dt>Email</dt><dd>{hotel.email??'No registrado'}</dd></div><div><dt>Categoría</dt><dd>{hotel.categoria} · {hotel.estrellas} estrellas</dd></div>
        <div><dt>Fecha de apertura</dt><dd>{hotel.fecha_apertura??'No registrada'}</dd></div><div><dt>Estado</dt><dd>{hotel.activo?'Activo':'Inactivo'}</dd></div>
      </dl>
      <h3>Monedas habilitadas</h3>
      {currencies.length?<div className="table-wrap"><table><thead><tr><th>Moneda</th><th>Símbolo</th><th>Uso</th><th>Acciones</th></tr></thead><tbody>{currencies.map(currency=><tr key={currency.id_moneda}>
        <td>{currency.codigo_iso} · {currency.nombre}</td><td>{currency.simbolo}</td><td>{currency.es_principal?'Principal':'Adicional'}</td>
        <td>{!currency.es_principal&&<button className="text-btn" disabled={saving} onClick={()=>void makePrimary(currency.id_moneda)}><Star size={13}/> Principal</button>} {!currency.es_principal&&<button className="text-btn danger" disabled={saving} onClick={()=>void disable(currency.id_moneda)}><Trash2 size={13}/> Quitar</button>}</td>
      </tr>)}</tbody></table></div>:<p className="no-results">No hay monedas habilitadas para este hotel.</p>}
      <div className="inline-form"><label>Habilitar moneda<select value={currencyId} onChange={e=>setCurrencyId(e.target.value)}><option value="">Seleccionar moneda</option>{allCurrencies.filter(c=>!currencies.some(row=>row.id_moneda===c.id_moneda)).map(c=><option key={c.id_moneda} value={c.id_moneda}>{c.codigo_iso} · {c.nombre}</option>)}</select></label><button className="secondary" disabled={!currencyId||saving} onClick={()=>void enable()}><Plus size={14}/> Habilitar</button></div>
    </>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cerrar</button></div>
  </section></div>;
}
