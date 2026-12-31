import { useCallback, useEffect, useState } from 'react';
import { AlertCircle, CheckCircle2, CircleDollarSign, FileText, Plus, RefreshCw, XCircle } from 'lucide-react';
import { financeApi, hotelApi, reservationApi, type ApiInvoice, type ApiPaymentMethod, type ApiCurrency, type ApiReservation } from './api';

export default function BillingPage() {
  const [invoices, setInvoices] = useState<ApiInvoice[]>([]);
  const [selected, setSelected] = useState<ApiInvoice | null>(null);
  const [methods, setMethods] = useState<ApiPaymentMethod[]>([]);
  const [reservations, setReservations] = useState<ApiReservation[]>([]);
  const [currencies, setCurrencies] = useState<ApiCurrency[]>([]);
  const [showInvoiceForm, setShowInvoiceForm] = useState(false);
  const [showPaymentForm, setShowPaymentForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [nextInvoices, nextMethods, nextReservations] = await Promise.all([
        financeApi.invoices(), financeApi.paymentMethods(), reservationApi.list({ limit: 200 }),
      ]);
      setInvoices(nextInvoices); setMethods(nextMethods); setReservations(nextReservations);
      if (selected) {
        const refreshed = await financeApi.invoice(selected.id_factura);
        setSelected(refreshed);
      }
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo cargar facturación.'); }
    finally { setLoading(false); }
  }, [selected?.id_factura]);

  useEffect(() => { void load(); }, []);

  async function openInvoice(id: number) {
    setError(''); setNotice('');
    try {
      const invoice = await financeApi.invoice(id);
      setSelected(invoice); setShowPaymentForm(false);
      const nextCurrencies = await hotelApi.currencies(invoice.id_hotel, 200);
      setCurrencies(nextCurrencies);
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo abrir la factura.'); }
  }

  async function createInvoice(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setSaving(true); setError(''); setNotice('');
    const form = new FormData(event.currentTarget);
    const source = String(form.get('source'));
    const sourceId = Number(form.get('source_id'));
    try {
      const invoice = await financeApi.createInvoice({
        id_reserva: Number(form.get('id_reserva')),
        observaciones: String(form.get('observaciones') || '') || null,
        lineas: [{
          id_reserva_habitacion: source === 'stay' ? sourceId : null,
          id_solicitud_servicio: source === 'service' ? sourceId : null,
          descripcion: String(form.get('descripcion')),
          cantidad: Number(form.get('cantidad')),
          precio_unitario: Number(form.get('precio_unitario')),
        }],
      });
      setShowInvoiceForm(false); setNotice('Borrador de factura creado.'); await load(); await openInvoice(invoice.id_factura);
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo crear la factura.'); }
    finally { setSaving(false); }
  }

  async function issue() {
    if (!selected) return;
    setSaving(true); setError('');
    try { await financeApi.issueInvoice(selected.id_factura); setNotice('Factura emitida. El número oficial se asignó en el servidor.'); await openInvoice(selected.id_factura); await load(); }
    catch (e) { setError(e instanceof Error ? e.message : 'No se pudo emitir.'); }
    finally { setSaving(false); }
  }

  async function voidInvoice() {
    if (!selected || !window.confirm('¿Anular esta factura? La operación conserva el documento y no puede deshacerse.')) return;
    setSaving(true); setError('');
    try { await financeApi.voidInvoice(selected.id_factura); setNotice('Factura anulada.'); await openInvoice(selected.id_factura); await load(); }
    catch (e) { setError(e instanceof Error ? e.message : 'No se pudo anular.'); }
    finally { setSaving(false); }
  }

  async function createPayment(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!selected) return;
    setSaving(true); setError('');
    const form = new FormData(event.currentTarget);
    try {
      await financeApi.createPayment(selected.id_factura, {
        id_metodo_pago: Number(form.get('id_metodo_pago')), id_moneda: Number(form.get('id_moneda')),
        monto: Number(form.get('monto')), tasa_cambio: Number(form.get('tasa_cambio')),
        referencia: String(form.get('referencia') || '') || null,
      });
      setShowPaymentForm(false); setNotice('Pago registrado y aplicado al saldo.'); await openInvoice(selected.id_factura); await load();
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo registrar el pago.'); }
    finally { setSaving(false); }
  }

  async function voidPayment(id: number) {
    if (!selected || !window.confirm('¿Anular este pago? Se conservará el registro y se liberará el importe aplicado.')) return;
    setSaving(true); setError('');
    try { await financeApi.voidPayment(id); setNotice('Pago anulado.'); await openInvoice(selected.id_factura); await load(); }
    catch (e) { setError(e instanceof Error ? e.message : 'No se pudo anular el pago.'); }
    finally { setSaving(false); }
  }

  const fmt = (amount: string | number, currency: string) => new Intl.NumberFormat('es-ES', { style: 'currency', currency, maximumFractionDigits: 2 }).format(Number(amount));
  return <section className="billing-page">
    <div className="panel">
      <div className="panel-title"><div><h2>Facturación y pagos</h2><p>Documentos inmutables, pagos parciales y saldos calculados desde PostgreSQL.</p></div><div className="heading-actions"><button className="secondary" onClick={() => void load()} disabled={loading}><RefreshCw size={15}/> Actualizar</button><button className="primary" onClick={() => setShowInvoiceForm(v => !v)}><Plus size={16}/> Nueva factura</button></div></div>
      {error && <p className="form-error" role="alert"><AlertCircle size={15}/> {error}</p>}{notice && <p className="form-success" role="status"><CheckCircle2 size={15}/> {notice}</p>}
      {showInvoiceForm && <form className="maintenance-form" onSubmit={createInvoice}>
        <label>Reserva<select name="id_reserva" required>{reservations.map(r => <option key={r.id_reserva} value={r.id_reserva}>{r.codigo_reserva} · {r.hotel} · {r.estado}</option>)}</select></label>
        <label>Origen de la línea<select name="source"><option value="stay">Estancia / habitación</option><option value="service">Solicitud de servicio</option></select></label>
        <label>ID de estancia o servicio<input name="source_id" type="number" min="1" required/></label>
        <label>Descripción<input name="descripcion" required maxLength={200}/></label>
        <label>Cantidad<input name="cantidad" type="number" min="0.01" step="0.01" defaultValue="1" required/></label>
        <label>Precio unitario<input name="precio_unitario" type="number" min="0" step="0.01" required/></label>
        <label className="wide">Observaciones<input name="observaciones"/></label>
        <div className="maintenance-form-actions"><button className="primary" disabled={saving}>{saving ? 'Guardando…' : 'Crear borrador'}</button></div>
      </form>}
      <div className="table-wrap"><table><thead><tr><th>Factura</th><th>Reserva</th><th>Hotel</th><th>Fecha</th><th>Estado</th><th>Total</th><th>Pagado</th><th>Saldo</th></tr></thead><tbody>
        {invoices.map(invoice => <tr key={invoice.id_factura} className={selected?.id_factura === invoice.id_factura ? 'selected-row' : ''} onClick={() => void openInvoice(invoice.id_factura)}><td className="ref">{invoice.numero_factura}</td><td>#{invoice.id_reserva}</td><td>{invoice.hotel}</td><td>{new Date(invoice.fecha_emision).toLocaleDateString('es-ES')}</td><td><span className={'status '+(invoice.estado === 'EMITIDA' ? 'good' : invoice.estado === 'BORRADOR' ? 'warn' : 'muted')}>{invoice.estado}</span></td><td>{fmt(invoice.total, invoice.moneda)}</td><td>{fmt(invoice.pagado, invoice.moneda)}</td><td><b>{fmt(invoice.saldo_pendiente, invoice.moneda)}</b></td></tr>)}
      </tbody></table>{loading ? <p className="no-results">Cargando facturas…</p> : invoices.length === 0 ? <div className="empty"><FileText size={25}/><p>Aún no hay facturas registradas.</p></div> : null}</div>
    </div>
    {selected && <div className="panel invoice-detail">
      <div className="panel-title"><div><h2>{selected.numero_factura}</h2><p>{selected.hotel} · Reserva #{selected.id_reserva} · {selected.estado}</p></div><div className="heading-actions">
        {selected.estado === 'BORRADOR' && <button className="primary" disabled={saving} onClick={() => void issue()}>Emitir factura</button>}
        {selected.estado === 'EMITIDA' && <><button className="secondary" disabled={saving || Number(selected.saldo_pendiente) <= 0} onClick={() => setShowPaymentForm(v => !v)}><CircleDollarSign size={15}/> Registrar pago</button><button className="danger-btn" disabled={saving} onClick={() => void voidInvoice()}><XCircle size={15}/> Anular factura</button></>}
      </div></div>
      <div className="metrics invoice-metrics"><Metric label="Total" value={fmt(selected.total,selected.moneda)}/><Metric label="Pagado" value={fmt(selected.pagado,selected.moneda)}/><Metric label="Saldo pendiente" value={fmt(selected.saldo_pendiente,selected.moneda)}/></div>
      {showPaymentForm && <form className="maintenance-form" onSubmit={createPayment}>
        <label>Método de pago<select name="id_metodo_pago" required>{methods.filter(m => m.activo).map(m => <option key={m.id_metodo_pago} value={m.id_metodo_pago}>{m.nombre}</option>)}</select></label>
        <label>Moneda<select name="id_moneda" required>{currencies.map((c: ApiCurrency) => <option key={c.id_moneda} value={c.id_moneda}>{c.codigo_iso} · {c.nombre}</option>)}</select></label>
        <label>Importe<input name="monto" type="number" min="0.01" step="0.01" required/></label>
        <label>Tasa de cambio<input name="tasa_cambio" type="number" min="0.00000001" step="0.00000001" defaultValue="1" required/></label>
        <label className="wide">Referencia<input name="referencia" maxLength={60}/></label>
        <div className="maintenance-form-actions"><button className="primary" disabled={saving}>Aplicar pago</button></div>
      </form>}
      <h3>Líneas de factura</h3><div className="table-wrap"><table><thead><tr><th>Concepto</th><th>Cantidad</th><th>Precio unitario</th><th>Subtotal</th></tr></thead><tbody>{selected.lineas.map(line => <tr key={line.id_detalle_factura}><td>{line.descripcion}</td><td>{line.cantidad}</td><td>{fmt(line.precio_unitario,selected.moneda)}</td><td>{fmt(line.subtotal,selected.moneda)}</td></tr>)}</tbody></table></div>
      <h3>Historial de pagos</h3><div className="table-wrap"><table><thead><tr><th>Fecha</th><th>Método</th><th>Importe</th><th>Tipo de cambio</th><th>Aplicado</th><th>Estado</th><th>Acción</th></tr></thead><tbody>{selected.pagos.map(payment => <tr key={payment.id_pago}><td>{new Date(payment.fecha_pago).toLocaleString('es-ES')}</td><td>{payment.metodo_pago}</td><td>{fmt(payment.monto,payment.moneda_pago)}</td><td>{payment.tasa_cambio}</td><td>{fmt(payment.monto_aplicado || 0,selected.moneda)}</td><td>{payment.estado}</td><td>{payment.estado === 'APLICADO' ? <button className="text-btn danger" onClick={() => void voidPayment(payment.id_pago)}>Anular pago</button> : '—'}</td></tr>)}</tbody></table>{selected.pagos.length === 0 && <p className="no-results">Sin pagos registrados.</p>}</div>
      {selected.id_factura_rectificada && <p className="maintenance-note">Rectifica la factura anulada #{selected.id_factura_rectificada}.</p>}
    </div>}
  </section>;
}

function Metric({label,value}:{label:string;value:string}) {
  return <section className="metric"><div className="metric-top"><span>{label}</span><i><CircleDollarSign size={17}/></i></div><strong>{value}</strong></section>;
}
