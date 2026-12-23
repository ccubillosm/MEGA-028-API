import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AppRoutes } from '../App';
import { AUTH_STORAGE_KEY, AuthProvider } from '../context/AuthContext';
import { ApiError } from '../services/api';
import { closeSupportTicket, updateSupportTicketStatus } from '../services/supportApi';
import type {
  TicketDetail,
  TicketListResponse,
  TokenResponse,
  UserResponse,
} from '../types/contracts';

const TEST_TOKENS: TokenResponse = {
  access_token: 'jwt-support-access-token',
  refresh_token: 'jwt-support-refresh-token',
  token_type: 'bearer',
  expires_in: 1800,
};

const CLIENT_USER: UserResponse = {
  id: 'usr-cliente-001',
  email: 'cliente_test@example.com',
  full_name: 'Ana Gómez',
  role: 'cliente',
  is_active: true,
};

const AGENT_USER: UserResponse = {
  id: 'usr-soporte-001',
  email: 'soporte_test@example.com',
  full_name: 'Carlos Ruiz',
  role: 'soporte',
  is_active: true,
};

const OPEN_TICKET_DETAIL: TicketDetail = {
  id: 'TICK-001',
  asunto: 'Error de login',
  categoria: 'acceso',
  estado: 'abierto',
  owner_id: CLIENT_USER.id,
  owner_email: CLIENT_USER.email,
  descripcion: 'No puedo acceder a mi cuenta desde la última actualización del portal.',
  created_at: '2026-12-22T20:00:00Z',
  updated_at: '2026-12-22T20:00:00Z',
  respuestas: [
    {
      id: 'REP-001',
      author_id: AGENT_USER.id,
      author_email: AGENT_USER.email,
      author_role: 'soporte',
      mensaje: 'Estamos revisando tu caso.',
      created_at: '2026-12-22T20:10:00Z',
    },
  ],
};

const TICKETS_LIST: TicketListResponse = {
  items: [
    {
      id: OPEN_TICKET_DETAIL.id,
      asunto: OPEN_TICKET_DETAIL.asunto,
      categoria: OPEN_TICKET_DETAIL.categoria,
      estado: OPEN_TICKET_DETAIL.estado,
      owner_id: OPEN_TICKET_DETAIL.owner_id,
      owner_email: OPEN_TICKET_DETAIL.owner_email,
      created_at: OPEN_TICKET_DETAIL.created_at,
      updated_at: OPEN_TICKET_DETAIL.updated_at,
    },
  ],
  total: 1,
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function seedAuthenticatedSession() {
  window.sessionStorage.setItem(
    AUTH_STORAGE_KEY,
    JSON.stringify({
      accessToken: TEST_TOKENS.access_token,
      refreshToken: TEST_TOKENS.refresh_token,
      expiresAt: Date.now() + 60_000,
    }),
  );
}

function renderSupport(initialPath = '/support') {
  return render(
    <AuthProvider>
      <MemoryRouter initialEntries={[initialPath]}>
        <AppRoutes />
      </MemoryRouter>
    </AuthProvider>,
  );
}

describe('MEGA-028-WEB-002 Panel de Soporte Frontend', () => {
  beforeEach(() => {
    window.sessionStorage.clear();
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('crea un ticket exitosamente con Bearer token y lo agrega a la tabla (Happy Path)', async () => {
    seedAuthenticatedSession();
    const createdTicket: TicketDetail = {
      id: 'TICK-002',
      asunto: 'Error de acceso',
      categoria: 'tecnico',
      estado: 'abierto',
      owner_id: CLIENT_USER.id,
      owner_email: CLIENT_USER.email,
      descripcion: 'No puedo ingresar al módulo de pagos desde esta mañana',
      created_at: '2026-12-22T21:00:00Z',
      updated_at: '2026-12-22T21:00:00Z',
      respuestas: [],
    };

    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input);
      const method = init?.method || 'GET';
      if (url.endsWith('/api/auth/me')) return jsonResponse(CLIENT_USER);
      if (url.endsWith('/api/support/tickets') && method === 'GET') {
        return jsonResponse({ items: [], total: 0 });
      }
      if (url.endsWith('/api/support/tickets') && method === 'POST') {
        return jsonResponse(createdTicket, 201);
      }
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderSupport('/support');

    expect(await screen.findByTestId('support-page')).toBeInTheDocument();
    expect(await screen.findByTestId('tickets-empty-state')).toBeInTheDocument();
    expect(screen.getByTestId('support-role-badge')).toHaveTextContent('cliente');

    await user.type(screen.getByTestId('ticket-asunto-input'), 'Error de acceso');
    await user.selectOptions(screen.getByTestId('ticket-categoria-select'), 'tecnico');
    await user.type(
      screen.getByTestId('ticket-mensaje-input'),
      'No puedo ingresar al módulo de pagos desde esta mañana',
    );
    await user.click(screen.getByTestId('ticket-submit-btn'));

    expect(await screen.findByTestId('toast-success')).toHaveTextContent('TICK-002');
    expect(await screen.findByTestId('tickets-table')).toBeInTheDocument();
    expect(screen.getByTestId('ticket-row-TICK-002')).toBeInTheDocument();
    expect(screen.getByTestId('ticket-status-TICK-002')).toHaveTextContent(/abierto/i);

    const postCall = fetchSpy.mock.calls.find(
      ([url, init]) => String(url).endsWith('/api/support/tickets') && init?.method === 'POST',
    );
    expect(postCall).toBeDefined();
    expect(new Headers(postCall?.[1]?.headers).get('Authorization')).toBe(
      `Bearer ${TEST_TOKENS.access_token}`,
    );
    expect(JSON.parse(String(postCall?.[1]?.body))).toEqual({
      asunto: 'Error de acceso',
      categoria: 'tecnico',
      descripcion: 'No puedo ingresar al módulo de pagos desde esta mañana',
    });
  });

  it('bloquea el envío y muestra errores inline ante asunto vacío y mensaje menor a 20 chars (Edge Case 1)', async () => {
    seedAuthenticatedSession();
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(CLIENT_USER);
      if (url.includes('/api/support/tickets')) return jsonResponse(TICKETS_LIST);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderSupport('/support');

    await screen.findByTestId('tickets-table');
    const callsBeforeSubmit = fetchSpy.mock.calls.length;

    await user.type(screen.getByTestId('ticket-mensaje-input'), 'Demasiado corto');
    await user.click(screen.getByTestId('ticket-submit-btn'));

    const asuntoError = screen.getByTestId('ticket-asunto-error');
    const categoriaError = screen.getByTestId('ticket-categoria-error');
    const mensajeError = screen.getByTestId('ticket-mensaje-error');

    expect(asuntoError).toHaveAttribute('role', 'alert');
    expect(asuntoError).toHaveTextContent('El asunto es obligatorio.');
    expect(categoriaError).toHaveAttribute('role', 'alert');
    expect(mensajeError).toHaveAttribute('role', 'alert');
    expect(mensajeError).toHaveTextContent('al menos 20 caracteres');
    expect(screen.getByTestId('ticket-asunto-input')).toHaveAttribute('aria-invalid', 'true');
    expect(screen.getByTestId('ticket-mensaje-input')).toHaveAttribute('aria-invalid', 'true');
    expect(fetchSpy.mock.calls.length).toBe(callsBeforeSubmit);
  });

  it('oculta acciones de cierre/estado para rol cliente y bloquea el servicio programáticamente (Edge Case 2)', async () => {
    seedAuthenticatedSession();
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(CLIENT_USER);
      if (url.endsWith('/api/support/tickets/TICK-001')) return jsonResponse(OPEN_TICKET_DETAIL);
      if (url.includes('/api/support/tickets')) return jsonResponse(TICKETS_LIST);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderSupport('/support');

    await screen.findByTestId('tickets-table');
    await user.click(screen.getByTestId('ticket-view-btn-TICK-001'));

    const panel = await screen.findByTestId('ticket-detail-panel');
    expect(await within(panel).findByTestId('ticket-detail-status')).toHaveTextContent(/abierto/i);
    expect(within(panel).getByTestId('ticket-reply-form')).toBeInTheDocument();
    expect(screen.queryByTestId('ticket-close-btn')).not.toBeInTheDocument();
    expect(screen.queryByTestId('ticket-status-select')).not.toBeInTheDocument();

    const callsBeforeGuard = fetchSpy.mock.calls.length;
    await expect(closeSupportTicket('TICK-001', 'cliente')).rejects.toBeInstanceOf(ApiError);
    await expect(closeSupportTicket('TICK-001', 'cliente')).rejects.toMatchObject({ status: 403 });
    await expect(updateSupportTicketStatus('TICK-001', 'resuelto', 'cliente')).rejects.toMatchObject({
      status: 403,
    });
    expect(fetchSpy.mock.calls.length).toBe(callsBeforeGuard);
  });

  it('permite a rol soporte filtrar, responder, cambiar estado y cerrar ticket (BR-03)', async () => {
    seedAuthenticatedSession();
    const repliedTicket: TicketDetail = {
      ...OPEN_TICKET_DETAIL,
      respuestas: [
        ...OPEN_TICKET_DETAIL.respuestas,
        {
          id: 'REP-002',
          author_id: AGENT_USER.id,
          author_email: AGENT_USER.email,
          author_role: 'soporte',
          mensaje: 'Hemos restablecido tu sesión correctamente.',
          created_at: '2026-12-22T20:20:00Z',
        },
      ],
    };
    const closedTicket: TicketDetail = {
      ...repliedTicket,
      estado: 'cerrado',
      updated_at: '2026-12-22T20:25:00Z',
    };

    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input);
      const method = init?.method || 'GET';
      if (url.endsWith('/api/auth/me')) return jsonResponse(AGENT_USER);
      if (url.endsWith('/api/support/tickets/TICK-001') && method === 'GET') {
        return jsonResponse(OPEN_TICKET_DETAIL);
      }
      if (url.endsWith('/api/support/tickets/TICK-001') && method === 'PATCH') {
        const body = JSON.parse(String(init?.body || '{}')) as {
          respuesta?: string;
          estado?: string;
        };
        if (body.estado === 'cerrado') {
          return jsonResponse(closedTicket);
        }
        return jsonResponse(repliedTicket);
      }
      if (url.includes('/api/support/tickets')) return jsonResponse(TICKETS_LIST);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderSupport('/support');

    await screen.findByTestId('tickets-table');
    expect(screen.getByTestId('support-role-badge')).toHaveTextContent('soporte');

    // Filtrar por estado
    await user.selectOptions(screen.getByTestId('ticket-filter-status'), 'abierto');
    expect(
      fetchSpy.mock.calls.some(([url]) => String(url).includes('/api/support/tickets?estado=abierto')),
    ).toBe(true);

    // Resetear filtro
    await user.click(screen.getByTestId('ticket-filter-reset-btn'));

    // Abrir detalle
    await user.click(screen.getByTestId('ticket-view-btn-TICK-001'));
    await screen.findByTestId('ticket-reply-item-REP-001');
    expect(screen.getByTestId('ticket-status-select')).toBeInTheDocument();
    expect(screen.getByTestId('ticket-close-btn')).toBeInTheDocument();

    // Enviar respuesta
    await user.type(
      screen.getByTestId('ticket-reply-input'),
      'Hemos restablecido tu sesión correctamente.',
    );
    await user.click(screen.getByTestId('ticket-reply-submit-btn'));
    expect(await screen.findByTestId('ticket-reply-item-REP-002')).toHaveTextContent(
      'Hemos restablecido tu sesión correctamente.',
    );

    // Cerrar ticket
    await user.click(screen.getByTestId('ticket-close-btn'));
    expect(await screen.findByTestId('ticket-closed-notice')).toBeInTheDocument();
    expect(screen.queryByTestId('ticket-reply-form')).not.toBeInTheDocument();
    expect(screen.queryByTestId('ticket-close-btn')).not.toBeInTheDocument();
    expect(screen.queryByTestId('ticket-status-select')).not.toBeInTheDocument();
  });

  it('expone etiquetas ARIA y foco por teclado en controles de SupportPage (WCAG 2.1 AA)', async () => {
    seedAuthenticatedSession();
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/auth/me')) return jsonResponse(CLIENT_USER);
      if (url.includes('/api/support/tickets')) return jsonResponse(TICKETS_LIST);
      return jsonResponse({ detail: 'Not found', code: 'NOT_FOUND' }, 404);
    });

    const user = userEvent.setup();
    renderSupport('/support');

    const filterSelect = await screen.findByTestId('ticket-filter-status');
    const asuntoInput = screen.getByTestId('ticket-asunto-input');
    const categoriaSelect = screen.getByTestId('ticket-categoria-select');
    const mensajeInput = screen.getByTestId('ticket-mensaje-input');

    expect(screen.getByLabelText(/filtrar por estado/i)).toBe(filterSelect);
    expect(screen.getByLabelText(/asunto/i)).toBe(asuntoInput);
    expect(screen.getByLabelText(/categoría/i)).toBe(categoriaSelect);
    expect(screen.getByLabelText(/mensaje/i)).toBe(mensajeInput);
    expect(asuntoInput).toHaveAttribute('aria-required', 'true');
    expect(categoriaSelect).toHaveAttribute('aria-required', 'true');
    expect(mensajeInput).toHaveAttribute('aria-required', 'true');
    expect(screen.getByTestId('ticket-view-btn-TICK-001')).toHaveAttribute(
      'aria-label',
      'Ver detalle del ticket TICK-001',
    );

    filterSelect.focus();
    expect(filterSelect).toHaveFocus();
    await user.tab();
    expect(screen.getByTestId('ticket-filter-reset-btn')).toHaveFocus();
    await user.tab();
    expect(screen.getByTestId('ticket-view-btn-TICK-001')).toHaveFocus();
    await user.tab();
    expect(asuntoInput).toHaveFocus();
    await user.tab();
    expect(categoriaSelect).toHaveFocus();
    await user.tab();
    expect(mensajeInput).toHaveFocus();
    await user.tab();
    expect(screen.getByTestId('ticket-submit-btn')).toHaveFocus();
  });
});
