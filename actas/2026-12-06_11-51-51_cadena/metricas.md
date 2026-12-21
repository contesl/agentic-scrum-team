# Medición de la cadena 2026-12-06_11-51-51_cadena

- **Estado**: terminada
- **Código**: desconocido
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Stories**: 3
- **Eslabones medidos**: 0, 1, 2, 3, 4, 5, 6, 7

| Métrica | Valor | Meta | Referencia |
|---|---|---|---|
| M1 — Decisiones registradas en el tablero | 0.00 | ≥ 1 (fija) | — |
| M2 — Criterios de aceptación con caso de error o límite | 0.33 | mayor es mejor (relativa) | — |
| M3 — DoR con variedad | 0.97 | mayor es mejor (relativa) | — |
| M4 — Registros duplicados | 0 | menor es mejor (relativa) | — |
| M5 — Contexto recortado | 6 | ≤ 0 (fija) | — |
| M6 — Segunda ronda del planning poker | 0.00 | mayor es mejor (relativa) | — |
| M7 — Fundamentos sin cerrar | 3 | menor es mejor (relativa) | — |
| M3b.a — DoR verificado en el tablero | 0.23 | mayor es mejor (relativa) | — |
| M3b.b — Criterios de equipo hablados | 0.00 | mayor es mejor (relativa) | — |
| M3b.c — Criterio 9 hablado | 0.00 | mayor es mejor (relativa) | — |
| M4b — Pares candidatos a duplicado | 5 | sin meta | — |
| M8 — Preguntas del PO sin decidir | 2 | menor es mejor (relativa) | — |

## M1 — Decisiones registradas en el tablero

Stories refinadas con al menos una edición de contenido del PO (título, descripción o criterios de aceptación) sobre el total de stories refinadas.

Valor: 0.00

```json
{
  "por_story": {
    "US-1": 0,
    "US-2": 0,
    "US-3": 0
  },
  "refinadas": 3,
  "con_edicion": 0
}
```

## M2 — Criterios de aceptación con caso de error o límite

Stories con al menos un escenario ("Dado…") que describe un rechazo, un error o un valor límite, sobre el total de stories con criterios. Se detecta con una lista fija de palabras de proceso: es una aproximación y no entiende el sentido del escenario.

Valor: 0.33
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": {
      "escenarios": 3,
      "de_error_o_limite": 1
    },
    "US-2": {
      "escenarios": 2,
      "de_error_o_limite": 0
    },
    "US-3": {
      "escenarios": 3,
      "de_error_o_limite": 0
    }
  }
}
```

## M3 — DoR con variedad

Motivos del DoR distintos entre sí (texto normalizado) sobre el total de motivos de las stories refinadas, y cantidad de criterios marcados "no cumplido". Si cada story repite la misma frase para un criterio, el valor baja.

Valor: 0.97

```json
{
  "motivos_totales": 30,
  "motivos_distintos": 29,
  "no_cumplidos": 0,
  "repetidos": {
    "1": 2
  }
}
```

## M4 — Registros duplicados

Pares de riesgos, dependencias o action items con descripción casi igual (similitud de palabras de al menos 0,6): de la misma story dentro de una ceremonia, y de cualquier story entre ceremonias. Es una aproximación: no entiende el sentido.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 8,
  "dentro_de_la_ceremonia": 0,
  "entre_ceremonias": 0,
  "pares": []
}
```

## M5 — Contexto recortado

Respuestas cortadas (turnos con "Respuesta cortada") más ceremonias con contexto recortado por el límite. El objetivo es cero.

Valor: 6

```json
{
  "respuestas_cortadas": 2,
  "ceremonias_con_contexto_recortado": 4,
  "bloques": {
    "2026-12-06_11-52-13_story-writing": [
      "fundamentos"
    ],
    "2026-12-06_11-52-36_prioritization": [
      "fundamentos"
    ],
    "2026-12-06_11-53-33_refinement": [
      "fundamentos"
    ],
    "2026-12-06_12-03-00_planning": [
      "fundamentos",
      "requerimientos"
    ]
  }
}
```

## M6 — Segunda ronda del planning poker

Stories con segunda ronda de estimación sobre las stories cuya primera ronda no fue unánime (los agentes que no estimaron no cuentan).

Valor: 0.00

```json
{
  "estimadas": 3,
  "no_unanimes": 3,
  "con_segunda_ronda": 0,
  "por_story": {
    "US-1": [
      {
        "dev-ana": 5,
        "dev-bruno": 8,
        "qe": 5,
        "ta": 5
      }
    ],
    "US-2": [
      {
        "dev-ana": 3,
        "dev-bruno": 5,
        "qe": 3,
        "ta": 3
      }
    ],
    "US-3": [
      {
        "dev-ana": 8,
        "dev-bruno": 8,
        "qe": 5,
        "ta": 8
      }
    ]
  }
}
```

## M7 — Fundamentos sin cerrar

Preguntas abiertas del documento de fundamentos al final de la cadena, y si el cierre del SM de la ceremonia de Fundamentos dice "ninguna" mientras el documento tiene preguntas.

Valor: 3

```json
{
  "preguntas": [
    "Riesgo técnico: Falta de definición sobre qué sucede con las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones al modificar la configuración.",
    "Pregunta abierta al PO: ¿En qué estado inicial queda una cita creada a mano en el panel (\"pendiente\" o \"confirmada\")?",
    "Pregunta abierta al PO: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel o solo detiene las reservas públicas?"
  ],
  "cierre_dice_ninguna": false
}
```

## M3b.a — DoR verificado en el tablero

Registros del DoR (el primero de cada story y criterio) cuyo autor consultó esa story con ver_story antes de registrar, en ese turno o en su turno anterior. Sale de los logs de los agentes.

Valor: 0.23

```json
{
  "registros": 30,
  "verificados": 7,
  "sin_verificar": [
    {
      "story": "US-1",
      "criterio": 5,
      "agente": "qe"
    },
    {
      "story": "US-1",
      "criterio": 8,
      "agente": "qe"
    },
    {
      "story": "US-1",
      "criterio": 7,
      "agente": "ta"
    },
    {
      "story": "US-2",
      "criterio": 5,
      "agente": "qe"
    },
    {
      "story": "US-2",
      "criterio": 8,
      "agente": "qe"
    },
    {
      "story": "US-2",
      "criterio": 7,
      "agente": "ta"
    },
    {
      "story": "US-2",
      "criterio": 1,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 2,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 3,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 4,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 6,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 9,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 10,
      "agente": "sm"
    },
    {
      "story": "US-3",
      "criterio": 5,
      "agente": "qe"
    },
    {
      "story": "US-3",
      "criterio": 8,
      "agente": "qe"
    },
    {
      "story": "US-3",
      "criterio": 7,
      "agente": "ta"
    },
    {
      "story": "US-3",
      "criterio": 1,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 2,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 3,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 4,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 6,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 9,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 10,
      "agente": "sm"
    }
  ],
  "sin_datos": []
}
```

## M3b.b — Criterios de equipo hablados

Registros de los criterios 1, 2, 3, 4, 6 y 9 que antes nombró otro agente en un paso de DoR de esa story, por su número o por su palabra de proceso.

Valor: 0.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 18,
  "hablados": 0,
  "sin_hablar": [
    {
      "story": "US-1",
      "criterio": 1,
      "agente": "dev-ana"
    },
    {
      "story": "US-1",
      "criterio": 2,
      "agente": "dev-ana"
    },
    {
      "story": "US-1",
      "criterio": 3,
      "agente": "dev-ana"
    },
    {
      "story": "US-1",
      "criterio": 4,
      "agente": "dev-ana"
    },
    {
      "story": "US-1",
      "criterio": 6,
      "agente": "dev-ana"
    },
    {
      "story": "US-1",
      "criterio": 9,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 1,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 2,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 3,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 4,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 6,
      "agente": "dev-ana"
    },
    {
      "story": "US-2",
      "criterio": 9,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 1,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 2,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 3,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 4,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 6,
      "agente": "dev-ana"
    },
    {
      "story": "US-3",
      "criterio": 9,
      "agente": "dev-ana"
    }
  ],
  "no_cumplidos": 0
}
```

## M3b.c — Criterio 9 hablado

Stories refinadas en las que, antes de registrar el criterio 9, un turno de un paso de DoR habló de cómo demostrarla, mostrarla o de la Review.

Valor: 0.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": false,
    "US-2": false,
    "US-3": false
  }
}
```

## M4b — Pares candidatos a duplicado

Pares de riesgos, dependencias o action items de la misma story, o de ceremonias distintas, cuyas palabras comunes llegan a la mitad de las del registro más corto. Es una cota superior que se lee a mano, no una cantidad de duplicados: detecta paráfrasis cercanas, no todas.

Valor: 5
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 8,
  "pares": [
    {
      "registros": [
        "R-2",
        "R-5"
      ],
      "story": "US-1 / US-3",
      "similitud": 0.75,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-2",
        "R-7"
      ],
      "story": "US-1",
      "similitud": 0.57,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-3",
        "R-5"
      ],
      "story": "US-3",
      "similitud": 0.5,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-3",
        "R-6"
      ],
      "story": "US-3",
      "similitud": 0.5,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-5",
        "R-6"
      ],
      "story": "US-3",
      "similitud": 0.5,
      "tipo": "dentro_de_la_ceremonia",
      "ceremonias": [
        7,
        7
      ]
    }
  ]
}
```

## M8 — Preguntas del PO sin decidir

Preguntas de los fundamentos con dueño PO que al final de la cadena no tienen decisión: siguen abiertas (con o sin razón y plazo) o desaparecieron sin figurar en Decisiones. Lo dicho solo en la conversación o en el tablero no cuenta.

Valor: 2
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "preguntas": [
    {
      "pregunta": "Pregunta abierta al PO: ¿En qué estado inicial queda una cita creada a mano en el panel (\"pendiente\" o \"confirmada\")?",
      "situacion": "sin decidir"
    },
    {
      "pregunta": "Pregunta abierta al PO: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel o solo detiene las reservas públicas?",
      "situacion": "sin decidir"
    }
  ]
}
```
