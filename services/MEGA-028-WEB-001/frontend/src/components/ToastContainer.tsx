export type ToastKind = 'success' | 'error';

export interface ToastItem {
  id: string;
  kind: ToastKind;
  message: string;
}

interface ToastContainerProps {
  toasts: ToastItem[];
  onDismiss: (id: string) => void;
}

export function ToastContainer({ toasts, onDismiss }: ToastContainerProps) {
  return (
    <div
      data-testid="toast-container"
      aria-live="polite"
      aria-relevant="additions text"
      className="pointer-events-none fixed bottom-4 right-4 z-50 flex w-full max-w-sm flex-col gap-2 px-4 sm:px-0"
    >
      {toasts.map((toast) => {
        const isError = toast.kind === 'error';
        return (
          <div
            key={toast.id}
            data-testid={isError ? 'toast-error' : 'toast-success'}
            role={isError ? 'alert' : 'status'}
            className={`pointer-events-auto flex items-start justify-between gap-3 rounded-lg border px-4 py-3 text-sm shadow-lg ${
              isError
                ? 'status-badge-overdue border-red-300 dark:border-red-800'
                : 'status-badge-paid border-emerald-300 dark:border-emerald-800'
            }`}
          >
            <p className="font-medium leading-snug">{toast.message}</p>
            <button
              type="button"
              onClick={() => onDismiss(toast.id)}
              aria-label="Cerrar notificación"
              className="rounded px-1.5 py-0.5 text-xs font-semibold opacity-80 transition hover:opacity-100"
            >
              ×
            </button>
          </div>
        );
      })}
    </div>
  );
}

