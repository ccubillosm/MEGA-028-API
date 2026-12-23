import { useEffect, useState, type ChangeEvent, type FormEvent } from 'react';
import { ApiError } from '../services/api';
import {
  closeSupportTicket,
  replyToSupportTicket,
  updateSupportTicketStatus,
} from '../services/supportApi';
import {
  isSupportAgent,
  TICKET_STATUS_LABELS,
  type TicketDetail as TicketDetailModel,
  type TicketStatus,
  type UserRole,
} from '../types/contracts';

interface TicketDetailProps {
  ticket: TicketDetailModel | null;
  isLoading: boolean;
  currentUserRole: UserRole;
  onTicketUpdated: (ticket: TicketDetailModel) => void;
  onSuccess: (message: string) => void;
  onError: (message: string) => void;
}

const MANAGEABLE_STATUSES: TicketStatus[] = ['abierto', 'en_progreso', 'resuelto'];

function formatDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString('es-ES', {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

export function TicketDetail({
  ticket,
  isLoading,
  currentUserRole,
  onTicketUpdated,
  onSuccess,
  onError,
}: TicketDetailProps) {
  const [replyText, setReplyText] = useState<string>('');
  const [replyError, setReplyError] = useState<string | null>(null);
  const [isSubmittingReply, setIsSubmittingReply] = useState<boolean>(false);
  const [isUpdatingStatus, setIsUpdatingStatus] = useState<boolean>(false);

  useEffect(() => {
    setReplyText('');
    setReplyError(null);
  }, [ticket?.id]);

  const canManageStatus = isSupportAgent(currentUserRole);
  const isClosed = ticket?.estado === 'cerrado';

  const handleReplySubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!ticket || isClosed) return;

    const trimmed = replyText.trim();
    if (!trimmed) {
      setReplyError('La respuesta no puede estar vacía.');
      return;
    }

    setReplyError(null);
    setIsSubmittingReply(true);
    try {
      const updated = await replyToSupportTicket(ticket.id, trimmed);
      setReplyText('');
      onTicketUpdated(updated);
      onSuccess(`Respuesta enviada al ticket ${ticket.id}.`);
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.detail
          : 'No se pudo enviar la respuesta al ticket.';
      onError(message);
    } finally {
      setIsSubmittingReply(false);
    }
  };

  const handleStatusChange = async (event: ChangeEvent<HTMLSelectElement>) => {
    if (!ticket || !canManageStatus || isClosed) return;
    const nextStatus = event.target.value as TicketStatus;
    if (nextStatus === ticket.estado) return;

    setIsUpdatingStatus(true);
    try {
      const updated = await updateSupportTicketStatus(ticket.id, nextStatus, currentUserRole);
      onTicketUpdated(updated);
      onSuccess(`Estado del ticket ${ticket.id} actualizado a ${TICKET_STATUS_LABELS[nextStatus]}.`);
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.detail
          : 'No se pudo actualizar el estado del ticket.';
      onError(message);
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  const handleCloseTicket = async () => {
    if (!ticket || !canManageStatus || isClosed) return;

    setIsUpdatingStatus(true);
    try {
      const updated = await closeSupportTicket(ticket.id, currentUserRole);
      onTicketUpdated(updated);
      onSuccess(`Ticket ${ticket.id} cerrado correctamente.`);
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.detail
          : 'No se pudo cerrar el ticket.';
      onError(message);
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  return (
    <section
      data-testid="ticket-detail-panel"
      aria-labelledby="ticket-detail-heading"
      aria-busy={isLoading}
      className="rounded-xl border border-subtle bg-surface p-5 shadow-sm"
    >
      <h2 id="ticket-detail-heading" className="text-base font-semibold text-primary">
        Detalle del Ticket
      </h2>

      {isLoading ? (
        <div className="mt-6 flex flex-col items-center justify-center gap-3 py-8 text-secondary">
          <span className="spinner h-6 w-6" aria-hidden="true" />
          <p className="text-sm">Cargando detalle e historial...</p>
        </div>
      ) : !ticket ? (
        <div
          data-testid="ticket-detail-empty"
          className="mt-4 rounded-lg border border-dashed border-subtle bg-canvas p-8 text-center"
        >
          <p className="text-sm font-medium text-primary">Sin ticket seleccionado</p>
          <p className="mt-1 text-xs text-secondary">
            Selecciona un ticket de la tabla para consultar su descripción, historial de respuestas y acciones disponibles.
          </p>
        </div>
      ) : (
        <div className="mt-4 space-y-5">
          {/* Encabezado del ticket */}
          <div className="rounded-lg border border-subtle bg-canvas p-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p className="text-xs font-semibold tabular-nums text-secondary">
                  {ticket.id} · Categoría: <span className="capitalize">{ticket.categoria}</span>
                </p>
                <h3 className="mt-1 text-base font-semibold text-primary">{ticket.asunto}</h3>
              </div>
              <span
                data-testid="ticket-detail-status"
                className={`status-badge-${ticket.estado} inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold`}
              >
                {TICKET_STATUS_LABELS[ticket.estado]}
              </span>
            </div>

            <dl className="mt-3 grid grid-cols-1 gap-2 border-t border-subtle pt-3 text-xs sm:grid-cols-2">
              <div>
                <dt className="text-secondary">Titular</dt>
                <dd className="font-medium text-primary">{ticket.owner_email}</dd>
              </div>
              <div>
                <dt className="text-secondary">Creado</dt>
                <dd className="font-medium tabular-nums text-primary">
                  {formatDateTime(ticket.created_at)}
                </dd>
              </div>
            </dl>

            <div className="mt-3 border-t border-subtle pt-3">
              <p className="text-xs font-semibold text-secondary">Descripción inicial</p>
              <p className="mt-1 whitespace-pre-wrap text-sm text-primary">{ticket.descripcion}</p>
            </div>
          </div>

          {/* Controles exclusivos de rol soporte (BR-03) */}
          {canManageStatus && !isClosed && (
            <div className="flex flex-wrap items-end justify-between gap-3 rounded-lg border border-subtle bg-canvas p-3">
              <div className="min-w-[180px] flex-1">
                <label
                  htmlFor="ticket-status-select"
                  className="mb-1 block text-xs font-semibold text-primary"
                >
                  Cambiar estado
                </label>
                <select
                  id="ticket-status-select"
                  data-testid="ticket-status-select"
                  value={ticket.estado}
                  onChange={handleStatusChange}
                  disabled={isUpdatingStatus}
                  aria-label="Cambiar estado del ticket"
                  className="w-full rounded-md border border-subtle bg-surface px-3 py-1.5 text-sm text-primary disabled:opacity-60"
                >
                  {MANAGEABLE_STATUSES.map((status) => (
                    <option key={status} value={status}>
                      {TICKET_STATUS_LABELS[status]}
                    </option>
                  ))}
                </select>
              </div>

              <button
                type="button"
                data-testid="ticket-close-btn"
                onClick={handleCloseTicket}
                disabled={isUpdatingStatus}
                className="danger-action inline-flex items-center gap-2 rounded-md border border-red-300 px-3.5 py-2 text-xs font-semibold transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60 dark:border-red-800"
              >
                {isUpdatingStatus && <span className="spinner h-3.5 w-3.5" aria-hidden="true" />}
                <span>Cerrar Ticket</span>
              </button>
            </div>
          )}

          {/* Historial de respuestas */}
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wide text-secondary">
              Historial de respuestas ({ticket.respuestas.length})
            </h3>
            {ticket.respuestas.length === 0 ? (
              <p
                data-testid="ticket-detail-history"
                className="mt-2 rounded-lg border border-dashed border-subtle p-4 text-xs text-secondary"
              >
                Aún no hay respuestas registradas en este ticket.
              </p>
            ) : (
              <ul
                data-testid="ticket-detail-history"
                aria-label="Historial de respuestas del ticket"
                className="mt-2 space-y-2.5"
              >
                {ticket.respuestas.map((reply) => (
                  <li
                    key={reply.id}
                    data-testid={`ticket-reply-item-${reply.id}`}
                    className="rounded-lg border border-subtle bg-canvas p-3"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-primary">{reply.author_email}</span>
                        <span className="inline-flex items-center rounded-full border border-subtle bg-surface px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-secondary">
                          {reply.author_role}
                        </span>
                      </div>
                      <span className="tabular-nums text-secondary">
                        {formatDateTime(reply.created_at)}
                      </span>
                    </div>
                    <p className="mt-1.5 whitespace-pre-wrap text-sm text-primary">
                      {reply.mensaje}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Aviso de ticket cerrado o formulario de respuesta */}
          {isClosed ? (
            <div
              data-testid="ticket-closed-notice"
              role="status"
              className="status-badge-cerrado rounded-lg border border-subtle px-4 py-3 text-sm font-medium"
            >
              Este ticket se encuentra cerrado y no admite nuevas respuestas ni modificaciones.
            </div>
          ) : (
            <form
              data-testid="ticket-reply-form"
              onSubmit={handleReplySubmit}
              noValidate
              className="space-y-3 border-t border-subtle pt-4"
            >
              <div>
                <label
                  htmlFor="ticket-reply-input"
                  className="mb-1.5 block text-xs font-semibold text-primary"
                >
                  Nueva respuesta
                </label>
                <textarea
                  id="ticket-reply-input"
                  data-testid="ticket-reply-input"
                  rows={3}
                  value={replyText}
                  onChange={(e) => {
                    setReplyText(e.target.value);
                    if (replyError) setReplyError(null);
                  }}
                  placeholder="Escribe tu respuesta..."
                  aria-required="true"
                  aria-invalid={Boolean(replyError)}
                  aria-describedby={replyError ? 'ticket-reply-error-msg' : undefined}
                  className={`w-full rounded-lg border bg-surface px-3 py-2 text-sm text-primary placeholder:text-secondary/70 ${
                    replyError ? 'border-red-600 dark:border-red-400' : 'border-subtle'
                  }`}
                />
                {replyError && (
                  <p
                    id="ticket-reply-error-msg"
                    data-testid="ticket-reply-error"
                    role="alert"
                    className="mt-1 text-xs font-medium text-red-700 dark:text-red-300"
                  >
                    {replyError}
                  </p>
                )}
              </div>

              <button
                type="submit"
                data-testid="ticket-reply-submit-btn"
                disabled={isSubmittingReply}
                className="inline-flex items-center gap-2 rounded-lg bg-brand px-4 py-2 text-xs font-semibold text-white transition hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isSubmittingReply && <span className="spinner h-3.5 w-3.5" aria-hidden="true" />}
                <span>{isSubmittingReply ? 'Enviando...' : 'Enviar Respuesta'}</span>
              </button>
            </form>
          )}
        </div>
      )}
    </section>
  );
}
