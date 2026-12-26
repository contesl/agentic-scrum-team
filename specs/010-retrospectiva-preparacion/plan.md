# Implementation Plan: Retrospectiva de la preparación

**Branch**: `010-retrospectiva-preparacion` | **Date**: 2026-12-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/010-retrospectiva-preparacion/spec.md`

## Summary

Un noveno eslabón de la cadena en el que los seis agentes revisan cómo trabajaron y el SM deja hasta tres propuestas estructuradas. La persona las aprueba o descarta con un comando; nada se edita solo. Una métrica nueva (M9.a con evidencia de actas, M9.b sin ella) las compara con las debilidades conocidas, sin modelo. La documentación muestra el ciclo PDCA completo.

Se apoya en lo que ya existe: una agenda YAML, un tipo de paso nuevo leído como hoy se lee `Tomo:`, cuatro bloques de contexto, una decisión humana registrada como la aprobación de la cadena y una regla de solo lectura en el tablero. Decisiones en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: las actuales (a2a-sdk, MCP SDK, PyYAML). Ninguna nueva.

**Storage**: actas en archivos; historial en SQLite; `decisiones.json` en la carpeta de la cadena.

**Testing**: pytest con el proveedor falso (`tests/guiones/`); Ruff.

**Target Platform**: Windows en la PC del usuario; el CI también en Linux.

**Project Type**: CLI y agentes locales.

**Performance Goals**: la retrospectiva entra en la cuota diaria: de 21 a 45 pedidos estimados (sin medir).

**Constraints**: solo planes gratuitos (500 pedidos por día); contexto de 24000 caracteres por turno; sala limpia.

**Scale/Scope**: una agenda, un módulo nuevo y cambios chicos en motor, cadena, tablero, comandos y medición.

## Constitution Check

| Principio | Cómo se cumple | Estado |
|---|---|---|
| I. Agentes independientes | Los turnos van por A2A y las lecturas por MCP; no hay rol nuevo | Pasa |
| II. Permisos impuestos por el sistema | La solo lectura la impone el tablero; decidir es un comando del usuario, sin herramienta para agentes | Pasa |
| III. Proceso fijo, decisiones libres | Agenda YAML con turnos acotados; propuestas como salida estructurada validada | Pasa |
| IV. Sala limpia | Agenda y textos solo de proceso; `debilidades.yaml` no lo leen los agentes | Pasa |
| V. Trazabilidad | Acta propia; decisiones en el historial y junto a las actas | Pasa |
| VI. Dos niveles de prueba | Cada FR con test y proveedor falso; M9.a, M9.b y la lectura de actas para los agentes; fila por etapa en `docs/cambios-validacion.md`, como en la 008 y la 009 | Pasa |
| VII. Simple y por etapas | Se desactiva comentando una línea; sin herramientas ni dependencias nuevas | Pasa |
| VIII. Seguridad y costo | Turnos y propuestas con máximo; sin facturación | Pasa |

VI(b) sigue igual: corregir instrucciones y agendas lo hace la persona, con su fila en `docs/cambios-validacion.md`. No hace falta enmienda.

**Re-chequeo después del diseño**: pasa, sin violaciones.

## Project Structure

### Documentation (this feature)

```text
specs/010-retrospectiva-preparacion/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── agenda-y-salida.md
│   ├── comandos.md
│   └── metrica-m9.md
└── tasks.md          # /speckit-tasks
```

### Source Code (repository root)

```text
ceremonias/
├── retrospectiva.yaml      # nuevo
└── cadena.yaml             # noveno eslabón y comentario
roles/sm/agente.yaml        # facilita: retrospectiva
ceremonia/
├── retrospectiva.py        # nuevo: bloques de contexto, lectura y validación de propuestas
├── agenda.py               # tipo `propuestas`, `max_propuestas`, contextos
├── motor.py                # paso `propuestas`, cierre de la retrospectiva
├── contexto.py             # cuatro bloques
├── acta.py                 # propuestas en el acta
├── cadena.py               # posición del eslabón, observaciones antes
├── facilitador.py          # arma la revisión; rechaza la suelta
└── huellas.py              # excluye decisiones.json
tablero/
├── servicio.py             # solo lectura; decisión sobre una propuesta
└── admin.py                # decision-propuesta
equipo/__main__.py          # propuestas ver | aprobar | descartar
validacion/
├── metricas.py             # M9.a y M9.b; M5 sin la retrospectiva
├── informe.py              # el recorte de la retrospectiva, aparte
├── debilidades.yaml        # nuevo
└── lector.py               # sin cambios de formato
scripts/                    # recorrido_cadena y demo: nueve eslabones
tests/                      # tests nuevos, guiones/cadena.yaml y los que cuentan ocho eslabones
README.md, docs/{gobierno-ia,ficha-del-sistema,diseno,cambios-validacion}.md, CLAUDE.md
docs/registro-de-riesgos.md   # residual de R-06: decisiones.json sin huella
docs/informe-validacion.md    # corrida real: M9.a y M9.b y su diferencia
```

**Structure Decision**: proyecto único, con las carpetas actuales. La lógica nueva queda junta en `ceremonia/retrospectiva.py` para no agrandar `motor.py`.

## Orden de trabajo

1. Solo lectura en el tablero.
2. Agenda, tipo de paso, lectura de propuestas y acta.
3. Contexto, observaciones adelantadas y eslabón en la cadena, con el guion falso (hasta acá, MVP).
4. Comandos y decisiones.
5. `debilidades.yaml`, M9.a y M9.b.
6. Documentación y filas en `docs/cambios-validacion.md` (debilidad "ninguna", métrica "revisión").
7. Corrida real, con `debilidades.yaml` ya commiteado, e informe en `docs/informe-validacion.md`.

## Riesgos

| Riesgo | Qué se hace |
|---|---|
| El modelo gratuito no respeta el formato | Una corrección; lo que quede se informa en el acta |
| Propuestas genéricas | Evidencia obligatoria para contar; se corrige la agenda, no el código |
| SC-004 no se cumple en la única corrida (solo cuenta M9.a) | Se informa tal cual, con M9.b aparte |
| `decisiones.json` se altera sin que se detecte | Residual de R-06; la copia encadenada está en el historial |
| Se corta por cuota en la retrospectiva | La cadena queda cortada con el sprint ya planificado; `cadena continuar` la retoma |

## Complexity Tracking

Sin violaciones de la constitución.
