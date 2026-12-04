import { useState } from "react";
import { useLocation, useNavigate, useSearchParams } from "react-router-dom";

import useAuth from "../../hooks/useAuth.js";
import "./LoginPage.css";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const expired = searchParams.get("expired") === "1";
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);

  const handleChange = (event) => {
    setForm({ ...form, [event.target.name]: event.target.value });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSending(true);
    try {
      await login(form.username, form.password);
      navigate(location.state?.from ?? searchParams.get("next") ?? "/", { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  };

  return (
    <section className="login panel">
      <h1>Iniciar sesión</h1>
      {expired && <p className="alert alert--info">Tu sesión expiró. Vuelve a ingresar.</p>}
      <form onSubmit={handleSubmit} className="login__form">
        <label>
          Usuario
          <input name="username" value={form.username} onChange={handleChange} required autoFocus />
        </label>
        <label>
          Contraseña
          <input name="password" type="password" value={form.password} onChange={handleChange} required />
        </label>
        {error && <p className="alert alert--error">{error}</p>}
        <button type="submit" className="btn" disabled={sending}>
          {sending ? "Ingresando..." : "Ingresar"}
        </button>
      </form>
    </section>
  );
}
