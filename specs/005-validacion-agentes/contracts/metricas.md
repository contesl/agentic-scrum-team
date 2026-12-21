# Contrato: `metricas.json` y `metricas.md`

## `metricas.json` (versión 1)

```json
{
  "version": 1,
  "cadena": "2026-12-06_11-32-30_cadena",
  "estado": "terminada",
  "eslabones_medidos": [0, 1, 2, 3, 4, 5, 6, 7],
  "eslabones_sin_medir": [],
  "codigo": {"commit": "d43c964…", "cambios_sin_commitear": false},
  "proveedor_modelo": ["compatible, gemini-3.5-flash-lite"],
  "stories": 2,
  "metricas": [
    {
      "id": "M1",
      "nombre": "Decisiones registradas en el tablero",
      "definicion": "Stories refinadas con al menos una edición de contenido del PO / stories refinadas.",
      "valor": 0.5,
      "aproximacion": false,
      "meta": {"tipo": "fija", "valor": 1.0, "sentido": "mayor"},
      "referencia": 0.0,
      "no_aplica": null,
      "detalle": {"US-1": 1, "US-2": 0}
    }
  ]
}
```

Reglas:

- Las siete métricas van siempre, en orden M1 a M7. `valor` es `null` y `no_aplica` lleva el motivo
  cuando no hay datos (por ejemplo, "no hubo Refinement terminado").
- `meta.tipo` es `fija` (M1, M5) o `relativa` (las demás, respecto de la corrida de referencia).
- `referencia` solo aparece si se midió con una cadena de referencia.
- `eslabones_sin_medir` lista los eslabones sin acta leida (cadena cortada o con actas que faltan);
  lista vacia si se midieron todos. Con `eslabones_medidos` cubre los ocho eslabones.
- `codigo` es `null` en las cadenas anteriores a la spec 005.
- El archivo no copia texto de los agentes salvo identificadores de stories y registros; se
  escribe igual con `ocultar`.

## `metricas.md`

Armado a partir del JSON, en español: encabezado con la cadena, el estado, el commit y el modelo;
una tabla `Métrica | Valor | Meta | Referencia`; una sección por métrica con su definición, el
detalle y, en M2 y M4, el aviso "aproximación: …". Si la cadena está cortada, una línea con los
eslabones que faltan.

## `comparacion.json` (versión 1)

Ver `data-model.md` §3. La conclusión de cada fila sale de comparar los rangos de los dos lados.
