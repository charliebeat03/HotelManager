import { useState } from 'react';
import { Building2, LockKeyhole, ShieldCheck } from 'lucide-react';
import { authApi, type ApiAuthSession } from './api';

export default function LoginPage({ onLogin }: { onLogin: (session: ApiAuthSession) => void }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setLoading(true); setError('');
    try {
      const session = await authApi.login({ email, password });
      onLogin({ user: session.user, selected_hotel: session.selected_hotel, memberships: session.memberships });
    } catch (e) { setError(e instanceof Error ? e.message : 'No se pudo iniciar sesión.'); }
    finally { setLoading(false); }
  }

  return <main className="auth-screen">
    <section className="auth-card">
      <div className="auth-brand"><span className="brand-mark"><Building2 size={23}/></span><div><b>hotel<span>manager</span></b><small>HOSPITALITY PLATFORM</small></div></div>
      <div className="auth-heading"><span className="auth-icon"><LockKeyhole size={21}/></span><div><h1>Bienvenido de nuevo</h1><p>Accede al espacio de trabajo de tu hotel.</p></div></div>
      {error && <p className="form-error" role="alert">{error}</p>}
      <form onSubmit={submit} className="auth-form">
        <label>Correo electrónico<input type="email" autoComplete="username" value={email} onChange={e=>setEmail(e.target.value)} placeholder="nombre@hotel.com" required/></label>
        <label>Contraseña<input type="password" autoComplete="current-password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Tu contraseña" required/></label>
        <button className="primary" disabled={loading}>{loading ? 'Verificando…' : 'Iniciar sesión'}</button>
      </form>
      <div className="auth-foot"><ShieldCheck size={15}/> Sesión segura · acceso según rol y hotel</div>
    </section>
  </main>;
}
