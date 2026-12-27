import React from 'react';
import { Brand } from './Brand';
import { PropertyIllustration } from './PropertyIllustration';

export function AuthVisual() {
  return <aside className="login-visual">
    <div className="login-brand"><Brand /></div>
    <div className="login-art"><PropertyIllustration /></div>
    <div className="login-story"><h1>PG management</h1><p>Manage rooms, residents, rent and meal schedules.</p></div>
  </aside>;
}
