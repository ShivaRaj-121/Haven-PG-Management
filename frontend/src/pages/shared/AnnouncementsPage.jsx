import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { Plus, Pencil, ArrowRight, ArrowLeftRight, Bell, Check, MapPin } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, Status, dateLabel } from '../../components/Elements';

const management = role => ['owner', 'manager'].includes(role);

export function AnnouncementsPage() {
  const { session, data, mutate } = useWorkspace();
  const [dialog, setDialog] = useState(null);
  const canManage = management(session.user.role);
  return <><PageHeading title="Announcements" subtitle="Notices shared with everyone at the property.">
    {canManage && <button className="button primary" onClick={() => setDialog('new')}><Plus size={17} /> Publish announcement</button>}</PageHeading>
    <div className="record-list">{data.announcements.map(a => <article className="record" key={a.id}>
      <div className="record-meta">Published {dateLabel(a.created_at)}{a.expires_on && ` · Expires ${dateLabel(`${a.expires_on}T12:00:00`)}`}</div>
      <h2>{a.title}</h2><p>{a.message}</p>{canManage && <div className="record-actions"><button className="button secondary compact" onClick={() => setDialog(a)}><Pencil size={15} /> Edit</button>
        <button className="text-button danger" onClick={async () => { if (window.confirm('Delete this announcement?')) { try { await mutate(`announcements/${a.id}/`, 'DELETE', undefined, 'Announcement deleted.'); } catch (e) { window.alert(e.message); } } }}>Delete</button></div>}
    </article>)}</div>{!data.announcements.length && <EmptyState title="No announcements published" />}
    {dialog && <FormDialog title={dialog === 'new' ? 'Publish announcement' : 'Edit announcement'}
      initial={dialog === 'new' ? {} : { ...dialog, expires_on: dialog.expires_on || '' }}
      fields={[{ name: 'title', label: 'Title' }, { name: 'message', label: 'Message', type: 'textarea' }, { name: 'expires_on', label: 'Expiry date', type: 'date', required: false }]}
      onClose={() => setDialog(null)} submitLabel={dialog === 'new' ? 'Publish' : 'Save changes'}
      onSubmit={v => mutate(dialog === 'new' ? 'announcements/' : `announcements/${dialog.id}/`, dialog === 'new' ? 'POST' : 'PATCH', { ...v, expires_on: v.expires_on || null }, 'Announcement saved.')} />}
  </>;
}
