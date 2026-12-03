import { Link } from "react-router-dom";

import "./ProductCard.css";

export default function ProductCard({ product }) {
  return (
    <article className="product-card">
      <h3>{product.name}</h3>
      <p className="product-card__sku">{product.sku}</p>
      <p className="product-card__price">S/ {product.price}</p>
      <p className="product-card__stock">
        {product.stock > 0 ? `${product.stock} en stock` : "Agotado"}
      </p>
      <Link to={`/products/${product.sku}`} className="btn btn--outline">Ver detalle</Link>
    </article>
  );
}
