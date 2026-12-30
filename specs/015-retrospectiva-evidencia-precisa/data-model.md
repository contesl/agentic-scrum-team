# Modelo de datos: Retrospectiva con evidencia precisa

## Ubicación (en memoria, dentro de `Revision`)

Para cada código citable (`E<n>`, `M…`, `M4b·par<n>`, `O<n>`):

| Campo | Qué es |
|---|---|
| `codigo` | `E3`, `M4b·par1`… (el que cita el equipo) |
| `eslabones` | números de eslabón a los que se atribuye la señal (para un par de M4b: el del registro posterior) |
| `ceremonias` | nombre de la ceremonia de cada eslabón |
| `roles` | ids de agente con turnos o registros en la señal |
| `story` | story de la señal, si tiene |
| `registros` | ids y texto de los registros (R-n) |
| `turnos` | (número de turno, agente) del acta |
| `referencia` | línea precisa citable: `M4b·par1: R-4 y R-6, eslabón 7 (Sprint Planning)…` |

`Revision` suma `detalle: str` (el texto del bloque), `ubicaciones: dict[str, Ubicacion]` y
`omitidas: list[str]` (señales que no entraron en el tope).

## Propuesta (spec 010, ampliada)

| Campo | Cambio |
|---|---|
| `evidencia_principal: str` | nuevo: la referencia declarada; vacío si no la declaró |
| `no_valida: str \| None` | puede traer ahora `evidencia no coincide: <motivo>`, junto con los motivos que ya existían |

La marca se muestra como `no válida (evidencia no coincide: …)`; una propuesta no válida solo se
puede descartar y no cuenta para M9 (comportamiento existente).

## Acta de la retrospectiva

`propuestas[].evidencia_principal` y la línea «Evidencia principal» en `acta.md`. Las actas
anteriores (sin el campo) se leen igual: se muestra vacío y no se re-evalúan.
