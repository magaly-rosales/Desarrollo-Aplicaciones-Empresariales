// The ONLY place that knows the tokens and talks to the Django API.
// Components never read or write tokens: they call the functions in src/api/*.js.
import axios from "axios";

// The address comes from frontend/.env (VITE_API_URL), not from the code.
const API_URL = import.meta.env.VITE_API_URL;
if (!API_URL) throw new Error("Falta VITE_API_URL: copia frontend/.env.example a frontend/.env");

// sessionStorage: the session ends when the tab is closed (see the audit for the pending httpOnly cookie).
const STORAGE_KEY = "shop.session";
const listeners = new Set();
let session = readSession(); // { access, refresh, user } or null

function readSession() {
  try {
    return JSON.parse(sessionStorage.getItem(STORAGE_KEY)) ?? null;
  } catch {
    return null;
  }
}

function saveSession(next) {
  session = next;
  if (next) sessionStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  else sessionStorage.removeItem(STORAGE_KEY);
  listeners.forEach((listener) => listener(session?.user ?? null));
}

export const tokenStore = {
  getUser: () => session?.user ?? null,
  getAccess: () => session?.access ?? null,
  getRefresh: () => session?.refresh ?? null,
  setSession: ({ access, refresh, user }) => saveSession({ access, refresh, user }),
  // rotation: the server sends a new refresh with every refresh; the old one is blacklisted
  setTokens: (access, refresh) => saveSession({ ...session, access, refresh: refresh ?? session?.refresh }),
  clear: () => saveSession(null),
  subscribe: (listener) => {
    listeners.add(listener);
    return () => listeners.delete(listener);
  },
};

export const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Request interceptor: every request carries the access token, no component adds it by hand.
api.interceptors.request.use((config) => {
  const access = tokenStore.getAccess();
  if (access) config.headers.Authorization = `Bearer ${access}`;
  return config;
});

// Response interceptor: if the access token expired (401), try the refresh token once and repeat
// the request. If the refresh is also rejected, close the session and send the user to the login.
let refreshing = null; // one refresh shared by every request that failed at the same time

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const isAuthCall = original?.url?.startsWith("/auth/token");

    if (error.response?.status === 401 && original && !original._retried && !isAuthCall) {
      original._retried = true;
      try {
        refreshing ??= refreshAccess().finally(() => {
          refreshing = null;
        });
        await refreshing;
        return api(original); // the request interceptor adds the NEW access token
      } catch {
        expireSession();
      }
    }
    return Promise.reject(toAppError(error));
  }
);

async function refreshAccess() {
  const refresh = tokenStore.getRefresh();
  if (!refresh) throw new Error("No refresh token");
  // plain axios (not api) so this call does not go through the interceptors again
  const { data } = await axios.post(`${API_URL}/auth/token/refresh/`, { refresh });
  tokenStore.setTokens(data.access, data.refresh);
}

function expireSession() {
  const hadSession = Boolean(tokenStore.getUser());
  tokenStore.clear();
  if (hadSession && window.location.pathname !== "/login") {
    window.location.assign(`/login?expired=1&next=${encodeURIComponent(window.location.pathname)}`);
  }
}

export function toAppError(error) {
  const status = error.response?.status ?? 0;
  const data = error.response?.data;
  const appError = new Error(extractMessage(data) ?? (status ? `Error ${status}` : "No se pudo conectar con el servidor"));
  appError.status = status;
  appError.data = data;
  return appError;
}

function extractMessage(data) {
  if (!data || typeof data !== "object") return null;
  if (data.detail) return data.detail;
  if (data.non_field_errors) return data.non_field_errors.join(" ");
  const first = Object.values(data)[0];
  return Array.isArray(first) ? first.join(" ") : null;
}
