import { apiFetch } from "./client.js";

export const getProducts = () => apiFetch("/products/");
export const getProduct = (sku) => apiFetch(`/products/${sku}/`);
