import { Link } from "react-router-dom";

import useCart from "../../hooks/useCart.js";
import "./ProductCard.css";

export default function ProductCard({ product }) {
  const { items, addItem } = useCart();
  const inCart = items.find((item) => item.sku === product.sku)?.qty ?? 0;
  const soldOut = inCart >= product.stock;

  return (
    <article className="product-card">
      <h3>{product.name}</h3>
      <p className="product-card__sku">{product.sku}</p>
      <p className="product-card__price">S/ {product.price}</p>
      <p className="product-card__stock">
        {product.stock > 0 ? `${product.stock} en stock` : "Agotado"}
        {inCart > 0 && ` · ${inCart} en tu carrito`}
      </p>
      <div className="product-card__actions">
        <Link to={`/products/${product.sku}`} className="btn btn--outline">Ver detalle</Link>
        <button type="button" className="btn" onClick={() => addItem(product)} disabled={soldOut}>
          Agregar
        </button>
      </div>
    </article>
  );
}
