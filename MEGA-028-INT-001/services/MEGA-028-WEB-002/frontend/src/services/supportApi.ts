import { ApiError, requestJson } from './api';
import {
  isSupportAgent,
  type TicketCreateRequest,
  type TicketDetail,
  type TicketListResponse,
  type TicketStatus,
  type TicketUpdateRequest,
  type UserRole,
} from '../types/contracts';

/**
 * Lista tickets de soporte autorizados para el usuario autenticado (GET /api/support/tickets).
 * Un usuario con rol 'cliente' recibe solo sus tickets; 'soporte' recibe todos.
 */
export function listSupportTickets(estado?: TicketStatus | ''): Promise<TicketListResponse> {
  const path = estado
    ? `/api/support/tickets?estado=${encodeURIComponent(estado)}`
    : '/api/support/tickets';

  return requestJson<TicketListResponse>(path, {
    method: 'GET',
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo cargar el listado de tickets de soporte.',
  });
}

/**
 * Crea un nuevo ticket de soporte en estado inicial 'abierto' (POST /api/support/tickets).
 */
export function createSupportTicket(payload: TicketCreateRequest): Promise<TicketDetail> {
  return requestJson<TicketDetail>('/api/support/tickets', {
    method: 'POST',
    body: payload,
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo crear el ticket de soporte.',
  });
}

/**
 * Consulta el detalle completo e historial de respuestas de un ticket (GET /api/support/tickets/{id}).
 */
export function getSupportTicketById(id: string): Promise<TicketDetail> {
  return requestJson<TicketDetail>(`/api/support/tickets/${encodeURIComponent(id)}`, {
    method: 'GET',
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo cargar el detalle del ticket de soporte.',
  });
}

/**
 * Agrega una respuesta a un ticket no cerrado (PATCH /api/support/tickets/{id}).
 */
export function replyToSupportTicket(id: string, respuesta: string): Promise<TicketDetail> {
  const payload: TicketUpdateRequest = { respuesta };
  return requestJson<TicketDetail>(`/api/support/tickets/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: payload,
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo enviar la respuesta al ticket.',
  });
}

/**
 * Actualiza el estado de un ticket (PATCH /api/support/tickets/{id}).
 * Defensa en profundidad (BR-03): bloquea programáticamente el consumo si actorRole !== 'soporte'.
 */
export async function updateSupportTicketStatus(
  id: string,
  estado: TicketStatus,
  actorRole: UserRole,
): Promise<TicketDetail> {
  if (!isSupportAgent(actorRole)) {
    throw new ApiError({
      status: 403,
      code: 'FORBIDDEN',
      detail: 'Solo un agente de soporte puede cambiar el estado o cerrar un ticket.',
    });
  }

  const payload: TicketUpdateRequest = { estado };
  return requestJson<TicketDetail>(`/api/support/tickets/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: payload,
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo actualizar el estado del ticket.',
  });
}

/**
 * Cierra un ticket de soporte (PATCH /api/support/tickets/{id} con estado: 'cerrado').
 * Defensa en profundidad (BR-03): bloquea programáticamente el consumo si actorRole !== 'soporte'.
 */
export async function closeSupportTicket(
  id: string,
  actorRole: UserRole,
): Promise<TicketDetail> {
  if (!isSupportAgent(actorRole)) {
    throw new ApiError({
      status: 403,
      code: 'FORBIDDEN',
      detail: 'No cuenta con los permisos necesarios para cerrar tickets.',
    });
  }

  const payload: TicketUpdateRequest = { estado: 'cerrado' };
  return requestJson<TicketDetail>(`/api/support/tickets/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: payload,
    requiresAuth: true,
    fallbackErrorMessage: 'No se pudo cerrar el ticket de soporte.',
  });
}
