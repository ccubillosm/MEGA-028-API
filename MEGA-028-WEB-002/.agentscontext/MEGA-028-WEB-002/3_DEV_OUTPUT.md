# MEGA-028-WEB-002 — Entrega de Desarrollo (`3_DEV_OUTPUT.md`)

**Iniciativa:** MEGA-028-WEB-002 - Frontend Módulo Panel de Soporte
**Proyecto:** `MEGA-028-WEB`
**Perfil Técnico:** `org1_frontend_react_vite` (React + TypeScript + Vite + Tailwind CSS)

## Archivos Creados
- `frontend/src/types/support.ts` — Tipos estrictos derivados de `support_openapi.json`, constantes `TICKET_CATEGORIES` / `TICKET_STATUS_LABELS` y helper RBAC `isSupportAgent(role)`.
- `frontend/src/services/supportApi.ts` — Cliente HTTP tipado reutilizando `requestJson` y `ApiError` de `api.ts` con guarda RBAC programática (`ApiError(403)`) para `updateSupportTicketStatus` y `closeSupportTicket`.
- `frontend/src/components/TicketForm.tsx` — Formulario de creación accesible con validación BR-02 (`validateTicketForm`), contador de caracteres y `data-testid` obligatorios.
- `frontend/src/components/TicketDetail.tsx` — Detalle de ticket con historial cronológico, respuesta inline, aviso de cerrado (`ticket-closed-notice`) y controles exclusivos para rol `soporte` (`ticket-status-select`, `ticket-close-btn`).
- `frontend/src/pages/SupportPage.tsx` — Página protegida `/support` con filtro por estado, tabla de tickets, estados loading/empty, `TicketForm`, `TicketDetail` y `ToastContainer`.
- `frontend/src/__tests__/support.test.tsx` — Suite de 5 pruebas automatizadas cubriendo Happy Path, Edge Case 1, Edge Case 2 (RBAC cliente), flujo agente `soporte`, filtrado/respuestas/cierre y accesibilidad WCAG 2.1 AA.

## Archivos Modificados (mínimos y retrocompatibles)
- `frontend/src/types/contracts.ts` — Añadido `export * from './support';`.
- `frontend/src/services/api.ts` — Exportados `RequestOptions` y `requestJson<T>` sin cambiar firma ni comportamiento.
- `frontend/src/index.css` — Añadidos tokens CSS Light/Dark para `TicketStatus` y `.danger-action`.
- `frontend/src/components/PortalHeader.tsx` — Añadida barra `<nav aria-label="Navegación principal">` con enlaces a `/invoices` ("Facturas") y `/support` ("Soporte") con `aria-current="page"`.
- `frontend/src/App.tsx` — Registrada ruta protegida `/support` dentro de `<ProtectedRoute />`.

## Verificación Ejecutada
- `npm run typecheck` (`tsc --noEmit`): **PASS** (0 errores)
- `npm test` (`vitest run`): **PASS** — 2 suites, 12/12 tests (`portal.test.tsx`: 7/7, `support.test.tsx`: 5/5)
- `npm run build` (`tsc --noEmit && vite build`): **PASS**

## Handoff a QA
- Archivo generado: `.agentscontext/MEGA-028-WEB-002/4_QA_TASK.md`
- Contratos upstream inmutables preservados sin modificaciones.
