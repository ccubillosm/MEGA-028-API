import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export function ProtectedRoute() {
  const { isAuthenticated, isInitializing } = useAuth();
  const location = useLocation();

  if (isInitializing) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="flex min-h-screen items-center justify-center bg-canvas text-primary"
      >
        <div className="flex items-center gap-3 rounded-lg border border-subtle bg-surface px-6 py-4 shadow-sm">
          <span className="spinner text-brand" aria-hidden="true" />
          <span className="text-sm font-medium text-secondary">Verificando sesión...</span>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ redirectedFrom: location.pathname }}
      />
    );
  }

  return <Outlet />;
}

