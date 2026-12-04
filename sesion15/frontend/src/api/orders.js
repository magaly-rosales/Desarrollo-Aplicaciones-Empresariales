import { apiFetch } from "./client.js";

// Only sku and quantity travel to the server: the price is decided there.
export const createOrder = (token, items) =>
  apiFetch("/orders/", {
    method: "POST",
    token,
    body: { items: items.map((item) => ({ sku: item.sku, qty: item.qty })) },
  });

export const getMyOrders = (token) => apiFetch("/orders/", { token });
