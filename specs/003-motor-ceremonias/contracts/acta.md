# Contrato: acta de una corrida (`actas/<id>/`)

Dos archivos con la misma información, en UTF-8, en español y sin secretos (el texto pasa por el
enmascarado del registro de la spec 002). Se reescriben de forma atómica después de cada evento
(research R7). Modelo de datos: `data-model.md`.

## `acta.json`

Para procesar después (validación de la spec 005, comparación del experimento). Claves en español
sin acentos; `version` permite cambiar el formato más adelante.

```json
{
  "version": 1,
  "id": "2026-12-05_10-30-00_refinement",
  "ceremonia": "refinement",
  "objetivo": "...",
  "participantes": {"po": "Product Owner", "sm": "Scrum Master", "...": "..."},
  "inicio": "2026-12-05T10:30:00-03:00",
  "fin": "2026-12-05T11:05:12-03:00",
  "proveedor": "compatible",
  "modelo": "gemini-...",
  "limites": {"max_turnos": 60, "max_stories": 1, "por_story_max_turnos": 30,
              "pasos": {"Ajuste de candidatas": {"max_vueltas": 2}}},
  "como_termino": "completa",
  "motivo": null,
  "turnos_usados": 38,
  "candidatas": ["US-2", "US-3"],
  "no_tratadas": ["US-3"],
  "pasos": [
    {
      "nombre": "Aclaración", "tipo": "discusion", "story": "US-2",
      "termino_por": "sin_aportes",
      "turnos": [
        {"numero": 12, "agente": "po", "tipo": "turno", "resultado": "hablo",
         "texto": "...", "momento": "2026-12-05T10:41:03-03:00"}
      ],
      "estimacion": null
    },
    {
      "nombre": "Estimación (planning poker)", "tipo": "ronda_independiente", "story": "US-2",
      "termino_por": "completo",
      "turnos": ["..."],
      "estimacion": {"rondas": [{"dev-ana": 2, "dev-bruno": 8, "qe": 5, "ta": null}],
                     "divergente": true, "final": 8,
                     "diferencia_anotada": "Dev Ana 2, Dev Bruno 8", "registrado_por": "dev-ana"}
    }
  ],
  "resultados": [
    {"story": "US-2", "titulo": "...", "estado_final": "Ready",
     "story_points": 8,
     "dor": {"5": {"cumplido": true, "motivo": "...", "registrado_por": "qe"}},
     "criterios_faltantes": [], "pendiente": null}
  ],
  "cierre": {"disponible": true, "resumen": "Decisiones: ... Pendiente: ..."},
  "cambios_tablero": [ {"...": "entradas de ver_historial(ceremonia=id), tal cual"} ]
}
```

Mientras la corrida sigue: `fin: null`, `como_termino: "en_curso"`.

## `acta.md`

Secciones en este orden:

1. `# Acta: <ceremonia> — <id>`
2. **Datos de la corrida**: ceremonia, objetivo, inicio, fin, proveedor y modelo, límites, turnos
   usados, cómo terminó (y motivo).
3. **Resultado por story** (tabla): story, título, estado final, story points, criterios del DoR
   faltantes. Después, las stories no tratadas y por qué.
4. **Decisiones y pendiente**: el resumen del SM, o `Resumen no disponible: el Scrum Master no
   respondió. El resultado de arriba sale del tablero.`
5. **Conversación**: un subtítulo por paso (`## Paso 3.1 — Aclaración — US-2`, con cómo terminó) y
   un renglón por turno: `**#12 Product Owner**: texto`, `**#13 Dev Ana**: _(pasó)_`,
   `**#14 Dev Bruno**: _(no respondió: <motivo>)_`, `**#15 QE**: _(falla: <motivo>)_`. En la
   estimación, además, la tabla de valores por ronda y el valor final.
6. **DoR por story**: criterio, cumplido o no, motivo y quién lo registró.
7. **Cambios en el tablero**: tabla del historial filtrado por la ceremonia, en orden: momento,
   agente, acción, story, detalle, `aceptado` o `rechazado: <motivo>`.

Una corrida `sin_candidatas` tiene solo las secciones 1, 2 y un párrafo: `No hubo stories en
Prioritized ni Refining: no se discutió ninguna.`
