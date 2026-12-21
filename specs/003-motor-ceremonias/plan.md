# Implementation Plan: Motor de ceremonias y Backlog Refinement

**Branch**: `003-motor-ceremonias` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/003-motor-ceremonias/spec.md`; decisiones técnicas de
`docs/entradas-specs/003-ceremonia-plan.md`.

## Summary

Un paquete nuevo `ceremonia/` con un **motor determinístico** (el "harness" del principio III) que
corre dentro del proceso del SM. El motor lee una agenda de `ceremonias/<nombre>.yaml`, recorre sus
pasos según cinco tipos (exposición, discusión, ronda independiente, por story, cierre), le da la
palabra a cada agente con un mensaje A2A, aplica el timebox en turnos, lee el tablero por MCP para
los criterios de entrada y salida, y escribe el acta en `actas/<id>/` (Markdown y JSON) a medida que
avanza.

El usuario dispara la ceremonia con `uv run python -m equipo ceremonia <nombre> [--stories N]`: el
comando le manda al SM un mensaje con metadata `facilitar`; el SM valida, arranca la ceremonia en
segundo plano y responde enseguida con el id; el comando muestra el avance leyendo el acta. Los
agentes participan con el mismo programa de la spec 002: cada turno es un mensaje más, en una
conversación propia por agente y por ceremonia.

La agenda del Refinement sale de material de referencia de Scrum, la RACI y el DoR. Cada rol suma
documentos de proceso en `roles/<rol>/conocimiento/`, con un límite de tamaño.

## Technical Context

**Language/Version**: Python 3.13 (uv)

**Primary Dependencies**: sin dependencias nuevas. Se usan las de la spec 002: `a2a-sdk` (turnos),
`mcp` (lectura del tablero), `pyyaml` (agenda), `uvicorn`/`starlette` (ya en el SM). Ver research R1.

**Storage**: archivos. `actas/<id>/acta.json` y `actas/<id>/acta.md`, reescritos de forma atómica
después de cada evento (research R7). `actas/` va al `.gitignore`.

**Testing**: pytest con el proveedor falso (principio VI, nivel a). Por capa: agenda; motor con
participantes simulados (funciones con guion, sin red); acta (incluida la interrupción); comando;
punta a punta con el tablero real y los seis agentes con guiones (research R13).

**Target Platform**: PC Windows del usuario (CMD/PowerShell), todo en `127.0.0.1`.

**Project Type**: servicios locales (agentes A2A de la spec 002) + comandos de terminal.

**Performance Goals**: el comando responde con el id en menos de 5 segundos (la ceremonia sigue en
segundo plano). La duración la define el modelo; el costo se acota en turnos.

**Constraints**: el motor no escribe en el tablero (solo lee como `sm`); todo cambio lo hace un
agente con sus herramientas. El resultado del acta (estado, DoR, cambios) sale siempre del tablero.
Turnos en orden fijo. Una ceremonia a la vez. Sin secretos en el acta. UTF-8 y español.
`ceremonia/` no importa `tablero.almacen*` ni `tablero.servicio`.

**Scale/Scope**: 1 ceremonia (Refinement), 6 participantes, hasta 3 stories y 60 turnos por corrida
con los límites por defecto.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio / sección | Cómo lo cumple el plan | Estado |
|---|---|---|
| I. Agentes independientes, protocolos estándar (NO NEGOCIABLE) | Cada turno es un mensaje A2A del SM al agente (también a sí mismo). El motor lee el tablero solo por MCP. La capacidad de facilitar es configuración (`facilita:` en `roles/sm/agente.yaml`), no un programa aparte. Un test verifica que `ceremonia/` no importe el almacén ni el servicio del tablero | ✅ |
| II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE) | El motor no escribe en el tablero: le pide a un agente que registre (p. ej. la estimación final, con `estimar_story`) y el tablero valida su rol. Los rechazos quedan en el acta. Solo un agente con `facilita` acepta facilitar | ✅ |
| III. Proceso fijo, decisiones libres | Agenda en `ceremonias/refinement.yaml`, validada antes de arrancar. El motor no saltea ni reordena pasos ni turnos. Timebox en turnos (por paso, por story y por ceremonia). La estimación es salida estructurada (`Estimación: <n>`) validada contra la escala del tablero; los cambios en el tablero son llamadas a herramientas con esquema | ✅ |
| IV. Sala limpia (NO NEGOCIABLE) | Agenda y conocimiento describen solo el proceso, a partir de `docs/user-stories-y-estados.md` y `docs/diseno.md`. Tests, guiones y el recorrido usan una Feature de prueba propia, no la del experimento. Un test busca términos del dominio en agendas y conocimiento | ✅ |
| V. Trazabilidad | Acta en `actas/<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` con conversación, decisiones, DoR por story y cambios del tablero; escrita a medida que avanza, así una interrupción deja un acta parcial. Mismo enmascarado de secretos que el registro de la spec 002 | ✅ |
| VI. Dos niveles de prueba | Nivel a: todo con el proveedor falso y participantes simulados; cada FR con al menos un test. Nivel b: spec 005. La prueba con Gemini es un script que corre el usuario | ✅ |
| VII. Simple y por etapas | Solo el Refinement; las demás ceremonias, la cadena, AG-UI y ceremonias en paralelo quedan fuera. Funciones y dataclasses inmutables; sin jerarquías de clases (cada tipo de paso es una función). Las specs 001 y 002 siguen en verde; sus cambios son aditivos (research R12) | ✅ |
| VIII. Seguridad y costo | Límites de turnos en la agenda (achicables con `--stories`) y `TIEMPO_MAXIMO_TURNO` en `.env`. Estimación de pedidos al modelo por story en el quickstart para el plan gratuito de Gemini. Acta sin secretos | ✅ |
| Idioma y codificación | Código en español sin acentos; estados en inglés; acta en español y UTF-8 | ✅ |
| Flujo de trabajo | Sin dependencias nuevas. Rama propia. El recorrido final lo corre el usuario | ✅ |

**Resultado del gate (pre-research)**: sin violaciones. **Re-check post-diseño**: sin cambios; los
contratos y el modelo de datos mantienen el motor sin escritura en el tablero y la agenda como único
origen del orden.

## Project Structure

### Documentation (this feature)

```text
specs/003-motor-ceremonias/
├── plan.md              # este archivo
├── research.md          # decisiones R1 a R16
├── data-model.md        # agenda, paso, corrida, turno, resultado por story, acta
├── quickstart.md        # prueba con el proveedor falso y con Gemini; cuota estimada
├── contracts/
│   ├── agenda.md        # formato de ceremonias/<nombre>.yaml y su validación
│   ├── a2a-ceremonia.md # metadata facilitar/detener, mensaje de turno, respuestas esperadas
│   ├── comando.md       # equipo ceremonia: argumentos, salida, códigos de salida
│   └── acta.md          # acta.json (esquema) y acta.md (secciones)
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasks (no lo crea este comando)
```

### Source Code (repository root)

```text
ceremonia/                      # NUEVO
├── __init__.py
├── agenda.py                   # carga y valida ceremonias/<nombre>.yaml → Agenda (dataclasses)
├── motor.py                    # recorre la agenda: tipos de paso, turnos, timebox, estimación
├── acta.py                     # estado de la corrida → acta.json + acta.md (escritura atómica)
└── facilitador.py              # integración con el SM: metadata facilitar/detener, tarea en
                                #   segundo plano, turnos por A2A, lecturas del tablero por MCP

ceremonias/
└── refinement.yaml             # NUEVO: agenda del Backlog Refinement

roles/<rol>/conocimiento/       # NUEVO contenido (solo proceso)
├── definition-of-ready.md      # todos los roles
├── formato-user-story.md       # todos los roles
└── refinement-<rol>.md         # lo que se espera de ese rol en el Refinement

roles/sm/agente.yaml            # + facilita: [refinement]

agente/
├── configuracion.py            # + campo opcional 'facilita'; + límite de tamaño del conocimiento
├── entorno.py                  # + TIEMPO_MAXIMO_TURNO, MAX_CARACTERES_CONOCIMIENTO
├── servidor_a2a.py             # + lee 'facilitar' y 'detener_ceremonia' de la metadata
└── __main__.py                 # + envuelve 'procesar' con el facilitador si el rol facilita

equipo/__main__.py              # + subcomando 'ceremonia'

scripts/recorrido_ceremonia.py  # NUEVO: prueba final del usuario (con Gemini)

tests/
├── test_agenda.py              # NUEVO
├── test_motor.py               # NUEVO: participantes simulados, sin red
├── test_acta.py                # NUEVO
├── test_ceremonia_comando.py   # NUEVO: comando y facilitador
├── test_ceremonia_punta_a_punta.py  # NUEVO: tablero real + 6 agentes con guiones
├── test_conocimiento.py        # NUEVO: tamaño y sala limpia
└── guiones/refinement.yaml     # NUEVO: guion del modelo falso para el punta a punta

.env.example                    # + TIEMPO_MAXIMO_TURNO, MAX_CARACTERES_CONOCIMIENTO
.gitignore                      # + actas/
```

**Structure Decision**: un paquete nuevo `ceremonia/` al lado de `agente/`, `equipo/` y `tablero/`,
con las mismas convenciones (funciones, dataclasses inmutables, errores con `ErrorConfiguracion`).
El motor (`motor.py`) recibe por parámetro las funciones para hablar con un agente y leer el
tablero, así se prueba sin red; `facilitador.py` las arma con A2A y MCP reales.

## Complexity Tracking

Sin violaciones que justificar. Única nota: la ceremonia corre como tarea `asyncio` en segundo
plano dentro del SM (research R3), para no dejar un pedido A2A abierto durante decenas de minutos.
