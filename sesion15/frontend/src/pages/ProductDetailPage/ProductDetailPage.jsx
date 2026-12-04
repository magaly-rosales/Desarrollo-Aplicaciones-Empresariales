import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getProduct } from "../../api/products.js";
import useCart from "../../hooks/useCart.js";

export default function ProductDetailPage() {
  const { sku } = useParams();
  const { items, addItem } = useCart();
  const [product, setProduct] = useState(null);
  const [qty, setQty] = useState(1);
  const [error, setError] = useState("");

  useEffect(() => {
    getProduct(sku)
      .then(setProduct)
      .catch((err) => setError(err.message));
  }, [sku]);

  if (error) return <p className="alert alert--error">{error}</p>;
  if (!product) return <p>Cargando producto...</p>;

  const inCart = items.find((item) => item.sku === product.sku)?.qty ?? 0;
  const available = product.stock - inCart;

  return (
    <section className="panel">
      <Link to="/">← Volver al catálogo</Link>
      <h1>{product.name}</h1>
      <p>Código: {product.sku}</p>
      <p className="price">S/ {product.price}</p>
      <p>{product.stock > 0 ? `${product.stock} unidades disponibles` : "Agotado"}</p>
      {inCart > 0 && <p className="alert alert--info">Ya tienes {inCart} en tu carrito.</p>}
      <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
        <input
          type="number"
          min="1"
          max={Math.max(available, 1)}
          value={qty}
          onChange={(event) => setQty(Number(event.target.value))}
          style={{ width: "5rem", padding: "0.45rem" }}
        />
        <button
          type="button"
          className="btn"
          disabled={available < 1 || qty < 1}
          onClick={() => addItem(product, Math.min(qty, available))}
        >
          Agregar al carrito
        </button>
      </div>
    </section>
  );
}
