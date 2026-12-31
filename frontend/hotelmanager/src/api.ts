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
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { Accept: 'application/json', ...(init.body ? { 'Content-Type': 'application/json' } : {}), ...init.headers },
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
export type ApiHotelDetail = ApiHotel & { codigo_postal: string | null; fecha_apertura: string | null };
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
};
