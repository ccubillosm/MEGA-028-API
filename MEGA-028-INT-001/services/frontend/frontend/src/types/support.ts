import type { UserRole } from './contracts';

// === Derivados de support_openapi.json ===
export type TicketStatus = 'abierto' | 'en_progreso' | 'resuelto' | 'cerrado';

export const TICKET_CATEGORIES = [
  { value: 'tecnico', label: 'Técnico' },
  { value: 'acceso', label: 'Acceso' },
  { value: 'facturacion', label: 'Facturación' },
  { value: 'general', label: 'General' },
] as const;

export type TicketCategory = (typeof TICKET_CATEGORIES)[number]['value'];

export const TICKET_STATUS_LABELS: Record<TicketStatus, string> = {
  abierto: 'Abierto',
  en_progreso: 'En progreso',
  resuelto: 'Resuelto',
  cerrado: 'Cerrado',
};

export interface TicketCreateRequest {
  asunto: string;
  descripcion: string;
  categoria?: TicketCategory;
}

export interface TicketUpdateRequest {
  respuesta?: string | null;
  estado?: TicketStatus;
}

export interface TicketReply {
  id: string;
  author_id: string;
  author_email: string;
  author_role: UserRole;
  mensaje: string;
  created_at: string; // ISO 8601 date-time
}

export interface TicketSummary {
  id: string;
  asunto: string;
  categoria: string;
  estado: TicketStatus;
  owner_id: string;
  owner_email: string;
  created_at: string; // ISO 8601 date-time
  updated_at: string; // ISO 8601 date-time
}

export interface TicketDetail extends TicketSummary {
  descripcion: string;
  respuestas: TicketReply[];
}

export interface TicketListResponse {
  items: TicketSummary[];
  total: number;
}

export interface TicketFormErrors {
  asunto?: string;
  categoria?: string;
  mensaje?: string;
}

/**
 * Helper RBAC alineado con auth_openapi.json y support_openapi.json (BR-03).
 * Solo los usuarios con rol 'soporte' pueden cambiar estado operativo o cerrar tickets.
 */
export function isSupportAgent(role?: UserRole): boolean {
  return role === 'soporte';
}
