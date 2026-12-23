# MEGA-028-WEB-002 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Desarrollo del módulo frontend para el Panel de Soporte integrado en el portal existente, consumiendo los contratos de API especificados en `auth_openapi.json` y `support_openapi.json`. 

El alcance incluye la gestión de tipos basados en contratos, un servicio tipado para llamadas HTTP reutilizando el token de autenticación Bearer existente, la implementación del formulario de creación de tickets, una tabla de visualización con filtros por estado, la vista de detalle con historial de interacciones, y la capacidad de responder o cerrar tickets en función de los permisos del rol autenticado. Quedan excluidos explícitamente la reimplementación de `AuthContext`, pantallas de login y módulos de facturas.

## 2. Historia de Usuario (Formato INVEST)
**Como** usuario autenticado del portal (Cliente o Agente de Soporte)  
**Quiero** acceder a un panel de soporte integrado en el frontend  
**Para** crear, consultar, filtrar, responder y cerrar tickets de soporte de manera eficiente y segura, sin salir de la plataforma.  

## 3. Reglas de Negocio (Business Rules)
* **BR-01: Autenticación de Solicitudes (Bearer Token):** Todas las peticiones HTTP realizadas desde `supportApi.ts` hacia el backend deben inyectar automáticamente el token Bearer vigente obtenido desde el `AuthContext` existente en el header `Authorization`.
* **BR-02: Validación Estricta del Formulario de Tickets:** El formulario `TicketForm.tsx` no permitirá el envío si el campo "Asunto" está vacío o excede los 100 caracteres, si la "Categoría" no es seleccionada de una lista predefinida en el esquema, o si el "Mensaje" principal tiene menos de 20 caracteres.
* **BR-03: Control de Acceso por Roles para Acciones:** La opción para "Cerrar Ticket" solo estará habilitada visualmente y permitida a nivel funcional para usuarios con rol de Agente (`ROLE_SUPPORT_AGENT` o superior). Los clientes solo podrán crear tickets, visualizarlos y responderlos.
* **BR-04: Sincronización y Tipado con OpenAPI:** Los modelos de datos y los métodos del cliente HTTP deben derivar estrictamente de las especificaciones definidas en `support_openapi.json`, prohibiendo el uso de tipos `any` o interfaces ad-hoc no validadas contra el contrato.

## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)

```gherkin
Feature: Gestión de Panel de Soporte en el Portal Web
  Como usuario del portal
  Quiero interactuar con el módulo de soporte frontend
  Para gestionar mis solicitudes de ayuda cumpliendo con las reglas de negocio y contratos OpenAPI

  Scenario: Creación exitosa de un ticket de soporte (Happy Path)
    Given que el usuario está autenticado en el portal con un token Bearer válido
    And se encuentra en la ruta "/support" visualizando "SupportPage.tsx"
    When completa el formulario "TicketForm.tsx" con Asunto "Error de acceso", Categoría "Técnico" y Mensaje "No puedo ingresar al módulo de pagos desde esta mañana"
    And hace clic en el botón "Enviar Ticket"
    Then el sistema realiza una petición HTTP POST tipada según "support_openapi.json" incluyendo el token Bearer
    And el ticket se crea exitosamente mostrando un mensaje de confirmación en pantalla
    And el nuevo ticket aparece listado en la tabla de tickets del usuario

  Scenario: Validación de campos obligatorios en la creación de tickets (Edge Case 1)
    Given que el usuario se encuentra en el componente "TicketForm.tsx"
    When intenta enviar el formulario dejando el campo "Asunto" vacío y el "Mensaje" con menos de 20 caracteres
    Then el sistema bloquea el envío de la petición HTTP
    And muestra mensajes de error inline indicando que el asunto es obligatorio y el mensaje debe tener al menos 20 caracteres

  Scenario: Restricción de permisos para cerrar tickets según el rol (Edge Case 2)
    Given que el usuario autenticado tiene el rol de Cliente estándar (sin privilegios de agente)
    When accede al detalle de un ticket abierto en "TicketDetail.tsx"
    Then el botón o acción para "Cerrar Ticket" no se renderiza en la interfaz
    And el sistema previene cualquier intento de consumir el endpoint de cierre de ticket

  Scenario: Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional)
    Given que el usuario accede al panel de soporte "SupportPage.tsx" utilizando un lector de pantalla o navegación por teclado
    When navega a través de la tabla de tickets y el formulario utilizando la tecla Tab
    Then todos los elementos interactivos, filtros, campos de entrada y botones deben poseer etiquetas ARIA descriptivas y un indicador visual de foco claro cumpliendo con las directrices WCAG 2.1 AA
```