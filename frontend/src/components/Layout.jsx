import React, { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom';
import { LayoutGrid, DoorOpen, UsersRound, WalletCards, MessageSquareText, UtensilsCrossed, Megaphone,
  UserRoundCog, Bell, Menu, X, LogOut, ChevronDown, UserRound, Pencil, Ellipsis } from 'lucide-react';
import { Brand } from './Brand';
import { PropertySettingsDialog } from './PropertySettingsDialog';
import { useWorkspace } from '../workspace';

const links = [
  { to: '/', label: 'Overview', icon: LayoutGrid },
  { to: '/rooms', label: 'Rooms', icon: DoorOpen, management: true },
  { to: '/residents', label: 'Residents', icon: UsersRound, management: true },
  { to: '/rent', label: 'Rent ledger', icon: WalletCards, management: true },
  { to: '/complaints', label: 'Complaints', icon: MessageSquareText },
  { to: '/food-menu', label: 'Food menu', icon: UtensilsCrossed },
  { to: '/announcements', label: 'Announcements', icon: Megaphone },
  { to: '/team', label: 'Team', icon: UserRoundCog, management: true },
];

export function Layout() {
  const { session, data, signOut, mutate, notify } = useWorkspace();
  const [menuOpen, setMenuOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const [editingProperty, setEditingProperty] = useState(false);
  useEffect(() => {
    const closeOnEscape = event => { if (event.key === 'Escape') { setMenuOpen(false); setAccountOpen(false); } };
    const desktop = window.matchMedia('(min-width: 901px)');
    const closeOnDesktop = () => { if (desktop.matches) setMenuOpen(false); };
    document.addEventListener('keydown', closeOnEscape);
    desktop.addEventListener('change', closeOnDesktop);
    return () => { document.removeEventListener('keydown', closeOnEscape); desktop.removeEventListener('change', closeOnDesktop); };
  }, []);
  const location = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [location.pathname]);
  const user = session.user;
  const management = ['owner', 'manager'].includes(user.role);
  const visible = links.filter(link => (!link.management || management) && (!link.roles || link.roles.includes(user.role)));
  const current = visible.find(link => link.to === location.pathname)?.label || (location.pathname === '/notifications' ? 'Notifications' : 'Page');
  useEffect(() => {
    const page = current === 'Page' ? 'Page not found' : current;
    document.title = `${page} · Haven`;
    const descriptions = {
      Overview: 'View room occupancy and property activity', Rooms: 'Manage rooms and bed allocations',
      Residents: 'Manage resident profiles and contact details', 'Rent ledger': 'Track rent charges and payments',
      Complaints: 'Review and track property complaints', 'Food menu': 'Manage the weekly meal schedule',
      Announcements: 'Read and publish property announcements', Team: 'Manage property staff accounts',
      Notifications: 'Read personal property notifications',
    };
    document.querySelector('meta[name="description"]')?.setAttribute('content', `${descriptions[page] || 'Page not found'} in Haven.`);
  }, [current]);
  const unread = data.notifications.filter(item => !item.read_at).length;
  const initials = `${user.first_name?.[0] || ''}${user.last_name?.[0] || ''}` || user.name[0];
  return <div className="app-shell">
    {menuOpen && <button className="mobile-scrim" aria-label="Close navigation" onClick={() => setMenuOpen(false)} />}
    <aside className={`sidebar ${menuOpen ? 'sidebar-open' : ''}`}>
      <Link to="/" className="brand-link" onClick={() => setMenuOpen(false)} aria-label={`${session.property} home`} title={session.property}><Brand logo={session.property_logo} name={session.property} /></Link>
      <button className="mobile-close icon-button" aria-label="Close navigation" onClick={() => setMenuOpen(false)}><X size={20} /></button>
      {user.role === 'owner' && <button className="sidebar-settings" onClick={() => { setMenuOpen(false); setEditingProperty(true); }}>
        <Pencil size={15} /> PG settings
      </button>}
      <div className="nav-label">Workspace</div>
      <nav aria-label="Main navigation" className="main-nav">
        {visible.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end={to === '/'} onClick={() => setMenuOpen(false)} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><Icon size={19} strokeWidth={1.8} /><span>{label}</span></NavLink>)}
      </nav>
    </aside>
    <div className="main-area">
      <header className="topbar">
        <button className="mobile-toggle icon-button" aria-label="Open navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen(true)}><Menu size={22} /></button>
        <div className="breadcrumb"><span>Workspace</span><span className="crumb-divider">/</span><strong>{current}</strong></div>
        <div className="top-actions">
          <Link to="/notifications" className="icon-button notification-link" aria-label={`Notifications${unread ? `, ${unread} unread` : ''}`}><Bell size={20} />{unread > 0 && <i />}</Link>
          <div className="account-wrap"><button className="account-button" onClick={() => setAccountOpen(!accountOpen)} aria-expanded={accountOpen}>
            <span className="avatar">{initials}</span><span className="account-name"><strong>{user.name}</strong><small>{user.role}</small></span><ChevronDown size={16} />
          </button>
          {accountOpen && <div className="account-menu"><div><UserRound size={16} /> {user.email}</div><button onClick={signOut}><LogOut size={16} /> Sign out</button></div>}
          </div>
        </div>
      </header>
      <main className="content"><div key={location.pathname} className="page-motion"><Outlet /></div></main>
      <footer className="app-footer"><span>© {new Date().getFullYear()} Haven</span>
        <nav aria-label="Footer navigation"><Link to="/announcements">Announcements</Link><Link to="/notifications">Notifications</Link></nav>
      </footer>
    </div>
    <nav className="mobile-tab-bar" aria-label="Quick navigation">
      {visible.slice(0, 3).map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end={to === '/'}>
        <Icon size={21} strokeWidth={1.8} /><span>{label}</span>
      </NavLink>)}
      <button className={menuOpen ? 'tab-more active' : 'tab-more'} aria-label="More navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
        <Ellipsis size={22} /><span>More</span>
      </button>
    </nav>
    {editingProperty && <PropertySettingsDialog session={session} mutate={mutate} notify={notify} onClose={() => setEditingProperty(false)} />}
  </div>;
}
