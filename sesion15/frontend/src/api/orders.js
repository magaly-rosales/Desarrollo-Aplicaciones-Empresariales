import { api } from "./client.js";

// Only sku and quantity travel to the server: the price and the total are decided there.
export const createOrder = (items) =>
  api
    .post("/orders/", { items: items.map((item) => ({ sku: item.sku, qty: item.qty })) })
    .then((response) => response.data);

export const getMyOrders = () => api.get("/orders/").then((response) => response.data);
