import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const THEME_STORAGE_KEY = 'mega_028_theme';

function readInitialDark(): boolean {
  if (typeof window === 'undefined') {
    return false;
  }
  try {
    const stored = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (stored === 'dark') return true;
    if (stored === 'light') return false;
  } catch {
    // Ignore storage access errors
  }
  return document.documentElement.classList.contains('dark');
}

export function PortalHeader() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [isDark, setIsDark] = useState<boolean>(readInitialDark);

  useEffect(() => {
    const root = document.documentElement;
    if (isDark) {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, isDark ? 'dark' : 'light');
    } catch {
      // Ignore storage access errors
    }
  }, [isDark]);

  const handleToggleTheme = () => {
    setIsDark((prev) => !prev);
  };

  const handleLogout = () => {
    logout('manual');
    navigate('/login', { replace: true });
  };

  return (
    <header
      data-testid="portal-header"
      className="sticky top-0 z-20 border-b border-subtle bg-surface"
    >
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <div className="flex flex-wrap items-center gap-6">
          <div className="flex items-center gap-3">
            <div
              aria-hidden="true"
              className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand text-sm font-bold text-white"
            >
              PF
            </div>
            <div>
              <p className="text-base font-semibold leading-tight text-primary">
                Portal de Facturas
              </p>
              <p className="text-xs text-secondary">Facturación y Comprobantes</p>
            </div>
          </div>

          <nav aria-label="Navegación principal" className="flex items-center gap-1">
            <Link
              to="/invoices"
              aria-current={location.pathname === '/invoices' ? 'page' : undefined}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition ${
                location.pathname === '/invoices'
                  ? 'bg-canvas text-primary'
                  : 'text-secondary hover:bg-canvas hover:text-primary'
              }`}
            >
              Facturas
            </Link>
            <Link
              to="/support"
              aria-current={location.pathname === '/support' ? 'page' : undefined}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition ${
                location.pathname === '/support'
                  ? 'bg-canvas text-primary'
                  : 'text-secondary hover:bg-canvas hover:text-primary'
              }`}
            >
              Soporte
            </Link>
          </nav>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {user && (
            <div
              data-testid="user-profile-badge"
              className="flex flex-col rounded-md border border-subtle bg-canvas px-3 py-1.5 text-right sm:flex-row sm:items-center sm:gap-2"
            >
              <span className="text-sm font-medium text-primary">{user.full_name}</span>
              <span className="text-xs text-secondary">{user.email}</span>
              <span className="inline-flex items-center rounded-full border border-subtle bg-surface px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-secondary">
                {user.role}
              </span>
            </div>
          )}

          <button
            type="button"
            data-testid="theme-toggle-btn"
            onClick={handleToggleTheme}
            aria-label={isDark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
            aria-pressed={isDark}
            className="inline-flex items-center gap-1.5 rounded-md border border-subtle bg-surface px-3 py-2 text-xs font-medium text-primary transition hover:bg-canvas"
          >
            <span aria-hidden="true">{isDark ? '☀️' : '🌙'}</span>
            <span>{isDark ? 'Claro' : 'Oscuro'}</span>
          </button>

          <button
            type="button"
            data-testid="logout-btn"
            onClick={handleLogout}
            className="rounded-md border border-subtle bg-surface px-3 py-2 text-xs font-semibold text-primary transition hover:bg-canvas"
          >
            Cerrar Sesión
          </button>
        </div>
      </div>
    </header>
  );
}
