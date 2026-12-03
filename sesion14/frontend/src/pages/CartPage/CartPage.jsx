import { Link } from "react-router-dom";

import useCart from "../../hooks/useCart.js";
import "./CartPage.css";

const IGV_RATE = 0.18;
const money = (value) => (Math.round(value * 100) / 100).toFixed(2);

export default function CartPage() {
  const { items, subtotal, setQty, removeItem, clearCart } = useCart();

  if (items.length === 0) {
    return (
      <section className="panel">
        <h1>Tu carrito</h1>
        <p>Tu carrito está vacío.</p>
        <Link to="/" className="btn">Ir al catálogo</Link>
      </section>
    );
  }

  const igv = subtotal * IGV_RATE;
  const total = subtotal + igv;

  return (
    <section className="panel">
      <h1>Tu carrito</h1>
      <table className="cart-table">
        <thead>
          <tr>
            <th>Producto</th>
            <th>Precio</th>
            <th>Cantidad</th>
            <th>Subtotal</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.sku}>
              <td>
                <strong>{item.name}</strong>
                <br />
                <small>{item.sku}</small>
              </td>
              <td>S/ {item.price}</td>
              <td>
                <input
                  type="number"
                  min="1"
                  max={item.stock}
                  value={item.qty}
                  onChange={(event) => setQty(item.sku, Number(event.target.value))}
                  className="cart-table__qty"
                />
              </td>
              <td>S/ {money(Number(item.price) * item.qty)}</td>
              <td>
                <button type="button" className="btn btn--danger" onClick={() => removeItem(item.sku)}>
                  Quitar
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="cart-summary">
        <p>Subtotal: <strong>S/ {money(subtotal)}</strong></p>
        <p>IGV (18 %): <strong>S/ {money(igv)}</strong></p>
        <p className="cart-summary__total">Total estimado: S/ {money(total)}</p>
        <p className="alert alert--info">
          Este total es <strong>provisional</strong>: lo calcula el navegador con los precios que viste.
          El total real lo confirma el servidor al crear el pedido, con los precios y el stock del catálogo.
        </p>
        <div className="cart-summary__actions">
          <button type="button" className="btn btn--outline" onClick={clearCart}>Vaciar carrito</button>
        </div>
      </div>
    </section>
  );
}
