# Data model: Retrospectiva de la preparación

## Propuesta (en `acta.json` de la retrospectiva)

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto | `P1`, `P2`, … en el orden de la respuesta |
| `problema` | texto | obligatorio |
| `evidencia` | lista de textos | referencias tal como vinieron (`E3`, `M2`, `O1`); puede estar vacía |
| `cambio` | texto | obligatorio |
| `archivo` | texto | ruta relativa al repositorio |
| `seccion` | texto | obligatorio, libre |
| `duenio` | texto | rol en minúsculas |
| `sin_evidencia` | booleano | ninguna referencia existe (research R8) |
| `no_valida` | texto o null | motivo: archivo o dueño no admitido |
| `detalles` | objeto | cada referencia → a qué se refiere (eslabón y su acta, métrica u observación), al momento de la retrospectiva |

El acta, `propuestas ver` y la sección "Propuestas de la retrospectiva" de `resumen.md` muestran cada referencia con su detalle. El resumen no lleva `problema`, `cambio` ni `seccion`.

Para M9.a y M9.b, una propuesta con evidencia es "con actas" si al menos una de sus referencias `E<n>` es válida. Se calcula al medir; no se guarda.

El acta no guarda el estado: toda propuesta nace pendiente.

`Corrida` suma `propuestas: list | None` (None en las demás ceremonias) y `propuestas_fuera: int` (las que no entraron por el máximo). `acta.md` muestra la sección "Propuestas" solo cuando `propuestas` no es None. Las actas anteriores se leen igual.

## Decisión (historial del tablero y `decisiones.json`)

Historial: `agente` y `rol` del usuario, `accion` = `aprobar_propuesta` o `descartar_propuesta`, `elemento` = id de la cadena, `pedido` = `{cadena, corrida, propuesta, motivo}`, `intervencion_humana: true`.

`actas/<id_cadena>/decisiones.json`:

```json
{"version": 1, "decisiones": [
  {"corrida": "…_retrospectiva", "propuesta": "P1", "decision": "descartada",
   "motivo": "…", "quien": "usuario", "momento": "2026-12-26T10:00:00-03:00"}
]}
```

## Estados de una propuesta

```text
pendiente ──aprobar──▶ aprobada
pendiente ──descartar (con motivo)──▶ descartada
```

- Una decisión es final. Repetir la misma no escribe otra; la contraria se rechaza.
- Una propuesta `no_valida` solo se puede descartar.
- El estado que se muestra sale de `decisiones.json`. El historial es la prueba y es quien impide la decisión contraria; si el archivo falta, repetir la decisión lo repone.
- Solo se decide sobre la última corrida del eslabón, y solo si ese eslabón está terminado.

## Cambios en lo existente

| Elemento | Cambio |
|---|---|
| `Agenda` | tipo de paso `propuestas`; campo `max_propuestas` (obligatorio si hay un paso de ese tipo); contextos `resumen`, `metricas`, `observaciones`, `archivos` |
| `DatosContexto` | esos cuatro bloques, como textos ya armados |
| `EntradaEslabon` | `observaciones` (lista), solo para la retrospectiva |
| `cadena.yaml` | noveno eslabón `{ceremonia: retrospectiva, vuelta: 1}` |
| Huellas | `decisiones.json` queda fuera |
| `cadena.json` | sin cambios de formato |
| `metricas.json` | clave `retrospectiva: {respuestas_cortadas, bloques_recortados}`, `null` si no la hay |
