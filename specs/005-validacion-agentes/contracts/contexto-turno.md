# Contrato: contexto del turno y resultado de `ver_story`

Amplía `specs/004-cadena-ceremonias/contracts/a2a-cadena.md` §2.

## Recorte del contexto

Cuando los bloques estáticos del turno pasan `MAX_CARACTERES_CONTEXTO` (por defecto 24000), se
recortan en este orden: `features`, `requerimientos`, `fundamentos`. Antes era al revés:
primero los fundamentos.

Marca que queda en el texto (sin mandar a ningún archivo, porque los agentes no pueden abrirlos):

| Bloque | Marca |
| --- | --- |
| `features` | `(recortado por el límite de contexto; leelo con ver_feature)` |
| `requerimientos` | `(recortado por el límite de contexto)` |
| `fundamentos` | `(recortado por el límite de contexto)` |

El acta de la corrida sigue registrando los bloques en `contexto_recortado`, y la métrica M5 los
cuenta.

## Bloques estáticos en un paso `documento` (H3)

Los bloques estáticos (`features`, `requerimientos`, `fundamentos`, `dor_faltante`) van solo en el
primer turno de cada agente. Excepción: el turno de un paso `documento` trae siempre `fundamentos`
(leído en ese momento) si la agenda lo declara en `contexto`; los demás bloques estáticos siguen la
regla de siempre.

## Fundamentos más recientes y Cierre (T051a)

Cuando la ceremonia escribe `fundamentos.md`, ese texto reemplaza a la copia de la cadena en los
turnos siguientes. El Cierre de esa agenda trae siempre el bloque `fundamentos`, lo declare o no
(ver `agenda.md`).

## Bloque `cerradas`

`## Stories ya cerradas en esta ceremonia`: una línea por story cerrada
(`- US-1 — <título>: <estado>, <N> story points`, y `; faltan los criterios del DoR 5 y 8` si
faltan). Va en todos los turnos (no es estático) y sin stories cerradas no aparece. Ver
`agenda.md`.

## `ver_story` en el agente

El programa de agente (no el tablero) acota el `historial` del resultado de `ver_story` antes de
dárselo al modelo:

- Conserva las últimas `MAX_ENTRADAS_HISTORIAL` entradas (por defecto 6; entero ≥ 1; sin límite si
  el historial es más corto).
- Si recorta, agrega al resultado un campo `historial_nota`:
  `historial: últimas N de M entradas; el resto con ver_historial(story="<id>")`.
- No toca los demás campos (`dor`, `registros`, criterios) ni el resultado de ninguna otra
  herramienta. `ver_historial` devuelve siempre todo lo que se le pide.
- El contrato MCP del tablero (spec 001) no cambia: el motor y el SM siguen leyendo `ver_story`
  completo por MCP.

Valor de `MAX_ENTRADAS_HISTORIAL` inválido: `MAX_ENTRADAS_HISTORIAL en .env no es válida
('<valor>'): tiene que ser un número entero, 1 o más.`
