import React, { useState } from 'react';
import { ArrowRight, AlertCircle } from 'lucide-react';
import { Brand } from '../components/Brand';
import { AuthVisual } from '../components/AuthVisual';
import { PasswordField } from '../components/PasswordField';
import { Link } from 'react-router-dom';

export function LoginPage({ signIn, connectionError }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault(); setBusy(true); setError('');
    try { await signIn(email, password); } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return <div className="login-page">
    <AuthVisual />
    <div className="login-form-wrap"><form className="login-form" onSubmit={submit}>
      <div className="login-small-brand"><Brand /></div>
      <h2>Sign in to Haven</h2><p>Enter your account email and password.</p>
      <label>Email address<input type="email" required autoComplete="username" value={email} onChange={e => setEmail(e.target.value)} /></label>
      <PasswordField label="Password" required autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} />
      <Link className="forgot-link" to="/forgot-password">Forgot password?</Link>
      {(error || connectionError) && <div className="form-error" role="alert"><AlertCircle size={18} />{error || connectionError}</div>}
      <button className="button primary login-submit" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'} <ArrowRight size={18} /></button>
      <Link className="button secondary" to="/create-owner">Create PG owner account</Link>
    </form></div>
  </div>;
}
