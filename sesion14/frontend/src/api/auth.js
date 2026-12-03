import { apiFetch } from "./client.js";

export const login = (username, password) =>
  apiFetch("/auth/login/", { method: "POST", body: { username, password } });

export const logout = (token) => apiFetch("/auth/logout/", { method: "POST", token });
