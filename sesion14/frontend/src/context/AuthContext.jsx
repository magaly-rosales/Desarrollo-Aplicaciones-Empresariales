import { createContext, useCallback, useMemo, useState } from "react";

import * as authApi from "../api/auth.js";

const STORAGE_KEY = "shop.auth";

export const AuthContext = createContext(null);

function readStoredAuth() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : { token: null, user: null };
  } catch {
    return { token: null, user: null };
  }
}

export function AuthProvider({ children }) {
  // Read once on start: after a reload the client already knows who is logged in,
  // without asking the server again.
  const [auth, setAuth] = useState(readStoredAuth);

  const login = useCallback(async (username, password) => {
    const data = await authApi.login(username, password);
    const next = { token: data.token, user: data.user };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    setAuth(next);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    const { token } = auth;
    localStorage.removeItem(STORAGE_KEY);
    setAuth({ token: null, user: null });
    if (token) await authApi.logout(token).catch(() => null);
  }, [auth]);

  const value = useMemo(
    () => ({ token: auth.token, user: auth.user, isAuthenticated: Boolean(auth.token), login, logout }),
    [auth, login, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
