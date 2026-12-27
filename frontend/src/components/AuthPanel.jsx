import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Brand } from './Brand';

export function AuthPanel({ title, description, children }) {
  useEffect(() => {
    document.title = `${title} · Haven`;
    document.querySelector('meta[name="description"]')?.setAttribute('content', description);
  }, [title, description]);
  return <main className="auth-panel"><div className="login-form">
    <Link to="/" className="auth-brand"><Brand /></Link>
    <h2>{title}</h2><p>{description}</p>{children}
  </div></main>;
}
