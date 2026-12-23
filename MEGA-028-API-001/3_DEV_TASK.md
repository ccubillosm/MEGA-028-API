# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-API-001] Backend de Autenticación JWT y Contratos Base
**Proyecto:** `MEGA-028-API` | **Perfil Técnico:** `org1_backend_api_python_fastapi` (Backend API (Python FastAPI + Pytest))
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_backend_api_python_fastapi)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md` (`sandboxes/MEGA-028-API/PROJECT_CONTEXT.md`)

---

## 🎯 Instrucciones de Ejecución Backend (API REST / FastAPI)
1. Lee detalladamente el plan de arquitectura: `.agentscontext/MEGA-028-API-001/2B_IMPLEMENTATION_PLAN.md`.
2. Nota: Especificación UX/UI omitida en este perfil.
3. Consulta el contexto del proyecto en: `./PROJECT_CONTEXT.md`.
4. **ARQUITECTURA MODULAR MULTI-NODO Y SEGURIDAD COMPARTIDA (PROYECTO COMPARTIDO):**
   - Implementa tus modelos Pydantic en `app/schemas/mega_028_api_001.py`.
   - Implementa tus endpoints en `app/routers/mega_028_api_001.py` exponiendo obligatoriamente `router = APIRouter()`.
   - Implementa lógica de negocio en `app/services/mega_028_api_001.py` y pruebas en `tests/test_mega_028_api_001.py`.
   - **CONVENCIÓN JWT OBLIGATORIA:** Usa `os.getenv('JWT_SECRET_KEY', 'constellation-shared-jwt-secret-2026')` con algoritmo `HS256` y claim estándar `sub` para el identificador del cliente/comercio en todos los servicios.
   - **PROHIBIDO sobrescribir `app/main.py` o `main.py`** (el ensamblador dinámico monta automáticamente todos los módulos de `app/routers/`).
5. **IMPORTANTE:** Respeta estrictamente los endpoints, métodos HTTP, validaciones de tipos y códigos de respuesta (200, 201, 400, 404, 422) definidos en la matriz de trazabilidad para que la certificación de QA sea exitosa.
6. **SMOKE TEST:** Si el sandbox contiene `tests/test_smoke.py`, asegúrate de mantenerlo alineado con los endpoints reales implementados en la API (o validando `GET /openapi.json` además de los endpoints del contrato) para evitar falsos positivos en `pytest`.



---

### ℹ️ CONTEXTO Y ANTECEDENTES DEL PROYECTO
> Proyecto: `MEGA-028-API`
> No se han definido documentos de contexto permanente para este proyecto aún. Puedes configurarlos en la interfaz de Ajustes del Proyecto o editando `./PROJECT_CONTEXT.md`.

---

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-API-001/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- `.agentscontext/MEGA-028-API-001/1_PO_SPEC.md`
- `.agentscontext/MEGA-028-API-001/2B_IMPLEMENTATION_PLAN.md`
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-API-001/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-API-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-API-001/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]


## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-API-001/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-API-001): suite de verificación QA" && git push origin main` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-001
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Notificar Entrega de Desarrollo (Modo Híbrido / Laboratorio)
Puedes utilizar cualquiera de las siguientes vías habilitadas:

- **Opción CLI Bridge (`BRIDGE_CLI`):**
  Asegura `.agentscontext/MEGA-028-API-001/3_DEV_OUTPUT.md` con el resumen técnico real de archivos y pruebas, y ejecuta en tu terminal:
  ```bash
  python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-API-001 --push
  ```

- **Opción Rama Git (`GIT_BRANCH`):**
  Asegura `.agentscontext/MEGA-028-API-001/3_DEV_OUTPUT.md` (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit; **PROHIBIDO** hacer `git push` directo a `main`) y ejecuta:
  ```bash
  git checkout -b main 2>/dev/null || git checkout main
  git add <archivos_de_codigo>
  git commit -m "feat(MEGA-028-API-001): complete dev task"
  git push -u origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma web para certificar)*

- **Opción Manual (`MANUAL_ZIP`):**
  Copia o sube el contenido de `.agentscontext/MEGA-028-API-001/3_DEV_OUTPUT.md` en la pestaña de Desarrollo de la plataforma web.

*(Retrocompatibilidad terminal local: `python orchestrator.py --handoff-qa MEGA-028-API-001`)*