import { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, Building2, ClipboardList, HardHat, Package, Plus, RefreshCw, Trash2, Wrench } from 'lucide-react';
import { maintenanceApi } from './api';

type Row = Record<string, unknown>;
type Tab = 'incidents' | 'facilities' | 'equipment' | 'interventions';
const tabs: { id: Tab; label: string; icon: typeof AlertTriangle }[] = [
  { id: 'incidents', label: 'Incidencias', icon: AlertTriangle },
  { id: 'facilities', label: 'Instalaciones', icon: Building2 },
  { id: 'equipment', label: 'Equipamiento', icon: Package },
  { id: 'interventions', label: 'Intervenciones', icon: Wrench },
];
const value = (row: Row, key: string) => row[key] == null ? '—' : String(row[key]);
const asNumber = (form: FormData, key: string) => Number(form.get(key));
const optionalNumber = (form: FormData, key: string) => form.get(key) ? Number(form.get(key)) : null;

export default function MaintenancePage() {
  const [tab, setTab] = useState<Tab>('incidents');
  const [rows, setRows] = useState<Row[]>([]);
  const [hotels, setHotels] = useState<Row[]>([]);
  const [facilityTypes, setFacilityTypes] = useState<Row[]>([]);
  const [equipmentTypes, setEquipmentTypes] = useState<Row[]>([]);
  const [facilities, setFacilities] = useState<Row[]>([]);
  const [equipment, setEquipment] = useState<Row[]>([]);
  const [incidents, setIncidents] = useState<Row[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [nextHotels, nextFacilityTypes, nextEquipmentTypes, nextFacilities, nextEquipment, nextIncidents, nextInterventions] = await Promise.all([
        fetch((import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1') + '/hotels?limit=200').then(r => { if (!r.ok) throw new Error('No se pudieron cargar los hoteles'); return r.json(); }),
        maintenanceApi.facilityTypes(), maintenanceApi.equipmentTypes(),
        maintenanceApi.facilities(), maintenanceApi.equipment(), maintenanceApi.incidents(),
        maintenanceApi.interventions(),
      ]);
      setHotels(nextHotels); setFacilityTypes(nextFacilityTypes); setEquipmentTypes(nextEquipmentTypes);
      setFacilities(nextFacilities); setEquipment(nextEquipment); setIncidents(nextIncidents);
      const data = tab === 'incidents' ? nextIncidents : tab === 'facilities' ? nextFacilities : tab === 'equipment' ? nextEquipment : nextInterventions;
      setRows(data);
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo cargar mantenimiento.'); }
    finally { setLoading(false); }
  }, [tab]);

  useEffect(() => { void load(); }, [load]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setSaving(true); setError(''); setNotice('');
    const form = new FormData(event.currentTarget);
    try {
      if (tab === 'facilities') {
        await maintenanceApi.createFacility({
          id_hotel: asNumber(form, 'id_hotel'), id_tipo_instalacion: asNumber(form, 'id_tipo_instalacion'),
          nombre: String(form.get('nombre')), ubicacion: form.get('ubicacion') || null,
          capacidad: optionalNumber(form, 'capacidad'),
        });
      } else if (tab === 'equipment') {
        const location = String(form.get('ubicacion_tipo'));
        await maintenanceApi.createEquipment({
          id_tipo_equipamiento: asNumber(form, 'id_tipo_equipamiento'),
          id_instalacion: location === 'instalacion' ? asNumber(form, 'id_instalacion') : null,
          id_habitacion: location === 'habitacion' ? asNumber(form, 'id_habitacion') : null,
          nombre: String(form.get('nombre')), marca: form.get('marca') || null,
          modelo: form.get('modelo') || null, numero_serie: form.get('numero_serie') || null,
          estado: 'OPERATIVO',
        });
      } else if (tab === 'incidents') {
        const kind = String(form.get('elemento'));
        await maintenanceApi.createIncident({
          id_habitacion: kind === 'habitacion' ? asNumber(form, 'elemento_id') : null,
          id_instalacion: kind === 'instalacion' ? asNumber(form, 'elemento_id') : null,
          id_equipamiento: kind === 'equipo' ? asNumber(form, 'elemento_id') : null,
          titulo: String(form.get('titulo')), descripcion: form.get('descripcion') || null,
          prioridad: String(form.get('prioridad')), estado: 'ABIERTA',
        });
      } else {
        await maintenanceApi.createIntervention({
          id_incidencia: asNumber(form, 'id_incidencia'),
          descripcion_trabajo: String(form.get('descripcion_trabajo')),
          fecha_inicio: new Date(String(form.get('fecha_inicio'))).toISOString(),
          fecha_fin: form.get('fecha_fin') ? new Date(String(form.get('fecha_fin'))).toISOString() : null,
          resultado: form.get('resultado') || null,
        });
      }
      setShowForm(false); setNotice('Registro guardado correctamente.'); await load();
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo guardar el registro.'); }
    finally { setSaving(false); }
  }

  async function updateStatus(row: Row) {
    try {
      if (tab === 'incidents') {
        const id = Number(row.id_incidencia);
        const state = String(row.estado);
        const next = state === 'ABIERTA' ? 'EN_PROCESO' : state === 'EN_PROCESO' ? 'RESUELTA' : 'CERRADA';
        await maintenanceApi.updateIncident(id, { estado: next, ...(next === 'RESUELTA' ? { fecha_resolucion: new Date().toISOString() } : {}) });
      } else if (tab === 'equipment') {
        const id = Number(row.id_equipamiento);
        const state = String(row.estado);
        const next = state === 'OPERATIVO' ? 'EN_REPARACION' : state === 'EN_REPARACION' ? 'BAJA' : 'OPERATIVO';
        await maintenanceApi.updateEquipment(id, { estado: next });
      } else return;
      setNotice('Estado actualizado.'); await load();
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo actualizar el estado.'); }
  }

  async function remove(row: Row) {
    if (!window.confirm('¿Eliminar este registro? Si tiene referencias históricas, la base de datos impedirá la operación.')) return;
    try {
      if (tab === 'facilities') await maintenanceApi.deleteFacility(Number(row.id_instalacion));
      else if (tab === 'equipment') await maintenanceApi.deleteEquipment(Number(row.id_equipamiento));
      else if (tab === 'incidents') await maintenanceApi.deleteIncident(Number(row.id_incidencia));
      else await maintenanceApi.deleteIntervention(Number(row.id_intervencion));
      setNotice('Registro eliminado.'); await load();
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo eliminar.'); }
  }

  const columns: Record<Tab, { key: string; label: string }[]> = {
    incidents: [{key:'id_incidencia',label:'ID'},{key:'titulo',label:'Incidencia'},{key:'id_hotel',label:'Hotel'},{key:'prioridad',label:'Prioridad'},{key:'estado',label:'Estado'},{key:'fecha_reporte',label:'Reportada'}],
    facilities: [{key:'id_instalacion',label:'ID'},{key:'nombre',label:'Instalación'},{key:'hotel_nombre',label:'Hotel'},{key:'tipo_instalacion_nombre',label:'Tipo'},{key:'ubicacion',label:'Ubicación'},{key:'capacidad',label:'Capacidad'}],
    equipment: [{key:'id_equipamiento',label:'ID'},{key:'nombre',label:'Equipo'},{key:'tipo_equipamiento_nombre',label:'Tipo'},{key:'id_hotel',label:'Hotel'},{key:'numero_serie',label:'N.º serie'},{key:'estado',label:'Estado'}],
    interventions: [{key:'id_intervencion',label:'ID'},{key:'id_incidencia',label:'Incidencia'},{key:'descripcion_trabajo',label:'Trabajo'},{key:'fecha_inicio',label:'Inicio'},{key:'fecha_fin',label:'Fin'},{key:'resultado',label:'Resultado'}],
  };

  return <section className="maintenance-page">
    <div className="panel">
      <div className="panel-title"><div><h2>Centro de mantenimiento</h2><p>Instalaciones, equipos, incidencias e intervenciones conectados a PostgreSQL.</p></div><button className="secondary" onClick={() => void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
      <div className="maintenance-tabs" role="tablist" aria-label="Secciones de mantenimiento">
        {tabs.map(item => <button key={item.id} role="tab" aria-selected={tab === item.id} className={tab === item.id ? 'maintenance-tab active' : 'maintenance-tab'} onClick={() => { setTab(item.id); setShowForm(false); setNotice(''); }}>{<item.icon size={16}/>} {item.label}</button>)}
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}{notice && <p className="form-success" role="status">{notice}</p>}
      <div className="panel-title maintenance-toolbar"><div><h3>{tabs.find(item => item.id === tab)?.label}</h3><p>{rows.length} registros · {facilities.length} instalaciones · {equipment.length} equipos disponibles</p></div><button className="primary" onClick={() => setShowForm(value => !value)}><Plus size={16}/>{showForm ? 'Cerrar' : 'Nuevo registro'}</button></div>
      {showForm && <form className="maintenance-form" onSubmit={submit}>
        {tab === 'facilities' && <>
          <label>Hotel<select name="id_hotel" required>{hotels.map(h => <option key={String(h.id_hotel)} value={String(h.id_hotel)}>{String(h.nombre)}</option>)}</select></label>
          <label>Tipo de instalación<select name="id_tipo_instalacion" required>{facilityTypes.map(t => <option key={String(t.id_tipo_instalacion)} value={String(t.id_tipo_instalacion)}>{String(t.nombre)}</option>)}</select></label>
          <label>Nombre<input name="nombre" required maxLength={100}/></label><label>Ubicación<input name="ubicacion" maxLength={100}/></label><label>Capacidad<input name="capacidad" type="number" min="1"/></label>
        </>}
        {tab === 'equipment' && <>
          <label>Tipo de equipo<select name="id_tipo_equipamiento" required>{equipmentTypes.map(t => <option key={String(t.id_tipo_equipamiento)} value={String(t.id_tipo_equipamiento)}>{String(t.nombre)}</option>)}</select></label>
          <label>Ubicar en<select name="ubicacion_tipo"><option value="instalacion">Instalación</option><option value="habitacion">Habitación</option></select></label>
          <label>ID de instalación<input name="id_instalacion" type="number" min="1" placeholder="Si corresponde"/></label><label>ID de habitación<input name="id_habitacion" type="number" min="1" placeholder="Si corresponde"/></label>
          <label>Nombre<input name="nombre" required maxLength={100}/></label><label>Marca<input name="marca"/></label><label>Modelo<input name="modelo"/></label><label>N.º de serie<input name="numero_serie"/></label>
        </>}
        {tab === 'incidents' && <>
          <label>Elemento afectado<select name="elemento"><option value="habitacion">Habitación</option><option value="instalacion">Instalación</option><option value="equipo">Equipamiento</option></select></label>
          <label>ID del elemento<input name="elemento_id" type="number" min="1" required/></label><label>Título<input name="titulo" required maxLength={150}/></label>
          <label>Prioridad<select name="prioridad"><option>MEDIA</option><option>BAJA</option><option>ALTA</option><option>CRITICA</option></select></label><label className="wide">Descripción<textarea name="descripcion" rows={2}/></label>
        </>}
        {tab === 'interventions' && <>
          <label>Incidencia<select name="id_incidencia" required>{incidents.map(i => <option key={String(i.id_incidencia)} value={String(i.id_incidencia)}>#{String(i.id_incidencia)} · {String(i.titulo)}</option>)}</select></label>
          <label>Inicio<input name="fecha_inicio" type="datetime-local" required/></label><label>Fin<input name="fecha_fin" type="datetime-local"/></label>
          <label className="wide">Trabajo realizado<input name="descripcion_trabajo" required/></label><label className="wide">Resultado<input name="resultado" maxLength={200}/></label>
        </>}
        <div className="maintenance-form-actions"><button className="primary" disabled={saving}>{saving ? 'Guardando…' : 'Guardar registro'}</button></div>
      </form>}
      {loading ? <div className="empty"><RefreshCw size={22}/> Cargando datos de mantenimiento…</div> : <div className="table-wrap"><table><thead><tr>{columns[tab].map(col => <th key={col.key}>{col.label}</th>)}<th>Acciones</th></tr></thead><tbody>
        {rows.map(row => <tr key={String(row[columns[tab][0].key])}>{columns[tab].map(col => <td key={col.key}>{value(row,col.key)}</td>)}<td className="maintenance-actions">
          {(tab === 'incidents' && !['RESUELTA','CERRADA'].includes(String(row.estado))) || (tab === 'equipment' && String(row.estado) !== 'BAJA') ? <button className="text-btn" onClick={() => void updateStatus(row)}>Cambiar estado</button> : null}
          <button className="text-btn danger" onClick={() => void remove(row)} aria-label="Eliminar registro"><Trash2 size={14}/></button>
        </td></tr>)}
      </tbody></table>{rows.length === 0 && <div className="empty"><ClipboardList size={24}/><p>No hay registros para mostrar.</p></div>}</div>}
    </div>
    <div className="maintenance-note"><HardHat size={16}/> Los cambios respetan las restricciones del modelo. Si existen relaciones históricas, la base de datos bloquea el borrado.</div>
  </section>;
}
