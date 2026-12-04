import { createContext, useCallback, useEffect, useMemo, useState } from "react";

import * as authApi from "../api/auth.js";
import { tokenStore } from "../api/client.js";

export const AuthContext = createContext(null);

// The context only knows WHO is logged in. The tokens stay inside src/api/client.js.
export function AuthProvider({ children }) {
  const [user, setUser] = useState(tokenStore.getUser);

  useEffect(() => tokenStore.subscribe(setUser), []);

  const login = useCallback((username, password) => authApi.login(username, password), []);
  const logout = useCallback(() => authApi.logout(), []);

  const value = useMemo(
    () => ({ user, isAuthenticated: Boolean(user), login, logout }),
    [user, login, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
