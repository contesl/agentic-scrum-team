# Contrato: agenda y salida de las propuestas

## Agenda `ceremonias/retrospectiva.yaml`

```yaml
nombre: retrospectiva
facilitador: sm
participantes: [sm, po, dev-ana, dev-bruno, qe, ta]
criterio_entrada: {features: true}
contexto: [resumen, metricas, observaciones, archivos]
max_turnos: 22
max_propuestas: 3
pasos: []   # los de research R3
```

Reglas de validación: un paso `propuestas` lleva `responsable` y `se_espera`, sin `participantes`; hay a lo sumo uno; no va dentro de `por_story`; `max_propuestas` es un entero de 1 o más.

## Lo dicho en los pasos anteriores

Cada turno muestra solo lo dicho en su paso. En una agenda con un paso `propuestas`, los turnos de `discusion` y de `propuestas` suman lo dicho en los pasos anteriores (en el primer turno de cada agente en ese paso). Sin esto, el SM escribiría las propuestas sin haber oído las rondas.

## Respuesta del paso `propuestas`

Un bloque por propuesta, hasta el máximo:

```text
Propuesta:
Problema: <qué se vio>
Evidencia: <E3, M2, O1 — una o más, separadas por coma>
Cambio: <qué texto se agregaría o cambiaría>
Archivo: <ruta de la lista "Archivos">
Sección: <título de la sección o nombre del paso de la agenda>
Dueño: <sm | po | ta | qe | dev>
```

Si no hay ninguna mejora que proponer: `Paso`.

| Caso | Resultado |
|---|---|
| Falta `Problema`, `Cambio`, `Archivo`, `Sección` o `Dueño` | el bloque no entra; queda en los rechazos del motor |
| Falta `Evidencia` o ninguna referencia existe | entra, marcada "sin evidencia" |
| Archivo o dueño no admitido | entra, marcada "no válida" |
| Más bloques que el máximo | entran los primeros; se cuenta cuántos quedaron fuera |
| Habló y no quedó ninguna | el motor pide una corrección, una sola vez |

Los nombres de campo se leen sin distinguir mayúsculas ni acentos. El texto de un campo puede seguir en varias líneas hasta el campo siguiente.

## Tablero durante la retrospectiva

Toda escritura de un agente con `X-Ceremonia` terminada en `_retrospectiva` se rechaza con: "La retrospectiva es de solo lectura: no se cambian stories, sprints ni registros." El rechazo queda en el historial. Las lecturas funcionan igual.
