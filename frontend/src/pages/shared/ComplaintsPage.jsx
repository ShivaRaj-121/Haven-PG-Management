import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { Plus, Pencil, ArrowRight, ArrowLeftRight, Bell, Check, MapPin } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, Status, dateLabel } from '../../components/Elements';

const management = role => ['owner', 'manager'].includes(role);

export function ComplaintsPage() {
  const { session, data, mutate } = useWorkspace();
  const [dialog, setDialog] = useState(null);
  const [filter, setFilter] = useState('all');
  const canManage = management(session.user.role);
  const shown = data.complaints.filter(c => filter === 'all' || c.status === filter);
  return <><PageHeading title={canManage ? 'Complaints' : 'My complaints'} subtitle={canManage ? 'Review complaints and update their status.' : 'Send a complaint and track its status.'}>
    {!canManage && <button className="button primary" onClick={() => setDialog('new')}><Plus size={17} /> Raise complaint</button>}</PageHeading>
    <div className="filter-row"><label>Filter by status <select value={filter} onChange={e => setFilter(e.target.value)}>
      <option value="all">All statuses</option><option value="sent">Sent to management</option><option value="soon">Will solve soon</option><option value="declined">Not to be solved</option><option value="solved">Solved</option>
    </select></label></div>
    <div className="record-list">{shown.map(c => <article className="record" key={c.id}>
      <div className="record-top"><span className="record-meta">{c.author_name} · {dateLabel(c.created_at)}</span><Status value={c.status} /></div>
      <h2>{c.title}</h2><p>{c.description}</p>{c.response && <div className="response-note"><strong>Management response</strong><p>{c.response}</p></div>}
      {canManage && <button className="button secondary compact" onClick={() => setDialog(c)}><Pencil size={15} /> Update status</button>}
    </article>)}</div>{!shown.length && <EmptyState title="No complaints to show" />}
    {dialog === 'new' && <FormDialog title="Raise a complaint" fields={[{ name: 'title', label: 'Title' }, { name: 'description', label: 'Description', type: 'textarea' }]}
      onClose={() => setDialog(null)} submitLabel="Send to management" onSubmit={v => mutate('complaints/', 'POST', v, 'Complaint sent to management.')} />}
    {dialog && dialog !== 'new' && <FormDialog title="Update complaint status" initial={{ status: dialog.status === 'sent' ? '' : dialog.status, response: dialog.response }}
      fields={[{ name: 'status', label: 'Status', type: 'select', options: [{ value: 'soon', label: 'Will solve soon' }, { value: 'declined', label: 'Not to be solved' }, { value: 'solved', label: 'Solved' }] },
        { name: 'response', label: 'Response to submitter', type: 'textarea', required: false }]}
      onClose={() => setDialog(null)} onSubmit={v => mutate(`complaints/${dialog.id}/status/`, 'POST', v, 'Complaint status updated.')} />}
  </>;
}
