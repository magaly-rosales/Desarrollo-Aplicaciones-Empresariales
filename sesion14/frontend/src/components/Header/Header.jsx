import { Link, NavLink, useNavigate } from "react-router-dom";

import useAuth from "../../hooks/useAuth.js";
import "./Header.css";

export default function Header() {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <header className="header">
      <div className="container header__inner">
        <Link to="/" className="header__brand">Tecsup Store</Link>
        <nav className="header__nav">
          <NavLink to="/" end>Catálogo</NavLink>
          {isAuthenticated ? (
            <>
              <span className="header__user">Hola, {user.username}</span>
              <button type="button" className="btn btn--outline header__logout" onClick={handleLogout}>
                Salir
              </button>
            </>
          ) : (
            <NavLink to="/login">Ingresar</NavLink>
          )}
        </nav>
      </div>
    </header>
  );
}
