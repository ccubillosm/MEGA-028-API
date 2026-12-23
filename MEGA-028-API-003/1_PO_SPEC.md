# MEGA-028-API-003 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Implementación del servicio backend para el panel de soporte técnico, permitiendo la creación, consulta filtrada, respuesta y cierre de tickets. Esta iniciativa busca estandarizar la atención al cliente mediante una API robusta y documentada, garantizando la trazabilidad y el control de acceso estricto basado en roles (Cliente vs. Agente de Soporte) mediante tokens JWT. El alcance incluye los endpoints definidos en el contrato OpenAPI, la lógica de negocio en servicios y la cobertura completa de pruebas automatizadas con Pytest.

## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (Cliente o Agente de Soporte)
**Quiero** gestionar y consultar tickets de soporte a través de una API segura
**Para** resolver incidencias de manera eficiente, manteniendo un control estricto sobre el ciclo de vida y los permisos de acceso

## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint de la API de soporte debe estar protegido mediante autenticación JWT basada en el esquema definido en `auth_openapi.json`.
- **BR-02:** Los usuarios con rol `Cliente` solo pueden crear tickets y consultar/actualizar exclusivamente sus propios tickets. Los usuarios con rol `Agente` pueden consultar todos los tickets y actualizar cualquier ticket del sistema.
- **BR-03:** El ciclo de vida válido de un ticket contempla los estados: `abierto`, `en_progreso`, `resuelto` y `cerrado`. Un ticket en estado `cerrado` no puede recibir nuevas actualizaciones ni respuestas.
- **BR-04:** La creación de un ticket (`POST /api/support/tickets`) requiere obligatoriamente un `asunto` y una `descripcion`. El estado inicial por defecto será `abierto`.
- **BR-05:** El contrato OpenAPI resultante de la API de soporte debe exportarse formalmente en `contracts/support_openapi.json` y mantenerse sincronizado con la implementación en `backend/support/router.py`.

## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)

```gherkin
Feature: Gestión y Ciclo de Vida del Backend de Soporte de Tickets

  Background:
    Given el sistema de autenticación OpenAPI está activo
    And el contrato de soporte está exportado en "contracts/support_openapi.json"

  Scenario: Creación exitosa de un ticket por parte de un cliente (Happy Path)
    Given que el cliente "cliente_1@empresa.com" cuenta con un token JWT válido
    When envía una solicitud POST a "/api/support/tickets" con asunto "Error de login" y descripción "No puedo acceder a mi cuenta"
    Then el código de respuesta HTTP debe ser 201 Created
    And el cuerpo de la respuesta debe contener el ID del ticket y el estado "abierto"
    And el ticket debe quedar registrado en la base de datos asociado al "cliente_1@empresa.com"

  Scenario: Intento de actualizar un ticket cerrado (Edge Case)
    Given que el agente "agente_1@empresa.com" cuenta con un token JWT de agente válido
    And existe un ticket con ID "TICK-999" en estado "cerrado"
    When envía una solicitud PATCH a "/api/support/tickets/TICK-999" con una nueva respuesta
    Then el código de respuesta HTTP debe ser 400 Bad Request
    And el mensaje de error debe indicar que no se pueden modificar tickets cerrados

  Scenario: Acceso no autorizado a tickets de otro cliente (Edge Case / Validación de Permisos)
    Given que el cliente "cliente_2@empresa.com" cuenta con un token JWT válido
    And existe un ticket con ID "TICK-001" creado por "cliente_1@empresa.com"
    When intenta consultar el ticket mediante GET a "/api/support/tickets/TICK-001"
    Then el código de respuesta HTTP debe ser 403 Forbidden
    And el sistema debe denegar el acceso por falta de privilegios sobre el recurso ajeno

  Scenario: Requisito No Funcional de Seguridad y Contrato OpenAPI
    Given que un usuario anónimo intenta acceder a GET "/api/support/tickets" sin cabecera de autorización
    When realiza la petición HTTP sin el token JWT
    Then el código de respuesta HTTP debe ser 401 Unauthorized
    And el esquema de seguridad debe cumplir estrictamente con las especificaciones de "auth_openapi.json"
```