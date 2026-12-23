import { useState, type FormEvent } from 'react';
import { ApiError } from '../services/api';
import { createSupportTicket } from '../services/supportApi';
import {
  TICKET_CATEGORIES,
  type TicketCategory,
  type TicketDetail,
  type TicketFormErrors,
} from '../types/contracts';

interface TicketFormProps {
  onCreated: (ticket: TicketDetail) => void;
  onError: (message: string) => void;
}

export function validateTicketForm(values: {
  asunto: string;
  categoria: string;
  mensaje: string;
}): TicketFormErrors {
  const errors: TicketFormErrors = {};
  const trimmedAsunto = values.asunto.trim();
  const trimmedMensaje = values.mensaje.trim();

  if (trimmedAsunto.length === 0) {
    errors.asunto = 'El asunto es obligatorio.';
  } else if (trimmedAsunto.length > 100) {
    errors.asunto = 'El asunto no puede superar los 100 caracteres.';
  }

  const isValidCategory = TICKET_CATEGORIES.some((cat) => cat.value === values.categoria);
  if (!isValidCategory) {
    errors.categoria = 'Debes seleccionar una categoría válida.';
  }

  if (trimmedMensaje.length < 20) {
    errors.mensaje = 'El mensaje debe tener al menos 20 caracteres.';
  } else if (trimmedMensaje.length > 4000) {
    errors.mensaje = 'El mensaje no puede superar los 4000 caracteres.';
  }

  return errors;
}

export function TicketForm({ onCreated, onError }: TicketFormProps) {
  const [asunto, setAsunto] = useState<string>('');
  const [categoria, setCategoria] = useState<string>('');
  const [mensaje, setMensaje] = useState<string>('');
  const [errors, setErrors] = useState<TicketFormErrors>({});
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  const mensajeLength = mensaje.trim().length;

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const validationErrors = validateTicketForm({ asunto, categoria, mensaje });
    setErrors(validationErrors);

    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    setIsSubmitting(true);
    try {
      const created = await createSupportTicket({
        asunto: asunto.trim(),
        categoria: categoria as TicketCategory,
        descripcion: mensaje.trim(),
      });
      setAsunto('');
      setCategoria('');
      setMensaje('');
      setErrors({});
      onCreated(created);
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.detail
          : 'No se pudo crear el ticket de soporte. Inténtalo nuevamente.';
      onError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section
      aria-labelledby="ticket-form-heading"
      className="rounded-xl border border-subtle bg-surface p-5 shadow-sm"
    >
      <div className="mb-4">
        <h2 id="ticket-form-heading" className="text-base font-semibold text-primary">
          Crear Nuevo Ticket
        </h2>
        <p className="mt-1 text-xs text-secondary">
          Describe tu solicitud o incidencia y nuestro equipo de soporte te responderá a la brevedad.
        </p>
      </div>

      <form
        data-testid="ticket-form"
        onSubmit={handleSubmit}
        noValidate
        className="space-y-4"
      >
        <div>
          <label
            htmlFor="ticket-asunto"
            className="mb-1.5 block text-xs font-semibold text-primary"
          >
            Asunto <span className="text-red-600 dark:text-red-400">*</span>
          </label>
          <input
            id="ticket-asunto"
            data-testid="ticket-asunto-input"
            type="text"
            value={asunto}
            onChange={(e) => {
              setAsunto(e.target.value);
              if (errors.asunto) {
                setErrors((prev) => ({ ...prev, asunto: undefined }));
              }
            }}
            maxLength={100}
            placeholder="Ej. Error de acceso"
            aria-required="true"
            aria-invalid={Boolean(errors.asunto)}
            aria-describedby={errors.asunto ? 'ticket-asunto-error-msg' : 'ticket-asunto-help'}
            className={`w-full rounded-lg border bg-surface px-3 py-2 text-sm text-primary transition placeholder:text-secondary/70 ${
              errors.asunto ? 'border-red-600 dark:border-red-400' : 'border-subtle'
            }`}
          />
          <div className="mt-1 flex items-center justify-between gap-2">
            {errors.asunto ? (
              <p
                id="ticket-asunto-error-msg"
                data-testid="ticket-asunto-error"
                role="alert"
                className="text-xs font-medium text-red-700 dark:text-red-300"
              >
                {errors.asunto}
              </p>
            ) : (
              <p id="ticket-asunto-help" className="text-[11px] text-secondary">
                Máximo 100 caracteres.
              </p>
            )}
            <span className="text-[11px] tabular-nums text-secondary">
              {asunto.trim().length}/100
            </span>
          </div>
        </div>

        <div>
          <label
            htmlFor="ticket-categoria"
            className="mb-1.5 block text-xs font-semibold text-primary"
          >
            Categoría <span className="text-red-600 dark:text-red-400">*</span>
          </label>
          <select
            id="ticket-categoria"
            data-testid="ticket-categoria-select"
            value={categoria}
            onChange={(e) => {
              setCategoria(e.target.value);
              if (errors.categoria) {
                setErrors((prev) => ({ ...prev, categoria: undefined }));
              }
            }}
            aria-required="true"
            aria-invalid={Boolean(errors.categoria)}
            aria-describedby={errors.categoria ? 'ticket-categoria-error-msg' : undefined}
            className={`w-full rounded-lg border bg-surface px-3 py-2 text-sm text-primary transition ${
              errors.categoria ? 'border-red-600 dark:border-red-400' : 'border-subtle'
            }`}
          >
            <option value="">Selecciona una categoría</option>
            {TICKET_CATEGORIES.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
          {errors.categoria && (
            <p
              id="ticket-categoria-error-msg"
              data-testid="ticket-categoria-error"
              role="alert"
              className="mt-1 text-xs font-medium text-red-700 dark:text-red-300"
            >
              {errors.categoria}
            </p>
          )}
        </div>

        <div>
          <label
            htmlFor="ticket-mensaje"
            className="mb-1.5 block text-xs font-semibold text-primary"
          >
            Mensaje <span className="text-red-600 dark:text-red-400">*</span>
          </label>
          <textarea
            id="ticket-mensaje"
            data-testid="ticket-mensaje-input"
            rows={4}
            value={mensaje}
            onChange={(e) => {
              setMensaje(e.target.value);
              if (errors.mensaje) {
                setErrors((prev) => ({ ...prev, mensaje: undefined }));
              }
            }}
            placeholder="Describe detalladamente tu solicitud (mínimo 20 caracteres)..."
            aria-required="true"
            aria-invalid={Boolean(errors.mensaje)}
            aria-describedby={errors.mensaje ? 'ticket-mensaje-error-msg' : 'ticket-mensaje-help'}
            className={`w-full rounded-lg border bg-surface px-3 py-2 text-sm text-primary transition placeholder:text-secondary/70 ${
              errors.mensaje ? 'border-red-600 dark:border-red-400' : 'border-subtle'
            }`}
          />
          <div className="mt-1 flex items-center justify-between gap-2">
            {errors.mensaje ? (
              <p
                id="ticket-mensaje-error-msg"
                data-testid="ticket-mensaje-error"
                role="alert"
                className="text-xs font-medium text-red-700 dark:text-red-300"
              >
                {errors.mensaje}
              </p>
            ) : (
              <p id="ticket-mensaje-help" className="text-[11px] text-secondary">
                Incluye pasos o detalles útiles para agilizar la atención.
              </p>
            )}
            <span
              className={`text-[11px] tabular-nums ${
                mensajeLength >= 20 ? 'text-emerald-700 dark:text-emerald-300' : 'text-secondary'
              }`}
            >
              {mensajeLength} / 20 mín.
            </span>
          </div>
        </div>

        <button
          type="submit"
          data-testid="ticket-submit-btn"
          disabled={isSubmitting}
          className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-brand px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isSubmitting && <span className="spinner" aria-hidden="true" />}
          <span>{isSubmitting ? 'Enviando...' : 'Enviar Ticket'}</span>
        </button>
      </form>
    </section>
  );
}
