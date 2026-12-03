import { Route, Routes } from "react-router-dom";

import Header from "./components/Header/Header.jsx";
import ProtectedRoute from "./components/ProtectedRoute/ProtectedRoute.jsx";
import CartPage from "./pages/CartPage/CartPage.jsx";
import CatalogPage from "./pages/CatalogPage/CatalogPage.jsx";
import LoginPage from "./pages/LoginPage/LoginPage.jsx";
import OrdersPage from "./pages/OrdersPage/OrdersPage.jsx";
import ProductDetailPage from "./pages/ProductDetailPage/ProductDetailPage.jsx";

export default function App() {
  return (
    <>
      <Header />
      <main className="container">
        <Routes>
          <Route path="/" element={<CatalogPage />} />
          <Route path="/products/:sku" element={<ProductDetailPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/orders"
            element={
              <ProtectedRoute>
                <OrdersPage />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<p>Página no encontrada.</p>} />
        </Routes>
      </main>
    </>
  );
}
