# MEGA-028-WEB-001 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Desarrollo de la aplicación frontend base utilizando React y TypeScript para el portal de clientes. El alcance incluye la implementación de un cliente API tipado basado en especificaciones OpenAPI, un flujo de autenticación seguro con manejo de tokens Bearer, rutas protegidas, un módulo de consulta de facturas con filtros avanzados por fecha y estado, y la funcionalidad de descarga de comprobantes en formato PDF con gestión de estados transitorios (carga y error). Queda estrictamente fuera de alcance la interfaz del panel de soporte y cualquier modificación a los contratos de backend existentes.

## 2. Historia de Usuario (Formato INVEST)
**Como** cliente autenticado del portal
**Quiero** acceder de forma segura a mi sesión, consultar mi listado de facturas filtrando por criterios específicos y descargar los comprobantes en PDF
**Para** gestionar eficientemente mi contabilidad y obtener los respaldos tributarios necesarios sin fricción.

## 3. Reglas de Negocio (Business Rules)
- **BR-01**: El cliente API (`frontend/src/services/api.ts`) debe inyectar automáticamente el token de autenticación en formato Bearer en todas las cabeceras HTTP de solicitudes protegidas, basándose en los esquemas tipados de `auth_openapi.json` e `invoices_openapi.json`.
- **BR-02**: El acceso a rutas privadas (`frontend/src/components/ProtectedRoute.tsx`) está condicionado estrictamente a la validez de la sesión en el `AuthContext`. Si el token expira o no existe, el usuario debe ser redirigido automáticamente a la `LoginPage`.
- **BR-03**: La pantalla de consulta de facturas (`frontend/src/pages/InvoicesPage.tsx`) debe permitir filtrar los resultados simultáneamente por rango de fechas (desde/hasta) y estado de la factura, validando que la fecha "desde" no sea posterior a la fecha "hasta".
- **BR-04**: El botón de descarga de comprobante PDF debe bloquearse visualmente y mostrar un indicador de carga (spinner) durante el proceso de obtención del archivo, manejando errores de red mediante una notificación emergente sin bloquear la interfaz general.
- **BR-05**: Se prohíbe explícitamente desarrollar componentes o vistas relacionadas con el panel de soporte, así como alterar las estructuras de datos definidas en los contratos OpenAPI del backend.

## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)

```gherkin
Feature: Gestión de Autenticación, Consulta de Facturas y Descarga de Comprobantes
  Como usuario del portal web
  Quiero autenticarme, listar mis facturas y descargar comprobantes PDF de forma segura
  Para operar el sistema cumpliendo con los estándares de calidad y seguridad

  Scenario: Inicio de sesión exitoso y navegación a facturas (Happy Path)
    Given que el usuario se encuentra en la "LoginPage"
    When ingresa credenciales válidas y hace clic en "Iniciar Sesión"
    Then el sistema almacena el token Bearer en el "AuthContext"
    And redirige al usuario a la ruta protegida "/invoices"
    And muestra el listado de facturas asociadas a su cuenta

  Scenario: Intento de acceso a ruta protegida sin autenticación (Edge Case)
    Given que el usuario no ha iniciado sesión
    When intenta acceder directamente a la URL "/invoices" a través de la barra de direcciones
    Then el componente "ProtectedRoute" intercepta la navegación
    And redirige inmediatamente al usuario hacia la "LoginPage"

  Scenario: Manejo de error en la descarga de un comprobante PDF (Edge Case)
    Given que el usuario está autenticado en la "InvoicesPage"
    And visualiza el listado de facturas
    When hace clic en el botón "Descargar PDF" de una factura y el servidor responde con un error 500
    Then el botón de descarga revierte su estado de carga a normal
    And el sistema muestra un mensaje de error claro indicando que la descarga falló

  Scenario: Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional)
    Given que el usuario accede a la "LoginPage" utilizando un lector de pantalla o teclado
    When presiona la tecla "Tab" secuencialmente para navegar por los elementos interactivos
    Then el foco del teclado se desplaza de forma lógica y visible por los campos de usuario, contraseña y el botón de "Iniciar Sesión"
    And todos los campos de entrada cuentan con etiquetas ARIA asociadas correctamente
```