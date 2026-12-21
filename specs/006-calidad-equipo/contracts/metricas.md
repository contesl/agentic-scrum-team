# Contrato: métricas nuevas de `equipo medir`

El comando y sus opciones no cambian. El informe suma, después de M7: `M3b.a`, `M3b.b`, `M3b.c`, `M4b`, `M8`. M1 a M7 quedan iguales. Sin datos, `valor` es nulo y `no_aplica` dice por qué.

## Formato de `logs/<agente>.log` (el actual)

```text
<fecha ISO> | <ceremonia> | <conversacion> | <tipo> | <contenido>
    <líneas de continuación, con 4 espacios>
```

Se usan solo las líneas con `conversacion` igual a `<ceremonia>/<agente>`:

- `recibido`: empieza un turno.
- `herramienta`: `<nombre> <argumentos en JSON>`, por ejemplo `ver_story {"story": "US-1"}`.
- `resultado`: la respuesta a la llamada anterior (`aceptado: ...` si valió).

## Métricas

| Id | Valor | Mejor | Cuenta |
|---|---|---|---|
| M3b.a | proporción de registros de DoR | mayor | el mismo agente llamó `ver_story` de esa story antes del registro, en ese turno o en su turno anterior |
| M3b.b | proporción de registros de criterios 1, 2, 3, 4, 6 y 9 | mayor | antes del registro, otro agente habló (no "Paso") nombrando el criterio, en un paso de DoR de esa story |
| M3b.c | proporción de stories refinadas | mayor | antes del registro del criterio 9, un turno de un paso de DoR de esa story lo menciona |
| M4b | cantidad de **pares candidatos** a duplicado | sin meta (se lee a mano) | contención de al menos 0,5 entre registros de ceremonias distintas, o de la misma story |
| M8 | cantidad de preguntas con dueño PO | menor | `sin decidir` más `pospuesta` al final de la cadena; "no aplica" si Fundamentos tuvo turnos fallidos |

- **Paso de DoR**: aquel cuyo nombre contiene "DoR" o "Definition of Ready".
- **Nombrar un criterio** (M3b.b): "criterio n" (también en una lista) o su palabra de proceso: 1 formato o user story; 2 prioridad; 3 valor; 4 estimación, story points o sprint; 6 dependencia; 9 demostrar, mostrar o Review.
- **M3b.c** usa solo las palabras del criterio 9.
- **M4b**: nombre en el informe, "Pares candidatos a duplicado". Es una cota superior: cada par lo confirma una persona. Incluye los pares de la misma story dentro de una ceremonia. Raíz de 5 letras, sin acentos ni palabras vacías (artículos, preposiciones y "riesgo", "técnico", "validar", "asegurar", "correctamente"). Su meta es de tipo `informativa`: el informe dice "sin meta" y la comparación concluye "se lee a mano", nunca "mejoró" o "empeoró".
- **Detalle**: M3b.a lista los registros sin verificar; M3b.b suma la cantidad de "no cumplido"; M4b lista los pares con sus ids; M8 lista cada pregunta con su situación.
- **Aproximación**: M3b.b, M3b.c, M4b y M8 se declaran como aproximaciones. La definición de M4b, que sale en el informe, dice: "detecta paráfrasis cercanas, no todas".
- **M8 no aplica**: si algún turno de la ceremonia de Fundamentos terminó en falla o sin respuesta, el valor es nulo, `no_aplica` dice "el documento de fundamentos puede haber perdido preguntas por fallas del servicio" y no cuenta como 0. Hoy es el caso de 2b.

Calibración: ver [research.md](../research.md) R5. Se detectan 3 de 4 duplicados de la corrida 1 (R-5, R-6, R-7; R-8 se escapa, máximo 0,38) y se exige cero falsos positivos solo en actas inventadas. En corridas reales hay falsos positivos conocidos (en 2b, R-6 con R-15: 0,78).
