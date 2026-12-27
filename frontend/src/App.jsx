import React, { useCallback, useEffect, useState } from 'react';
import { BrowserRouter, Route, Routes, Navigate } from 'react-router-dom';
import { api } from './api/client';
import { WorkspaceContext } from './workspace';
import { Layout } from './components/Layout';
import { Toast } from './components/Elements';
import { LoginPage } from './pages/LoginPage';
import { AuthRoute } from './pages/PasswordResetPages';
import { OverviewPage } from './pages/management/OverviewPage';
import { RoomsPage } from './pages/management/RoomsPage';
import { ResidentsPage } from './pages/management/ResidentsPage';
import { TeamPage } from './pages/management/TeamPage';
import { RentPage } from './pages/management/RentPage';
import { ComplaintsPage } from './pages/shared/ComplaintsPage';
import { AnnouncementsPage } from './pages/shared/AnnouncementsPage';
import { FoodPage } from './pages/shared/FoodPage';
import { NotificationsPage } from './pages/shared/NotificationsPage';
import { NotFoundPage } from './pages/shared/NotFoundPage';

const empty = { rooms: [], residents: [], cooks: [], managers: [], rent: [], complaints: [], announcements: [], food: [], notifications: [], myRoom: null };

export function App() {
  const [session, setSession] = useState(null);
  const [initializing, setInitializing] = useState(true);
  const [data, setData] = useState(empty);
  const [toast, setToast] = useState(null);
  const [loadError, setLoadError] = useState('');
  const closeToast = useCallback(() => setToast(null), []);
  const notify = useCallback((text, error = false) => setToast({ text, error }), []);

  useEffect(() => {
    if (!session) {
      document.title = 'Sign in · Haven';
      document.querySelector('meta[name="description"]')?.setAttribute('content', 'Sign in to your Haven PG management workspace.');
    }
  }, [session]);

  useEffect(() => {
    async function init() {
      try {
        await api('auth/csrf/');
        try { setSession(await api('auth/me/')); } catch { /* Sign-in is required. */ }
      } catch { setLoadError('Cannot connect to the server. Make sure the Django server is running.'); }
      finally { setInitializing(false); }
    }
    init();
  }, []);

  const refresh = useCallback(async () => {
    if (!session) return;
    const management = ['owner', 'manager'].includes(session.user.role);
    const endpoints = { profile: 'auth/me/', complaints: 'complaints/', announcements: 'announcements/', notifications: 'notifications/' };
    if (management) Object.assign(endpoints, { rooms: 'rooms/', residents: 'residents/', cooks: 'cooks/', rent: 'rent/', food: 'food-menu/' });
    if (session.user.role === 'owner') endpoints.managers = 'managers/';
    if (['cook', 'resident'].includes(session.user.role)) endpoints.food = 'food-menu/';
    if (session.user.role === 'resident') endpoints.myRoom = 'my-room/';
    try {
      const results = await Promise.all(Object.entries(endpoints).map(async ([key, path]) => [key, await api(path)]));
      const { profile, ...workspaceData } = Object.fromEntries(results);
      setData({ ...empty, ...workspaceData });
      setSession(previous => previous && (previous.property !== profile.property || previous.property_logo !== profile.property_logo)
        ? { ...previous, property: profile.property, property_logo: profile.property_logo } : previous);
      setLoadError('');
    } catch (err) { setLoadError(err.message); throw err; }
  }, [session]);

  useEffect(() => {
    if (!session) return;
    refresh().catch(() => {});
    const timer = setInterval(() => refresh().catch(() => {}), 15000);
    return () => clearInterval(timer);
  }, [session, refresh]);

  async function signIn(email, password) {
    await api('auth/csrf/');
    const result = await api('auth/login/', { method: 'POST', body: { email, password } });
    setLoadError(''); setSession(result);
  }
  async function signOut() {
    try {
      await api('auth/logout/', { method: 'POST' });
      setSession(null); setData(empty); setLoadError(''); setToast(null);
      window.location.replace('/');
    } catch (err) { notify(err.message, true); }
  }
  async function mutate(path, method, body, success) {
    const result = await api(path, { method, body });
    if (path === 'property/' && method === 'PATCH') setSession(previous => ({ ...previous, property: result.name }));
    if (path === 'property/logo/') setSession(previous => ({ ...previous, property_logo: result.logo_url }));
    if (success) notify(success);
    try { await refresh(); } catch { notify('Saved, but the workspace could not refresh.', true); }
    return result;
  }
  if (initializing) return <div className="loading-screen">Loading Haven…</div>;
  return <BrowserRouter>
    <AuthRoute signedIn={Boolean(session)} onRegistered={result => { setLoadError(''); setSession(result); }}>
    {!session ? <LoginPage signIn={signIn} connectionError={loadError} /> :
      <WorkspaceContext.Provider value={{ session, data, refresh, mutate, notify, signOut }}>
        {loadError && <div className="connection-banner" role="alert">{loadError} <button onClick={() => refresh().catch(() => {})}>Retry</button></div>}
        <Routes><Route element={<Layout />}>
          <Route index element={<OverviewPage />} />
          <Route path="rooms" element={<RoomsPage />} />
          <Route path="residents" element={<ResidentsPage />} />
          <Route path="team" element={<TeamPage />} />
          <Route path="rent" element={<RentPage />} />
          <Route path="complaints" element={<ComplaintsPage />} />
          <Route path="announcements" element={<AnnouncementsPage />} />
          <Route path="food-menu" element={<FoodPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="404" element={<NotFoundPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route></Routes>
      </WorkspaceContext.Provider>}
    </AuthRoute>
    {toast && <Toast message={toast} onClose={closeToast} />}
  </BrowserRouter>;
}
