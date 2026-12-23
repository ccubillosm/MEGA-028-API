import { useEffect, useState, type FormEvent } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { ApiError } from '../services/api';

interface LocationState {
  redirectedFrom?: string;
}

export function LoginPage() {
  const { login, isAuthenticated, sessionNotice, clearSessionNotice } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as LocationState | null;
  const redirectedFrom = state?.redirectedFrom;

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (isAuthenticated) {
      navigate(redirectedFrom || '/invoices', { replace: true });
    }
  }, [isAuthenticated, navigate, redirectedFrom]);

  const noticeText =
    sessionNotice ||
    (redirectedFrom
      ? `Debes iniciar sesión para acceder a ${redirectedFrom}.`
      : null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage(null);
    clearSessionNotice();

    const trimmedEmail = email.trim();
    if (!trimmedEmail || !password) {
      setErrorMessage('Por favor ingresa tu correo electrónico y contraseña.');
      return;
    }

    setIsSubmitting(true);
    try {
      await login({ email: trimmedEmail, password });
      navigate(redirectedFrom || '/invoices', { replace: true });
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.detail || 'Credenciales inválidas.');
      } else {
        setErrorMessage('No se pudo iniciar sesión. Inténtalo nuevamente.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const hasError = Boolean(errorMessage);
  const describedBy = hasError ? 'login-error-alert' : undefined;

  return (
    <main
      data-testid="login-page"
      className="flex min-h-screen flex-col items-center justify-center bg-canvas px-4 py-12"
    >
      <div className="w-full max-w-md rounded-xl border border-subtle bg-surface p-6 shadow-sm sm:p-8">
        <div className="mb-6">
          <span className="inline-block text-xs font-semibold uppercase tracking-wider text-brand">
            Portal de Facturación
          </span>
          <h1 className="mt-1 text-2xl font-bold text-primary">Iniciar Sesión</h1>
          <p className="mt-1 text-sm text-secondary">
            Accede para consultar tus facturas y descargar comprobantes PDF.
          </p>
        </div>

        {noticeText && (
          <div
            data-testid="protected-redirect-notice"
            role="status"
            className="status-badge-pending mb-4 rounded-lg border border-amber-300 px-4 py-3 text-sm font-medium dark:border-amber-800"
          >
            {noticeText}
          </div>
        )}

        {errorMessage && (
          <div
            id="login-error-alert"
            data-testid="login-error-alert"
            role="alert"
            aria-live="assertive"
            className="status-badge-overdue mb-4 rounded-lg border border-red-300 px-4 py-3 text-sm font-medium dark:border-red-800"
          >
            {errorMessage}
          </div>
        )}

        <form
          data-testid="login-form"
          onSubmit={handleSubmit}
          noValidate
          className="space-y-4"
        >
          <div>
            <label
              htmlFor="login-email-input"
              className="mb-1.5 block text-sm font-medium text-primary"
            >
              Correo electrónico
            </label>
            <input
              id="login-email-input"
              data-testid="login-email-input"
              name="email"
              type="email"
              autoComplete="username"
              required
              aria-required="true"
              aria-invalid={hasError ? 'true' : 'false'}
              aria-describedby={describedBy}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="cliente_test@example.com"
              className="w-full rounded-lg border border-subtle bg-surface px-3 py-2 text-sm text-primary placeholder:text-secondary/70"
            />
          </div>

          <div>
            <label
              htmlFor="login-password-input"
              className="mb-1.5 block text-sm font-medium text-primary"
            >
              Contraseña
            </label>
            <input
              id="login-password-input"
              data-testid="login-password-input"
              name="password"
              type="password"
              autoComplete="current-password"
              required
              aria-required="true"
              aria-invalid={hasError ? 'true' : 'false'}
              aria-describedby={describedBy}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full rounded-lg border border-subtle bg-surface px-3 py-2 text-sm text-primary placeholder:text-secondary/70"
            />
          </div>

          <button
            type="submit"
            data-testid="login-submit-btn"
            disabled={isSubmitting}
            className="mt-2 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-brand px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting && <span className="spinner" aria-hidden="true" />}
            <span>{isSubmitting ? 'Validando...' : 'Iniciar Sesión'}</span>
          </button>
        </form>
      </div>
    </main>
  );
}
