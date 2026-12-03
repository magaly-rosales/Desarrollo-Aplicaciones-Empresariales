import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { getMyOrders } from "../../api/orders.js";
import useAuth from "../../hooks/useAuth.js";
import "./OrdersPage.css";

const formatDate = (iso) => new Date(iso).toLocaleString("es-PE");

export default function OrdersPage() {
  const { token, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getMyOrders(token)
      .then(setOrders)
      .catch(async (err) => {
        if (err.status === 401) {
          await logout();
          navigate("/login", { state: { from: "/orders" } });
          return;
        }
        setError(err.message);
      })
      .finally(() => setLoading(false));
  }, [token, logout, navigate]);

  if (loading) return <p>Cargando tus pedidos...</p>;

  return (
    <section>
      <h1>Mis pedidos</h1>
      {location.state?.createdId && (
        <p className="alert alert--success">
          Pedido #{location.state.createdId} creado. El total confirmado por el servidor es S/ {location.state.total}.
        </p>
      )}
      {error && <p className="alert alert--error">{error}</p>}
      {orders.length === 0 && !error && <p>Todavía no tienes pedidos.</p>}

      <div className="orders">
        {orders.map((order) => (
          <article key={order.id} className="order panel">
            <header className="order__header">
              <h3>Pedido #{order.id}</h3>
              <span className={`order__status order__status--${order.status}`}>{order.status_display}</span>
            </header>
            <p className="order__date">{formatDate(order.created_at)}</p>
            <ul className="order__items">
              {order.items.map((item) => (
                <li key={item.sku}>
                  {item.quantity} × {item.name} — S/ {item.unit_price} c/u = S/ {item.line_total}
                </li>
              ))}
            </ul>
            <p className="order__total">Total (con IGV): S/ {order.total}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
