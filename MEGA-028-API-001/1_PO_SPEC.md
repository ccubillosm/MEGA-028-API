# MEGA-028-API-001 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Esta iniciativa tiene como objetivo implementar el servicio backend de autenticación basado en JSON Web Tokens (JWT), estableciendo contratos base de la API mediante OpenAPI. Proporciona una capa de seguridad robusta con hashing de contraseñas y control de acceso basado en roles (`cliente`, `soporte`), garantizando que los servicios expuestos cumplan con estándares de calidad, seguridad y testabilidad mediante Pytest.

**Alcance:**
- Desarrollo de endpoints de autenticación (`/login`, `/refresh`, `/me`).
- Implementación de seguridad con Bearer JWT y validación estricta de roles.
- Generación y publicación del contrato OpenAPI (`auth_openapi.json`).
- Cobertura de pruebas unitarias y de integración.
- **Fuera de alcance:** Lógica de negocio relacionada con facturas, comprobantes o gestión de tickets de soporte.

## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (cliente o personal de soporte)
**Quiero** autenticarme de forma segura mediante credenciales para obtener un token JWT
**Para** acceder a los recursos protegidos de la API según los permisos de mi rol asignado

## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Las contraseñas de los usuarios deben almacenarse utilizando un algoritmo de hashing seguro (ej. bcrypt). Las contraseñas en texto plano nunca deben persistirse ni devolverse en las respuestas de la API.
- **BR-02:** El endpoint `POST /api/auth/login` debe validar las credenciales contra la base de datos y, en caso de éxito, retornar un Access Token (JWT) con expiración corta y un Refresh Token.
- **BR-03:** El endpoint `GET /api/auth/me` requiere obligatoriamente un token JWT válido en la cabecera de autorización (`Authorization: Bearer <token>`) y debe retornar el perfil del usuario autenticado incluyendo su rol.
- **BR-04:** Las rutas protegidas deben validar el rol del usuario extraído del JWT; si el usuario no posee el rol autorizado, el sistema debe denegar el acceso retornando un código HTTP 403.
- **BR-05:** El contrato OpenAPI debe estar disponible y actualizado en `contracts/auth_openapi.json`, reflejando estrictamente los esquemas de sesión, usuario y errores HTTP estándar.

## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)

```gherkin
Feature: Autenticación JWT y Control de Acceso Base
  Como sistema backend
  Quiero gestionar el ciclo de vida de la sesión del usuario mediante JWT
  Para garantizar acceso seguro y basado en roles a los endpoints

  Scenario: Autenticación exitosa y obtención de perfil (Happy Path)
    Given que el usuario "cliente_test@example.com" existe con contraseña "Password123!" y rol "cliente"
    When envíos una petición POST a "/api/auth/login" con las credenciales correctas
    Then el código de respuesta HTTP debe ser 200
    And la respuesta debe contener un "access_token" y un "refresh_token"
    When realizo una petición GET a "/api/auth/me" incluyendo el "access_token" como Bearer Token
    Then el código de respuesta HTTP debe ser 200
    And la respuesta debe incluir el correo "cliente_test@example.com" y el rol "cliente"

  Scenario: Rechazo de autenticación por credenciales inválidas (Edge Case)
    Given que el usuario "cliente_test@example.com" existe en el sistema
    When envíos una petición POST a "/api/auth/login" con el correo correcto y la contraseña "PasswordErronea!"
    Then el código de respuesta HTTP debe ser 401
    And la respuesta debe contener un esquema de error HTTP con el mensaje "Credenciales inválidas"

  Scenario: Denegación de acceso por falta de permisos de rol (Edge Case)
    Given que un usuario con rol "cliente" se ha autenticado exitosamente
    When intenta acceder a un recurso protegido exclusivo para el rol "soporte"
    Then el código de respuesta HTTP debe ser 403
    And la respuesta debe indicar que no cuenta con los permisos necesarios para realizar la acción

  Scenario: Accesibilidad y cumplimiento del contrato OpenAPI (Requisito No Funcional)
    Given que el servicio backend ha sido desplegado
    When se genera o consulta el archivo en la ruta "contracts/auth_openapi.json"
    Then el archivo debe existir y cumplir con la especificación OpenAPI 3.x
    And debe documentar correctamente los esquemas para sesión, usuario y los códigos de error HTTP (401, 403, 422, 200) asegurando legibilidad y contraste en herramientas de documentación automatizadas
```