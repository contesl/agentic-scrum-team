# Implementation Plan: Tablero del equipo (servidor MCP con almacenamiento local)

**Branch**: `001-tablero-mcp` | **Date**: 2026-11-13 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-tablero-mcp/spec.md`; decisiones técnicas de
`docs/entradas-specs/001-tablero-plan.md`.

## Summary

El tablero es un servidor MCP (Streamable HTTP, un solo proceso para los seis agentes) que guarda
Features, stories, DoR, registros, sprints e historial en SQLite, y **hace cumplir las reglas del
proceso**: transiciones por rol y condición, permisos por campo, dueños del DoR, estados finales
y bloqueos por estado comprometido. La identidad del que llama llega en el encabezado `X-Agente`,
que pone el programa del agente, y se resuelve contra `config/equipo.yaml`. Ninguna herramienta
acepta rol ni agente.

El código se separa en capas: reglas puras, almacén intercambiable (SQLite ahora, Jira después),
servicio con transacciones e historial, herramientas MCP delgadas y comandos de administración
para el usuario. Esta spec no usa ningún LLM.

## Technical Context

**Language/Version**: Python 3.13 (uv; instalado `cpython-3.13.2`)

**Primary Dependencies**: `mcp>=2.3.0,<3` (SDK oficial, `MCPServer` + Streamable HTTP), `pyyaml`. Dev:
`pytest`, `ruff`. Ver research R10.

**Storage**: SQLite con `sqlite3` de la biblioteca estándar, `datos/tablero.db`; copias en
`datos/copias/`.

**Testing**: pytest (`uv run pytest`): reglas (matriz completa), servicio con SQLite en memoria,
punta a punta del servidor por HTTP, comandos de administración con archivos temporales.

**Target Platform**: PC Windows del usuario (CMD/PowerShell), servidor local en `127.0.0.1`.

**Project Type**: servicio local (servidor MCP) + CLI de administración.

**Performance Goals**: uso interactivo de seis agentes; cada operación responde en menos de
1 s con un backlog de decenas de stories. Preparar una corrida en menos de 1 min (SC-005).

**Constraints**: escrituras serializadas entre procesos (`BEGIN IMMEDIATE`); todo o nada por
pedido; UTF-8 en archivos y consola; mensajes en español; sin dependencias fuera de R10.

**Scale/Scope**: 1–2 Features, del orden de 10–50 stories por corrida, 6 agentes, 1 usuario.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio / sección | Cómo lo cumple el plan | Estado |
|---|---|---|
| I. Agentes independientes, protocolos estándar (NO NEGOCIABLE) | El tablero se usa solo por MCP (SDK oficial). Ningún agente toca la base: solo el servidor y los comandos humanos. | ✅ |
| II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE) | Transiciones, permisos por campo y dueños del DoR en `reglas.py`, aplicados en el servicio. La identidad viene de la configuración (encabezado), no del modelo. Rechazos con error claro, sin cambios. | ✅ |
| III. Proceso fijo, decisiones libres | El tablero valida contra esquemas y tablas de valores toda decisión que lo cambia (parámetros tipados en las herramientas, validación en `reglas.py`). La agenda de las ceremonias no es de esta spec. | ✅ (aplica en parte) |
| IV. Sala limpia (NO NEGOCIABLE) | No se agrega nada de PsicoCMS. `experimento/spec-001-entrada.md` solo se lee en la prueba manual; los tests usan textos propios. | ✅ |
| V. Trazabilidad | Historial de todo cambio aceptado y rechazado, con agente, rol, momento y ceremonia; consultable por story y ceremonia. Sin secretos (no hay secretos en esta spec). | ✅ |
| VI. Dos niveles de prueba | Solo tests del software, determinísticos. No hay LLM en esta spec, así que no hace falta el falso. Cada requisito funcional tiene al menos un test (los escenarios de la spec se mapean a tests). | ✅ |
| VII. Simple y por etapas | Solo lo de la spec; Jira, agentes y ceremonias fuera. Funciones y datos en `reglas.py` y `admin.py`; clases solo para el `Protocol` del almacén y su implementación (ver Complexity Tracking). | ✅ con justificación |
| VIII. Seguridad y costo | Sin secretos ni llamadas a modelos. Sin datos de clientes. | ✅ |
| Idioma y codificación | Código en español sin acentos, estados en inglés, mensajes en español, UTF-8 y consola reconfigurada (R8). | ✅ |
| Restricciones técnicas | Python 3.13, uv, Ruff, SDK oficial de MCP, SQLite como primer tablero, puertos en un único archivo (`config/sistema.yaml`). | ✅ |
| Flujo de trabajo | Rama `001-tablero-mcp`; dependencias justificadas (R10); se para al final para la prueba manual. | ✅ |

**Gate inicial**: pasa. **Re-check post-diseño** (después de data-model y contracts): pasa. El
diseño no agrega dependencias y las herramientas no exponen rol ni almacenamiento.

## Project Structure

### Documentation (this feature)

```text
specs/001-tablero-mcp/
├── plan.md              # Este archivo
├── research.md          # Fase 0
├── data-model.md        # Fase 1
├── quickstart.md        # Fase 1
├── contracts/
│   ├── herramientas-mcp.md
│   ├── comandos-admin.md
│   └── configuracion.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Fase 2 (/speckit-tasks; no lo crea este comando)
```

### Source Code (repository root)

```text
pyproject.toml           # uv: dependencias, configuración de pytest y Ruff
uv.lock
config/
├── sistema.yaml         # host/puerto/rutas del tablero (archivo único de puertos)
└── equipo.yaml          # agentes: id, nombre, rol
datos/                   # en .gitignore: tablero.db y copias/
tablero/
├── __init__.py
├── reglas.py            # constantes, transiciones, permisos, dueños del DoR (funciones puras)
├── almacen.py           # interfaz de almacenamiento (Protocol)
├── almacen_sqlite.py    # implementación SQLite: esquema, transacciones, copias
├── servicio.py          # casos de uso: valida con reglas, escribe con el almacén, historial
├── configuracion.py     # lectura y validación de config/*.yaml, resolver identidad
├── servidor_mcp.py      # MCPServer: herramientas delgadas, ctx.headers, errores en español
└── admin.py             # argparse: cargar-feature, reiniciar, copia, resumen, recuperar
tests/
├── conftest.py          # fixtures: almacén en memoria, servicio, identidades
├── test_reglas.py       # matriz 11×11×5, permisos por campo, valores válidos, dueños DoR
├── test_servicio_stories.py     # US2, US3, US5
├── test_servicio_estados.py     # US4
├── test_servicio_historial.py   # US6
├── test_servicio_registros_sprints.py  # US7, US8
├── test_configuracion.py        # validación de YAML, resolución de identidad
├── test_servidor_mcp.py         # punta a punta por HTTP
└── test_admin.py                # US1, US9
```

**Structure Decision**: un solo proyecto con el paquete `tablero/` en la raíz, como pide el
documento de decisiones. `configuracion.py` se suma a lo listado ahí para que la lectura del YAML
y la resolución de identidad sean funciones puras, testeables sin servidor y reutilizables por la
spec 002. `datos/` se agrega al `.gitignore`.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Clases fuera de un SDK: `Almacen` (`typing.Protocol`) y `AlmacenSqlite` (principio VII, guía SHOULD) | FR-005 y la spec 005 exigen reemplazar el almacenamiento por Jira sin tocar servicio ni herramientas; el `Protocol` fija el contrato que tendrá que cumplir `almacen_jira.py` | Funciones que reciben una conexión `sqlite3` atan todas las firmas a SQLite; elegir el módulo por configuración oculta el contrato y no se puede verificar |
| Clase `Rechazo(Exception)` en `servicio.py` | Python exige una clase para levantar un error propio; el servicio la levanta y el servidor MCP y los comandos de administración la convierten en `CallToolResult(is_error=True)` (no `ToolError`, que en el SDK 2.x antepone un prefijo en inglés; ver research R4) o en mensaje y código 1 | Levantar `ValueError` genérico mezcla los rechazos del proceso con errores de programación, y devolver el error como valor obliga a revisar el resultado en cada llamada |
| `@dataclass(frozen=True) Identidad` en `configuracion.py` | Es un dato inmutable (agente, nombre, rol) que se pasa a todas las operaciones del servicio; no tiene comportamiento | Un `dict` o una tupla se pueden modificar o armar con claves erróneas sin aviso, y la identidad es justamente lo que el modelo no tiene que poder cambiar (FR-001) |
