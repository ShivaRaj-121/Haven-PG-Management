import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowLeft, ArrowRight } from 'lucide-react';
import { AuthVisual } from '../components/AuthVisual';
import { PasswordField } from '../components/PasswordField';
import { api } from '../api/client';

export function OwnerRegistrationPage({ onRegistered }) {
  const navigate = useNavigate();
  const [values, setValues] = useState({ property_name: '', first_name: '', last_name: '', email: '', phone: '', password: '', confirmation: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    document.title = 'Create PG owner account · Haven';
    document.querySelector('meta[name="description"]')?.setAttribute('content', 'Register a new PG property and owner account.');
  }, []);
  const fields = [
    { key: 'property_name', label: 'PG name', max: 120 },
    { key: 'first_name', label: 'Owner first name', max: 150 },
    { key: 'last_name', label: 'Owner last name', max: 150, optional: true },
    { key: 'email', label: 'Email address', type: 'email', max: 150 },
    { key: 'phone', label: 'Phone number', type: 'tel', max: 25, optional: true },
    { key: 'password', label: 'Password', type: 'password' },
    { key: 'confirmation', label: 'Confirm password', type: 'password' },
  ];
  async function submit(event) {
    event.preventDefault(); setError('');
    if (values.password !== values.confirmation) { setError('Passwords do not match.'); return; }
    setBusy(true);
    try {
      await api('auth/csrf/');
      const result = await api('auth/register-owner/', { method: 'POST', body: values });
      onRegistered(result);
      navigate('/', { replace: true });
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return <div className="login-page registration-page">
    <div className="login-form-wrap"><form className="login-form" onSubmit={submit}>
      <h2>Create PG owner account</h2>
      <p>Register a new PG property and its owner account.</p>
      {fields.map(field => field.type === 'password' ? <PasswordField key={field.key} label={field.label} required
        autoComplete="new-password" value={values[field.key]} onChange={event => setValues({ ...values, [field.key]: event.target.value })} /> :
      <label key={field.key}>{field.label}{field.optional ? ' (optional)' : ''}
        <input type={field.type || 'text'} required={!field.optional} maxLength={field.max}
          autoComplete={field.type === 'password' ? 'new-password' : field.key === 'email' ? 'email' : undefined}
          value={values[field.key]} onChange={event => setValues({ ...values, [field.key]: event.target.value })} />
      </label>)}
      {error && <div className="form-error" role="alert"><AlertCircle size={18} />{error}</div>}
      <button className="button primary" disabled={busy}>{busy ? 'Creating account…' : 'Create owner account'} <ArrowRight size={17} /></button>
      <Link className="inline-link" to="/"><ArrowLeft size={16} /> Back to sign in</Link>
    </form></div>
    <AuthVisual />
  </div>;
}
