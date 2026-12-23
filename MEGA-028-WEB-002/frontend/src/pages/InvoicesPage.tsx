import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { InvoiceDetailModal } from '../components/InvoiceDetailModal';
import { PortalHeader } from '../components/PortalHeader';
import { ToastContainer, type ToastItem } from '../components/ToastContainer';
import {
  ApiError,
  downloadInvoiceReceipt,
  getInvoiceDetail,
  getInvoices,
} from '../services/api';
import type {
  InvoiceDetail,
  InvoiceStatus,
  InvoiceSummary,
  PaginationMeta,
} from '../types/contracts';

const DEFAULT_LIMIT = 10;

const STATUS_BADGE_CLASS: Record<InvoiceStatus, string> = {
  PAID: 'status-badge-paid',
  PENDING: 'status-badge-pending',
  OVERDUE: 'status-badge-overdue',
  CANCELLED: 'status-badge-cancelled',
};

interface FilterValues {
  start_date: string;
  end_date: string;
  status: InvoiceStatus | '';
}

const EMPTY_FILTERS: FilterValues = {
  start_date: '',
  end_date: '',
  status: '',
};

const EMPTY_PAGINATION: PaginationMeta = {
  page: 1,
  limit: DEFAULT_LIMIT,
  total_items: 0,
  total_pages: 0,
};

function triggerBrowserDownload(blob: Blob, filename: string): void {
  const objectUrl = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = objectUrl;
  link.download = filename;
  link.style.display = 'none';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(objectUrl);
}

export function InvoicesPage() {
  const [draftFilters, setDraftFilters] = useState<FilterValues>(EMPTY_FILTERS);
  const [appliedFilters, setAppliedFilters] = useState<FilterValues>(EMPTY_FILTERS);
  const [dateError, setDateError] = useState<string | null>(null);

  const [invoices, setInvoices] = useState<InvoiceSummary[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta>(EMPTY_PAGINATION);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const [downloadingIds, setDownloadingIds] = useState<Set<string>>(() => new Set());
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const [isDetailOpen, setIsDetailOpen] = useState<boolean>(false);
  const [isDetailLoading, setIsDetailLoading] = useState<boolean>(false);
  const [selectedInvoice, setSelectedInvoice] = useState<InvoiceDetail | null>(null);

  const dismissToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const pushToast = useCallback((kind: 'success' | 'error', message: string) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    setToasts((prev) => [...prev, { id, kind, message }]);
  }, []);

  const fetchInvoices = useCallback(
    async (page: number, filters: FilterValues) => {
      setIsLoading(true);
      try {
        const data = await getInvoices({
          page,
          limit: DEFAULT_LIMIT,
          status: filters.status || undefined,
          start_date: filters.start_date || undefined,
          end_date: filters.end_date || undefined,
        });
        setInvoices(data.items);
        setPagination(data.pagination);
      } catch (error) {
        const message =
          error instanceof ApiError
            ? error.detail
            : 'No se pudo obtener el listado de facturas.';
        pushToast('error', message);
        setInvoices([]);
        setPagination(EMPTY_PAGINATION);
      } finally {
        setIsLoading(false);
      }
    },
    [pushToast],
  );

  useEffect(() => {
    void fetchInvoices(currentPage, appliedFilters);
  }, [currentPage, appliedFilters, fetchInvoices]);

  const handleApplyFilters = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (
      draftFilters.start_date &&
      draftFilters.end_date &&
      draftFilters.start_date > draftFilters.end_date
    ) {
      setDateError('La fecha "Desde" no puede ser posterior a la fecha "Hasta".');
      return;
    }
    setDateError(null);
    setCurrentPage(1);
    setAppliedFilters({ ...draftFilters });
  };

  const handleResetFilters = () => {
    setDateError(null);
    setDraftFilters(EMPTY_FILTERS);
    setCurrentPage(1);
    setAppliedFilters(EMPTY_FILTERS);
  };

  const handleDownloadReceipt = useCallback(
    async (invoiceId: string) => {
      setDownloadingIds((prev) => {
        const next = new Set(prev);
        next.add(invoiceId);
        return next;
      });

      try {
        const { blob, filename } = await downloadInvoiceReceipt(invoiceId);
        triggerBrowserDownload(blob, filename);
        pushToast('success', `Comprobante ${filename} descargado correctamente.`);
      } catch (error) {
        const message =
          error instanceof ApiError
            ? `Error al descargar comprobante: ${error.detail}`
            : 'La descarga del comprobante PDF falló. Inténtalo nuevamente.';
        pushToast('error', message);
      } finally {
        setDownloadingIds((prev) => {
          const next = new Set(prev);
          next.delete(invoiceId);
          return next;
        });
      }
    },
    [pushToast],
  );

  const handleOpenDetail = useCallback(
    async (invoiceId: string) => {
      setIsDetailOpen(true);
      setIsDetailLoading(true);
      setSelectedInvoice(null);
      try {
        const detail = await getInvoiceDetail(invoiceId);
        setSelectedInvoice(detail);
      } catch (error) {
        setIsDetailOpen(false);
        const message =
          error instanceof ApiError
            ? error.detail
            : 'No se pudo cargar el detalle de la factura.';
        pushToast('error', message);
      } finally {
        setIsDetailLoading(false);
      }
    },
    [pushToast],
  );

  const handleCloseDetail = useCallback(() => {
    setIsDetailOpen(false);
  }, []);

  const canGoPrev = pagination.page > 1;
  const canGoNext = pagination.total_pages > 0 && pagination.page < pagination.total_pages;

  return (
    <div className="min-h-screen bg-canvas text-primary">
      <PortalHeader />

      <main
        data-testid="invoices-page"
        className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6"
      >
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold text-primary">Mis Facturas</h1>
          <p className="text-sm text-secondary">
            Consulta tu historial de facturación, filtra por fecha o estado y descarga tus
            comprobantes PDF.
          </p>
        </div>

        <section
          aria-label="Filtros de facturas"
          className="rounded-xl border border-subtle bg-surface p-4 shadow-sm sm:p-5"
        >
          <form onSubmit={handleApplyFilters} className="space-y-4">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div>
                <label
                  htmlFor="filter-start-date"
                  className="mb-1.5 block text-xs font-medium text-primary"
                >
                  Fecha desde
                </label>
                <input
                  id="filter-start-date"
                  data-testid="filter-start-date"
                  type="date"
                  value={draftFilters.start_date}
                  onChange={(e) => {
                    setDraftFilters((prev) => ({ ...prev, start_date: e.target.value }));
                    if (dateError) setDateError(null);
                  }}
                  aria-invalid={dateError ? 'true' : 'false'}
                  aria-describedby={dateError ? 'filter-date-error' : undefined}
                  className="w-full rounded-lg border border-subtle bg-surface px-3 py-2 text-sm text-primary"
                />
              </div>

              <div>
                <label
                  htmlFor="filter-end-date"
                  className="mb-1.5 block text-xs font-medium text-primary"
                >
                  Fecha hasta
                </label>
                <input
                  id="filter-end-date"
                  data-testid="filter-end-date"
                  type="date"
                  value={draftFilters.end_date}
                  onChange={(e) => {
                    setDraftFilters((prev) => ({ ...prev, end_date: e.target.value }));
                    if (dateError) setDateError(null);
                  }}
                  aria-invalid={dateError ? 'true' : 'false'}
                  aria-describedby={dateError ? 'filter-date-error' : undefined}
                  className="w-full rounded-lg border border-subtle bg-surface px-3 py-2 text-sm text-primary"
                />
              </div>

              <div>
                <label
                  htmlFor="filter-status-select"
                  className="mb-1.5 block text-xs font-medium text-primary"
                >
                  Estado
                </label>
                <select
                  id="filter-status-select"
                  data-testid="filter-status-select"
                  value={draftFilters.status}
                  onChange={(e) =>
                    setDraftFilters((prev) => ({
                      ...prev,
                      status: e.target.value as InvoiceStatus | '',
                    }))
                  }
                  className="w-full rounded-lg border border-subtle bg-surface px-3 py-2 text-sm text-primary"
                >
                  <option value="">Todos</option>
                  <option value="PAID">Pagada (PAID)</option>
                  <option value="PENDING">Pendiente (PENDING)</option>
                  <option value="OVERDUE">Vencida (OVERDUE)</option>
                  <option value="CANCELLED">Anulada (CANCELLED)</option>
                </select>
              </div>

              <div className="flex items-end gap-2">
                <button
                  type="submit"
                  data-testid="filter-apply-btn"
                  className="flex-1 rounded-lg bg-brand px-4 py-2 text-sm font-semibold text-white transition hover:bg-brand-hover"
                >
                  Aplicar filtros
                </button>
                <button
                  type="button"
                  data-testid="filter-reset-btn"
                  onClick={handleResetFilters}
                  className="rounded-lg border border-subtle bg-canvas px-4 py-2 text-sm font-medium text-primary transition hover:opacity-80"
                >
                  Limpiar
                </button>
              </div>
            </div>

            {dateError && (
              <p
                id="filter-date-error"
                data-testid="filter-date-error"
                role="alert"
                className="status-badge-overdue rounded-md border border-red-300 px-3 py-2 text-sm font-medium dark:border-red-800"
              >
                {dateError}
              </p>
            )}
          </form>
        </section>

        <section
          aria-label="Listado de facturas"
          className="overflow-hidden rounded-xl border border-subtle bg-surface shadow-sm"
        >
          {isLoading ? (
            <div
              data-testid="invoices-loading-state"
              aria-busy="true"
              role="status"
              className="space-y-3 p-6"
            >
              <span className="sr-only">Cargando facturas...</span>
              {[1, 2, 3, 4].map((row) => (
                <div
                  key={row}
                  className="h-12 animate-pulse rounded-md bg-canvas"
                />
              ))}
            </div>
          ) : invoices.length === 0 ? (
            <div
              data-testid="invoices-empty-state"
              className="px-6 py-12 text-center"
            >
              <p className="text-base font-medium text-primary">
                No se encontraron facturas
              </p>
              <p className="mt-1 text-sm text-secondary">
                Prueba ajustando el rango de fechas o el filtro de estado.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table data-testid="invoices-table" className="w-full text-left text-sm">
                <thead className="border-b border-subtle bg-canvas text-xs uppercase text-secondary">
                  <tr>
                    <th className="px-4 py-3 font-semibold">N° Factura</th>
                    <th className="px-4 py-3 font-semibold">Emisión</th>
                    <th className="px-4 py-3 font-semibold">Vencimiento</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 text-right font-semibold">Total</th>
                    <th className="px-4 py-3 text-right font-semibold">Acciones</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-subtle">
                  {invoices.map((invoice) => {
                    const isDownloading = downloadingIds.has(invoice.id);
                    return (
                      <tr
                        key={invoice.id}
                        data-testid={`invoice-row-${invoice.id}`}
                        className="transition hover:bg-canvas/60"
                      >
                        <td className="px-4 py-3 font-medium text-primary tabular-nums">
                          {invoice.invoice_number}
                        </td>
                        <td className="px-4 py-3 text-secondary tabular-nums">
                          {invoice.issue_date}
                        </td>
                        <td className="px-4 py-3 text-secondary tabular-nums">
                          {invoice.due_date}
                        </td>
                        <td className="px-4 py-3">
                          <span
                            data-testid={`invoice-status-${invoice.id}`}
                            className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${STATUS_BADGE_CLASS[invoice.status]}`}
                          >
                            {invoice.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-right font-semibold text-primary tabular-nums">
                          {invoice.currency} {invoice.total_amount}
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex flex-wrap justify-end gap-2">
                            <button
                              type="button"
                              data-testid={`invoice-detail-btn-${invoice.id}`}
                              onClick={() => void handleOpenDetail(invoice.id)}
                              className="rounded-md border border-subtle bg-canvas px-3 py-1.5 text-xs font-medium text-primary transition hover:opacity-80"
                            >
                              Ver detalle
                            </button>
                            <button
                              type="button"
                              data-testid={`invoice-download-btn-${invoice.id}`}
                              disabled={isDownloading}
                              aria-busy={isDownloading}
                              onClick={() => void handleDownloadReceipt(invoice.id)}
                              className="inline-flex items-center gap-1.5 rounded-md bg-brand px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60"
                            >
                              {isDownloading && (
                                <span
                                  data-testid={`invoice-download-spinner-${invoice.id}`}
                                  className="spinner"
                                  aria-hidden="true"
                                />
                              )}
                              <span>{isDownloading ? 'Descargando...' : 'Descargar PDF'}</span>
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-subtle bg-canvas px-4 py-3 sm:px-6">
            <p
              data-testid="pagination-info"
              className="text-xs text-secondary tabular-nums"
            >
              Página {pagination.total_pages === 0 ? 0 : pagination.page} de{' '}
              {pagination.total_pages} · {pagination.total_items} registros
            </p>
            <div className="flex items-center gap-2">
              <button
                type="button"
                data-testid="pagination-prev-btn"
                disabled={!canGoPrev || isLoading}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="rounded-md border border-subtle bg-surface px-3 py-1.5 text-xs font-medium text-primary transition hover:bg-canvas disabled:cursor-not-allowed disabled:opacity-50"
              >
                Anterior
              </button>
              <button
                type="button"
                data-testid="pagination-next-btn"
                disabled={!canGoNext || isLoading}
                onClick={() => setCurrentPage((p) => p + 1)}
                className="rounded-md border border-subtle bg-surface px-3 py-1.5 text-xs font-medium text-primary transition hover:bg-canvas disabled:cursor-not-allowed disabled:opacity-50"
              >
                Siguiente
              </button>
            </div>
          </div>
        </section>
      </main>

      <InvoiceDetailModal
        invoice={selectedInvoice}
        isOpen={isDetailOpen}
        isLoading={isDetailLoading}
        isDownloading={selectedInvoice ? downloadingIds.has(selectedInvoice.id) : false}
        onClose={handleCloseDetail}
        onDownload={(id) => void handleDownloadReceipt(id)}
      />

      <ToastContainer toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
