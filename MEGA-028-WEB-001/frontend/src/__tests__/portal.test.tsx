import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AppRoutes } from '../App';
import { AUTH_STORAGE_KEY, AuthProvider } from '../context/AuthContext';
import type {
  InvoiceDetail,
  PaginatedInvoiceResponse,
  TokenResponse,
  UserResponse,
} from '../types/contracts';

const TEST_TOKENS: TokenResponse = {
  access_token: 'jwt-access-token-123',
  refresh_token: 'jwt-refresh-token-456',
  token_type: 'bearer',
  expires_in: 1800,
};

const TEST_USER: UserResponse = {
  id: 'usr-001',
  email: 'cliente_test@example.com',
  full_name: 'Ana Gómez',
  role: 'cliente',
  is_active: true,
};

const TEST_INVOICES_PAGE_1: PaginatedInvoiceResponse = {
  items: [
    {
      id: 'inv-001',
      invoice_number: 'FAC-2026-001',
      owner_id: 'usr-001',
      issue_date: '2026-01-15',
      due_date: '2026-02-15',
      status: 'PAID',
      currency: 'USD',
      total_amount: '119.00',
    },
    {
      id: 'inv-002',
      invoice_number: 'FAC-2026-002',
      owner_id: 'usr-001',
      issue_date: '2026-02-01',
      due_date: '2026-03-01',
      status: 'PENDING',
      currency: 'USD',
      total_amount: '238.00',
    },
  ],
  pagination: {
    page: 1,
    limit: 10,
    total_items: 2,
    total_pages: 1,
  },
};

const TEST_INVOICE_DETAIL: InvoiceDetail = {
  ...TEST_INVOICES_PAGE_1.items[0],
  net_amount: '100.00',
  tax_amount: '19.00',
  payment_method: 'Tarjeta de Crédito',
  paid_at: '2026-01-20',
  items: [
    {
      description: 'Suscripción Plan Empresa',
      quantity: 1,
      unit_price: '100.00',
      subtotal: '100.00',
    },
  ],
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function renderPortal(initialPath = '/login') {
  return render(
    <AuthProvider>
      <MemoryRouter initialEntries={[initialPath]}>
        <AppRoutes />
      </MemoryRouter>
    </AuthProvider>,
  );
}

describe('MEGA-028-WEB-001 Portal Base, Login, Facturas y Comprobantes', () => {
  beforeEach(() => {
    window.sessionStorage.clear();
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('redirige a /login y muestra protected-redirect-notice al entrar a /invoices sin sesión (BR-02)', async () => {
    renderPortal('/invoices');

    expect(await screen.findByTestId('login-page')).toBeInTheDocument();
    expect(screen.getByTestId('protected-redirect-notice')).toBeInTheDocument();
    expect(screen.getByTestId('login-form')).toBeInTheDocument();
  });

  it('permite navegación por teclado con Tab y expone etiquetas ARIA en LoginPage', async () => {
    const user = userEvent.setup();
    renderPortal('/login');

    const emailInput = await screen.findByTestId('login-email-input');
    const passwordInput = screen.getByTestId('login-password-input');
    const submitBtn = screen.getByTestId('login-submit-btn');

    expect(emailInput).toHaveAttribute('aria-required', 'true');
    expect(passwordInput).toHaveAttribute('aria-required', 'true');
    expect(screen.getByLabelText(/correo electrónico/i)).toBe(emailInput);
    expect(screen.getByLabelText(/contraseña/i)).toBe(passwordInput);

    await user.tab();
    expect(emailInput).toHaveFocus();
    await user.tab();
    expect(passwordInput).toHaveFocus();
    await user.tab();
    expect(submitBtn).toHaveFocus();
  });

  it('muestra login-error-alert cuando el login responde 401', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      jsonResponse({ detail: 'Credenciales inválidas', code: 'INVALID_CREDENTIALS' }, 401),
    );
    const user = userEvent.setup();

    renderPortal('/login');

    await user.type(await screen.findByTestId('login-email-input'), 'malo@example.com');
    await user.type(screen.getByTestId('login-password-input'), 'wrongpass');
    await user.click(screen.getByTestId('login-submit-btn'));

    const alert = await screen.findByTestId('login-error-alert');
    expect(alert).toHaveTextContent('Credenciales inválidas');
    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(String(fetchSpy.mock.calls[0][0])).toContain('/api/auth/login');
  });

  it('inicia sesión exitosamente, inyecta Bearer token (BR-01), navega a /invoices y renderiza listado', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/login')) {
        return jsonResponse(TEST_TOKENS, 200);
      }
      if (url.endsWith('/api/auth/me')) {
        return jsonResponse(TEST_USER, 200);
      }
      if (url.includes('/api/invoices')) {
        return jsonResponse(TEST_INVOICES_PAGE_1, 200);
      }
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderPortal('/login');

    await user.type(await screen.findByTestId('login-email-input'), TEST_USER.email);
    await user.type(screen.getByTestId('login-password-input'), 'Password123!');
    await user.click(screen.getByTestId('login-submit-btn'));

    expect(await screen.findByTestId('invoices-page')).toBeInTheDocument();
    expect(screen.getByTestId('portal-header')).toBeInTheDocument();
    expect(screen.getByTestId('user-profile-badge')).toHaveTextContent(TEST_USER.full_name);
    expect(screen.getByTestId('user-profile-badge')).toHaveTextContent(TEST_USER.email);
    expect(screen.getByTestId('user-profile-badge')).toHaveTextContent(TEST_USER.role);
    // BR-05: no debe existir panel de soporte
    expect(screen.queryByText(/panel de soporte/i)).not.toBeInTheDocument();

    expect(await screen.findByTestId('invoices-table')).toBeInTheDocument();
    expect(screen.getByTestId('invoice-row-inv-001')).toBeInTheDocument();
    expect(screen.getByTestId('invoice-status-inv-001')).toHaveTextContent('PAID');
    expect(screen.getByTestId('invoice-row-inv-002')).toBeInTheDocument();
    expect(screen.getByTestId('pagination-info')).toHaveTextContent('Página 1 de 1 · 2 registros');

    const meCall = fetchSpy.mock.calls.find(([url]) => String(url).endsWith('/api/auth/me'));
    const invoicesCall = fetchSpy.mock.calls.find(([url]) => String(url).includes('/api/invoices'));
    expect(new Headers(meCall?.[1]?.headers).get('Authorization')).toBe(
      `Bearer ${TEST_TOKENS.access_token}`,
    );
    expect(new Headers(invoicesCall?.[1]?.headers).get('Authorization')).toBe(
      `Bearer ${TEST_TOKENS.access_token}`,
    );
  });

  it('valida start_date > end_date sin llamar API y aplica filtros simultáneos (BR-03)', async () => {
    window.sessionStorage.setItem(
      AUTH_STORAGE_KEY,
      JSON.stringify({
        accessToken: TEST_TOKENS.access_token,
        refreshToken: TEST_TOKENS.refresh_token,
        expiresAt: Date.now() + 60_000,
      }),
    );

    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(TEST_USER);
      if (url.includes('/api/invoices')) {
        if (url.includes('status=CANCELLED')) {
          return jsonResponse({
            items: [],
            pagination: { page: 1, limit: 10, total_items: 0, total_pages: 0 },
          });
        }
        return jsonResponse(TEST_INVOICES_PAGE_1);
      }
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderPortal('/invoices');

    await screen.findByTestId('invoices-table');
    const callsBeforeFilter = fetchSpy.mock.calls.length;

    await user.type(screen.getByTestId('filter-start-date'), '2026-05-10');
    await user.type(screen.getByTestId('filter-end-date'), '2026-05-01');
    await user.click(screen.getByTestId('filter-apply-btn'));

    expect(screen.getByTestId('filter-date-error')).toBeInTheDocument();
    expect(fetchSpy.mock.calls.length).toBe(callsBeforeFilter);

    await user.clear(screen.getByTestId('filter-start-date'));
    await user.clear(screen.getByTestId('filter-end-date'));
    await user.type(screen.getByTestId('filter-start-date'), '2026-01-01');
    await user.type(screen.getByTestId('filter-end-date'), '2026-12-31');
    await user.selectOptions(screen.getByTestId('filter-status-select'), 'CANCELLED');
    await user.click(screen.getByTestId('filter-apply-btn'));

    expect(await screen.findByTestId('invoices-empty-state')).toBeInTheDocument();
    const lastUrl = String(fetchSpy.mock.calls[fetchSpy.mock.calls.length - 1][0]);
    expect(lastUrl).toContain('start_date=2026-01-01');
    expect(lastUrl).toContain('end_date=2026-12-31');
    expect(lastUrl).toContain('status=CANCELLED');
    expect(lastUrl).toContain('page=1');

    await user.click(screen.getByTestId('filter-reset-btn'));
    expect(await screen.findByTestId('invoices-table')).toBeInTheDocument();
  });

  it('muestra spinner individual en descarga PDF y revierte el botón con toast-error ante HTTP 500 (BR-04)', async () => {
    window.sessionStorage.setItem(
      AUTH_STORAGE_KEY,
      JSON.stringify({
        accessToken: TEST_TOKENS.access_token,
        refreshToken: TEST_TOKENS.refresh_token,
        expiresAt: Date.now() + 60_000,
      }),
    );

    let rejectDownload!: (value: Response) => void;
    const downloadPromise = new Promise<Response>((resolve) => {
      rejectDownload = resolve;
    });

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(TEST_USER);
      if (url.endsWith('/api/invoices/inv-001/receipt')) return downloadPromise;
      if (url.includes('/api/invoices')) return jsonResponse(TEST_INVOICES_PAGE_1);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderPortal('/invoices');

    await screen.findByTestId('invoices-table');
    const downloadBtn = screen.getByTestId('invoice-download-btn-inv-001');
    const otherDownloadBtn = screen.getByTestId('invoice-download-btn-inv-002');

    await user.click(downloadBtn);

    expect(downloadBtn).toBeDisabled();
    expect(screen.getByTestId('invoice-download-spinner-inv-001')).toBeInTheDocument();
    expect(otherDownloadBtn).not.toBeDisabled();

    rejectDownload(
      jsonResponse({ detail: 'Fallo al generar PDF', code: 'PDF_ERROR', status_code: 500 }, 500),
    );

    await waitFor(() => {
      expect(downloadBtn).not.toBeDisabled();
    });
    expect(screen.queryByTestId('invoice-download-spinner-inv-001')).not.toBeInTheDocument();
    expect(screen.getByTestId('toast-container')).toBeInTheDocument();
    expect(screen.getByTestId('toast-error')).toHaveTextContent('Fallo al generar PDF');
  });

  it('abre modal de detalle, permite descarga PDF exitosa (toast-success), toggle de tema y logout', async () => {
    window.sessionStorage.setItem(
      AUTH_STORAGE_KEY,
      JSON.stringify({
        accessToken: TEST_TOKENS.access_token,
        refreshToken: TEST_TOKENS.refresh_token,
        expiresAt: Date.now() + 60_000,
      }),
    );

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(TEST_USER);
      if (url.endsWith('/api/invoices/inv-001/receipt')) {
        return new Response(new Blob(['%PDF-1.4'], { type: 'application/pdf' }), {
          status: 200,
          headers: {
            'Content-Type': 'application/pdf',
            'Content-Disposition': 'attachment; filename="factura_inv-001.pdf"',
          },
        });
      }
      if (url.endsWith('/api/invoices/inv-001')) return jsonResponse(TEST_INVOICE_DETAIL);
      if (url.includes('/api/invoices')) return jsonResponse(TEST_INVOICES_PAGE_1);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderPortal('/invoices');

    await screen.findByTestId('invoices-table');

    await user.click(screen.getByTestId('invoice-detail-btn-inv-001'));
    const modal = await screen.findByTestId('invoice-detail-modal');
    expect(within(modal).getByTestId('invoice-detail-items')).toHaveTextContent(
      'Suscripción Plan Empresa',
    );
    expect(modal).toHaveTextContent('100.00');
    expect(modal).toHaveTextContent('19.00');
    expect(modal).toHaveTextContent('119.00');

    await user.click(within(modal).getByTestId('invoice-detail-download-btn'));
    expect(await screen.findByTestId('toast-success')).toHaveTextContent(
      'factura_inv-001.pdf',
    );

    await user.click(within(modal).getByTestId('invoice-detail-close-btn'));
    expect(screen.queryByTestId('invoice-detail-modal')).not.toBeInTheDocument();

    await user.click(screen.getByTestId('theme-toggle-btn'));
    expect(document.documentElement.classList.contains('dark')).toBe(true);

    await user.click(screen.getByTestId('logout-btn'));
    expect(await screen.findByTestId('login-page')).toBeInTheDocument();
  });
});
