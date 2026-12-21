# Medición de la cadena 2026-12-10_17-56-35_cadena

- **Estado**: terminada
- **Código**: 1405c0d
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Stories**: 3
- **Eslabones medidos**: 0, 1, 2, 3, 4, 5, 6, 7

| Métrica | Valor | Meta | Referencia |
|---|---|---|---|
| M1 — Decisiones registradas en el tablero | 1.00 | ≥ 1 (fija) | 0.00 |
| M2 — Criterios de aceptación con caso de error o límite | 0.67 | mayor es mejor (relativa) | 1.00 |
| M3 — DoR con variedad | 1.00 | mayor es mejor (relativa) | 0.93 |
| M4 — Registros duplicados | 0 | menor es mejor (relativa) | 0 |
| M5 — Contexto recortado | 0 | ≤ 0 (fija) | 0 |
| M6 — Segunda ronda del planning poker | 1.00 | mayor es mejor (relativa) | — |
| M7 — Fundamentos sin cerrar | 1 | menor es mejor (relativa) | 1 |
| M3b.a — DoR verificado en el tablero | 1.00 | mayor es mejor (relativa) | 1.00 |
| M3b.b — Criterios de equipo hablados | 1.00 | mayor es mejor (relativa) | 1.00 |
| M3b.c — Criterio 9 hablado | 1.00 | mayor es mejor (relativa) | 1.00 |
| M4b — Pares candidatos a duplicado | 4 | sin meta | 5 |
| M8 — Preguntas del PO sin decidir | 0 | menor es mejor (relativa) | 0 |

## M1 — Decisiones registradas en el tablero

Stories refinadas con al menos una edición de contenido del PO (título, descripción o criterios de aceptación) sobre el total de stories refinadas.

Valor: 1.00

```json
{
  "por_story": {
    "US-1": 1,
    "US-3": 1,
    "US-2": 1
  },
  "refinadas": 3,
  "con_edicion": 3
}
```

## M2 — Criterios de aceptación con caso de error o límite

Stories con al menos un escenario ("Dado…") que describe un rechazo, un error o un valor límite, sobre el total de stories con criterios. Se detecta con una lista fija de palabras de proceso: es una aproximación y no entiende el sentido del escenario.

Valor: 0.67
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": {
      "escenarios": 2,
      "de_error_o_limite": 0
    },
    "US-2": {
      "escenarios": 2,
      "de_error_o_limite": 2
    },
    "US-3": {
      "escenarios": 3,
      "de_error_o_limite": 1
    }
  }
}
```

## M3 — DoR con variedad

Motivos del DoR distintos entre sí (texto normalizado) sobre el total de motivos de las stories refinadas, y cantidad de criterios marcados "no cumplido". Si cada story repite la misma frase para un criterio, el valor baja.

Valor: 1.00

```json
{
  "motivos_totales": 30,
  "motivos_distintos": 30,
  "no_cumplidos": 0,
  "repetidos": {}
}
```

## M4 — Registros duplicados

Pares de riesgos, dependencias o action items con descripción casi igual (similitud de palabras de al menos 0,6): de la misma story dentro de una ceremonia, y de cualquier story entre ceremonias. Es una aproximación: no entiende el sentido.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 12,
  "dentro_de_la_ceremonia": 0,
  "entre_ceremonias": 0,
  "pares": []
}
```

## M5 — Contexto recortado

Respuestas cortadas (turnos con "Respuesta cortada") más ceremonias con contexto recortado por el límite. El objetivo es cero.

Valor: 0

```json
{
  "respuestas_cortadas": 0,
  "ceremonias_con_contexto_recortado": 0,
  "bloques": {}
}
```

## M6 — Segunda ronda del planning poker

Stories con segunda ronda de estimación sobre las stories cuya primera ronda no fue unánime (los agentes que no estimaron no cuentan).

Valor: 1.00

```json
{
  "estimadas": 3,
  "no_unanimes": 3,
  "con_segunda_ronda": 3,
  "por_story": {
    "US-1": [
      {
        "dev-ana": 3,
        "dev-bruno": 5,
        "qe": 5,
        "ta": 5
      },
      {
        "dev-ana": 5,
        "dev-bruno": 5,
        "qe": 5,
        "ta": 5
      }
    ],
    "US-3": [
      {
        "dev-ana": 5,
        "dev-bruno": 8,
        "qe": 8,
        "ta": 8
      },
      {
        "dev-ana": 8,
        "dev-bruno": 8,
        "qe": 8,
        "ta": 8
      }
    ],
    "US-2": [
      {
        "dev-ana": 3,
        "dev-bruno": 5,
        "qe": 3,
        "ta": 3
      },
      {
        "dev-ana": 3,
        "dev-bruno": 3,
        "qe": 3,
        "ta": 3
      }
    ]
  }
}
```

## M7 — Fundamentos sin cerrar

Preguntas abiertas del documento de fundamentos al final de la cadena, y si el cierre del SM de la ceremonia de Fundamentos dice "ninguna" mientras el documento tiene preguntas.

Valor: 1

```json
{
  "preguntas": [
    "Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera."
  ],
  "cierre_dice_ninguna": false
}
```

## M3b.a — DoR verificado en el tablero

Registros del DoR (el primero de cada story y criterio) cuyo autor consultó esa story con ver_story antes de registrar, en ese turno o en su turno anterior. Sale de los logs de los agentes.

Valor: 1.00

```json
{
  "registros": 30,
  "verificados": 30,
  "sin_verificar": [],
  "sin_datos": []
}
```

## M3b.b — Criterios de equipo hablados

Registros de los criterios 1, 2, 3, 4, 6 y 9 que antes nombró otro agente en un paso de DoR de esa story, por su número o por su palabra de proceso.

Valor: 1.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 18,
  "hablados": 18,
  "sin_hablar": [],
  "no_cumplidos": 0
}
```

## M3b.c — Criterio 9 hablado

Stories refinadas en las que, antes de registrar el criterio 9, un turno de un paso de DoR habló de cómo demostrarla, mostrarla o de la Review.

Valor: 1.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": true,
    "US-3": true,
    "US-2": true
  }
}
```

## M4b — Pares candidatos a duplicado

Pares de riesgos, dependencias o action items de la misma story, o de ceremonias distintas, cuyas palabras comunes llegan a la mitad de las del registro más corto. Es una cota superior que se lee a mano, no una cantidad de duplicados: detecta paráfrasis cercanas, no todas.

Valor: 4
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 12,
  "pares": [
    {
      "registros": [
        "R-4",
        "R-10"
      ],
      "story": "US-3",
      "similitud": 0.6,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-4",
        "R-12"
      ],
      "story": "US-3",
      "similitud": 0.6,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-9",
        "R-12"
      ],
      "story": "US-3",
      "similitud": 0.5,
      "tipo": "dentro_de_la_ceremonia",
      "ceremonias": [
        7,
        7
      ]
    },
    {
      "registros": [
        "R-10",
        "R-12"
      ],
      "story": "US-3",
      "similitud": 0.67,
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

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "preguntas": [
    {
      "pregunta": "P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)",
      "situacion": "decidida"
    },
    {
      "pregunta": "P2: ¿En qué estado queda una cita creada a mano (\"pendiente\" o \"confirmada\")? (Dueño: PO)",
      "situacion": "decidida"
    },
    {
      "pregunta": "P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)",
      "situacion": "decidida"
    }
  ]
}
```
