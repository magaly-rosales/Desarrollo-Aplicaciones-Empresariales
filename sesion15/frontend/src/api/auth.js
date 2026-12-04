import { api, tokenStore } from "./client.js";

export async function login(username, password) {
  const { data } = await api.post("/auth/token/", { username, password });
  tokenStore.setSession(data); // { access, refresh, user }: stored in one place only
  return data.user;
}

// The server puts the refresh token on its blacklist, so a copied token cannot renew the session.
export async function logout() {
  const refresh = tokenStore.getRefresh();
  try {
    if (refresh) await api.post("/auth/logout/", { refresh });
  } catch {
    // even if the server cannot be reached, the session is closed in this browser
  } finally {
    tokenStore.clear();
  }
}
