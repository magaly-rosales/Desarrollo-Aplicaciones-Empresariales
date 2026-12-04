import { api } from "./client.js";

export const getProducts = () => api.get("/products/").then((response) => response.data);
export const getProduct = (sku) => api.get(`/products/${sku}/`).then((response) => response.data);
