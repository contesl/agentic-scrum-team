# Contrato: herramientas MCP del tablero

Servidor: `tablero.servidor_mcp`, transporte Streamable HTTP, `http://127.0.0.1:<puerto>/mcp`.

## Reglas comunes

- **Encabezados** (los pone el programa del agente, no el modelo):
  - `X-Agente: <id>` — obligatorio. Id de `config/equipo.yaml`.
  - `X-Ceremonia: <AAAA-MM-DD_HH-MM-SS>_<ceremonia>` — opcional.
- **Ninguna herramienta** tiene parámetros `rol`, `agente` ni nada que nombre el almacenamiento
  (FR-001, FR-005, SC-006, SC-007). Las descripciones hablan de "el tablero", nunca de bases o
  archivos.
- **Éxito**: objeto con `mensaje` (español) y los datos indicados.
- **Rechazo**: resultado con `isError: true` y un mensaje en español que dice qué se pidió, por
  qué no se permite y qué falta o quién puede hacerlo. El rechazo no cambia nada y queda en el
  historial.
- Las descripciones de cada herramienta (las que ve el modelo) dicen para qué sirve y quién la
  usa, en español.

## Objeto `story` (en las respuestas)

`id`, `feature`, `titulo`, `descripcion`, `criterios_aceptacion`, `estado`, `tipo`,
`informacion_sensible`, `prioridad`, `story_points`, `riesgo`, `sprint`, `asignada_a`,
`bloqueada`, `motivo_bloqueo`, `excepcion_dor`, `motivo_excepcion_dor`. El detalle agrega `dor`
(lista por criterio), `registros` e `historial`. Ver [data-model.md](../data-model.md).

## Consulta (todos los roles)

| Herramienta | Parámetros | Devuelve |
|---|---|---|
| `listar_features` | — | Features con todos sus campos |
| `ver_feature` | `feature: str` | Una Feature |
| `listar_stories` | `estado: str \| None`, `feature: str \| None`, `sprint: str \| None` | Stories que cumplen todos los filtros, ordenadas por prioridad y luego por id. Sin filtro de estado no se oculta ninguna (incluidas Dropped) |
| `ver_story` | `story: str` | Story con DoR por criterio, registros e historial |
| `ver_resumen` | — | Cantidad de stories por estado (los 11 estados, con 0 si no hay) |
| `listar_sprints` | — | Sprints |
| `ver_sprint` | `sprint: str` | Sprint, sus stories, `comprometido`, `capacity`, `disponible` |
| `ver_historial` | `story: str \| None`, `ceremonia: str \| None` | Entradas en orden, aceptadas y rechazadas |

## Stories

| Herramienta | Parámetros | Quién | Notas |
|---|---|---|---|
| `crear_story` | `feature`, `titulo`, `descripcion`, `criterios_aceptacion`, `tipo: str \| None`, `informacion_sensible: bool = False` | PO | Queda en Draft, prioridad 3, id `US-n` |
| `editar_story` | `story`, y al menos uno de: `titulo`, `descripcion`, `criterios_aceptacion`, `tipo`, `informacion_sensible`, `prioridad` | PO | Todo o nada. En Ready, cambiar `descripcion`/`criterios_aceptacion` la vuelve a Refining y borra el DoR. Desde Committed esos dos se rechazan |
| `estimar_story` | `story`, `story_points: int \| None`, `riesgo: int \| None` (al menos uno) | Dev Team | Story points fijos desde Committed |
| `registrar_dor` | `story`, `criterio: int`, `cumplido: bool`, `motivo: str` | Según `DUENOS_DOR` | Reemplaza el resultado anterior del criterio |
| `asignar_sprint` | `story`, `sprint: str` | SM o Dev Team | Sprint existente. Vaciar no está disponible desde Committed |
| `quitar_sprint` | `story` | SM o Dev Team | Se rechaza desde Committed |
| `tomar_story` | `story` | Dev Team | `asignada_a` = el agente que llama |
| `soltar_story` | `story` | Dev Team | Solo si la tiene asignada el que llama |
| `marcar_bloqueo` | `story`, `bloqueada: bool`, `motivo: str \| None` | Dev Team o SM | `motivo` obligatorio si `bloqueada` |
| `cambiar_estado` | `story`, `estado: str`, `motivo_excepcion_dor: str \| None` | Según la tabla de transiciones | El motivo solo se usa (y es obligatorio) en Refining → Committed |

## Registros

| Herramienta | Parámetros | Quién |
|---|---|---|
| `crear_registro` | `story`, `tipo: "riesgo" \| "dependencia" \| "action item"`, `descripcion`, `responsable` | Todos |
| `cerrar_registro` | `registro: str` | Todos |

## Sprints

| Herramienta | Parámetros | Quién |
|---|---|---|
| `crear_sprint` | `nombre`, `inicio: "AAAA-MM-DD"`, `fin: "AAAA-MM-DD"`, `capacity: int`, `sprint_goal: str \| None` | SM |
| `editar_sprint` | `sprint`, `capacity: int \| None`, `sprint_goal: str \| None` (al menos uno) | SM |

## Herramientas que NO existen (a propósito)

- Crear, editar o borrar Features (FR-008).
- Sacar una story de Dropped o de Done (FR-018b): `cambiar_estado` lo rechaza.
- Reiniciar, copiar o recuperar: son comandos de administración
  ([comandos-admin.md](comandos-admin.md)).

## Ejemplos de mensajes

- Éxito: `"Story US-3 movida de Prioritized a Refining."`
- Transición inválida: `"No se puede mover US-3 de Draft a Ready: esa transición no
  está permitida. Desde Draft solo se puede ir a Prioritized (PO) o a Dropped (PO)."`
- Rol: `"No se puede mover US-3 de Draft a Prioritized: esa transición la hace el PO, y vos sos Dev."`
- Condiciones: `"No se puede mover US-3 a Ready: faltan los criterios del DoR 5,
  7 y 8 y la story no tiene story points."`
- Estado final: `"US-3 está en Dropped, que es un estado final para los agentes. Recuperarla
  requiere una intervención humana."`
- Valor inválido: `"Story points inválidos: 4. Valores válidos: 1, 2, 3, 5, 8, 13, 21."`
- Sin identidad: `"Pedido rechazado: no se indicó qué agente lo hace. El programa del agente
  tiene que enviar su identidad."`
