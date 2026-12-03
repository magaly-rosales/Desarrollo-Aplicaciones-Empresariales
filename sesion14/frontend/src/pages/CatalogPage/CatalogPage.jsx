import { useEffect, useState } from "react";

import { getProducts } from "../../api/products.js";
import ProductCard from "../../components/ProductCard/ProductCard.jsx";

export default function CatalogPage() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getProducts()
      .then(setProducts)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Cargando catálogo...</p>;
  if (error) return <p className="alert alert--error">{error}</p>;

  return (
    <section>
      <h1>Catálogo</h1>
      <div className="grid">
        {products.map((product) => (
          <ProductCard key={product.sku} product={product} />
        ))}
      </div>
    </section>
  );
}
