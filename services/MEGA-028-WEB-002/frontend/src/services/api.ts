import type {
  ErrorResponse,
  HTTPValidationError,
  InvoiceDetail,
  InvoiceListQuery,
  LoginRequest,
  PaginatedInvoiceResponse,
  ReceiptDownloadResult,
  RefreshTokenRequest,
  TokenResponse,
  UserResponse,
} from '../types/contracts';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');

export interface AuthHandlers {
  getAccessToken: () => string | null;
  getRefreshToken: () => string | null;
  onTokensRefreshed: (tokens: TokenResponse) => void;
  onUnauthorized: () => void;
}

let authHandlers: AuthHandlers = {
  getAccessToken: () => null,
  getRefreshToken: () => null,
  onTokensRefreshed: () => undefined,
  onUnauthorized: () => undefined,
};

let refreshInFlight: Promise<TokenResponse | null> | null = null;

export function configureAuthHandlers(handlers: AuthHandlers): void {
  authHandlers = handlers;
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly detail: string;
  readonly raw?: unknown;

  constructor(params: { status: number; code: string; detail: string; raw?: unknown }) {
    super(params.detail);
    this.name = 'ApiError';
    this.status = params.status;
    this.code = params.code;
    this.detail = params.detail;
    this.raw = params.raw;
  }
}

function buildUrl(path: string): string {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  return `${API_BASE_URL}${normalizedPath}`;
}

function isErrorResponse(value: unknown): value is ErrorResponse {
  return (
    typeof value === 'object' &&
    value !== null &&
    'detail' in value &&
    typeof (value as { detail: unknown }).detail === 'string'
  );
}

function isValidationError(value: unknown): value is HTTPValidationError {
  return (
    typeof value === 'object' &&
    value !== null &&
    'detail' in value &&
    Array.isArray((value as { detail: unknown }).detail)
  );
}

async function parseErrorResponse(response: Response, fallbackMessage: string): Promise<ApiError> {
  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    payload = undefined;
  }

  if (isErrorResponse(payload)) {
    return new ApiError({
      status: response.status,
      code: payload.code || `HTTP_${response.status}`,
      detail: payload.detail || fallbackMessage,
      raw: payload,
    });
  }

  if (isValidationError(payload) && payload.detail.length > 0) {
    const firstMsg = payload.detail.map((item) => item.msg).join('. ');
    return new ApiError({
      status: response.status,
      code: 'VALIDATION_ERROR',
      detail: firstMsg || fallbackMessage,
      raw: payload,
    });
  }

  return new ApiError({
    status: response.status,
    code: `HTTP_${response.status}`,
    detail: fallbackMessage,
    raw: payload,
  });
}

function parseContentDispositionFilename(header: string | null, fallback: string): string {
  if (!header) {
    return fallback;
  }
  const utf8Match = header.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match?.[1]) {
    try {
      return decodeURIComponent(utf8Match[1].trim().replace(/^["']|["']$/g, ''));
    } catch {
      return utf8Match[1].trim().replace(/^["']|["']$/g, '');
    }
  }
  const standardMatch = header.match(/filename="?([^";]+)"?/i);
  if (standardMatch?.[1]) {
    return standardMatch[1].trim();
  }
  return fallback;
}

async function attemptTokenRefresh(): Promise<TokenResponse | null> {
  const refreshToken = authHandlers.getRefreshToken();
  if (!refreshToken) {
    return null;
  }

  if (!refreshInFlight) {
    refreshInFlight = postRefreshToken({ refresh_token: refreshToken })
      .then((tokens) => {
        authHandlers.onTokensRefreshed(tokens);
        return tokens;
      })
      .catch(() => null)
      .finally(() => {
        refreshInFlight = null;
      });
  }

  return refreshInFlight;
}

export interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  body?: unknown;
  headers?: Record<string, string>;
  requiresAuth?: boolean;
  retryOnUnauthorized?: boolean;
  fallbackErrorMessage?: string;
}

async function executeFetch(path: string, options: RequestOptions): Promise<Response> {
  const {
    method = 'GET',
    body,
    headers = {},
    requiresAuth = false,
    retryOnUnauthorized = true,
  } = options;

  const requestHeaders = new Headers(headers);
  if (body !== undefined && !requestHeaders.has('Content-Type')) {
    requestHeaders.set('Content-Type', 'application/json');
  }

  if (requiresAuth) {
    const token = authHandlers.getAccessToken();
    if (token) {
      requestHeaders.set('Authorization', `Bearer ${token}`);
    }
  }

  let response: Response;
  try {
    response = await fetch(buildUrl(path), {
      method,
      headers: requestHeaders,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (networkError) {
    throw new ApiError({
      status: 0,
      code: 'NETWORK_ERROR',
      detail: 'No se pudo conectar con el servidor. Verifica tu conexión e inténtalo nuevamente.',
      raw: networkError,
    });
  }

  if (response.status === 401 && requiresAuth && retryOnUnauthorized) {
    const refreshed = await attemptTokenRefresh();
    if (refreshed) {
      const retryHeaders = new Headers(headers);
      if (body !== undefined && !retryHeaders.has('Content-Type')) {
        retryHeaders.set('Content-Type', 'application/json');
      }
      retryHeaders.set('Authorization', `Bearer ${refreshed.access_token}`);
      try {
        return await fetch(buildUrl(path), {
          method,
          headers: retryHeaders,
          body: body !== undefined ? JSON.stringify(body) : undefined,
        });
      } catch (networkError) {
        throw new ApiError({
          status: 0,
          code: 'NETWORK_ERROR',
          detail: 'No se pudo conectar con el servidor. Verifica tu conexión e inténtalo nuevamente.',
          raw: networkError,
        });
      }
    }
    authHandlers.onUnauthorized();
  }

  return response;
}

export async function requestJson<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const response = await executeFetch(path, options);
  if (!response.ok) {
    throw await parseErrorResponse(
      response,
      options.fallbackErrorMessage || 'Ocurrió un error al comunicarse con el servidor.',
    );
  }
  return (await response.json()) as T;
}

// === Auth Endpoints (auth_openapi.json) ===
export function postLogin(credentials: LoginRequest): Promise<TokenResponse> {
  return requestJson<TokenResponse>('/api/auth/login', {
    method: 'POST',
    body: credentials,
    requiresAuth: false,
    retryOnUnauthorized: false,
    fallbackErrorMessage: 'Credenciales inválidas. Verifica tu correo y contraseña.',
  });
}

export function postRefreshToken(payload: RefreshTokenRequest): Promise<TokenResponse> {
  return requestJson<TokenResponse>('/api/auth/refresh', {
    method: 'POST',
    body: payload,
    requiresAuth: false,
    retryOnUnauthorized: false,
    fallbackErrorMessage: 'La sesión ha expirado. Inicia sesión nuevamente.',
  });
}

export function getCurrentUser(): Promise<UserResponse> {
  return requestJson<UserResponse>('/api/auth/me', {
    method: 'GET',
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo obtener el perfil del usuario autenticado.',
  });
}

// === Invoices Endpoints (invoices_openapi.json) ===
export function getInvoices(query: InvoiceListQuery = {}): Promise<PaginatedInvoiceResponse> {
  const params = new URLSearchParams();
  if (query.page !== undefined) {
    params.set('page', String(query.page));
  }
  if (query.limit !== undefined) {
    params.set('limit', String(query.limit));
  }
  if (query.status) {
    params.set('status', query.status);
  }
  if (query.start_date) {
    params.set('start_date', query.start_date);
  }
  if (query.end_date) {
    params.set('end_date', query.end_date);
  }

  const queryString = params.toString();
  const path = queryString ? `/api/invoices?${queryString}` : '/api/invoices';

  return requestJson<PaginatedInvoiceResponse>(path, {
    method: 'GET',
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo cargar el listado de facturas.',
  });
}

export function getInvoiceDetail(id: string): Promise<InvoiceDetail> {
  return requestJson<InvoiceDetail>(`/api/invoices/${encodeURIComponent(id)}`, {
    method: 'GET',
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo cargar el detalle de la factura.',
  });
}

export async function downloadInvoiceReceipt(id: string): Promise<ReceiptDownloadResult> {
  const response = await executeFetch(`/api/invoices/${encodeURIComponent(id)}/receipt`, {
    method: 'GET',
    headers: { Accept: 'application/pdf' },
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo descargar el comprobante PDF.',
  });

  if (!response.ok) {
    throw await parseErrorResponse(
      response,
      response.status >= 500
        ? 'Error interno del servidor al generar el comprobante PDF. Inténtalo nuevamente.'
        : 'No se pudo descargar el comprobante PDF.',
    );
  }

  const blob = await response.blob();
  const fallbackFilename = `factura_${id}.pdf`;
  const filename = parseContentDispositionFilename(
    response.headers.get('Content-Disposition'),
    fallbackFilename,
  );

  return { blob, filename };
}

