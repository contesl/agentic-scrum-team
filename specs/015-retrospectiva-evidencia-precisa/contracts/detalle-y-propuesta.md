# Contrato: el detalle de señales y el bloque de propuesta

## El bloque de contexto `detalle`

Texto plano, después de "Métricas" y "Observaciones". Una señal por ítem, con su código:

```text
Detalle de las señales
M4b — Pares candidatos a duplicado: 2
  M4b·par1: R-4 (eslabón 3, Backlog Refinement) y R-6 (eslabón 7, Sprint Planning), US-3,
    similitud 0.5. Se atribuye al eslabón 7 (el registro posterior).
    R-4: «<texto del registro>»
    R-6: «<texto del registro>»
  M4b·par2: R-6 y R-7 (eslabón 7, Sprint Planning), US-3, similitud 0.67.
M3 — DoR con variedad: 0.93
  - criterio 2: motivo repetido «…» — eslabón 3 (Backlog Refinement #1), US-1, turno 45 (dev-ana)
O1 — <motivo> (eslabón <n>)
Quedaron afuera por el tope: <lista>      ← solo si no entró todo
```

Cada métrica sobre el umbral informa dónde está en `detalle["donde"]`, una lista de lugares
`{que, eslabon, story, turno, agente, registro}` que sale de su propio cálculo (los pares de M4 y
M4b traen `registros` y `ceremonias`). El detalle los imprime sin interpretar:
`- <que> — eslabón <n> (<título>), <story>, turno <n> (<agente>), registro <id>`. Una métrica
sobre el umbral sin ubicación se imprime como «Sin ubicación», se anota en `faltantes` y no
sostiene ninguna propuesta; una prueba falla si eso pasa con las cadenas reales o si una métrica
nueva no calcula su ubicación. Los valores con decimales van a dos cifras.

Reglas: solo señales sobre el umbral de la retrospectiva (M1, M2, M3, M3b y M6 por debajo de 1; M4,
M5, M7, M8 y M4b por encima de 0) y las observaciones; textos de registros acotados; turnos como
`turno 12 (Dev Ana)`; ningún término de debilidades; orden fijo.

## El bloque `Propuesta:`

```text
Propuesta:
Problema: <qué se vio>
Evidencia principal: <una sola referencia, por ejemplo M4b·par2>
Evidencia: <apoyo: E3, M3, O1>
Cambio: <…>
Archivo: <ruta de la lista>
Sección: <…>
Dueño: <sm | po | ta | qe | dev>
```

`Evidencia principal` es nueva. Sin ella la propuesta entra marcada «evidencia no coincide: sin
evidencia principal». Las demás reglas del bloque (campos obligatorios, máximo, archivo y dueño
admitidos) no cambian.

## Salida de la regla

`no_valida` = `evidencia no coincide: <motivo>`; motivos posibles: `sin evidencia principal`,
`<ref> es de <ceremonias> y el archivo es de <ceremonia>`, `<ref> no tiene turnos ni registros de <rol>`.
