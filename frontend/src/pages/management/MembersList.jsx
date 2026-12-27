import React, { useState } from 'react';
import { Plus, Pencil } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { EmptyState, FormDialog } from '../../components/Elements';
import { memberFields } from './managementConfig';

export function MembersList({ kind, people, title }) {
  const { mutate } = useWorkspace();
  const [dialog, setDialog] = useState(null);
  const [search, setSearch] = useState('');
  const filtered = people.filter(p => `${p.name} ${p.email}`.toLowerCase().includes(search.toLowerCase()));
  return <section className="member-section"><div className="section-heading"><h2>{title}</h2><button className="button primary" onClick={() => setDialog('add')}><Plus size={17} /> Add {kind === 'cooks' ? 'cook' : kind === 'managers' ? 'manager' : 'resident'}</button></div>
    <input className="search-input" aria-label={`Search ${kind}`} value={search} onChange={e => setSearch(e.target.value)} placeholder={`Search ${kind}`} />
    <div className="data-list">{filtered.map(p => <div className="data-row" key={p.id}><span className="member-initials">{p.first_name?.[0]}{p.last_name?.[0]}</span>
      <span className="row-main"><strong>{p.name}</strong><small>
        {p.email ? <a href={`mailto:${p.email}`}>{p.email}</a> : 'No email added'}
        {p.phone && <> · <a href={`tel:${p.phone}`}>{p.phone}</a></>}
      </small></span>
      <button className="button secondary compact" onClick={() => setDialog(p)}><Pencil size={15} /> Edit</button>
      <button className="text-button danger" onClick={async () => { if (window.confirm(`Deactivate ${p.name}?`)) { try { await mutate(`${kind}/${p.id}/`, 'DELETE', undefined, 'Account deactivated.'); } catch (e) { window.alert(e.message); } } }}>Deactivate</button>
    </div>)}</div>{!filtered.length && <EmptyState title={`No ${kind} found`} />}
    {dialog && <FormDialog title={dialog === 'add' ? `Add ${kind.slice(0, -1)}` : `Edit ${dialog.name}`} fields={dialog === 'add' ? memberFields : memberFields.map(f => f.name === 'password' ? { ...f, required: false } : f)}
      initial={dialog === 'add' ? {} : { ...dialog, password: '' }} onClose={() => setDialog(null)} submitLabel={dialog === 'add' ? 'Add account' : 'Save changes'}
      onSubmit={v => { const payload = { ...v }; if (!payload.password) delete payload.password; return mutate(dialog === 'add' ? `${kind}/` : `${kind}/${dialog.id}/`, dialog === 'add' ? 'POST' : 'PATCH', payload, 'Account saved.'); }} />}
  </section>;
}
