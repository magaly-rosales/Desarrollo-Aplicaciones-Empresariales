import { createContext, useCallback, useEffect, useMemo, useReducer } from "react";

const STORAGE_KEY = "shop.cart";

export const CartContext = createContext(null);

// items: [{ sku, name, price, stock, qty }]. The price is only for display:
// the server takes the real price from its catalog when the order is created.
function cartReducer(items, action) {
  switch (action.type) {
    case "add": {
      const { product, qty } = action;
      const current = items.find((item) => item.sku === product.sku);
      if (current) {
        const nextQty = Math.min(current.qty + qty, product.stock);
        return items.map((item) => (item.sku === product.sku ? { ...item, qty: nextQty } : item));
      }
      const line = { sku: product.sku, name: product.name, price: product.price, stock: product.stock };
      return [...items, { ...line, qty: Math.min(qty, product.stock) }];
    }
    case "setQty": {
      if (action.qty < 1) return items.filter((item) => item.sku !== action.sku);
      return items.map((item) =>
        item.sku === action.sku ? { ...item, qty: Math.min(action.qty, item.stock) } : item
      );
    }
    case "remove":
      return items.filter((item) => item.sku !== action.sku);
    case "clear":
      return [];
    default:
      return items;
  }
}

function readStoredCart() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function CartProvider({ children }) {
  const [items, dispatch] = useReducer(cartReducer, [], readStoredCart);

  // Every change is written to the browser, so the cart survives a reload.
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  }, [items]);

  const addItem = useCallback((product, qty = 1) => dispatch({ type: "add", product, qty }), []);
  const setQty = useCallback((sku, qty) => dispatch({ type: "setQty", sku, qty }), []);
  const removeItem = useCallback((sku) => dispatch({ type: "remove", sku }), []);
  const clearCart = useCallback(() => dispatch({ type: "clear" }), []);

  const value = useMemo(() => {
    const count = items.reduce((sum, item) => sum + item.qty, 0);
    const subtotal = items.reduce((sum, item) => sum + Number(item.price) * item.qty, 0);
    return { items, count, subtotal, addItem, setQty, removeItem, clearCart };
  }, [items, addItem, setQty, removeItem, clearCart]);

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}
