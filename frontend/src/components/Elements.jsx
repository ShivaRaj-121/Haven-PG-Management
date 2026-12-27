import React, { useEffect, useRef, useState } from 'react';
import { X, Check, AlertCircle, Inbox } from 'lucide-react';
import { PasswordField } from './PasswordField';
export { money, dateLabel } from '../utilities/formatters';

export function PageHeading({ title, subtitle, children }) {
  return <div className="page-heading"><div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>{children && <div className="heading-actions">{children}</div>}</div>;
}

export function EmptyState({ title, children }) {
  return <div className="empty-state"><Inbox size={24} /><strong>{title}</strong>{children && <p>{children}</p>}</div>;
}

export function Status({ value }) {
  const labels = { sent: 'Sent to management', soon: 'Will solve soon', declined: 'Not to be solved', solved: 'Solved' };
  return <span className={`status status-${value}`}><i />{labels[value] || value}</span>;
}

export function Modal({ title, onClose, children }) {
  const ref = useRef(null);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  useEffect(() => {
    const previous = document.activeElement;
    ref.current?.focus();
    const keydown = e => {
      if (e.key === 'Escape') closeRef.current();
      if (e.key === 'Tab') {
        const items = [...(ref.current?.querySelectorAll('button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled)') || [])];
        if (!items.length) { e.preventDefault(); return; }
        if (e.shiftKey && (document.activeElement === items[0] || document.activeElement === ref.current)) { e.preventDefault(); items.at(-1).focus(); }
        else if (!e.shiftKey && document.activeElement === items.at(-1)) { e.preventDefault(); items[0].focus(); }
      }
    };
    document.addEventListener('keydown', keydown);
    return () => { document.removeEventListener('keydown', keydown); previous?.focus(); };
  }, []);
  return <div className="modal-backdrop" onMouseDown={e => { if (e.target === e.currentTarget) onClose(); }}>
    <section className="modal" role="dialog" aria-modal="true" aria-label={title} tabIndex={-1} ref={ref}>
      <div className="modal-head"><h2>{title}</h2><button className="icon-button" aria-label="Close dialog" onClick={onClose}><X size={19} /></button></div>{children}
    </section>
  </div>;
}

export function FormDialog({ title, fields, initial = {}, onClose, onSubmit, submitLabel = 'Save changes' }) {
  const [values, setValues] = useState(initial);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault(); setError(''); setBusy(true);
    try { await onSubmit(values); onClose(); } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return <Modal title={title} onClose={onClose}><form onSubmit={submit} className="dialog-form">
    {fields.map(field => field.type === 'password' ? <PasswordField key={field.name} label={field.label}
      required={field.required !== false} maxLength={field.maxLength} autoComplete="new-password"
      value={values[field.name] ?? ''} onChange={e => setValues({ ...values, [field.name]: e.target.value })} /> :
    <label key={field.name}>{field.label}
      {field.type === 'select' ? <select required={field.required !== false} value={values[field.name] ?? ''} onChange={e => setValues({ ...values, [field.name]: e.target.value })}>
        <option value="">Select {field.label.toLowerCase()}</option>{field.options.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}</select>
      : field.type === 'textarea' ? <textarea required={field.required !== false} rows={4} value={values[field.name] ?? ''} onChange={e => setValues({ ...values, [field.name]: e.target.value })} />
      : <input type={field.type || 'text'} required={field.required !== false} min={field.min} max={field.max} maxLength={field.maxLength} step={field.step} autoComplete={field.type === 'password' ? 'new-password' : undefined} value={values[field.name] ?? ''} onChange={e => setValues({ ...values, [field.name]: e.target.value })} />}
      {field.hint && <small className="field-hint">{field.hint}</small>}
    </label>)}
    {error && <div className="form-error" role="alert"><AlertCircle size={17} />{error}</div>}
    <div className="dialog-actions"><button type="button" className="button secondary" onClick={onClose}>Cancel</button><button className="button primary" disabled={busy}>{busy ? 'Saving…' : submitLabel}</button></div>
  </form></Modal>;
}

export function Toast({ message, onClose }) {
  useEffect(() => { const timer = setTimeout(onClose, 4500); return () => clearTimeout(timer); }, [message, onClose]);
  return <div className={`toast ${message.error ? 'toast-error' : ''}`} role={message.error ? 'alert' : 'status'}>{message.error ? <AlertCircle size={18} /> : <Check size={18} />}{message.text}</div>;
}

