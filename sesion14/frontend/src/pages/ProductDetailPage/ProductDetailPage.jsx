import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getProduct } from "../../api/products.js";

export default function ProductDetailPage() {
  const { sku } = useParams();
  const [product, setProduct] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getProduct(sku)
      .then(setProduct)
      .catch((err) => setError(err.message));
  }, [sku]);

  if (error) return <p className="alert alert--error">{error}</p>;
  if (!product) return <p>Cargando producto...</p>;

  return (
    <section className="panel">
      <Link to="/">← Volver al catálogo</Link>
      <h1>{product.name}</h1>
      <p>Código: {product.sku}</p>
      <p className="price">S/ {product.price}</p>
      <p>{product.stock > 0 ? `${product.stock} unidades disponibles` : "Agotado"}</p>
    </section>
  );
}
