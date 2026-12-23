import { useCallback, useEffect, useState } from 'react';
import { PortalHeader } from '../components/PortalHeader';
import { TicketDetail } from '../components/TicketDetail';
import { TicketForm } from '../components/TicketForm';
import { ToastContainer, type ToastItem, type ToastKind } from '../components/ToastContainer';
import { useAuth } from '../context/AuthContext';
import { ApiError } from '../services/api';
import { getSupportTicketById, listSupportTickets } from '../services/supportApi';
import {
  TICKET_STATUS_LABELS,
  type TicketDetail as TicketDetailModel,
  type TicketStatus,
  type TicketSummary,
} from '../types/contracts';

const FILTER_OPTIONS: TicketStatus[] = ['abierto', 'en_progreso', 'resuelto', 'cerrado'];

function formatShortDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleDateString('es-ES', {
    year: 'numeric',
    month: 'short',
    day: '2-digit',
  });
}

function toSummary(detail: TicketDetailModel): TicketSummary {
  return {
    id: detail.id,
    asunto: detail.asunto,
    categoria: detail.categoria,
    estado: detail.estado,
    owner_id: detail.owner_id,
    owner_email: detail.owner_email,
    created_at: detail.created_at,
    updated_at: detail.updated_at,
  };
}

export function SupportPage() {
  const { user } = useAuth();
  const [tickets, setTickets] = useState<TicketSummary[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [filterStatus, setFilterStatus] = useState<TicketStatus | ''>('');
  const [isLoadingList, setIsLoadingList] = useState<boolean>(true);
  const [selectedTicketId, setSelectedTicketId] = useState<string | null>(null);
  const [selectedTicket, setSelectedTicket] = useState<TicketDetailModel | null>(null);
  const [isLoadingDetail, setIsLoadingDetail] = useState<boolean>(false);
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const pushToast = useCallback((kind: ToastKind, message: string) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    setToasts((prev) => [...prev, { id, kind, message }]);
  }, []);

  const dismissToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const loadTickets = useCallback(
    async (estado: TicketStatus | '') => {
      setIsLoadingList(true);
      try {
        const response = await listSupportTickets(estado);
        setTickets(response.items);
        setTotal(response.total);
      } catch (error) {
        const message =
          error instanceof ApiError
            ? error.detail
            : 'No se pudo cargar el listado de tickets de soporte.';
        pushToast('error', message);
      } finally {
        setIsLoadingList(false);
      }
    },
    [pushToast],
  );

  useEffect(() => {
    void loadTickets(filterStatus);
  }, [filterStatus, loadTickets]);

  const handleSelectTicket = useCallback(
    async (id: string) => {
      setSelectedTicketId(id);
      setIsLoadingDetail(true);
      try {
        const detail = await getSupportTicketById(id);
        setSelectedTicket(detail);
      } catch (error) {
        const message =
          error instanceof ApiError
            ? error.detail
            : 'No se pudo cargar el detalle del ticket.';
        pushToast('error', message);
      } finally {
        setIsLoadingDetail(false);
      }
    },
    [pushToast],
  );

  const handleTicketCreated = useCallback(
    (created: TicketDetailModel) => {
      const summary = toSummary(created);
      if (filterStatus === '' || filterStatus === created.estado) {
        setTickets((prev) => [summary, ...prev.filter((item) => item.id !== created.id)]);
        setTotal((prev) => prev + 1);
      } else {
        setFilterStatus('');
      }
      setSelectedTicketId(created.id);
      setSelectedTicket(created);
      pushToast('success', `Ticket ${created.id} creado exitosamente.`);
    },
    [filterStatus, pushToast],
  );

  const handleTicketUpdated = useCallback(
    (updated: TicketDetailModel) => {
      const summary = toSummary(updated);
      setSelectedTicket(updated);
      setTickets((prev) => {
        if (filterStatus !== '' && updated.estado !== filterStatus) {
          setTotal((t) => Math.max(0, t - 1));
          return prev.filter((item) => item.id !== updated.id);
        }
        const exists = prev.some((item) => item.id === updated.id);
        if (!exists) {
          return [summary, ...prev];
        }
        return prev.map((item) => (item.id === updated.id ? summary : item));
      });
    },
    [filterStatus],
  );

  const handleResetFilter = () => {
    setFilterStatus('');
  };

  return (
    <div data-testid="support-page" className="min-h-screen bg-canvas text-primary">
      <PortalHeader />

      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-primary">Panel de Soporte</h1>
            <p className="mt-1 text-sm text-secondary">
              Gestiona tus solicitudes, consulta el historial de respuestas y da seguimiento a cada ticket.
            </p>
          </div>
          {user && (
            <span
              data-testid="support-role-badge"
              className="inline-flex items-center gap-1.5 rounded-full border border-subtle bg-surface px-3 py-1 text-xs font-semibold uppercase tracking-wide text-primary"
            >
              <span>Rol activo:</span>
              <span>{user.role}</span>
            </span>
          )}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Columna izquierda: Filtro y Tabla de Tickets */}
          <div className="space-y-4 lg:col-span-7">
            <section
              aria-labelledby="tickets-list-heading"
              className="rounded-xl border border-subtle bg-surface p-5 shadow-sm"
            >
              <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
                <div>
                  <h2 id="tickets-list-heading" className="text-base font-semibold text-primary">
                    Tickets ({total})
                  </h2>
                  <p className="text-xs text-secondary">
                    Filtra por estado para encontrar tus solicitudes más rápido.
                  </p>
                </div>

                <div className="flex flex-wrap items-end gap-2">
                  <div>
                    <label
                      htmlFor="ticket-filter-status"
                      className="mb-1 block text-xs font-semibold text-primary"
                    >
                      Filtrar por estado
                    </label>
                    <select
                      id="ticket-filter-status"
                      data-testid="ticket-filter-status"
                      value={filterStatus}
                      onChange={(e) => setFilterStatus(e.target.value as TicketStatus | '')}
                      className="rounded-md border border-subtle bg-surface px-3 py-1.5 text-sm text-primary"
                    >
                      <option value="">Todos los estados</option>
                      {FILTER_OPTIONS.map((status) => (
                        <option key={status} value={status}>
                          {TICKET_STATUS_LABELS[status]}
                        </option>
                      ))}
                    </select>
                  </div>

                  <button
                    type="button"
                    data-testid="ticket-filter-reset-btn"
                    onClick={handleResetFilter}
                    className="rounded-md border border-subtle bg-surface px-3 py-1.5 text-xs font-semibold text-primary transition hover:bg-canvas"
                  >
                    Limpiar filtro
                  </button>
                </div>
              </div>

              {isLoadingList ? (
                <div
                  data-testid="tickets-loading-state"
                  aria-busy="true"
                  aria-label="Cargando tickets"
                  className="space-y-3 py-4"
                >
                  {[0, 1, 2].map((idx) => (
                    <div
                      key={idx}
                      className="h-12 animate-pulse rounded-lg border border-subtle bg-canvas"
                    />
                  ))}
                </div>
              ) : tickets.length === 0 ? (
                <div
                  data-testid="tickets-empty-state"
                  className="rounded-lg border border-dashed border-subtle bg-canvas p-8 text-center"
                >
                  <p className="text-sm font-medium text-primary">
                    No se encontraron tickets para el filtro actual
                  </p>
                  <p className="mt-1 text-xs text-secondary">
                    Crea un nuevo ticket en el formulario o limpia el filtro para ver todos tus registros.
                  </p>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table data-testid="tickets-table" className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-subtle text-xs uppercase tracking-wide text-secondary">
                        <th scope="col" className="py-2.5 pr-3 font-semibold">
                          ID
                        </th>
                        <th scope="col" className="py-2.5 pr-3 font-semibold">
                          Asunto
                        </th>
                        <th scope="col" className="py-2.5 pr-3 font-semibold">
                          Estado
                        </th>
                        <th scope="col" className="py-2.5 pr-3 font-semibold">
                          Fecha
                        </th>
                        <th scope="col" className="py-2.5 text-right font-semibold">
                          Acción
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-subtle">
                      {tickets.map((ticket) => {
                        const isSelected = selectedTicketId === ticket.id;
                        return (
                          <tr
                            key={ticket.id}
                            data-testid={`ticket-row-${ticket.id}`}
                            className={`transition ${isSelected ? 'bg-canvas' : 'hover:bg-canvas/60'}`}
                          >
                            <td className="py-3 pr-3 text-xs font-semibold tabular-nums text-primary">
                              {ticket.id}
                            </td>
                            <td className="py-3 pr-3">
                              <p className="font-medium text-primary">{ticket.asunto}</p>
                              <p className="text-xs capitalize text-secondary">{ticket.categoria}</p>
                            </td>
                            <td className="py-3 pr-3">
                              <span
                                data-testid={`ticket-status-${ticket.id}`}
                                className={`status-badge-${ticket.estado} inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold`}
                              >
                                {TICKET_STATUS_LABELS[ticket.estado]}
                              </span>
                            </td>
                            <td className="py-3 pr-3 text-xs tabular-nums text-secondary">
                              {formatShortDate(ticket.created_at)}
                            </td>
                            <td className="py-3 text-right">
                              <button
                                type="button"
                                data-testid={`ticket-view-btn-${ticket.id}`}
                                onClick={() => void handleSelectTicket(ticket.id)}
                                aria-label={`Ver detalle del ticket ${ticket.id}`}
                                className="rounded-md border border-subtle bg-surface px-2.5 py-1.5 text-xs font-semibold text-primary transition hover:bg-canvas"
                              >
                                Ver detalle
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            {/* Panel de detalle debajo de la tabla en desktop para un flujo natural de lectura */}
            <TicketDetail
              ticket={selectedTicket}
              isLoading={isLoadingDetail}
              currentUserRole={user?.role ?? 'cliente'}
              onTicketUpdated={handleTicketUpdated}
              onSuccess={(message) => pushToast('success', message)}
              onError={(message) => pushToast('error', message)}
            />
          </div>

          {/* Columna derecha: Formulario de creación */}
          <div className="lg:col-span-5">
            <TicketForm
              onCreated={handleTicketCreated}
              onError={(message) => pushToast('error', message)}
            />
          </div>
        </div>
      </main>

      <ToastContainer toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
