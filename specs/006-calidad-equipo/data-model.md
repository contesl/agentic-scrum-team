# Data model: spec 006

Datos que lee la medición. Nada se escribe en `actas/` salvo el informe, como hoy.

## Turno de un agente (acta + log)

| Campo | Origen |
|---|---|
| ceremonia, número, agente, paso, story, resultado, texto | `acta.json` |
| llamadas, en orden (herramienta y argumentos) | `logs/<agente>.log` |

El turno n del agente en el acta (por número) corresponde al evento `recibido` n de la conversación `<ceremonia>/<agente>`. Si las cantidades no coinciden, sus llamadas quedan desconocidas.

## Registro de DoR

story, criterio (1 a 10), agente, turno, cumplido, motivo, `verificado` (sí, no o desconocido), `hablado` (solo criterios 1, 2, 3, 4, 6 y 9). Se toma el primer `registrar_dor` aceptado de cada story y criterio en la cadena.

## Registro del tablero (M4b)

id (R-n), ceremonia (eslabón), story, tipo, descripción. Sale de `cambios_tablero` con `crear_registro` aceptado.

## Pregunta con dueño (M8)

| Campo | Regla |
|---|---|
| numero | `P<n>` si lo tiene |
| texto | viñeta de "Preguntas abiertas y riesgos" |
| dueno | `(Dueño: PO)` o "al PO" |
| situacion | `decidida`, `pospuesta` o `sin decidir` |

Si la ceremonia de Fundamentos tuvo turnos fallidos, M8 no se calcula.

Dos versiones son la misma pregunta si comparten el número o la mitad de las palabras.

Transiciones: `sin decidir` → `pospuesta` (sigue abierta con "se decide en ... porque falta ...") → `decidida` (sale de las abiertas y figura en "Decisiones").

## Debilidad

Sin cambios de columnas. `Métrica` admite además `M3b`, `M4b` y `M8`.
