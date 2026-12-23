# MEGA-028-API-002 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Esta iniciativa consiste en el desarrollo e implementación del backend para la consulta de facturas y la descarga de comprobantes en formato PDF, integrado bajo una arquitectura de Desarrollo Impulsado por Especificaciones (Spec-Driven Development). Su propuesta de valor es dotar a los usuarios autenticados de un canal seguro, eficiente y estandarizado para la gestión y obtención de sus comprobantes fiscales y de pago, cumpliendo con estrictos estándares de seguridad basados en JWT y contratos OpenAPI.

**Alcance:**
- Desarrollo de endpoints RESTful para consulta paginada con filtros y obtención de detalles/PDFs.
- Validación estricta de seguridad basada en tokens JWT (`auth_openapi.json`).
- Generación dinámica de comprobantes en PDF.
- Publicación y sincronización del contrato OpenAPI (`invoices_openapi.json`).
- Cobertura de pruebas automatizadas con Pytest.

**Fuera de Alcance:**
- Implementación de vistas o componentes frontend.
- Gestión, creación o resolución de tickets de soporte técnico.

---

## 2. Historia de Usuario (Formato INVEST)
**Como** cliente titular autenticado en la plataforma  
**Quiero** consultar mi historial de facturas mediante filtros avanzados y descargar los comprobantes en formato PDF  
**Para** llevar un control contable preciso y respaldar mis transacciones de manera oportuna y legal  

---

## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint bajo el prefijo `/api/invoices` requiere obligatoriamente un token JWT válido y activo en el header `Authorization: Bearer <token>`, validado según las especificaciones de `auth_openapi.json`.
- **BR-02:** Los usuarios autenticados únicamente pueden consultar y descargar facturas que pertenezcan estrictamente a su propio ID de titular (`owner_id`). Intentar acceder a facturas de terceros debe retornar un error `403 Forbidden`.
- **BR-03:** El endpoint de listado (`GET /api/invoices`) debe aplicar de manera simultánea los filtros opcionales de rango de fechas (`start_date`, `end_date`), estado de la factura (`status`) y soportar paginación obligatoria mediante los parámetros `page` y `limit` (con valores por defecto definidos en el contrato).
- **BR-04:** El servicio de descarga de comprobantes (`GET /api/invoices/{id}/receipt`) debe generar y retornar un archivo binario con cabeceras HTTP correctas (`Content-Type: application/pdf` y `Content-Disposition: attachment; filename="factura_{id}.pdf"`).
- **BR-05:** Si se solicita una factura cuyo identificador `{id}` no existe en el sistema, el backend debe retornar un código de error `404 Not Found`.

---

## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)

```gherkin
Feature: Consulta de facturas y descarga de comprobantes PDF
  Como sistema backend de facturación
  Quiero procesar solicitudes seguras de consulta y descarga
  Para garantizar el acceso exclusivo del titular a su información financiera

  Scenario: Consulta exitosa de facturas con filtros y paginación (Happy Path)
    Given que el usuario está autenticado con un token JWT válido
    When realiza una solicitud GET a "/api/invoices" con los parámetros "page=1", "limit=10", "status=PAID" y rango de fechas "2023-01-01" a "2023-12-31"
    Then el sistema responde con un código de estado HTTP 200 OK
    And el cuerpo de la respuesta contiene una lista paginada de facturas que cumplen estrictamente con los filtros aplicados y pertenecen al usuario titular

  Scenario: Intento de consulta sin credenciales de autenticación (Edge Case)
    Given que el usuario no proporciona un token JWT en la cabecera de la solicitud
    When intenta acceder al endpoint GET "/api/invoices"
    Then el sistema rechaza la petición respondiendo con un código de estado HTTP 401 Unauthorized
    And el cuerpo de la respuesta detalla el fallo de autenticación según auth_openapi.json

  Scenario: Intento de descarga de comprobante inexistente (Edge Case)
    Given que el usuario está autenticado con un token JWT válido
    When solicita la descarga del PDF en el endpoint GET "/api/invoices/999999/receipt" donde el ID no existe
    Then el sistema responde con un código de estado HTTP 404 Not Found
    And el cuerpo de la respuesta indica que el recurso de factura no fue encontrado

  Scenario: Verificación de cumplimiento de contrato OpenAPI y accesibilidad de endpoints
    Given que la API de facturación está desplegada y documentada mediante "invoices_openapi.json"
    When un cliente automatizado valida los esquemas de respuesta para consultas y descargas
    Then todas las rutas expuestas deben cumplir estrictamente con los tipos de datos, códigos de error y cabeceras de seguridad definidas en la especificación
    And la respuesta del comprobante PDF debe incluir obligatoriamente el header "Content-Type: application/pdf" y "Content-Disposition: attachment"
```