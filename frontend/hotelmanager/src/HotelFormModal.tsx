import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, catalogApi, referenceApi, hotelApi, type ApiCity, type ApiHotelCategory, type ApiHotelDetail } from './api';

type FormValues = {
  nombre: string; id_ciudad: string; id_categoria_hotel: string; direccion: string;
  codigo_postal: string; telefono: string; email: string; fecha_apertura: string; activo: boolean;
};

const empty: FormValues = {
  nombre: '', id_ciudad: '', id_categoria_hotel: '', direccion: '',
  codigo_postal: '', telefono: '', email: '', fecha_apertura: '', activo: true,
};

export default function HotelFormModal({ id, onClose, onSaved }: { id?: number; onClose: () => void; onSaved: () => void }) {
  const [values,setValues]=useState<FormValues>(empty);
  const [cities,setCities]=useState<ApiCity[]>([]);
  const [categories,setCategories]=useState<ApiHotelCategory[]>([]);
  const [loading,setLoading]=useState(true);
  const [saving,setSaving]=useState(false);
  const [error,setError]=useState('');

  useEffect(()=>{
    let active=true;
    Promise.all([
      referenceApi.cities(),
      referenceApi.hotelCategories(),
      id ? hotelApi.detail(id) : Promise.resolve(null),
    ]).then(([cityRows,categoryRows,hotel])=>{
      if(!active)return;
      setCities(cityRows);setCategories(categoryRows);
      if(hotel)setValues({
        nombre:hotel.nombre,id_ciudad:String(hotel.id_ciudad),id_categoria_hotel:String(hotel.id_categoria_hotel),
        direccion:hotel.direccion,codigo_postal:hotel.codigo_postal??'',telefono:hotel.telefono??'',
        email:hotel.email??'',fecha_apertura:hotel.fecha_apertura??'',activo:hotel.activo,
      });
    }).catch(cause=>{if(active)setError(cause instanceof ApiError?cause.message:'No se pudieron cargar los catálogos del hotel.')})
      .finally(()=>{if(active)setLoading(false)});
    return()=>{active=false};
  },[id]);

  function set<K extends keyof FormValues>(key:K,value:FormValues[K]){
    setValues(current=>({...current,[key]:value}));
  }

  async function submit(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault();setSaving(true);setError('');
    try{
      const payload={
        nombre:values.nombre.trim(),id_ciudad:Number(values.id_ciudad),
        id_categoria_hotel:Number(values.id_categoria_hotel),direccion:values.direccion.trim(),
        codigo_postal:values.codigo_postal.trim()||null,telefono:values.telefono.trim()||null,
        email:values.email.trim()||null,fecha_apertura:values.fecha_apertura||null,activo:values.activo,
      };
      if(id)await catalogApi.updateHotel(id,payload);else await catalogApi.createHotel(payload);
      onSaved();onClose();
    }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo guardar el hotel.')}
    finally{setSaving(false)}
  }

  return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="hotel-form-title" onSubmit={submit}>
    <div className="modal-head"><h2 id="hotel-form-title">{id?'Editar hotel':'Registrar hotel'}</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    {loading?<p role="status">Cargando catálogos…</p>:<>
      <label>Nombre<input required maxLength={150} value={values.nombre} onChange={e=>set('nombre',e.target.value)}/></label>
      <div className="form-row">
        <label>Ciudad<select required value={values.id_ciudad} onChange={e=>set('id_ciudad',e.target.value)}><option value="">Seleccionar</option>{cities.map(city=><option key={city.id_ciudad} value={city.id_ciudad}>{city.nombre}, {city.pais}</option>)}</select></label>
        <label>Categoría<select required value={values.id_categoria_hotel} onChange={e=>set('id_categoria_hotel',e.target.value)}><option value="">Seleccionar</option>{categories.map(category=><option key={category.id_categoria_hotel} value={category.id_categoria_hotel}>{category.nombre} · {category.estrellas}★</option>)}</select></label>
      </div>
      <label>Dirección<input required maxLength={200} value={values.direccion} onChange={e=>set('direccion',e.target.value)}/></label>
      <div className="form-row"><label>Código postal<input maxLength={15} value={values.codigo_postal} onChange={e=>set('codigo_postal',e.target.value)}/></label><label>Teléfono<input maxLength={30} value={values.telefono} onChange={e=>set('telefono',e.target.value)}/></label></div>
      <div className="form-row"><label>Email<input type="email" maxLength={150} value={values.email} onChange={e=>set('email',e.target.value)}/></label><label>Fecha de apertura<input type="date" value={values.fecha_apertura} onChange={e=>set('fecha_apertura',e.target.value)}/></label></div>
      {id&&<label className="check-row"><input type="checkbox" checked={values.activo} onChange={e=>set('activo',e.target.checked)}/> Hotel activo</label>}
    </>}
    {error&&<p role="alert" className="no-results">{error}</p>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={loading||saving||cities.length===0||categories.length===0}>{saving?'Guardando…':'Guardar hotel'}</button></div>
  </form></div>;
}
