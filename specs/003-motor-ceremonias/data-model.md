# Data Model: Motor de ceremonias y Backlog Refinement

Estructuras en memoria (dataclasses inmutables salvo la corrida, que el motor va completando) y
cómo se guardan. El formato de los archivos está en `contracts/agenda.md` y `contracts/acta.md`.

## Agenda

Sale de `ceremonias/<nombre>.yaml`. Se valida completa antes de arrancar (FR-009).

| Campo | Tipo | Reglas |
|---|---|---|
| `nombre` | str | Igual al nombre del archivo; minúsculas, números y guiones (forma parte del id) |
| `objetivo` | str | No vacío |
| `participantes` | tuple[str] | Ids de `config/equipo.yaml`, sin repetir, al menos 1 |
| `facilitador` | str | Id de un agente cuyo rol tenga `facilita` con esta ceremonia |
| `criterio_entrada` | CriterioEntrada | Ver abajo |
| `criterio_salida` | str | Texto para el acta y los agentes |
| `max_turnos` | int | ≥ 2 (uno reservado para el cierre) |
| `max_stories` | int | ≥ 1; requerido si hay un paso `por_story` |
| `pasos` | tuple[Paso] | Al menos 1; exactamente un `cierre`, y es el último |

**CriterioEntrada**: `estados: tuple[str]` (estados válidos del tablero) de donde salen las
candidatas. Si no hay ninguna, la corrida termina como `sin_candidatas` (FR-019).

## Paso

| Campo | Tipo | Reglas |
|---|---|---|
| `nombre` | str | No vacío, único dentro de su nivel |
| `tipo` | str | `exposicion`, `discusion`, `ronda_independiente`, `por_story`, `cierre` |
| `responsable` | str | Id de un participante de la agenda |
| `participantes` | tuple[str] | Subconjunto de los de la agenda, en el orden de los turnos. En `exposicion` y `cierre` es solo el responsable |
| `se_espera` | str | No vacío; texto que recibe el agente |
| `max_vueltas` | int | Solo `discusion`; ≥ 1. Turnos máximos = vueltas × participantes |
| `estimacion` | bool | Solo `ronda_independiente`; si es `true` aplica la regla de estimación (research R8) |
| `max_turnos` | int | Solo `por_story`; ≥ 1, turnos del bloque de cada story |
| `pasos` | tuple[Paso] | Solo `por_story`; al menos 1; no puede haber `por_story` ni `cierre` adentro |

El motor vuelve a leer las candidatas del tablero justo antes de entrar a un paso `por_story`
(research R9). El responsable del `cierre` tiene que ser el facilitador.

## Corrida

Estado de una ejecución. Se crea al aceptar el pedido y se completa evento a evento.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | str | `AAAA-MM-DD_HH-MM-SS_<nombre>`, hora local del SM |
| `ceremonia` | str | Nombre de la agenda |
| `participantes` | dict[str, str] | Id → nombre de cada participante, para que el acta se lea sola (y se pueda regenerar desde el JSON) |
| `inicio`, `fin` | datetime ISO 8601 | `fin` vacío mientras está en curso |
| `proveedor`, `modelo` | str | De `.env` del SM (un único proveedor por corrida, principio VI) |
| `limites` | dict | Los efectivos: `max_turnos`, `max_stories` (ya con `--stories`), por paso |
| `como_termino` | str | `en_curso` → `completa` / `timebox` / `sin_candidatas` / `interrumpida` |
| `motivo` | str \| None | Obligatorio si `interrumpida`; también explica `timebox` |
| `turnos_usados` | int | Nunca supera `limites.max_turnos` |
| `candidatas` | list[str] | Ids leídos del tablero (orden de prioridad) |
| `no_tratadas` | list[str] | Candidatas que no entraron por `max_stories` o timebox |
| `pasos` | list[RegistroPaso] | En orden de ejecución |
| `resultados` | list[ResultadoStory] | Uno por story discutida |
| `cierre` | Cierre | Resumen del SM |
| `cambios_tablero` | list[dict] | Entradas de `ver_historial(ceremonia=id)`, tal cual |

**Transiciones de `como_termino`**:

```text
en_curso ──(todos los pasos)────────────► completa
en_curso ──(límite de la ceremonia)─────► timebox        (el cierre igual se ejecuta)
en_curso ──(no hay candidatas)──────────► sin_candidatas (no hay turnos; solo acta)
en_curso ──(detener / se cae el SM / error)► interrumpida (con motivo)
en_curso ──(el SM arranca y la encuentra)──► interrumpida ("el SM se cerró sin terminar")
```

## RegistroPaso

| Campo | Tipo | Notas |
|---|---|---|
| `nombre`, `tipo` | str | Del paso |
| `story` | str \| None | Id de la story si el paso está dentro de un `por_story` |
| `turnos` | list[Turno] | En orden |
| `termino_por` | str | `completo`, `sin_aportes` (vuelta en la que todos pasaron), `limite_paso`, `limite_story`, `limite_ceremonia`, `no_ejecutado` |
| `estimacion` | Estimacion \| None | Solo en rondas con `estimacion: true` |

## Turno

| Campo | Tipo | Notas |
|---|---|---|
| `numero` | int | Global en la corrida (1, 2, 3…) |
| `agente` | str | Id |
| `resultado` | str | `hablo`, `paso`, `sin_respuesta`, `falla` |
| `texto` | str | Lo que dijo (sin secretos); en `sin_respuesta`/`falla`, el motivo |
| `momento` | datetime ISO 8601 | Al recibir la respuesta |
| `tipo` | str | `turno` o `registro` (pedido del motor para registrar la estimación final) |

## Estimacion

| Campo | Tipo | Notas |
|---|---|---|
| `rondas` | list[dict[str, int \| None]] | Por agente: valor válido o `None` (sin estimación) |
| `divergente` | bool | Distancia en la escala > 2 en la última ronda |
| `final` | int \| None | Regla de research R8 |
| `diferencia_anotada` | str \| None | Si siguió divergente tras re-estimar |
| `registrado_por` | str \| None | Agente al que se le pidió registrarla |

## ResultadoStory

Sale siempre del tablero (`ver_story`), al cerrar el bloque de la story y otra vez al final.

| Campo | Tipo | Notas |
|---|---|---|
| `story` | str | `US-n` |
| `titulo` | str | |
| `estado_final` | str | Estado del tablero |
| `story_points` | int \| None | |
| `dor` | dict[int, {cumplido, motivo, registrado_por}] | Criterios registrados |
| `criterios_faltantes` | list[int] | Del 1 al 10, no cumplidos o sin registrar |
| `pendiente` | str \| None | Subpasos no hechos por timebox |

## Cierre

| Campo | Tipo | Notas |
|---|---|---|
| `resumen` | str \| None | Texto del modelo del SM (decisiones y pendientes); `None` si no respondió |
| `disponible` | bool | `false` → el acta dice "resumen no disponible" y se arma con el tablero |

## Relaciones

```text
Agenda 1──* Paso (por_story 1──* Paso)
Corrida *──1 Agenda
Corrida 1──* RegistroPaso 1──* Turno
RegistroPaso 0..1── Estimacion
Corrida 1──* ResultadoStory  (story ↔ tablero)
Corrida 1──1 Cierre
Corrida 1──* cambios_tablero (historial del tablero filtrado por Corrida.id)
```

## Persistencia

- `actas/<id>/acta.json`: la corrida completa (`contracts/acta.md`), reescrita de forma atómica
  después de cada evento.
- `actas/<id>/acta.md`: la misma información, legible, generada desde el JSON.
- Nada en el tablero: el tablero ya guarda los cambios con el id de la ceremonia (spec 001/002).
