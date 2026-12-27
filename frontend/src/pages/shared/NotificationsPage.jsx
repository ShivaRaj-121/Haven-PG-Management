import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { Plus, Pencil, ArrowRight, ArrowLeftRight, Bell, Check, MapPin } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, Status, dateLabel } from '../../components/Elements';

export function NotificationsPage() {
  const { data, mutate } = useWorkspace();
  return <><PageHeading title="Notifications" subtitle="View your rent reminders and other notifications." />
    <div className="record-list">{data.notifications.map(n => <article className="record notification-record" key={n.id}>
      <Bell size={20} /><div><p>{n.message}</p><small>{dateLabel(n.created_at)}</small></div>
      {!n.read_at ? <button className="button secondary compact" onClick={async () => { try { await mutate(`notifications/${n.id}/read/`, 'POST', undefined, 'Marked as read.'); } catch (e) { window.alert(e.message); } }}><Check size={15} /> Mark read</button> : <span className="help-text">Read</span>}
    </article>)}</div>{!data.notifications.length && <EmptyState title="No notifications yet" />}</>;
}
