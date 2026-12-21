# Data Model: Cadena de preparación del sprint

Amplía `specs/003-motor-ceremonias/data-model.md`. Todo son dataclasses (principio VII) en
`ceremonia/`; lo que se guarda va en JSON (UTF-8) dentro de `actas/`. El tablero no cambia.

## 1. Configuración de la cadena (`ceremonia/cadena.py`)

Se lee de `ceremonias/cadena.yaml` (formato en contracts/cadena-yaml.md). Inmutable.

**Parametros**

| Campo | Tipo | Por defecto | Validación |
| --- | --- | --- | --- |
| `max_stories_nuevas` | int | 6 | ≥ 1 |
| `integrantes_ejecucion` | int | 4 | ≥ 1 |
| `puntos_por_integrante` | int | 8 | ≥ 1 |
| `reserva` | int (porcentaje) | 25 | 20 a 25 |
| `duracion_sprint_dias` | int | 14 | ≥ 1 |
| `umbral_compuerta` | int (porcentaje) | 90 | 0 a 100 |
| `max_fallidos_seguidos` | int | 6 | ≥ 1 |

Derivado: `capacity = floor(integrantes_ejecucion × puntos_por_integrante × (100 − reserva) / 100)`,
tiene que ser ≥ 1.

**Eslabon** (configuración)

| Campo | Tipo | Validación |
| --- | --- | --- |
| `numero` | int | posición, desde 0 (0 = Fundamentos) |
| `ceremonia` | str | nombre con agenda válida en `ceremonias/` |
| `vuelta` | int | 1 o 2; 2 solo si la agenda tiene `segunda_vuelta` o no la necesita |
| `max_turnos` | int \| None | ≥ 2; reemplaza el de la agenda |
| `max_stories` | int \| None | ≥ 1; reemplaza el de la agenda (solo agendas con `por_story`). Es el "máximo de stories por Refinement" de FR-001 |

**ConfigCadena**: `parametros: Parametros`, `eslabones: tuple[Eslabon, ...]` (al menos uno; el
último tiene que ser `planning`; `compuerta` se evalúa antes de cada eslabón cuya agenda pida el
contexto `compuerta`).

Título de un eslabón para mostrar: nombre legible de la agenda + `#vuelta` si la ceremonia aparece
más de una vez (p. ej. "Backlog Refinement #2").

## 2. Agenda (cambios en `ceremonia/agenda.py`)

**CriterioEntrada**: `estados: tuple[str, ...]` (como antes) **o** `features: bool` (exactamente
uno de los dos).

**Agenda**, campos nuevos:

| Campo | Tipo | Regla |
| --- | --- | --- |
| `titulo` | str | nombre legible ("Backlog Refinement"); opcional, por defecto `nombre` |
| `contexto` | tuple[str, ...] | bloques de R4; por defecto vacío |
| `segunda_vuelta` | SegundaVuelta \| None | reemplaza `criterio_entrada` y/o `contexto` en la vuelta 2 |
| `max_stories_nuevas` | bool | si la agenda limita `crear_story` (usa el parámetro de la cadena) |

**Paso**, campos y tipos nuevos:

| Tipo | Campos propios | Reglas |
| --- | --- | --- |
| `documento` | `archivo` (str, nombre `.md` sin carpetas) | sin `participantes`; un solo turno del responsable |
| `pull` | `participantes`, `max_vueltas` | participantes del Dev Team (roles TA, QE, Dev); a lo sumo uno por agenda |

`TIPOS = (exposicion, discusion, ronda_independiente, por_story, cierre, documento, pull)`;
`documento` y `pull` no van dentro de un `por_story`.

## 3. Corrida (cambios en `ceremonia/acta.py`)

Campos nuevos de **Corrida** (todos con valor por defecto, así las actas de la spec 003 siguen
leyéndose):

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `cadena` | str \| None | id de la cadena, si la corrida es un eslabón |
| `vuelta` | int | 1 por defecto |
| `contexto_recortado` | list[str] | bloques recortados por el límite de contexto |
| `documento` | str \| None | archivo guardado por el paso `documento` (`fundamentos.md`) |
| `compuerta` | Compuerta \| None | si la agenda pidió el contexto `compuerta` |
| `sprint` | SprintPlanning \| None | solo Planning |
| `rechazos_motor` | list[RechazoMotor] | decisiones estructuradas que el motor no aceptó (pull) |

`como_termino` no cambia: `en_curso`, `completa`, `timebox`, `sin_candidatas`, `interrumpida`. El
corte por turnos fallidos seguidos es `interrumpida` con su motivo.

**ResultadoStory**, campos nuevos: `prioridad: int | None`, `motivo_dropped: str | None`.

**Turno.tipo**: se agrega `pull` (respuesta a un turno del paso pull) a `turno` y `registro`.

**Compuerta**

| Campo | Tipo |
| --- | --- |
| `candidatas` | int (stories de las Features no Dropped) |
| `listas` | int (en Ready) |
| `porcentaje` | float (0 si no hay candidatas) |
| `umbral` | int |
| `cumplida` | bool (`porcentaje > umbral`; False con 0 candidatas) |
| `faltan` | list[{story, titulo, estado, criterios_faltantes}] |

**SprintPlanning**

| Campo | Tipo |
| --- | --- |
| `a_crear` | {nombre, inicio, fin, capacity} (lo que el motor le pide al SM) |
| `id` | str \| None (sprint creado en la corrida, por el historial) |
| `capacity` | int \| None (del tablero) |
| `comprometido` | int (del tablero, `ver_sprint`) |
| `sprint_goal` | str \| None (del tablero) |
| `stories` | list[{story, titulo, story_points, excepcion_dor, motivo_excepcion_dor}] |
| `tomas` | list[{agente, story, aceptada: bool, motivo}] (decisiones del pull) |
| `capacity_superada` | bool |
| `incumplimientos` | list[str] (sin sprint, sin goal, capacity superada) |

**RechazoMotor**: `turno: int`, `agente: str`, `pedido: str`, `motivo: str`.

## 4. Estado de la cadena (`actas/<id_cadena>/cadena.json`)

**CorridaCadena**

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `version` | int | 1 |
| `id` | str | `AAAA-MM-DD_HH-MM-SS_cadena` |
| `estado` | str | `en_curso`, `cortada`, `terminada`, `descartada` |
| `config` | dict | copia de la `ConfigCadena` con la que arrancó (incluye `stories` del comando si se usó) |
| `requerimientos` | str | nombre del archivo original; la copia está en `requerimientos.md` |
| `features` | list[{id, titulo, prioridad}] | al iniciar |
| `eslabones` | list[EslabonCorrido] | uno por eslabón de la configuración, en orden |
| `tramos` | list[Tramo] | |
| `compuerta` | Compuerta \| None | la del Planning |
| `sprint` | SprintPlanning \| None | la del Planning |
| `pendiente` | list[{story, titulo, estado, criterios_faltantes}] | al terminar o cortar: stories no Dropped que no están comprometidas |
| `avisos` | list[str] | p. ej. proveedor o modelo distinto entre tramos |

**EslabonCorrido**

| Campo | Tipo |
| --- | --- |
| `numero`, `ceremonia`, `vuelta`, `titulo` | de la configuración |
| `estado` | `pendiente`, `en_curso`, `terminado`, `interrumpido` |
| `corridas` | list[str] (ids de las corridas, en orden; la última es la vigente) |
| `como_termino` | str \| None (el de la última corrida) |
| `motivo` | str \| None |
| `conteo` | dict[estado, int] \| None (del tablero, `ver_resumen`, al terminar el eslabón) |

**Tramo**: `numero: int`, `inicio: datetime`, `fin: datetime | None`,
`motivo_fin: str | None` (`terminada`, `detenida por el usuario`, `el modelo dejó de responder
(posible límite de uso del proveedor)`, `falla: <detalle>`, `el SM se cerró sin terminar`),
`proveedor: str`, `modelo: str`, `eslabones: list[int]`.

### Transiciones de estado

```text
(iniciar) ──► en_curso ──(último eslabón terminado)──► terminada
                 │
                 ├─(eslabón interrumpido / detener / SM cerrado)──► cortada
                 │                                                    │
                 │                     (continuar) ◄──────────────────┤
                 │                          │                         │
                 └──────────────────────────┘          (descartar) ───┴──► descartada
```

- Una sola cadena en `en_curso` en todo momento (y nada más corriendo en el SM).
- Una sola en `cortada`: iniciar otra se rechaza hasta continuarla o descartarla.
- `terminada` y `descartada` son finales.

**EslabonCorrido.estado**: `pendiente → en_curso → terminado` (completa, timebox o sin
candidatas) o `en_curso → interrumpido`; al continuar, un `interrumpido` vuelve a `en_curso` con
una corrida nueva.

## 5. Documento de fundamentos

Texto Markdown que escribe el TA en el paso `documento`. Se guarda en la carpeta del acta de su
corrida (`<id>/fundamentos.md`) y, en una cadena, se copia a `actas/<id_cadena>/fundamentos.md`.
Ambos con enmascarado de secretos. Si el eslabón de Fundamentos se repite al continuar, la copia de
la cadena se reemplaza por la de la última corrida.

## 6. Relaciones

```text
ConfigCadena 1──n Eslabon ──► Agenda (por nombre)
CorridaCadena 1──n EslabonCorrido 1──n Corrida (acta de la spec 003, en subcarpeta)
CorridaCadena 1──n Tramo
Corrida (Planning) 1──1 Compuerta, 1──1 SprintPlanning ──► sprint del tablero
Corrida ──► stories del tablero (ResultadoStory, leídos al cerrar)
```
