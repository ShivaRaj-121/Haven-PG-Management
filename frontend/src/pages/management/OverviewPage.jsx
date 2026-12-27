import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight, DoorOpen, UserRoundPlus } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, Status, money } from '../../components/Elements';
import { isManagement, memberFields } from './managementConfig';
import { RoomMap } from './RoomMap';
import { currentMonth } from '../../utilities/formatters';
import { OverviewAnnouncements } from '../../components/OverviewAnnouncements';
import { MealTable } from '../../components/MealTable';
import '../../styles/property-overview.css';

function OperationsAside() {
  const { data } = useWorkspace();
  const open = data.complaints.filter(c => c.status === 'sent' || c.status === 'soon');
  return <aside className="operations-aside">
    <section><div className="aside-title"><h2>Complaints</h2></div>
      <p className="aside-caption">{open.length} open {open.length === 1 ? 'complaint' : 'complaints'}</p>
      {open.slice(0, 3).map(c => <Link className="activity-item" key={c.id} to="/complaints"><strong>{c.title}</strong><small>{c.author_name}</small><Status value={c.status} /></Link>)}
      {!open.length && <p className="help-text">No open complaints.</p>}
      <Link className="inline-link" to="/complaints">View complaints <ArrowUpRight size={15} /></Link>
    </section>
  </aside>;
}

export function OverviewPage() {
  const { session, data } = useWorkspace();
  const [adding, setAdding] = useState(false);
  const { mutate } = useWorkspace();
  if (!isManagement(session.user.role)) return <PersonalOverview />;
  const beds = data.rooms.reduce((n, r) => n + r.capacity, 0);
  const occupied = data.rooms.reduce((n, r) => n + r.occupants.length, 0);
  const month = currentMonth(session.timezone);
  const currentRent = data.rent.filter(r => r.month.startsWith(month));
  const collected = currentRent.reduce((n, r) => n + Number(r.amount) - Number(r.balance), 0);
  const open = data.complaints.filter(c => ['sent', 'soon'].includes(c.status)).length;
  return <div className="management-overview">
    <PageHeading title="Property overview" subtitle="Room occupancy, rent and open complaints.">
      <button className="button primary" onClick={() => setAdding(true)}><UserRoundPlus size={18} /> Add resident</button>
    </PageHeading>
    <div className="metric-strip">
      {[{ label: 'Residents', value: data.residents.length, to: '/residents' },
        { label: 'Beds occupied', value: `${occupied} / ${beds}`, to: '/rooms' },
        { label: 'Rent collected this month', value: money(collected), to: '/rent' },
        { label: 'Open complaints', value: open, to: '/complaints' }].map(({ label, value, to }) =>
        <Link className="metric" key={label} to={to}><small>{label}</small><strong>{value}</strong></Link>)}
    </div>
    <OverviewAnnouncements announcements={data.announcements} />
    <div className="overview-grid"><RoomMap rooms={data.rooms} /><OperationsAside /></div>
    {adding && <FormDialog title="Add resident" fields={memberFields} onClose={() => setAdding(false)} submitLabel="Add resident"
      onSubmit={values => mutate('residents/', 'POST', values, 'Resident added. Assign a bed from the room map.')} />}
  </div>;
}

function PersonalOverview() {
  const { session, data } = useWorkspace();
  return <><PageHeading title={session.user.role === 'resident' ? 'Resident overview' : 'Cook overview'} subtitle={session.property} />
    <OverviewAnnouncements announcements={data.announcements} />
    <div className="personal-grid">
      {session.user.role === 'resident' ? <section className="flat-section"><h2>My room</h2>
        {data.myRoom?.room ? <><div className="personal-room"><DoorOpen size={26} /><strong>Room {data.myRoom.room}</strong><span>Bed {data.myRoom.bed}</span></div>
          <h3>Roommates</h3>{data.myRoom.roommates.length ? data.myRoom.roommates.map(p => <div className="detail-row" key={p.name}><strong>{p.name}</strong><a href={`tel:${p.phone}`}>{p.phone}</a></div>) : <p className="help-text">No roommates assigned.</p>}</> : <EmptyState title="No room assigned" />}
      </section> : <section className="flat-section"><h2>Food menu</h2><p className="help-text">Manage today’s meal exchanges in the weekly menu.</p><Link className="button primary" to="/food-menu">Open food menu <ArrowUpRight size={16} /></Link></section>}
      <section className="flat-section"><h2>My complaints</h2>{data.complaints.slice(0, 3).map(c => <div className="activity-item" key={c.id}><strong>{c.title}</strong><Status value={c.status} /></div>)}
        <Link className="inline-link" to="/complaints">Submit or view complaints <ArrowUpRight size={15} /></Link></section>
    </div>
    {session.user.role === 'resident' && <section className="flat-section resident-meals"><h2>Weekly food menu</h2><MealTable meals={data.food} /></section>}
  </>;
}
