import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError, clientApi, healthApi, reservationApi } from './api';

const fetchMock = vi.fn();

function jsonResponse(payload: unknown, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

describe('HotelManager API client', () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('consulta el estado de la API en la ruta versionada', async () => {
    fetchMock.mockResolvedValue(jsonResponse({ status: 'ok', database: 'connected' }));

    await expect(healthApi.get()).resolves.toEqual({ status: 'ok', database: 'connected' });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/api\/v1\/health$/),
      expect.objectContaining({ headers: expect.objectContaining({ Accept: 'application/json' }) }),
    );
  });

  it('envía el filtro de hotel al listar reservas', async () => {
    fetchMock.mockResolvedValue(jsonResponse([]));

    await reservationApi.list({ hotel_id: 12, limit: 20, offset: 0 });

    expect(fetchMock.mock.calls[0][0]).toContain('/reservations?hotel_id=12&limit=20&offset=0');
  });

  it('envía el payload de creación de cliente como JSON', async () => {
    fetchMock.mockResolvedValue(jsonResponse({
      id_cliente: 8, tipo_cliente: 'PERSONA', fecha_registro: '2026-12-15', id_persona: 21, id_empresa: null,
    }, 201));

    await clientApi.create({
      tipo_cliente: 'PERSONA',
      persona: {
        nombres: 'Ana', apellidos: 'Pérez', tipo_documento: 'PASAPORTE', numero_documento: 'A123',
      },
    });

    const [, init] = fetchMock.mock.calls[0];
    expect(init.method).toBe('POST');
    expect(JSON.parse(init.body)).toMatchObject({
      tipo_cliente: 'PERSONA',
      persona: { nombres: 'Ana', numero_documento: 'A123' },
    });
  });

  it('conserva el mensaje de validación devuelto por FastAPI', async () => {
    fetchMock.mockResolvedValue(jsonResponse({ detail: 'La moneda no está habilitada para este hotel' }, 422));

    await expect(healthApi.get()).rejects.toMatchObject({
      name: 'ApiError',
      status: 422,
      message: 'La moneda no está habilitada para este hotel',
    });
  });

  it('convierte un fallo de red en un error de API identificable', async () => {
    fetchMock.mockRejectedValue(new Error('Network unavailable'));

    await expect(healthApi.get()).rejects.toBeInstanceOf(ApiError);
    await expect(healthApi.get()).rejects.toMatchObject({ status: 0 });
  });
});
