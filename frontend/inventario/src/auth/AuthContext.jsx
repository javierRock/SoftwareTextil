import PropTypes from 'prop-types';
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';

import { api, SESSION_KEY } from '../services/api';

const AuthContext = createContext(null);

function storedSession() {
  try { return JSON.parse(window.localStorage.getItem(SESSION_KEY) || 'null'); } catch { return null; }
}

export function AuthProvider({ children }) {
  const [session, setSession] = useState(storedSession);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(Boolean(session?.token));

  useEffect(() => {
    if (!session?.token) return;
    api.auth.profile()
      .then(setProfile)
      .catch(() => {
        window.localStorage.removeItem(SESSION_KEY);
        setSession(null);
      })
      .finally(() => setLoading(false));
  }, [session?.token]);

  useEffect(() => {
    function clearExpiredSession() {
      setSession(null);
      setProfile(null);
      setLoading(false);
    }
    window.addEventListener('zuren:session-expired', clearExpiredSession);
    return () => window.removeEventListener('zuren:session-expired', clearExpiredSession);
  }, []);

  const login = useCallback(async (credentials) => {
    const next = await api.auth.login(credentials);
    window.localStorage.setItem(SESSION_KEY, JSON.stringify(next));
    setSession(next);
    setProfile({
      id: next.usuario_id,
      nombre: next.nombre,
      email: next.email,
      rol_nombre: next.rol,
    });
    return next;
  }, []);

  const register = useCallback(async (data) => {
    await api.auth.register(data);
    return login({ username: data.username, password: data.password });
  }, [login]);

  const logout = useCallback(async () => {
    try { await api.auth.logout(); } finally {
      window.localStorage.removeItem(SESSION_KEY);
      setSession(null);
      setProfile(null);
    }
  }, []);

  const updateProfile = useCallback(async (data) => {
    const next = await api.auth.updateProfile(data);
    setProfile(next);
    return next;
  }, []);

  const refreshProfile = useCallback(() => api.auth.profile().then(setProfile), []);

  const role = (profile?.rol_nombre || session?.rol || '').toLocaleLowerCase('es');
  const value = useMemo(
    () => ({ session, profile, role, loading, login, register, logout, updateProfile, refreshProfile }),
    [session, profile, role, loading, login, register, logout, updateProfile, refreshProfile],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

AuthProvider.propTypes = {
  children: PropTypes.node,
};

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth debe usarse dentro de AuthProvider');
  return context;
}
