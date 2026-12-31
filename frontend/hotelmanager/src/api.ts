/**
 * Cliente HTTP centralizado para la API versionada de HotelManager.
 * Solo expone operaciones que existen actualmente en el backend.
 * No contiene credenciales ni lógica de negocio.
 */
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly detail?: unknown) {
    super(message);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    const accessToken = typeof window !== 'undefined'
      ? window.sessionStorage.getItem('hotelmanager_access_token') : null;
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        Accept: 'application/json',
        ...(init.body ? { 'Content-Type': 'application/json' } : {}),
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
        ...init.headers,
      },
    });
  } catch {
    throw new ApiError('No se pudo conectar con el servidor. Comprueba la API y tu conexión.', 0);
  }

  const contentType = response.headers.get('content-type') || '';
  const payload: unknown = contentType.includes('application/json') ? await response.json() : await response.text();
  if (!response.ok) {
    const detail = typeof payload === 'object' && payload !== null && 'detail' in payload
      ? (payload as { detail: unknown }).detail : payload;
    const message = typeof detail === 'string' ? detail : `La API respondió con el estado ${response.status}.`;
    throw new ApiError(message, response.status, detail);
  }
  return payload as T;
}

function query(params: Record<string, string | number | boolean | undefined>): string {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined) search.set(key, String(value));
  });
  const value = search.toString();
  return value ? `?${value}` : '';
}

export type ApiHealth = { status: 'ok' | 'degraded'; database: 'connected' | 'unavailable' };
export type ApiHotel = {
  id_hotel: number; nombre: string; direccion: string; telefono: string | null;
  email: string | null; activo: boolean; ciudad: string; pais: string;
  categoria: string; estrellas: number;
};
export type ApiHotelDetail = ApiHotel & { id_ciudad: number; id_categoria_hotel: number; codigo_postal: string | null; fecha_apertura: string | null };
export type ApiRoomState = 'DISPONIBLE' | 'OCUPADA' | 'LIMPIEZA' | 'MANTENIMIENTO' | 'FUERA_DE_SERVICIO';
export type ApiRoom = {
  id_habitacion: number; numero: string | number; piso: number | null; estado: string;
  id_tipo_habitacion: number; tipo: string; capacidad_maxima: number;
};
export type ApiCurrency = {
  id_moneda: number; codigo_iso: string; nombre: string; simbolo: string;
  decimales: number; es_principal: boolean; fecha_habilitacion: string;
};
export type ApiReservation = {
  id_reserva: number; codigo_reserva: string; id_hotel: number; hotel: string;
  id_cliente: number; id_moneda: number; fecha_creacion: string; estado: string;
  observaciones: string | null;
};
export type ApiReservationDetail = ApiReservation & {
  rooms: { id_reserva_habitacion: number; id_habitacion: number; numero: string | number; fecha_entrada: string; fecha_salida: string; precio_noche_acordado: string; estado_asignacion: string }[];
  guests: { id_persona: number; nombres: string; apellidos: string; es_titular: boolean }[];
  assignments: { id_habitacion: number; id_persona: number }[];
};
export type ApiClient = {
  id_cliente: number; tipo_cliente: 'PERSONA' | 'EMPRESA'; fecha_registro: string;
  persona: {
    id_persona: number; nombres: string; apellidos: string; tipo_documento: string;
    numero_documento: string; fecha_nacimiento: string | null;
    id_pais_nacionalidad: number | null; email: string | null; telefono: string | null;
  } | null;
  empresa: {
    id_empresa: number; razon_social: string; identificador_fiscal: string;
    email: string | null; telefono: string | null; direccion: string | null; id_ciudad: number | null;
  } | null;
};
export type ClientCreate = {
  tipo_cliente: 'PERSONA'; persona: {
    nombres: string; apellidos: string; tipo_documento: 'DNI' | 'PASAPORTE' | 'NIE' | 'CARNE_IDENTIDAD' | 'OTRO';
    numero_documento: string; fecha_nacimiento?: string | null; id_pais_nacionalidad?: number | null;
    email?: string | null; telefono?: string | null;
  };
} | {
  tipo_cliente: 'EMPRESA'; empresa: {
    razon_social: string; identificador_fiscal: string; email?: string | null;
    telefono?: string | null; direccion?: string | null; id_ciudad?: number | null;
  };
};

export const healthApi = {
  get: () => request<ApiHealth>('/health'),
};

export const hotelApi = {
  list: (params: { active?: boolean; limit?: number; offset?: number } = {}) =>
    request<ApiHotel[]>(`/hotels${query(params)}`),
  detail: (id: number) => request<ApiHotelDetail>(`/hotels/${id}`),
  rooms: (hotelId: number, state?: ApiRoomState, limit = 50, offset = 0) =>
    request<ApiRoom[]>(`/hotels/${hotelId}/rooms${query({ state, limit, offset })}`),
  currencies: (hotelId: number, limit = 50, offset = 0) =>
    request<ApiCurrency[]>(`/hotels/${hotelId}/currencies${query({ limit, offset })}`),
};

export const reservationApi = {
  list: (params: { hotel_id?: number; status?: string; limit?: number; offset?: number } = {}) =>
    request<ApiReservation[]>(`/reservations${query(params)}`),
  detail: (id: number) => request<ApiReservationDetail>(`/reservations/${id}`),
  create: (payload: {
    id_hotel: number; id_cliente: number; id_moneda: number; codigo_reserva: string;
    observaciones?: string | null;
    rooms: { id_habitacion: number; fecha_entrada: string; fecha_salida: string; precio_noche_acordado: string }[];
    guests: { id_persona: number; es_titular: boolean }[];
    assignments?: { id_habitacion: number; id_persona: number }[];
  }) => request<Record<string, unknown>>('/reservations', { method: 'POST', body: JSON.stringify(payload) }),
};

export const clientApi = {
  list: (params: { q?: string; tipo_cliente?: 'PERSONA' | 'EMPRESA'; limit?: number; offset?: number } = {}) =>
    request<ApiClient[]>(`/clients${query(params)}`),
  detail: (id: number) => request<ApiClient>(`/clients/${id}`),
  create: (payload: ClientCreate) =>
    request<{ id_cliente: number; tipo_cliente: 'PERSONA' | 'EMPRESA'; fecha_registro: string; id_persona: number | null; id_empresa: number | null }>(
      '/clients', { method: 'POST', body: JSON.stringify(payload) },
    ),
  fromPerson: (personId: number) =>
    request<{ id_cliente: number; tipo_cliente: 'PERSONA'; fecha_registro: string; id_persona: number; id_empresa: null }>(
      `/clients/from-person/${personId}`, { method: 'POST' },
    ),
};


// Contratos de los módulos operativos integrados en la Etapa 2.
export type ApiHotelAdmin = {
  id_hotel: number; nombre: string; id_ciudad: number; id_categoria_hotel: number;
  direccion: string; codigo_postal: string | null; telefono: string | null;
  email: string | null; fecha_apertura: string | null; activo: boolean;
};
export type HotelCreate = Omit<ApiHotelAdmin, 'id_hotel'>;
export type HotelUpdate = Partial<HotelCreate>;
export type ApiRoomType = { id_tipo_habitacion: number; nombre: string; descripcion: string | null; capacidad_maxima: number };
export type ApiHotelCurrency = ApiCurrency & { id_hotel: number };
export type ApiRoomRate = {
  id_tarifa_habitacion: number; id_hotel: number; id_tipo_habitacion: number;
  id_moneda: number; precio_noche: string; fecha_inicio: string; fecha_fin: string | null;
};
export type ApiAvailabilityRoom = ApiRoom;
export type ApiPerson = {
  id_persona: number; nombres: string; apellidos: string; tipo_documento: string;
  numero_documento: string; fecha_nacimiento: string | null; id_pais_nacionalidad: number | null;
  email: string | null; telefono: string | null;
};
export type PersonCreate = Pick<ApiPerson, 'nombres' | 'apellidos' | 'tipo_documento' | 'numero_documento'> & Partial<Pick<ApiPerson, 'fecha_nacimiento' | 'id_pais_nacionalidad' | 'email' | 'telefono'>>;
export type PersonUpdate = Partial<PersonCreate>;
export type ApiServiceCategory = { id_categoria_servicio: number; nombre: string; descripcion: string | null };
export type ApiService = { id_servicio: number; id_categoria_servicio: number; categoria: string; nombre: string; descripcion: string | null };
export type ApiHotelService = { id_hotel: number; id_servicio: number; servicio: string; id_instalacion: number | null; instalacion: string | null; activo: boolean };
export type ApiServiceRate = {
  id_tarifa_servicio: number; id_hotel: number; id_servicio: number; servicio: string;
  id_moneda: number; codigo_iso: string; moneda: string; unidad_cobro: string;
  precio: string; fecha_inicio: string; fecha_fin: string | null;
};
export type ApiServiceRequest = {
  id_solicitud_servicio: number; id_reserva: number; id_hotel: number; codigo_reserva: string;
  id_servicio: number; servicio: string; id_habitacion: number | null; habitacion: string | null;
  id_empleado: number | null; empleado: string | null; fecha_solicitud: string;
  cantidad: string; unidad_cobro: string; precio_unitario_acordado: string;
  estado: 'SOLICITADO' | 'EN_PROCESO' | 'COMPLETADO' | 'CANCELADO'; observaciones: string | null;
};
export type ApiDepartment = { id_departamento: number; nombre: string; descripcion: string | null };
export type ApiPosition = { id_cargo: number; id_departamento: number; departamento_nombre: string; nombre: string; descripcion: string | null };
export type ApiEmployee = {
  id_empleado: number; id_persona: number; nombres: string; apellidos: string;
  id_hotel: number; hotel_nombre: string; id_cargo: number; cargo_nombre: string;
  id_departamento: number; departamento_nombre: string; codigo_empleado: string;
  fecha_contratacion: string; fecha_baja: string | null;
};
export type ApiEmployeeSchedule = {
  id_horario_empleado: number; id_empleado: number; dia_semana: number;
  hora_inicio: string; hora_fin: string; vigente_desde: string; vigente_hasta: string | null;
};

export const catalogApi = {
  createHotel: (payload: Omit<HotelCreate, 'codigo_postal' | 'telefono' | 'email' | 'fecha_apertura' | 'activo'> & Partial<Pick<HotelCreate, 'codigo_postal' | 'telefono' | 'email' | 'fecha_apertura' | 'activo'>>) =>
    request<ApiHotelAdmin>('/hotels', { method: 'POST', body: JSON.stringify(payload) }),
  updateHotel: (id: number, payload: HotelUpdate) =>
    request<ApiHotelAdmin>(`/hotels/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  roomTypes: (params: { q?: string; limit?: number; offset?: number } = {}) =>
    request<ApiRoomType[]>(`/room-types${query(params)}`),
  createRoomType: (payload: { nombre: string; descripcion?: string | null; capacidad_maxima: number }) =>
    request<ApiRoomType>('/room-types', { method: 'POST', body: JSON.stringify(payload) }),
  updateRoomType: (id: number, payload: Partial<{ nombre: string; descripcion: string | null; capacidad_maxima: number }>) =>
    request<ApiRoomType>(`/room-types/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteRoomType: (id: number) => request<void>(`/room-types/${id}`, { method: 'DELETE' }),
  createRoom: (hotelId: number, payload: { id_tipo_habitacion: number; numero: string; piso?: number | null; estado?: ApiRoomState }) =>
    request<ApiRoom>(`/hotels/${hotelId}/rooms`, { method: 'POST', body: JSON.stringify(payload) }),
  updateRoom: (hotelId: number, roomId: number, payload: Partial<{ id_tipo_habitacion: number; numero: string; piso: number | null; estado: ApiRoomState }>) =>
    request<ApiRoom>(`/hotels/${hotelId}/rooms/${roomId}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  enableCurrency: (hotelId: number, payload: { id_moneda: number; es_principal?: boolean }) =>
    request<ApiHotelCurrency>(`/hotels/${hotelId}/currencies`, { method: 'POST', body: JSON.stringify(payload) }),
  updateCurrency: (hotelId: number, currencyId: number, esPrincipal: boolean) =>
    request<ApiHotelCurrency>(`/hotels/${hotelId}/currencies/${currencyId}`, { method: 'PATCH', body: JSON.stringify({ es_principal: esPrincipal }) }),
  disableCurrency: (hotelId: number, currencyId: number) =>
    request<void>(`/hotels/${hotelId}/currencies/${currencyId}`, { method: 'DELETE' }),
  roomRates: (hotelId: number, params: { id_tipo_habitacion?: number; id_moneda?: number; fecha?: string; limit?: number; offset?: number } = {}) =>
    request<ApiRoomRate[]>(`/hotels/${hotelId}/room-rates${query(params)}`),
  createRoomRate: (hotelId: number, payload: { id_tipo_habitacion: number; id_moneda: number; precio_noche: string; fecha_inicio: string; fecha_fin?: string | null }) =>
    request<ApiRoomRate>(`/hotels/${hotelId}/room-rates`, { method: 'POST', body: JSON.stringify(payload) }),
  updateRoomRate: (hotelId: number, rateId: number, payload: Partial<{ precio_noche: string; fecha_inicio: string; fecha_fin: string | null }>) =>
    request<ApiRoomRate>(`/hotels/${hotelId}/room-rates/${rateId}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  availability: (hotelId: number, params: { fecha_entrada: string; fecha_salida: string; huespedes?: number }) =>
    request<ApiAvailabilityRoom[]>(`/hotels/${hotelId}/availability${query(params)}`),
};

export const peopleApi = {
  list: (params: { q?: string; limit?: number; offset?: number } = {}) => request<ApiPerson[]>(`/people${query(params)}`),
  detail: (id: number) => request<ApiPerson>(`/people/${id}`),
  create: (payload: PersonCreate) => request<ApiPerson>('/people', { method: 'POST', body: JSON.stringify(payload) }),
  update: (id: number, payload: PersonUpdate) => request<ApiPerson>(`/people/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
};

export const serviceApi = {
  categories: (params: { q?: string; limit?: number; offset?: number } = {}) => request<ApiServiceCategory[]>(`/service-categories${query(params)}`),
  createCategory: (payload: { nombre: string; descripcion?: string | null }) => request<ApiServiceCategory>('/service-categories', { method: 'POST', body: JSON.stringify(payload) }),
  updateCategory: (id: number, payload: Partial<{ nombre: string; descripcion: string | null }>) => request<ApiServiceCategory>(`/service-categories/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  services: (params: { id_categoria_servicio?: number; q?: string; limit?: number; offset?: number } = {}) => request<ApiService[]>(`/services${query(params)}`),
  createService: (payload: { id_categoria_servicio: number; nombre: string; descripcion?: string | null }) => request<ApiService>('/services', { method: 'POST', body: JSON.stringify(payload) }),
  updateService: (id: number, payload: Partial<{ id_categoria_servicio: number; nombre: string; descripcion: string | null }>) => request<ApiService>(`/services/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  hotelServices: (hotelId: number, activo?: boolean) => request<ApiHotelService[]>(`/hotels/${hotelId}/services${query({ activo })}`),
  offerService: (hotelId: number, payload: { id_servicio: number; id_instalacion?: number | null; activo?: boolean }) => request<ApiHotelService>(`/hotels/${hotelId}/services`, { method: 'POST', body: JSON.stringify(payload) }),
  updateOffer: (hotelId: number, serviceId: number, payload: Partial<{ id_instalacion: number | null; activo: boolean }>) => request<ApiHotelService>(`/hotels/${hotelId}/services/${serviceId}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  rates: (hotelId: number, params: { id_servicio?: number; id_moneda?: number; fecha?: string } = {}) => request<ApiServiceRate[]>(`/hotels/${hotelId}/service-rates${query(params)}`),
  createRate: (hotelId: number, payload: { id_servicio: number; id_moneda: number; unidad_cobro: string; precio: string; fecha_inicio: string; fecha_fin?: string | null }) => request<ApiServiceRate>(`/hotels/${hotelId}/service-rates`, { method: 'POST', body: JSON.stringify(payload) }),
  requests: (params: { id_hotel?: number; id_reserva?: number; estado?: string } = {}) => request<ApiServiceRequest[]>(`/service-requests${query(params)}`),
  createRequest: (payload: { id_reserva: number; id_servicio: number; id_habitacion?: number | null; id_empleado?: number | null; cantidad?: string; observaciones?: string | null }) => request<ApiServiceRequest>('/service-requests', { method: 'POST', body: JSON.stringify(payload) }),
  updateRequest: (id: number, payload: Partial<{ id_habitacion: number | null; id_empleado: number | null; cantidad: string; estado: ApiServiceRequest['estado']; observaciones: string | null }>) => request<ApiServiceRequest>(`/service-requests/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
};

export const reservationLifecycleApi = {
  update: (id: number, payload: Partial<{ id_cliente: number; id_moneda: number; observaciones: string | null }>) =>
    request<ApiReservation>(`/reservations/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  updateStatus: (id: number, estado: 'CONFIRMADA' | 'EN_CURSO' | 'FINALIZADA' | 'CANCELADA' | 'NO_SHOW') =>
    request<ApiReservation>(`/reservations/${id}/status`, { method: 'PATCH', body: JSON.stringify({ estado }) }),
  addRoom: (id: number, payload: { id_habitacion: number; fecha_entrada: string; fecha_salida: string; precio_noche_acordado: string }) =>
    request<{ id_reserva: number; id_habitacion: number }>(`/reservations/${id}/rooms`, { method: 'POST', body: JSON.stringify(payload) }),
  removeRoom: (id: number, roomId: number) => request<void>(`/reservations/${id}/rooms/${roomId}`, { method: 'DELETE' }),
  addGuest: (id: number, payload: { id_persona: number; es_titular?: boolean }) =>
    request<Record<string, unknown>>(`/reservations/${id}/guests`, { method: 'POST', body: JSON.stringify(payload) }),
  updateGuest: (id: number, personId: number, esTitular: boolean) =>
    request<Record<string, unknown>>(`/reservations/${id}/guests/${personId}`, { method: 'PATCH', body: JSON.stringify({ es_titular: esTitular }) }),
  removeGuest: (id: number, personId: number) => request<void>(`/reservations/${id}/guests/${personId}`, { method: 'DELETE' }),
  replaceAssignments: (id: number, assignments: { id_habitacion: number; id_persona: number }[]) =>
    request<{ id_reserva: number; assignments: { id_habitacion: number; id_persona: number }[] }>(`/reservations/${id}/assignments`, { method: 'PUT', body: JSON.stringify({ assignments }) }),
};

export const employeeApi = {
  departments: () => request<ApiDepartment[]>('/departments'),
  createDepartment: (payload: { nombre: string; descripcion?: string | null }) => request<ApiDepartment>('/departments', { method: 'POST', body: JSON.stringify(payload) }),
  updateDepartment: (id: number, payload: Partial<{ nombre: string; descripcion: string | null }>) => request<ApiDepartment>(`/departments/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteDepartment: (id: number) => request<void>(`/departments/${id}`, { method: 'DELETE' }),
  positions: (params: { id_departamento?: number } = {}) => request<ApiPosition[]>(`/positions${query(params)}`),
  createPosition: (payload: { id_departamento: number; nombre: string; descripcion?: string | null }) => request<ApiPosition>('/positions', { method: 'POST', body: JSON.stringify(payload) }),
  updatePosition: (id: number, payload: Partial<{ id_departamento: number; nombre: string; descripcion: string | null }>) => request<ApiPosition>(`/positions/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deletePosition: (id: number) => request<void>(`/positions/${id}`, { method: 'DELETE' }),
  employees: (params: { id_hotel?: number; id_departamento?: number; id_cargo?: number; activo?: boolean; q?: string } = {}) => request<ApiEmployee[]>(`/employees${query(params)}`),
  createEmployee: (payload: { id_persona: number; id_hotel: number; id_cargo: number; codigo_empleado: string; fecha_contratacion: string; fecha_baja?: string | null }) => request<ApiEmployee>('/employees', { method: 'POST', body: JSON.stringify(payload) }),
  updateEmployee: (id: number, payload: Partial<{ id_persona: number; id_hotel: number; id_cargo: number; codigo_empleado: string; fecha_contratacion: string; fecha_baja: string | null }>) => request<ApiEmployee>(`/employees/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteEmployee: (id: number) => request<void>(`/employees/${id}`, { method: 'DELETE' }),
  schedules: (params: { id_empleado?: number; dia_semana?: number; vigente_en?: string } = {}) => request<ApiEmployeeSchedule[]>(`/employee-schedules${query(params)}`),
  createSchedule: (payload: { id_empleado: number; dia_semana: number; hora_inicio: string; hora_fin: string; vigente_desde: string; vigente_hasta?: string | null }) => request<ApiEmployeeSchedule>('/employee-schedules', { method: 'POST', body: JSON.stringify(payload) }),
  updateSchedule: (id: number, payload: Partial<{ id_empleado: number; dia_semana: number; hora_inicio: string; hora_fin: string; vigente_desde: string; vigente_hasta: string | null }>) => request<ApiEmployeeSchedule>(`/employee-schedules/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteSchedule: (id: number) => request<void>(`/employee-schedules/${id}`, { method: 'DELETE' }),
};

export const maintenanceApi = {
  facilityTypes: () => request<Record<string, unknown>[]>('/facilities/types'),
  createFacilityType: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/facilities/types', { method: 'POST', body: JSON.stringify(payload) }),
  updateFacilityType: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/facilities/types/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteFacilityType: (id: number) => request<void>(`/facilities/types/${id}`, { method: 'DELETE' }),
  facilities: (params: { id_hotel?: number } = {}) => request<Record<string, unknown>[]>(`/facilities${query(params)}`),
  createFacility: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/facilities', { method: 'POST', body: JSON.stringify(payload) }),
  updateFacility: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/facilities/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteFacility: (id: number) => request<void>(`/facilities/${id}`, { method: 'DELETE' }),
  equipmentTypes: () => request<Record<string, unknown>[]>('/equipment/types'),
  createEquipmentType: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/equipment/types', { method: 'POST', body: JSON.stringify(payload) }),
  updateEquipmentType: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/equipment/types/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteEquipmentType: (id: number) => request<void>(`/equipment/types/${id}`, { method: 'DELETE' }),
  equipment: (params: { id_instalacion?: number; id_habitacion?: number } = {}) => request<Record<string, unknown>[]>(`/equipment${query(params)}`),
  createEquipment: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/equipment', { method: 'POST', body: JSON.stringify(payload) }),
  updateEquipment: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/equipment/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteEquipment: (id: number) => request<void>(`/equipment/${id}`, { method: 'DELETE' }),
  incidents: (params: { estado?: string; prioridad?: string } = {}) => request<Record<string, unknown>[]>(`/incidents${query(params)}`),
  createIncident: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/incidents', { method: 'POST', body: JSON.stringify(payload) }),
  updateIncident: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/incidents/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteIncident: (id: number) => request<void>(`/incidents/${id}`, { method: 'DELETE' }),
  interventions: (params: { id_incidencia?: number } = {}) => request<Record<string, unknown>[]>(`/maintenance-interventions${query(params)}`),
  createIntervention: (payload: Record<string, unknown>) => request<Record<string, unknown>>('/maintenance-interventions', { method: 'POST', body: JSON.stringify(payload) }),
  updateIntervention: (id: number, payload: Record<string, unknown>) => request<Record<string, unknown>>(`/maintenance-interventions/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteIntervention: (id: number) => request<void>(`/maintenance-interventions/${id}`, { method: 'DELETE' }),
};


export type ApiCity = { id_ciudad: number; nombre: string; pais: string };
export type ApiHotelCategory = { id_categoria_hotel: number; nombre: string; estrellas: number };
export type ApiGlobalCurrency = { id_moneda: number; codigo_iso: string; nombre: string; simbolo: string; decimales: number };
export const referenceApi = {
  cities: (q?: string) => request<ApiCity[]>(`/cities${query({ q, limit: 200, offset: 0 })}`),
  hotelCategories: () => request<ApiHotelCategory[]>('/hotel-categories'),
  currencies: (q?: string) => request<ApiGlobalCurrency[]>(`/currencies${query({ q, limit: 200, offset: 0 })}`),
};


export type ApiInvoiceLine = {
  id_detalle_factura: number; id_factura: number; id_reserva_habitacion: number | null;
  id_solicitud_servicio: number | null; descripcion: string; cantidad: string; precio_unitario: string; subtotal: string;
};
export type ApiPayment = {
  id_pago: number; id_factura: number; id_metodo_pago: number; metodo_pago: string;
  id_moneda: number; moneda_pago: string; monto: string; tasa_cambio: string;
  monto_aplicado: string | null; fecha_pago: string; referencia: string | null;
  estado: 'APLICADO' | 'ANULADO'; id_empleado: number | null;
};
export type ApiInvoice = {
  id_factura: number; id_reserva: number; id_hotel: number; hotel: string;
  numero_factura: string; fecha_emision: string; estado: 'BORRADOR' | 'EMITIDA' | 'ANULADA';
  observaciones: string | null; moneda: string; total: string; pagado: string;
  saldo_pendiente: string; id_factura_rectificada: number | null;
  lineas: ApiInvoiceLine[]; pagos: ApiPayment[];
};
export type ApiPaymentMethod = { id_metodo_pago: number; nombre: string; descripcion: string | null; activo: boolean };
export const financeApi = {
  invoices: (params: { id_hotel?: number; estado?: ApiInvoice['estado']; q?: string; limit?: number; offset?: number } = {}) =>
    request<ApiInvoice[]>(`/invoices${query(params)}`),
  invoice: (id: number) => request<ApiInvoice>(`/invoices/${id}`),
  createInvoice: (payload: {
    id_reserva: number; observaciones?: string | null; id_factura_rectificada?: number | null;
    lineas: { id_reserva_habitacion?: number | null; id_solicitud_servicio?: number | null;
      descripcion: string; cantidad: number; precio_unitario: number }[];
  }) => request<ApiInvoice>('/invoices', { method: 'POST', body: JSON.stringify(payload) }),
  issueInvoice: (id: number) => request<ApiInvoice>(`/invoices/${id}/issue`, { method: 'POST' }),
  voidInvoice: (id: number) => request<ApiInvoice>(`/invoices/${id}/void`, { method: 'POST' }),
  paymentMethods: () => request<ApiPaymentMethod[]>('/payment-methods'),
  createPayment: (id: number, payload: {
    id_metodo_pago: number; id_moneda: number; monto: number; tasa_cambio: number;
    referencia?: string | null; id_empleado?: number | null;
  }) => request<ApiPayment>(`/invoices/${id}/payments`, { method: 'POST', body: JSON.stringify(payload) }),
  voidPayment: (id: number) => request<ApiPayment>(`/payments/${id}/void`, { method: 'POST' }),
};


export type ApiDashboardSummary = {
  hotels_active: number; rooms_total: number; rooms_occupied: number; occupancy_percent: number;
  reservations_pending: number; reservations_confirmed: number; reservations_in_house: number;
  arrivals_today: number; open_incidents: number;
  monthly_revenue_by_currency: { moneda: string; total: string }[];
  recent_reservations: { id_reserva: number; codigo_reserva: string; estado: string; id_hotel: number;
    hotel: string; proxima_entrada: string | null; ultima_salida: string | null }[];
};
export const dashboardApi = {
  summary: (id_hotel?: number) => request<ApiDashboardSummary>(`/dashboard/summary${query({ id_hotel })}`),
};


export type ApiMembership = { id_hotel: number; hotel: string; rol: string };
export type ApiAuthUser = { id_usuario: number; nombre: string; email: string; debe_cambiar_password: boolean };
export type ApiAuthSession = { user: ApiAuthUser; selected_hotel: ApiMembership; memberships: ApiMembership[] };
export type ApiAuthLogin = ApiAuthSession & { access_token: string; token_type: 'bearer'; expires_at: string };
export const authApi = {
  login: async (payload: { email: string; password: string }) => {
    const result = await request<ApiAuthLogin>('/auth/login', { method: 'POST', body: JSON.stringify(payload) });
    if (typeof window !== 'undefined') window.sessionStorage.setItem('hotelmanager_access_token', result.access_token);
    return result;
  },
  me: () => request<ApiAuthSession>('/auth/me'),
  logout: async () => {
    try { await request<void>('/auth/logout', { method: 'POST' }); }
    finally { if (typeof window !== 'undefined') window.sessionStorage.removeItem('hotelmanager_access_token'); }
  },
  switchHotel: (id_hotel: number) => request<ApiMembership>('/auth/switch-hotel', { method: 'POST', body: JSON.stringify({ id_hotel }) }),
  changePassword: (current_password: string, new_password: string) =>
    request<void>('/auth/password', { method: 'POST', body: JSON.stringify({ current_password, new_password }) }),
  clearToken: () => { if (typeof window !== 'undefined') window.sessionStorage.removeItem('hotelmanager_access_token'); },
};
