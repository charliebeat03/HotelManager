import { useState } from 'react';
import { X } from 'lucide-react';
import { ApiError, clientApi } from './api';

export default function ClientCreateModal({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [kind, setKind] = useState<'PERSONA'|'EMPRESA'>('PERSONA');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [documentType, setDocumentType] = useState<'DNI'|'PASAPORTE'|'NIE'|'CARNE_IDENTIDAD'|'OTRO'>('PASAPORTE');
  const [documentNumber, setDocumentNumber] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [taxId, setTaxId] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError('');
    try {
      if (kind === 'PERSONA') {
        await clientApi.create({ tipo_cliente: 'PERSONA', persona: { nombres: firstName, apellidos: lastName, tipo_documento: documentType, numero_documento: documentNumber, email: email || null, telefono: phone || null } });
      } else {
        await clientApi.create({ tipo_cliente: 'EMPRESA', empresa: { razon_social: companyName, identificador_fiscal: taxId, email: email || null, telefono: phone || null } });
      }
      onCreated();
      onClose();
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'No se pudo crear el cliente.');
    } finally {
      setSaving(false);
    }
  }

  return <div className="modal-backdrop" role="presentation"><form className="modal" role="dialog" aria-modal="true" aria-labelledby="client-create-title" onSubmit={submit}>
    <div className="modal-head"><h2 id="client-create-title">Registrar cliente</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Cerrar"><X/></button></div>
    <label>Tipo de cliente<select value={kind} onChange={event => setKind(event.target.value as 'PERSONA'|'EMPRESA')}><option value="PERSONA">Persona</option><option value="EMPRESA">Empresa</option></select></label>
    {kind === 'PERSONA' ? <>
      <label>Nombres<input required value={firstName} onChange={event => setFirstName(event.target.value)} maxLength={100}/></label>
      <label>Apellidos<input required value={lastName} onChange={event => setLastName(event.target.value)} maxLength={100}/></label>
      <label>Tipo de documento<select value={documentType} onChange={event => setDocumentType(event.target.value as typeof documentType)}><option value="PASAPORTE">Pasaporte</option><option value="DNI">DNI</option><option value="NIE">NIE</option><option value="CARNE_IDENTIDAD">Carné de identidad</option><option value="OTRO">Otro</option></select></label>
      <label>Número de documento<input required value={documentNumber} onChange={event => setDocumentNumber(event.target.value)} maxLength={30}/></label>
    </> : <>
      <label>Razón social<input required value={companyName} onChange={event => setCompanyName(event.target.value)} maxLength={200}/></label>
      <label>Identificador fiscal<input required value={taxId} onChange={event => setTaxId(event.target.value)} maxLength={30}/></label>
    </>}
    <label>Email (opcional)<input type="email" value={email} onChange={event => setEmail(event.target.value)} maxLength={150}/></label>
    <label>Teléfono (opcional)<input value={phone} onChange={event => setPhone(event.target.value)} maxLength={30}/></label>
    {error && <p role="alert" className="no-results">{error}</p>}
    <div className="modal-actions"><button type="button" className="secondary" onClick={onClose}>Cancelar</button><button className="primary" disabled={saving}>{saving?'Guardando…':'Guardar cliente'}</button></div>
  </form></div>;
}
