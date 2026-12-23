// === Derivados de auth_openapi.json ===
export type UserRole = 'cliente' | 'soporte';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: 'bearer';
  expires_in: number;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface ValidationErrorItem {
  loc: Array<string | number>;
  msg: string;
  type: string;
}

export interface HTTPValidationError {
  detail: ValidationErrorItem[];
}

// === Derivados de invoices_openapi.json ===
export type InvoiceStatus = 'PAID' | 'PENDING' | 'OVERDUE' | 'CANCELLED';

export interface InvoiceLineItem {
  description: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface InvoiceSummary {
  id: string;
  invoice_number: string;
  owner_id: string;
  issue_date: string; // YYYY-MM-DD
  due_date: string; // YYYY-MM-DD
  status: InvoiceStatus;
  currency: string;
  total_amount: string;
}

export interface InvoiceDetail extends InvoiceSummary {
  tax_amount: string;
  net_amount: string;
  payment_method: string | null;
  paid_at: string | null;
  items: InvoiceLineItem[];
}

export interface PaginationMeta {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedInvoiceResponse {
  items: InvoiceSummary[];
  pagination: PaginationMeta;
}

export interface InvoiceListQuery {
  page?: number;
  limit?: number;
  status?: InvoiceStatus | '';
  start_date?: string;
  end_date?: string;
}

// Error unificado compatible con auth_openapi.json e invoices_openapi.json
export interface ErrorResponse {
  detail: string;
  code: string;
  status_code?: number;
}

export interface ReceiptDownloadResult {
  blob: Blob;
  filename: string;
}

// === Derivados de support_openapi.json ===
export * from './support';

