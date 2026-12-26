# Research: Retrospectiva de la preparación

Decisiones tomadas leyendo el código en la rama `009-controles-de-gobierno`. No queda ningún NEEDS CLARIFICATION.

## R1. Dónde viven las propuestas y las decisiones

**Decisión**:
- Las **propuestas** quedan en el acta de la retrospectiva (`acta.json` y `acta.md`), en estado "pendiente". El acta no cambia después: entra en las huellas de la cadena.
- Las **decisiones** se escriben en el historial del tablero (encadenado por hash) con `tablero.admin decision-propuesta`, como hoy `decision-cadena`, y además en `actas/<id_cadena>/decisiones.json`, que queda fuera de las huellas.

**Motivo**: el historial prueba quién decidió, pero `tablero.admin vaciar` (lo que se hace antes de otra corrida) lo borra. `decisiones.json` deja el registro junto a las actas. Escribir en el acta o en `cadena.json` rompería `equipo verificar`.

**Límite**: `decisiones.json` no está protegido por las huellas; la copia a prueba de alteraciones es la del historial, mientras no se vacíe el tablero. Se anota como riesgo residual de R-06 en `docs/registro-de-riesgos.md` (FR-022).

**Alternativas**: solo historial (se pierde al vaciar); reescribir el acta y recalcular huellas (deja de detectar alteraciones); estado en el tablero con herramientas nuevas (los agentes no deben decidir).

## R2. Salida estructurada de las propuestas

**Decisión**: bloques de texto con campos fijos, que el motor lee y valida, igual que `Tomo:` y `Estimación:`. Contrato en [contracts/agenda-y-salida.md](contracts/agenda-y-salida.md). Si el turno no deja ninguna propuesta leíble y no fue "Paso", el motor pide **una** corrección.

**Motivo**: las propuestas no cambian el tablero, así que no hace falta una herramienta nueva ni tocar permisos.

**Alternativas**: herramienta MCP `proponer_mejora` (más superficie y permisos para algo que no es del tablero); JSON libre (el modelo lo rompe más seguido).

## R3. Agenda, turnos y cuota

**Decisión**:

| Paso | Tipo | Quién | Turnos |
|---|---|---|---|
| Qué salió bien | `ronda_independiente` | los seis | 6 |
| Qué no salió bien | `ronda_independiente` | los seis | 6 |
| Qué cambiaríamos | `discusion`, 1 vuelta | los seis | 6 |
| Acciones | `propuestas` (tipo nuevo) | SM | 1 (+1 corrección) |
| Cierre | `cierre` | SM | 1 |

`max_turnos: 22`.

**Motivo**: las rondas independientes evitan que todos repitan lo del primero y no permiten consultas, que gastan pedidos. Un solo turno final del SM hace que el máximo de propuestas obligue a priorizar.

**Cuota (estimación, sin medir)**: 21 turnos a entre 1 y 2 pedidos son de 21 a 45 pedidos. Con la cadena de 3 stories (210 a 300) queda por debajo de 500. Se mide en la corrida real (SC-007).

## R4. Contexto que recibe el equipo

**Decisión**: cuatro bloques de contexto nuevos:

| Bloque | Contenido |
|---|---|
| `resumen` | Por eslabón (`E0`…): ceremonia, cómo terminó, turnos usados, turnos sin respuesta, rechazos y la parte "Pendiente" del cierre; compuerta y sprint |
| `metricas` | Id, nombre y valor de cada métrica de `medir` que tenga valor |
| `observaciones` | `O1`…, las comprobaciones del resultado |
| `archivos` | Rutas que se pueden proponer cambiar, con sus títulos de sección |

**Motivo**: las actas completas no entran (`MAX_CARACTERES_CONTEXTO`, 24000 por defecto). Sin `archivos`, los agentes inventarían rutas: no pueden abrir archivos.

**Límite**: el equipo ve un resumen de sus actas, no la conversación completa.

## R5. Observaciones antes del cierre

**Decisión**: separar de `comprobar_resultado_de` una función que solo devuelve la lista. El runner la llama antes del eslabón de la retrospectiva y la pasa en `EntradaEslabon`. El cierre sigue igual y es el único que cambia el estado de la cadena.

## R6. Solo lectura

**Decisión**: `tablero/servicio.ejecutar` rechaza toda escritura de un agente cuando la ceremonia del pedido termina en `_retrospectiva`. Todas las escrituras pasan por esa función.

**Motivo**: principio II. El encabezado `X-Ceremonia` lo pone el programa, no el modelo, y se propaga a las consultas entre agentes. El rechazo queda en el historial.

**Alternativa**: quitar las herramientas en el agente (lo impondría el cliente, no el sistema).

## R7. Posición y desactivación

**Decisión**: último eslabón de `ceremonias/cadena.yaml`, después de `planning`. Se desactiva **comentando su línea**; el comentario de al lado lo explica. `cargar_cadena` pasa a exigir: `planning` último, o penúltimo seguido de `retrospectiva`.

**Motivo**: datos antes que código (principio VII). Las cadenas viejas guardan su configuración y se continúan con ocho eslabones.

**Alternativa**: campo `activo: false` (código y casos de numeración que no hacen falta).

Correr `equipo ceremonia retrospectiva` suelta se rechaza: no tendría cadena que revisar.

## R8. Evidencia y validez, sin modelo

- **Evidencia válida**: al menos una referencia que exista: `E<n>` (acta de un eslabón terminado), id de métrica con valor, u `O<n>`. Si no, "sin evidencia".
- **No válida**: archivo que no está en la lista de `archivos`, o dueño que no es `sm`, `po`, `ta`, `qe` ni `dev`. No se puede aprobar.
- La sección es texto libre: no se valida.

## R9. Coincidencia con las debilidades conocidas (M9.a y M9.b)

**Decisión**: `validacion/debilidades.yaml` con, por cada fila de `docs/debilidades-agentes.md`, grupos de términos. Una propuesta válida y con evidencia coincide con `D<n>` si su problema o cambio contiene al menos un término de **cada** grupo, y cuenta para una sola debilidad: la que coincide con más términos (en un empate, la de número menor). El detalle lista todas las propuestas, coincidan o no, para leerlas a mano. Un test exige que el archivo y el registro tengan las mismas debilidades. Contrato en [contracts/metrica-m9.md](contracts/metrica-m9.md).

**Motivo**: es repetible y se puede discutir término por término. Los textos del registro son largos y con detalles de una corrida: compararlos por similitud daría un umbral que hoy no se puede calibrar.

**Regla**: el archivo se escribe y se commitea **antes** de la primera corrida real, para no ajustarlo al resultado.

**Actas y métricas por separado**: el equipo no ve el registro, pero sí ve métricas que se diseñaron a partir de esas debilidades. Por eso M9.a cuenta las debilidades sostenidas con al menos una referencia `E<n>` válida y M9.b las sostenidas solo con métricas u observaciones (las observaciones también son comprobaciones calculadas). SC-004 mira M9.a. El informe explica la diferencia.

**Límite**: una referencia `E<n>` prueba que el acta existe, no que diga lo que afirma la propuesta, y una propuesta puede citar un acta y haber partido de una métrica. La coincidencia se confirma a mano.

## R10. Número de spec e identificador de métrica

La hoja de ruta de `docs/diseno.md` asigna hoy el 010 a Jira y reserva M9 para "Feature verificada". Esta spec toma **010** y **M9** (M9.a y M9.b); en la hoja de ruta, Jira queda sin número y la otra métrica pasa a "número a asignar".

## R11. M5 y la retrospectiva

**Decisión**: M5 excluye el eslabón `retrospectiva`. Sus respuestas cortadas y bloques recortados salen aparte en `metricas.md` (y en `metricas.json`).

**Motivo**: M5 sumaría una ceremonia que las corridas anteriores no tienen y dejaría de ser comparable. Las otras métricas no cambian: la retrospectiva no refina, no estima ni escribe en el tablero.

