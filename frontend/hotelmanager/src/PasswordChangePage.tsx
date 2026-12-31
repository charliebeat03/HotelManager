import { useState } from 'react';
import { KeyRound, ShieldCheck } from 'lucide-react';
import { authApi, type ApiAuthSession } from './api';

export default function PasswordChangePage({ session, onComplete }: { session: ApiAuthSession; onComplete: (next: ApiAuthSession) => void }) {
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [confirm, setConfirm] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setNotice('');
    if (next.length < 12) { setError('La nueva contraseña debe tener al menos 12 caracteres.'); return; }
    if (next !== confirm) { setError('Las contraseñas nuevas no coinciden.'); return; }
    setLoading(true);
    try {
      await authApi.changePassword(current, next);
      const refreshed = await authApi.me();
      setNotice('Contraseña actualizada. Ya puedes continuar.');
      onComplete(refreshed);
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo cambiar la contraseña.'); }
    finally { setLoading(false); }
  }

  return <main className="auth-screen"><section className="auth-card">
    <span className="auth-icon"><KeyRound size={22}/></span><h1>Actualiza tu contraseña</h1>
    <p>Esta cuenta requiere reemplazar la contraseña temporal antes de entrar al sistema.</p>
    {error && <p className="form-error" role="alert">{error}</p>}{notice && <p className="form-success" role="status">{notice}</p>}
    <form className="auth-form" onSubmit={submit}>
      <label>Contraseña actual<input type="password" autoComplete="current-password" value={current} onChange={e=>setCurrent(e.target.value)} required/></label>
      <label>Nueva contraseña<input type="password" autoComplete="new-password" value={next} onChange={e=>setNext(e.target.value)} minLength={12} required/></label>
      <label>Repetir nueva contraseña<input type="password" autoComplete="new-password" value={confirm} onChange={e=>setConfirm(e.target.value)} minLength={12} required/></label>
      <button className="primary" disabled={loading}>{loading ? 'Actualizando…' : 'Guardar contraseña'}</button>
    </form>
    <div className="auth-foot"><ShieldCheck size={15}/> Mínimo 12 caracteres · no reutilices contraseñas</div>
  </section></main>;
}
