import { useEffect,useState } from 'react';
import { Plus,RefreshCw,Users,Clock3 } from 'lucide-react';
import { ApiError,employeeApi,hotelApi,peopleApi,type ApiDepartment,type ApiPosition,type ApiEmployee,type ApiEmployeeSchedule,type ApiHotel,type ApiPerson } from './api';

export default function EmployeesPage(){
 const [hotels,setHotels]=useState<ApiHotel[]>([]);const [people,setPeople]=useState<ApiPerson[]>([]);
 const [departments,setDepartments]=useState<ApiDepartment[]>([]);const [positions,setPositions]=useState<ApiPosition[]>([]);
 const [employees,setEmployees]=useState<ApiEmployee[]>([]);const [schedules,setSchedules]=useState<ApiEmployeeSchedule[]>([]);
 const [hotelId,setHotelId]=useState('');const [tab,setTab]=useState<'organization'|'employees'|'schedules'>('employees');
 const [departmentName,setDepartmentName]=useState('');const [positionName,setPositionName]=useState('');const [departmentId,setDepartmentId]=useState('');
 const [personId,setPersonId]=useState('');const [positionId,setPositionId]=useState('');const [employeeCode,setEmployeeCode]=useState('');
 const [hireDate,setHireDate]=useState(new Date().toISOString().slice(0,10));const [employeeId,setEmployeeId]=useState('');
 const [day,setDay]=useState('1');const [start,setStart]=useState('08:00');const [end,setEnd]=useState('16:00');const [validFrom,setValidFrom]=useState(new Date().toISOString().slice(0,10));
 const [loading,setLoading]=useState(false);const [saving,setSaving]=useState(false);const [error,setError]=useState('');

 async function load(selected=hotelId){
  setLoading(true);setError('');
  try{
   const [hs,ps,ds]=await Promise.all([hotelApi.list({active:true,limit:200,offset:0}),peopleApi.list({limit:200,offset:0}),employeeApi.departments()]);
   setHotels(hs);setPeople(ps);setDepartments(ds);
   const id=selected||String(hs[0]?.id_hotel??'');if(id)setHotelId(id);
   const [pos,emps,sch]=await Promise.all([employeeApi.positions(),employeeApi.employees({id_hotel:id?Number(id):undefined,activo:true}),employeeApi.schedules()]);
   setPositions(pos);setEmployees(emps);setSchedules(sch);
   if(!departmentId&&ds[0])setDepartmentId(String(ds[0].id_departamento));
   if(!positionId&&pos[0])setPositionId(String(pos[0].id_cargo));
   if(!personId&&ps[0])setPersonId(String(ps[0].id_persona));
   if(!employeeId&&emps[0])setEmployeeId(String(emps[0].id_empleado));
  }catch(cause){setError(cause instanceof ApiError?cause.message:'No se pudo cargar la organización y los empleados.')}
  finally{setLoading(false)}
 }
 useEffect(()=>{void load('')},[]);
 async function mutate(action:()=>Promise<unknown>){setSaving(true);setError('');try{await action();await load(hotelId)}catch(cause){setError(cause instanceof ApiError?cause.message:'La operación no se pudo completar.')}finally{setSaving(false)}}
 return <section className="panel table-panel">
  <div className="panel-title"><div><h2>Empleados y organización</h2><p>Departamentos, cargos, personal y horarios. Nóminas fuera de alcance.</p></div><button className="secondary" onClick={()=>void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button></div>
  <div className="table-filters"><label>Hotel<select value={hotelId} onChange={e=>{setHotelId(e.target.value);void load(e.target.value)}}><option value="">Todos los hoteles</option>{hotels.map(h=><option key={h.id_hotel} value={h.id_hotel}>{h.nombre}</option>)}</select></label></div>
  <div className="tabs" role="tablist"><button className={tab==='employees'?'tab active':'tab'} onClick={()=>setTab('employees')}>Empleados</button><button className={tab==='organization'?'tab active':'tab'} onClick={()=>setTab('organization')}>Departamentos y cargos</button><button className={tab==='schedules'?'tab active':'tab'} onClick={()=>setTab('schedules')}>Horarios</button></div>
  {error&&<p role="alert" className="no-results">{error}</p>}{loading&&<p role="status" className="no-results">Cargando datos…</p>}
  {tab==='organization'&&<>
   <div className="split-panels">
    <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>employeeApi.createDepartment({nombre:departmentName.trim()})).then(()=>setDepartmentName(''))}}>
     <h3>Nuevo departamento</h3><label>Nombre<input required maxLength={80} value={departmentName} onChange={e=>setDepartmentName(e.target.value)}/></label><button className="secondary" disabled={saving}><Plus size={14}/> Crear</button>
    </form>
    <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>employeeApi.createPosition({id_departamento:Number(departmentId),nombre:positionName.trim()})).then(()=>setPositionName(''))}}>
     <h3>Nuevo cargo</h3><label>Departamento<select value={departmentId} onChange={e=>setDepartmentId(e.target.value)}>{departments.map(d=><option key={d.id_departamento} value={d.id_departamento}>{d.nombre}</option>)}</select></label><label>Nombre<input required maxLength={80} value={positionName} onChange={e=>setPositionName(e.target.value)}/></label><button className="secondary" disabled={saving||!departments.length}><Plus size={14}/> Crear</button>
    </form>
   </div>
   <div className="split-panels"><div><h3>Departamentos</h3><div className="chip-list">{departments.map(d=><span className="chip" key={d.id_departamento}>{d.nombre}</span>)}</div></div><div><h3>Cargos</h3><div className="chip-list">{positions.map(p=><span className="chip" key={p.id_cargo}>{p.nombre} · {p.departamento_nombre}</span>)}</div></div></div>
  </>}
  {tab==='employees'&&<>
   <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>employeeApi.createEmployee({id_persona:Number(personId),id_hotel:Number(hotelId),id_cargo:Number(positionId),codigo_empleado:employeeCode.trim(),fecha_contratacion:hireDate})).then(()=>setEmployeeCode(''))}}>
    <h3><Users size={17}/> Registrar empleado</h3>
    <div className="form-row"><label>Persona<select required value={personId} onChange={e=>setPersonId(e.target.value)}>{people.map(p=><option key={p.id_persona} value={p.id_persona}>{p.nombres} {p.apellidos} · {p.numero_documento}</option>)}</select></label><label>Cargo<select required value={positionId} onChange={e=>setPositionId(e.target.value)}>{positions.map(p=><option key={p.id_cargo} value={p.id_cargo}>{p.nombre} · {p.departamento_nombre}</option>)}</select></label></div>
    <div className="form-row"><label>Código<input required maxLength={20} value={employeeCode} onChange={e=>setEmployeeCode(e.target.value)}/></label><label>Contratación<input required type="date" value={hireDate} onChange={e=>setHireDate(e.target.value)}/></label></div>
    <button className="secondary" disabled={saving||!hotelId||!people.length||!positions.length}><Plus size={14}/> Registrar empleado</button>
   </form>
   <h3>Personal del hotel</h3><div className="table-wrap"><table><thead><tr><th>Empleado</th><th>Código</th><th>Cargo</th><th>Departamento</th><th>Contratación</th><th>Estado</th><th>Acción</th></tr></thead><tbody>{employees.map(e=><tr key={e.id_empleado}><td>{e.nombres} {e.apellidos}</td><td>{e.codigo_empleado}</td><td>{e.cargo_nombre}</td><td>{e.departamento_nombre}</td><td>{e.fecha_contratacion}</td><td><span className={e.fecha_baja?'status muted':'status good'}>{e.fecha_baja?'Baja':'Activo'}</span></td><td>{!e.fecha_baja&&<button className="text-btn danger" disabled={saving} onClick={()=>{if(window.confirm('¿Dar de baja a este empleado?'))void mutate(()=>employeeApi.updateEmployee(e.id_empleado,{fecha_baja:new Date().toISOString().slice(0,10)}))}}>Dar baja</button>}</td></tr>)}</tbody></table></div>
  </>}
  {tab==='schedules'&&<>
   <form className="inline-editor" onSubmit={e=>{e.preventDefault();void mutate(()=>employeeApi.createSchedule({id_empleado:Number(employeeId),dia_semana:Number(day),hora_inicio:start,hora_fin:end,vigente_desde:validFrom}))}}>
    <h3><Clock3 size={17}/> Asignar horario</h3><div className="form-row"><label>Empleado<select value={employeeId} onChange={e=>setEmployeeId(e.target.value)}>{employees.map(e=><option key={e.id_empleado} value={e.id_empleado}>{e.nombres} {e.apellidos} · {e.codigo_empleado}</option>)}</select></label><label>Día<select value={day} onChange={e=>setDay(e.target.value)}>{['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'].map((d,i)=><option key={d} value={i+1}>{d}</option>)}</select></label></div>
    <div className="form-row"><label>Desde<input type="time" value={start} onChange={e=>setStart(e.target.value)}/></label><label>Hasta<input type="time" value={end} onChange={e=>setEnd(e.target.value)}/></label><label>Vigente desde<input type="date" value={validFrom} onChange={e=>setValidFrom(e.target.value)}/></label></div>
    <button className="secondary" disabled={saving||!employees.length}><Plus size={14}/> Guardar horario</button>
   </form>
   <h3>Horarios registrados</h3><div className="table-wrap"><table><thead><tr><th>Empleado ID</th><th>Día</th><th>Inicio</th><th>Fin</th><th>Vigente desde</th><th>Hasta</th></tr></thead><tbody>{schedules.map(s=><tr key={s.id_horario_empleado}><td>{s.id_empleado}</td><td>{['','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'][s.dia_semana]}</td><td>{s.hora_inicio}</td><td>{s.hora_fin}</td><td>{s.vigente_desde}</td><td>{s.vigente_hasta??'Indefinido'}</td></tr>)}</tbody></table></div>
  </>}
 </section>;
}
