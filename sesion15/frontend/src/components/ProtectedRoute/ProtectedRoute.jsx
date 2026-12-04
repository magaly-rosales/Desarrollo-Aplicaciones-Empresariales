import { Navigate, useLocation } from "react-router-dom";

import useAuth from "../../hooks/useAuth.js";

// Hides screens that need a logged user. The real protection is IsAuthenticated in Django:
// hiding a screen in React does not stop anyone from calling the API.
export default function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  return children;
}
