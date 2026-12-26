# Contrato: métricas M9.a y M9.b y `validacion/debilidades.yaml`

## M9.a y M9.b — Debilidades conocidas que el equipo encontró

| Id | Nombre | Valor: debilidades distintas del registro que coinciden con… |
|---|---|---|
| M9.a | Debilidades conocidas, con evidencia de actas | alguna propuesta que cita al menos un acta (`E<n>`) válida |
| M9.b | Debilidades conocidas, solo con métricas u observaciones | propuestas con evidencia, ninguna de las cuales cita un acta válida |

- **Cada propuesta cuenta a lo sumo una vez**, para la debilidad con la que coinciden más términos (todos los términos distintos hallados); en un empate, la de número menor. Las demás coincidencias no suman: `metricas.md` las lista como "También se parece a".
- **Las propuestas no válidas no cuentan** en M9.a ni en M9.b, tengan o no evidencia; `metricas.md` las lista aparte como "no válida, no cuenta".
- Son disjuntas: una debilidad sostenida de las dos formas cuenta solo en M9.a. Las propuestas sin evidencia no cuentan en ninguna.
- **Meta**: informativas, sin número. `aproximacion: true`: se leen a mano. SC-004 se cumple con M9.a de 1 o más, confirmada a mano.
- **Sin datos**: la cadena no tiene retrospectiva terminada.
- **Detalle**: en M9.a y M9.b, las coincidencias de su grupo como `{debilidad, propuesta, evidencia, terminos, problema}`; en M9.a, además, `propuestas`: las válidas de la corrida con su grupo (`actas`, `sin_actas` o `sin_evidencia`), `coincide_con` (una debilidad o `null`) y `tambien_se_parece_a`, para ver también las que no coincidieron; y `no_validas`: `{propuesta, motivo, problema}`. `metricas.md` muestra las dos listas en M9.a, una línea por propuesta.
- El equipo no las recibe en su contexto.

### La diferencia, como la dice el informe

Las definiciones salen en `metricas.md`. Texto:

- **M9.a**: "Las métricas que ve el equipo se diseñaron a partir de las debilidades conocidas. Aquí cuentan solo las propuestas que además citan un acta, que es lo más cercano a haber visto el problema. Que el acta exista no prueba que diga lo que la propuesta afirma: se lee a mano."
- **M9.b**: "Propuestas que se apoyan solo en métricas u observaciones ya calculadas. Muestran que el equipo leyó la medición, no que haya encontrado la debilidad. No cuentan para SC-004."

## M5 y la retrospectiva

M5 no cuenta el eslabón `retrospectiva`; su definición lo dice. `metricas.json` suma `retrospectiva: {respuestas_cortadas, bloques_recortados}` (`null` si no hay retrospectiva), y `metricas.md` lo muestra en la sección "Contexto de la retrospectiva (no entra en M5)".

## `validacion/debilidades.yaml`

```yaml
D5:
  grupos:
  - [definition of ready, dor]
  - [en bloque, sin verificar, formulari]
```

- Coincide si el texto `problema + cambio`, en minúsculas y sin acentos, contiene al menos un término de cada grupo. Un término de una palabra matchea al principio de una palabra (`formulari` matchea "formularia"). Un término de 3 letras o menos matchea la palabra entera (`dor` no matchea "dorado" ni "indoor").
- Cada debilidad lleva al menos dos grupos.
- Ningún término contiene a otro de la misma debilidad, para que una palabra no cuente dos veces; un test lo exige.
- Están todas las filas de `docs/debilidades-agentes.md`, salvo las de estado "no es un defecto" y D22 (registrada después de la corrida real, con los términos ya fijos); un test lo exige.
- No es conocimiento de ningún rol: los agentes no lo leen.
