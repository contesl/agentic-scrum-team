# Contrato: agendas (cambios a la spec 004)

Amplía `specs/004-cadena-ceremonias/contracts/agenda.md`. Lo que no se nombra no cambia.

## Campo nuevo

```yaml
segunda_ronda_desde: 1     # opcional, entero ≥ 1; por defecto 3
```

Distancia mínima, en posiciones de la escala de story points (1, 2, 3, 5, 8, 13, 21), entre el
valor más bajo y el más alto de la primera ronda para abrir la segunda. Con 1, cualquier diferencia
la abre; con 3 (por defecto) solo una distancia de 3 posiciones o más (el comportamiento de las
specs 003 y 004). Solo tiene sentido si la agenda tiene un paso `ronda_independiente` con
`estimacion: true`; en otra agenda es un error: `<ruta>: 'segunda_ronda_desde' necesita un paso de
estimación.` Un valor inválido da: `<ruta>: 'segunda_ronda_desde' tiene que ser un número entero, 1
o más.`

## Qué hace el motor

1. Primera ronda independiente (sin ver a los demás).
2. Si la distancia entre el más bajo y el más alto es ≥ `segunda_ronda_desde`: una vuelta de
   discusión (quien estimó más bajo y más alto explican; los demás pueden agregar) y una segunda
   ronda. Una sola ronda extra.
3. Valor final: el más votado; ante empate, el mayor. Si después de la segunda ronda la distancia
   sigue siendo mayor a 2 posiciones, el máximo y la diferencia anotada (regla de la spec 003, sin
   cambio).
4. El acta de la estimación guarda las rondas, como hoy.

## Bloque de contexto nuevo: `cerradas`

Se suma a la lista de la spec 004 (`features`, `requerimientos`, `fundamentos`, `backlog`,
`dor_faltante`, `compuerta`, `sprint`). Una línea por story cerrada en la corrida, en cada turno:

```text
## Stories ya cerradas en esta ceremonia
- US-1 — <título>: Ready, 5 story points
- US-2 — <título>: Refining, 5 story points; faltan los criterios del DoR 5 y 8
```

Sin stories cerradas, el bloque no aparece. Solo se declara en agendas con `por_story`
(`refinement.yaml`); en otra agenda es un error: `<ruta>: el contexto 'cerradas' necesita un paso
por_story.`

## `refinement.yaml`

Suma `segunda_ronda_desde: 1` y `cerradas` a su `contexto`. `ceremonias/cadena.yaml`: el eslabón de
Refinement pasa a `max_turnos: 160`.

## Paso `Actualizar fundamentos` (M5)

`refinement.yaml` y `story-writing.yaml` terminan, antes del Cierre, con un paso `Actualizar
fundamentos`: tipo `documento`, a cargo del TA, `archivo: fundamentos.md`. Así los fundamentos se
actualizan una vez, con todo lo decidido, y no en medio de la ceremonia.

## Pasos `documento` finales y el timebox (H2)

Un paso `documento` que está entre el último paso y el Cierre se reserva igual que el Cierre: si
`max_turnos` se agota, el timebox corta los pasos anteriores (`limite_ceremonia`, `no_ejecutado`)
pero ese paso y el Cierre se ejecutan. `disponibles()` descuenta los turnos reservados. Un paso
`documento` que no está al final (por ejemplo, el de `fundamentos.yaml`, seguido de otros pasos) no
se reserva.

## Bloque `fundamentos` en el turno de un paso `documento` (H3)

El turno de un paso `documento` trae siempre el bloque `fundamentos` (leído en ese momento) si la
agenda lo declara en `contexto`, aunque no sea el primer turno del agente en la corrida. Ver
`contexto-turno.md`.

## Bloque `fundamentos` en el Cierre (T051a, D7)

En una agenda con un paso `documento` que escribe `fundamentos.md`, el turno del Cierre trae siempre
el bloque `fundamentos`, aunque la agenda no lo declare: el documento escrito en la ceremonia o, si
no se escribió, la copia de la cadena. Sin ninguno de los dos, el bloque no aparece.
