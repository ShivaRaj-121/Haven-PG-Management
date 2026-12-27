import React, { useEffect, useState } from 'react';
import { Link, Navigate, useLocation } from 'react-router-dom';
import { AlertCircle, ArrowLeft, Check } from 'lucide-react';
import { AuthPanel } from '../components/AuthPanel';
import { PasswordField } from '../components/PasswordField';
import { OwnerRegistrationPage } from './OwnerRegistrationPage';
import { api } from '../api/client';

export function AuthRoute({ children, signedIn, onRegistered }) {
  const { pathname } = useLocation();
  let page;
  if (pathname === '/create-owner') {
    if (signedIn) return <Navigate to="/" replace />;
    page = <OwnerRegistrationPage onRegistered={onRegistered} />;
  } else if (pathname === '/forgot-password') {
    page = <ForgotPasswordPage />;
  } else if (pathname === '/reset-password') {
    page = <ResetPasswordPage />;
  } else if (!signedIn) {
    page = children;
  } else {
    return children;
  }
  return <div key={pathname} className="auth-page-motion">{page}</div>;
}

function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(event) {
    event.preventDefault(); setBusy(true); setError('');
    try {
      await api('auth/csrf/');
      const result = await api('auth/password-reset/', { method: 'POST', body: { email } });
      setMessage(result.detail);
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return <AuthPanel title="Forgot password" description="Enter your account email to request a reset link.">
    {message ? <div className="reset-success" role="status"><Check size={18} />{message}</div> :
      <form className="dialog-form" onSubmit={submit}>
        <label>Email address<input type="email" required autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} /></label>
        {error && <div className="form-error" role="alert"><AlertCircle size={18} />{error}</div>}
        <button className="button primary" disabled={busy}>{busy ? 'Requesting…' : 'Send reset link'}</button>
      </form>}
    <Link className="inline-link" to="/"><ArrowLeft size={16} /> Back to sign in</Link>
  </AuthPanel>;
}

function ResetPasswordPage() {
  const [link] = useState(() => {
    const params = new URLSearchParams(window.location.hash.slice(1));
    return { uid: params.get('uid'), token: params.get('token') };
  });
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (window.location.hash) window.history.replaceState(window.history.state, '', window.location.pathname);
  }, []);
  async function submit(event) {
    event.preventDefault(); setError('');
    if (password !== confirmation) { setError('Passwords do not match.'); return; }
    setBusy(true);
    try {
      await api('auth/csrf/');
      await api('auth/password-reset/confirm/', { method: 'POST', body: { ...link, password, confirmation } });
      setPassword(''); setConfirmation(''); setDone(true);
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  const validLink = Boolean(link.uid && link.token);
  return <AuthPanel title="Reset password" description="Choose a new password for your Haven account.">
    {done ? <div className="reset-success" role="status"><Check size={18} /> Password updated.</div> :
      !validLink ? <div className="form-error" role="alert">This reset link is invalid. Request a new link.</div> :
      <form className="dialog-form" onSubmit={submit}>
        <PasswordField label="New password" required minLength={8} autoComplete="new-password" value={password} onChange={e => setPassword(e.target.value)} />
        <PasswordField label="Confirm new password" required minLength={8} autoComplete="new-password" value={confirmation} onChange={e => setConfirmation(e.target.value)} />
        {error && <div className="form-error" role="alert">{error}</div>}
        <button className="button primary" disabled={busy}>{busy ? 'Updating…' : 'Update password'}</button>
      </form>}
    {!done && <Link className="inline-link" to="/forgot-password">Request a new link</Link>}
    {done && <a className="inline-link" href="/"><ArrowLeft size={16} /> Back to sign in</a>}
  </AuthPanel>;
}
