# Contrato: mensajes A2A de la cadena

Amplía `specs/003-motor-ceremonias/contracts/a2a-ceremonia.md`. Sin la metadata nueva, nada
cambia.

## 1. Cadena (comando → SM)

Mensaje al SM; el texto no se usa (lo exige A2A).

| Metadata | Tipo | Reglas |
| --- | --- | --- |
| `cadena` | str | `iniciar`, `continuar`, `descartar` o `detener` |
| `requerimientos` | str | solo con `iniciar`; contenido del archivo, no vacío, ≤ `MAX_CARACTERES_CONTEXTO` |
| `requerimientos_archivo` | str | solo con `iniciar`; nombre del archivo (para el acta) |
| `stories` | int | opcional, solo con `iniciar`, ≥ 1 (research R23) |

**Respuestas (texto, inmediatas)**:

| Acción | Respuesta |
| --- | --- |
| `iniciar` | `Cadena iniciada: <id>\nActa: actas/<id>/` |
| `continuar` | `Cadena continuada: <id> (desde el eslabón <n>: <título>)\nActa: actas/<id>/` |
| `descartar` | `Cadena <id> descartada.` |
| `detener` | `Cadena <id> detenida. Acta: actas/<id>/` o `No hay ninguna cadena en curso.` |

**Errores** (`InvalidParams`, en español, sin iniciar nada):

| Caso | Mensaje |
| --- | --- |
| No es el SM | `Solo el Scrum Master facilita ceremonias.` |
| Valor de `cadena` inválido | `'cadena' tiene que ser iniciar, continuar, descartar o detener.` |
| `cadena.yaml` o agenda inválidas | mensajes de contracts/cadena-yaml.md |
| Algo en curso | `Ya hay una cadena en curso: <id>. …` o `Ya hay una ceremonia en curso: <id>. …` |
| Pendiente al iniciar | `Hay una cadena sin terminar: <id> (cortada en el eslabón <n>: <título>). Continuala con: uv run python -m equipo cadena continuar, o descartala con: uv run python -m equipo cadena descartar` |
| Nada que continuar o descartar | `No hay ninguna cadena sin terminar.` |
| Sin Feature | `El tablero no tiene ninguna Feature. Cargala con: uv run python -m tablero.admin cargar-feature <archivo>` |
| Requerimientos vacíos | `El archivo de requerimientos técnicos está vacío.` |
| Participantes caídos | `No están levantados: …` (como la spec 003, uniendo los participantes de todos los eslabones) |

`equipo ceremonia --detener` (metadata `detener_ceremonia`) durante una cadena detiene la ceremonia
en curso y, con ella, la cadena (queda cortada).

## 2. Turnos: contexto de la ceremonia

El texto del turno de la spec 003 suma, después de "Qué se espera", cuando la agenda declara
contexto:

```text
Vuelta: 2 de la cadena <id_cadena>            [solo si vuelta 2]

Contexto de la ceremonia:
## Features
F-1 — <título> (prioridad 2-High)
<texto de la Feature>
## Requerimientos técnicos dados
<texto>
## Fundamentos técnicos
<texto> [(recortado: el texto completo está en actas/<id_cadena>/fundamentos.md)]
## Backlog
- US-1 — <título>: Refining, prioridad 2, 3 story points
## Lo que les falta (DoR)
- US-1 — <título>: criterio 5 (no cumplido: <motivo>), criterio 8 (sin registrar). Pendiente del Refinement: <texto>
## Compuerta
3 de 4 candidatas en Ready (75 %): no se cumplió (umbral: más del 90 %).
Faltan: US-4 — <título> (Refining; criterios 5, 8).
## Sprint
A crear: Sprint 1, del 2026-12-07 al 2026-12-20, capacity 24.
[o] S-1 Sprint 1: capacity 24, comprometido 8, disponible 16. Stories: US-1 (5), US-2 (3).
```

Los bloques `features`, `requerimientos`, `fundamentos` y `dor_faltante` van solo en el primer
turno de cada agente en la corrida; `backlog`, `compuerta` y `sprint`, en todos (research R4). Un
bloque sin datos no aparece (ni su título); si ninguno tiene datos, tampoco aparece "Contexto de la
ceremonia:".

## 3. Turno de pull (SM → Dev Team)

Texto del turno con el contexto `sprint` y `backlog`, y como última instrucción:

```text
Respondé con una línea "Tomo: US-n" para tomar una story en Ready que entre en lo
que queda de capacity, o "Tomo: US-n — excepción DoR: <motivo>" para una en Refining con story
points, si el equipo decide incluirla igual. No la asignes vos: el sistema te pide registrarla.
Si no tomás ninguna, respondé exactamente: Paso.
```

Rechazo (en el siguiente turno del mismo agente y en el acta): `No se tomó US-n: <motivo>.`, con
motivo `no existe`, `no está en Ready`, `no tiene story points`, `no entra en lo
que queda de capacity (quedan 3, tiene 5)`, `falta el motivo de la excepción DoR` o `ya está en el
sprint`.

Registro (turno `registro`, mismo agente):
`Asigná US-n al sprint S-1 con asignar_sprint y pasala a Committed con cambiar_estado.`
[+ ` Usá motivo_excepcion_dor: "<motivo>".`]

## 4. Máximo de stories nuevas (SM → PO)

En los turnos del PO en una agenda con `max_stories_nuevas: true`, la metadata lleva
`"max_stories_nuevas": <k>` (entero ≥ 0, lo que queda del máximo). El agente:

- ejecuta `crear_story` como mucho `k` veces en ese mensaje; las siguientes devuelven al modelo
  `Se alcanzó el máximo de stories nuevas de esta ceremonia (<máximo>).` sin llamar al tablero;
- si rechazó alguna, agrega al final de su respuesta:
  `(Sistema: se rechazaron <n> pedidos de crear_story por el máximo de stories nuevas.)`.

Un valor que no es entero ≥ 0 es `InvalidParams`:
`'max_stories_nuevas' tiene que ser un número entero, 0 o más.`
