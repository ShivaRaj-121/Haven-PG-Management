import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';

export function OverviewAnnouncements({ announcements }) {
  return <section className="overview-announcements" aria-labelledby="overview-announcements-title">
    <div className="overview-announcements-heading">
      <h2 id="overview-announcements-title">Announcements</h2>
      <Link className="inline-link" to="/announcements">View all <ArrowUpRight size={15} /></Link>
    </div>
    {announcements.length ? <div className="overview-notices">{announcements.slice(0, 2).map(item => <div key={item.id}>
      <strong>{item.title}</strong><p>{item.message}</p>
    </div>)}</div> : <p className="help-text">No announcements published.</p>}
  </section>;
}
