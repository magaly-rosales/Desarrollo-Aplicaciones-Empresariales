import { api, tokenStore } from "./client.js";

export async function login(username, password) {
  const { data } = await api.post("/auth/token/", { username, password });
  tokenStore.setSession(data); // { access, refresh, user }: stored in one place only
  return data.user;
}

export function logout() {
  tokenStore.clear();
}
