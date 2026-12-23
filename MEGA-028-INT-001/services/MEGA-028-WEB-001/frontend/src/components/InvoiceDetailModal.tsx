import { useEffect, useRef } from 'react';
import type { InvoiceDetail, InvoiceStatus } from '../types/contracts';

const STATUS_BADGE_CLASS: Record<InvoiceStatus, string> = {
  PAID: 'status-badge-paid',
  PENDING: 'status-badge-pending',
  OVERDUE: 'status-badge-overdue',
  CANCELLED: 'status-badge-cancelled',
};

const STATUS_LABEL: Record<InvoiceStatus, string> = {
  PAID: 'PAID',
  PENDING: 'PENDING',
  OVERDUE: 'OVERDUE',
  CANCELLED: 'CANCELLED',
};

interface InvoiceDetailModalProps {
  invoice: InvoiceDetail | null;
  isOpen: boolean;
  isLoading: boolean;
  isDownloading: boolean;
  onClose: () => void;
  onDownload: (invoiceId: string) => void;
}

export function InvoiceDetailModal({
  invoice,
  isOpen,
  isLoading,
  isDownloading,
  onClose,
  onDownload,
}: InvoiceDetailModalProps) {
  const closeButtonRef = useRef<HTMLButtonElement | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    closeButtonRef.current?.focus();

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) {
    return null;
  }

  return (
    <div
      className="fixed inset-0 z-40 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm"
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose();
        }
      }}
    >
      <div
        data-testid="invoice-detail-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="invoice-detail-modal-title"
        className="w-full max-w-2xl rounded-xl border border-subtle bg-surface p-6 text-primary shadow-xl"
      >
        <div className="mb-4 flex items-start justify-between gap-4 border-b border-subtle pb-4">
          <div>
            <h2
              id="invoice-detail-modal-title"
              className="text-xl font-semibold text-primary tabular-nums"
            >
              {invoice ? `Factura ${invoice.invoice_number}` : 'Detalle de factura'}
            </h2>
            {invoice && (
              <p className="mt-1 text-xs text-secondary tabular-nums">
                ID: {invoice.id} · Emitida: {invoice.issue_date} · Vence: {invoice.due_date}
              </p>
            )}
          </div>

          <button
            ref={closeButtonRef}
            type="button"
            data-testid="invoice-detail-close-btn"
            onClick={onClose}
            aria-label="Cerrar detalle de factura"
            className="rounded-md border border-subtle bg-canvas px-3 py-1.5 text-sm font-medium text-primary transition hover:opacity-80"
          >
            Cerrar
          </button>
        </div>

        {isLoading && (
          <div className="flex items-center justify-center gap-3 py-12 text-secondary" role="status">
            <span className="spinner text-brand" aria-hidden="true" />
            <span>Cargando detalle de factura...</span>
          </div>
        )}

        {!isLoading && invoice && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div className="rounded-lg border border-subtle bg-canvas p-3">
                <p className="text-xs text-secondary">Estado</p>
                <span
                  className={`mt-1 inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${STATUS_BADGE_CLASS[invoice.status]}`}
                >
                  {STATUS_LABEL[invoice.status]}
                </span>
              </div>
              <div className="rounded-lg border border-subtle bg-canvas p-3">
                <p className="text-xs text-secondary">Método de pago</p>
                <p className="mt-1 text-sm font-medium text-primary">
                  {invoice.payment_method || 'Pendiente'}
                </p>
              </div>
              <div className="rounded-lg border border-subtle bg-canvas p-3">
                <p className="text-xs text-secondary">Fecha de pago</p>
                <p className="mt-1 text-sm font-medium text-primary tabular-nums">
                  {invoice.paid_at || '—'}
                </p>
              </div>
            </div>

            <div className="overflow-x-auto rounded-lg border border-subtle">
              <table data-testid="invoice-detail-items" className="w-full text-left text-sm">
                <thead className="border-b border-subtle bg-canvas text-xs uppercase text-secondary">
                  <tr>
                    <th className="px-4 py-2.5 font-semibold">Descripción</th>
                    <th className="px-4 py-2.5 text-right font-semibold">Cant.</th>
                    <th className="px-4 py-2.5 text-right font-semibold">Precio Unit.</th>
                    <th className="px-4 py-2.5 text-right font-semibold">Subtotal</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-subtle">
                  {invoice.items.map((item, idx) => (
                    <tr key={`${item.description}-${idx}`}>
                      <td className="px-4 py-2.5 text-primary">{item.description}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums text-secondary">
                        {item.quantity}
                      </td>
                      <td className="px-4 py-2.5 text-right tabular-nums text-secondary">
                        {invoice.currency} {item.unit_price}
                      </td>
                      <td className="px-4 py-2.5 text-right font-medium tabular-nums text-primary">
                        {invoice.currency} {item.subtotal}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="flex flex-col items-end gap-1 rounded-lg border border-subtle bg-canvas p-4 text-sm tabular-nums">
              <div className="flex w-full max-w-xs justify-between text-secondary">
                <span>Neto:</span>
                <span>
                  {invoice.currency} {invoice.net_amount}
                </span>
              </div>
              <div className="flex w-full max-w-xs justify-between text-secondary">
                <span>Impuesto:</span>
                <span>
                  {invoice.currency} {invoice.tax_amount}
                </span>
              </div>
              <div className="mt-1 flex w-full max-w-xs justify-between border-t border-subtle pt-2 text-base font-semibold text-primary">
                <span>Total:</span>
                <span>
                  {invoice.currency} {invoice.total_amount}
                </span>
              </div>
            </div>

            <div className="flex flex-wrap justify-end gap-3 pt-2">
              <button
                type="button"
                data-testid="invoice-detail-download-btn"
                disabled={isDownloading}
                onClick={() => onDownload(invoice.id)}
                className="inline-flex items-center gap-2 rounded-md bg-brand px-4 py-2 text-sm font-semibold text-white transition hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isDownloading && <span className="spinner" aria-hidden="true" />}
                <span>{isDownloading ? 'Descargando...' : 'Descargar PDF'}</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

