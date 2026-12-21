# Medición de la cadena 2026-12-09_18-42-45_cadena

- **Estado**: terminada
- **Código**: 1c4247f
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Stories**: 3
- **Eslabones medidos**: 0, 1, 2, 3, 4, 5, 6, 7

| Métrica | Valor | Meta | Referencia |
|---|---|---|---|
| M1 — Decisiones registradas en el tablero | 0.00 | ≥ 1 (fija) | 0.00 |
| M2 — Criterios de aceptación con caso de error o límite | 1.00 | mayor es mejor (relativa) | 0.33 |
| M3 — DoR con variedad | 0.93 | mayor es mejor (relativa) | 0.97 |
| M4 — Registros duplicados | 0 | menor es mejor (relativa) | 0 |
| M5 — Contexto recortado | 0 | ≤ 0 (fija) | 6 |
| M6 — Segunda ronda del planning poker | no aplica | mayor es mejor (relativa) | 0.00 |
| M7 — Fundamentos sin cerrar | 1 | menor es mejor (relativa) | 3 |
| M3b.a — DoR verificado en el tablero | 1.00 | mayor es mejor (relativa) | 0.23 |
| M3b.b — Criterios de equipo hablados | 1.00 | mayor es mejor (relativa) | 0.00 |
| M3b.c — Criterio 9 hablado | 1.00 | mayor es mejor (relativa) | 0.00 |
| M4b — Pares candidatos a duplicado | 5 | sin meta | 5 |
| M8 — Preguntas del PO sin decidir | 0 | menor es mejor (relativa) | 2 |

## M1 — Decisiones registradas en el tablero

Stories refinadas con al menos una edición de contenido del PO (título, descripción o criterios de aceptación) sobre el total de stories refinadas.

Valor: 0.00

```json
{
  "por_story": {
    "US-1": 0,
    "US-3": 0,
    "US-2": 0
  },
  "refinadas": 3,
  "con_edicion": 0
}
```

## M2 — Criterios de aceptación con caso de error o límite

Stories con al menos un escenario ("Dado…") que describe un rechazo, un error o un valor límite, sobre el total de stories con criterios. Se detecta con una lista fija de palabras de proceso: es una aproximación y no entiende el sentido del escenario.

Valor: 1.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": {
      "escenarios": 1,
      "de_error_o_limite": 1
    },
    "US-2": {
      "escenarios": 1,
      "de_error_o_limite": 1
    },
    "US-3": {
      "escenarios": 1,
      "de_error_o_limite": 1
    }
  }
}
```

## M3 — DoR con variedad

Motivos del DoR distintos entre sí (texto normalizado) sobre el total de motivos de las stories refinadas, y cantidad de criterios marcados "no cumplido". Si cada story repite la misma frase para un criterio, el valor baja.

Valor: 0.93

```json
{
  "motivos_totales": 30,
  "motivos_distintos": 28,
  "no_cumplidos": 0,
  "repetidos": {
    "2": 2,
    "3": 2
  }
}
```

## M4 — Registros duplicados

Pares de riesgos, dependencias o action items con descripción casi igual (similitud de palabras de al menos 0,6): de la misma story dentro de una ceremonia, y de cualquier story entre ceremonias. Es una aproximación: no entiende el sentido.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 13,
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

Valor: no aplica
No aplica: todas las estimaciones fueron unánimes.

```json
{
  "estimadas": 3,
  "no_unanimes": 0,
  "con_segunda_ronda": 0,
  "por_story": {
    "US-1": [
      {
        "dev-ana": 5,
        "dev-bruno": 5,
        "qe": 5,
        "ta": 5
      }
    ],
    "US-3": [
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
        "dev-bruno": 3,
        "qe": 3,
        "ta": null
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
    "Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL."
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

Valor: 5
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 13,
  "pares": [
    {
      "registros": [
        "R-1",
        "R-10"
      ],
      "story": "US-1 / US-3",
      "similitud": 0.57,
      "tipo": "entre_ceremonias",
      "ceremonias": [
        3,
        7
      ]
    },
    {
      "registros": [
        "R-7",
        "R-9"
      ],
      "story": "US-2",
      "similitud": 0.5,
      "tipo": "dentro_de_la_ceremonia",
      "ceremonias": [
        3,
        3
      ]
    },
    {
      "registros": [
        "R-10",
        "R-11"
      ],
      "story": "US-3",
      "similitud": 0.71,
      "tipo": "dentro_de_la_ceremonia",
      "ceremonias": [
        7,
        7
      ]
    },
    {
      "registros": [
        "R-10",
        "R-13"
      ],
      "story": "US-3",
      "similitud": 0.57,
      "tipo": "dentro_de_la_ceremonia",
      "ceremonias": [
        7,
        7
      ]
    },
    {
      "registros": [
        "R-12",
        "R-13"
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

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "preguntas": [
    {
      "pregunta": "P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)",
      "situacion": "decidida"
    },
    {
      "pregunta": "P2: ¿En qué estado queda una cita creada a mano: \"pendiente\" o \"confirmada\"? (Dueño: PO)",
      "situacion": "decidida"
    },
    {
      "pregunta": "P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)",
      "situacion": "decidida"
    }
  ]
}
```
