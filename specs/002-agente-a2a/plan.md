# Implementation Plan: Programa genérico de agente (A2A + tablero por MCP)

**Branch**: `002-agente-a2a` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-agente-a2a/spec.md`; decisiones técnicas de
`docs/entradas-specs/002-agente-plan.md`.

## Summary

Un único programa (`python -m agente --agente <id>`) que, según `config/` y `roles/`, se convierte en
cualquiera de los seis agentes. Cada proceso publica su Agent Card y atiende mensajes por A2A, los
procesa en un bucle modelo ↔ herramientas y responde texto. Las herramientas son las del tablero que
permite su rol, por MCP, y `consultar_<id>`, por A2A.

La identidad, la ceremonia y la profundidad viajan fuera del alcance del modelo: en la configuración y
en un `Pedido` inmutable por mensaje. El modelo se elige en `.env` entre cuatro proveedores con la misma
interfaz (falso, Ollama, Claude). El paquete `equipo/` levanta y detiene todo y manda mensajes desde
la terminal.

## Technical Context

**Language/Version**: Python 3.13 (uv)

**Primary Dependencies**: se agregan `a2a-sdk[http-server]>=1.4,<2` y `anthropic>=2.17,<3`. El
proveedor compatible con OpenAI (Gemini gratis; enmienda del 04/12, research R19) usa `httpx2`, sin
dependencias nuevas. Ya están
`mcp>=2.3.0,<3` (que trae `httpx2`, `uvicorn` y `starlette`) y `pyyaml`. Ver research R18.

**Storage**: ninguno nuevo. Memoria de conversación en el proceso; logs en `logs/<id>.log`.

**Testing**: pytest con el proveedor falso: por capa, punta a punta (tablero real + agentes en hilos) y
procesos reales para el lanzador (research R17).

**Target Platform**: PC Windows del usuario (CMD/PowerShell), todo en `127.0.0.1`.

**Project Type**: servicios locales (un servidor A2A por agente) + comandos de terminal.

**Performance Goals**: equipo completo listo en menos de 1 minuto en total (SC-009). El tiempo de respuesta lo
define el modelo.

**Constraints**: `agente/` no importa `tablero.almacen*` ni `tablero.servicio`; solo
`tablero.configuracion`. Historial sin ediciones salvo el recorte (research R8). Sin secretos en
ninguna salida. UTF-8 y español.

**Scale/Scope**: 6 agentes, 1 usuario, 22 herramientas del tablero, consultas de profundidad 2.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio / sección | Cómo lo cumple el plan | Estado |
|---|---|---|
| I. Agentes independientes, protocolos estándar (NO NEGOCIABLE) | Un proceso, puerto y Agent Card por agente. Agente ↔ agente solo por A2A y tablero solo por MCP, con los SDK oficiales. Un solo programa; los roles son `roles/<rol>/`. Un test verifica que `agente/` no importe el almacén ni el servicio del tablero | ✅ |
| II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE) | Al modelo se le ofrecen solo las herramientas de `agente.yaml`; una no ofrecida no se ejecuta. `X-Agente` sale de la configuración. El tablero no cambia y sigue validando todo | ✅ |
| III. Proceso fijo, decisiones libres | Los cambios en el tablero salen como llamadas a herramientas con esquema, que valida el tablero. Sin agendas ni timebox (spec 003) | ✅ (aplica en parte) |
| IV. Sala limpia (NO NEGOCIABLE) | Instrucciones y personalidades solo con `docs/diseno.md` §3 y `docs/user-stories-y-estados.md`. `conocimiento/` queda vacío. El modelo no tiene herramientas de archivos. Tests y guiones con textos propios | ✅ |
| V. Trazabilidad | Terminal con color por rol y log por agente con ceremonia y conversación. La ceremonia llega al historial del tablero. API key enmascarada. Las actas son de la spec 003 | ✅ |
| VI. Dos niveles de prueba | Nivel a: todo con el proveedor falso; cada FR tiene al menos un test. Proveedor elegido en `.env`. El nivel b es de la spec 005; la prueba con Ollama es un script aparte que corre el usuario | ✅ |
| VII. Simple y por etapas | Solo lo de la spec. Funciones y datos; clases justificadas abajo. La spec 001 no se modifica, salvo campos nuevos en `config/` | ✅ con justificación |
| VIII. Seguridad y costo | Secretos solo en `.env`; la key no se toma de otro lado. Límites de llamadas, tokens, profundidad y tiempo. Todo en `127.0.0.1` | ✅ |
| Idioma y codificación | Código en español sin acentos; mensajes en español, también los errores previos del SDK de A2A (R2). Límite conocido: un argumento de tipo inválido devuelve al modelo el texto en inglés del SDK de MCP (R6; anotado en Assumptions de la spec) | ✅ |
| Restricciones técnicas | Python 3.13, uv, Ruff, `a2a-sdk` con A2A 1.0, SDK de MCP, SDK de Anthropic, Ollama `qwen3:8b`; puertos en `config/sistema.yaml`; lanzador y cliente de terminal | ✅ |
| Flujo de trabajo | Rama `002-agente-a2a`; dependencias con `uv add` justificadas (R18); se para al final para la prueba del usuario | ✅ |

**Gate inicial**: pasa. **Re-check post-diseño** (después de data-model y contracts): pasa. El diseño no
agrega dependencias fuera de R18, y ninguna herramienta expone identidad, ceremonia ni profundidad.

## Project Structure

### Documentation (this feature)

```text
specs/002-agente-a2a/
├── plan.md              # Este archivo
├── research.md          # Fase 0
├── data-model.md        # Fase 1
├── quickstart.md        # Fase 1
├── contracts/
│   ├── a2a.md                      # Agent Card, mensaje, metadata, errores
│   ├── configuracion.md            # config/, roles/, .env, guion, validación
│   ├── herramientas-del-modelo.md  # instrucciones, herramientas y resultados
│   └── comandos-y-log.md           # comandos, terminal, log
├── checklists/
│   └── requirements.md
└── tasks.md             # Fase 2 (/speckit-tasks; no lo crea este comando)
```

### Source Code (repository root)

```text
.env.example             # nuevo: todas las variables, sin valores
.gitignore               # se agrega logs/
pyproject.toml           # dependencias nuevas
config/
├── sistema.yaml         # se agregan agentes (puertos) y lanzador
└── equipo.yaml          # se agrega personalidad
roles/{sm,po,ta,qe,dev}/ # nuevo
├── instrucciones.md
├── agente.yaml
└── conocimiento/.gitkeep
agente/                  # nuevo: el programa genérico
├── __init__.py
├── __main__.py          # argumentos, validación, arranque
├── configuracion.py     # lee y valida config/ y roles/; arma las instrucciones de sistema
├── entorno.py           # lee y valida .env
├── proveedores.py       # Llamada, Respuesta, Proveedor, ErrorModelo; falso; elección por entorno
├── proveedor_ollama.py
├── proveedor_claude.py
├── proveedor_compatible.py
├── herramientas.py      # tablero por MCP y consultar_<id>
├── bucle.py             # modelo ↔ herramientas, límites, memoria y recorte
├── cliente_a2a.py       # enviar un mensaje a un agente
├── servidor_a2a.py      # Agent Card, ejecutor, errores en español, app
└── registro.py          # terminal con color, log, enmascarado
equipo/                  # nuevo: comandos del usuario
├── __init__.py
├── __main__.py          # levantar, detener, mensaje
├── lanzador.py          # procesos, espera, cierre, puerto de control
└── hijo.py              # ejecuta un módulo y termina si se cierra su entrada estándar
tablero/                 # sin cambios
scripts/
└── recorrido_equipo.py  # nuevo: prueba final del usuario
tests/
├── conftest.py          # se agregan fixtures: agentes en hilos, configuración temporal
├── guiones/ejemplo.yaml # guion del modelo falso para el quickstart
├── test_agente_configuracion.py   # US1, validación, config real de los seis agentes
├── test_agente_entorno.py         # US6: .env, límites, secretos, .env.example completo
├── test_proveedores.py            # US6: falso; Ollama, Claude y compatible simulados
├── test_bucle.py                  # US2, US3, US6: herramientas, límites, memoria, recorte
├── test_herramientas.py           # US3, US4, US5: filtrado, encabezados, profundidad, fallas
├── test_registro.py               # US7: formato, color, UTF-8, enmascarado
├── test_agente_a2a.py             # punta a punta: US2, US3, US4, US5
└── test_equipo.py                 # US8, US9: procesos reales en carpeta temporal
```

**Structure Decision**: un solo proyecto, con dos paquetes nuevos en la raíz junto a `tablero/`, como
propone el documento de decisiones. `agente/` es lo que corre en cada proceso; `equipo/` son
herramientas del usuario y usa `agente.cliente_a2a` para mandar mensajes. Ollama y Claude van en
archivos propios porque son traducciones independientes; el falso queda con la interfaz por ser corto.

## Orden de construcción sugerido

1. Base: dependencias, `config/`, entorno, configuración, registro y proveedor falso.
2. Bucle y servidor A2A, sin herramientas (US2).
3. Tablero (US3), consultas (US4) y ceremonia (US5).
4. Roles reales (US1), Ollama y Claude (US6).
5. Comandos `mensaje` y `levantar`/`detener` (US8, US9), script final y quickstart.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Clase ejecutora en `servidor_a2a.py` | La exige el SDK (`AgentExecutor` es abstracta) | No hay alternativa en el SDK |
| `@dataclass` de datos: `ConfigAgente`, `Consultable`, `Entorno`, `Pedido`, `Herramienta`, `Resultado`, `Llamada`, `Respuesta`, `Proveedor` | Se pasan entre capas sin comportamiento. `Pedido` y `ConfigAgente` son inmutables porque llevan lo que el modelo no puede cambiar (FR-016, FR-022, FR-025) | Con `dict`, una clave mal escrita pasa inadvertida y cualquiera puede modificar la identidad o la ceremonia |
| Excepciones `ErrorConfiguracion`, `ErrorModelo` y `ErrorConsulta` | Separan fallas esperadas, con mensaje para el usuario, de errores de programación, cuyo texto no puede salir del agente (FR-012). `ErrorConsulta` unifica las del cliente A2A y distingue agente no disponible, tiempo vencido y error del otro agente (FR-023) | Con `ValueError` genérico, un error interno podría mostrarse como mensaje válido |
| Clase `Registro` | Cada agente tiene su nombre, color, archivo y secretos; en los tests conviven varios en un proceso | Estado global: los agentes de un mismo test se pisarían |
| `equipo/hijo.py`, un proceso intermedio | Windows no tiene una señal de cierre ordenado que funcione entre consolas ni cubra la muerte del lanzador (R15) | Forzar el cierre corta escrituras y deja huérfanos; guardar números de proceso puede detener uno ajeno |
