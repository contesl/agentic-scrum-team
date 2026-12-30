# Medición de la cadena 2026-12-30_13-31-04_cadena

- **Estado**: terminada
- **Código**: 5aad0dd
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Stories**: 3
- **Eslabones medidos**: 0, 1, 2, 3, 4, 5, 6, 7, 8

| Métrica | Valor | Meta | Referencia |
|---|---|---|---|
| M1 — Decisiones registradas en el tablero | 0.00 | ≥ 1 (fija) | — |
| M2 — Criterios de aceptación con caso de error o límite | 0.00 | mayor es mejor (relativa) | — |
| M3 — DoR con variedad | 0.90 | mayor es mejor (relativa) | — |
| M4 — Registros duplicados | 0 | menor es mejor (relativa) | — |
| M5 — Contexto recortado | 0 | ≤ 0 (fija) | — |
| M6 — Segunda ronda del planning poker | no aplica | mayor es mejor (relativa) | — |
| M7 — Fundamentos sin cerrar | 0 | menor es mejor (relativa) | — |
| M3b.a — DoR verificado en el tablero | 1.00 | mayor es mejor (relativa) | — |
| M3b.b — Criterios de equipo hablados | 1.00 | mayor es mejor (relativa) | — |
| M3b.c — Criterio 9 hablado | 1.00 | mayor es mejor (relativa) | — |
| M4b — Pares candidatos a duplicado | 0 | sin meta | — |
| M8 — Preguntas del PO sin decidir | 0 | menor es mejor (relativa) | — |
| M9.a — Debilidades conocidas, con evidencia de actas | 0 | sin meta | — |
| M9.b — Debilidades conocidas, solo con métricas u observaciones | 0 | sin meta | — |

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
  "con_edicion": 0,
  "donde": [
    {
      "que": "ninguna edición de contenido del PO",
      "eslabon": 3,
      "story": "US-1",
      "turno": 33,
      "agente": "po"
    },
    {
      "que": "ninguna edición de contenido del PO",
      "eslabon": 3,
      "story": "US-2",
      "turno": 63,
      "agente": "po"
    },
    {
      "que": "ninguna edición de contenido del PO",
      "eslabon": 3,
      "story": "US-3",
      "turno": 93,
      "agente": "po"
    }
  ]
}
```

## M2 — Criterios de aceptación con caso de error o límite

Stories con al menos un escenario ("Dado…") que describe un rechazo, un error o un valor límite, sobre el total de stories con criterios. Se detecta con una lista fija de palabras de proceso: es una aproximación y no entiende el sentido del escenario.

Valor: 0.00
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "por_story": {
    "US-1": {
      "escenarios": 1,
      "de_error_o_limite": 0
    },
    "US-2": {
      "escenarios": 1,
      "de_error_o_limite": 0
    },
    "US-3": {
      "escenarios": 1,
      "de_error_o_limite": 0
    }
  },
  "donde": [
    {
      "que": "1 escenarios, ninguno de error o límite",
      "eslabon": 1,
      "story": "US-1",
      "turno": 1,
      "agente": "po"
    },
    {
      "que": "1 escenarios, ninguno de error o límite",
      "eslabon": 1,
      "story": "US-2",
      "turno": 1,
      "agente": "po"
    },
    {
      "que": "1 escenarios, ninguno de error o límite",
      "eslabon": 1,
      "story": "US-3",
      "turno": 1,
      "agente": "po"
    }
  ]
}
```

## M3 — DoR con variedad

Motivos del DoR distintos entre sí (texto normalizado) sobre el total de motivos de las stories refinadas, y cantidad de criterios marcados "no cumplido". Si cada story repite la misma frase para un criterio, el valor baja.

Valor: 0.90

```json
{
  "motivos_totales": 30,
  "motivos_distintos": 27,
  "no_cumplidos": 0,
  "repetidos": {
    "4": 2,
    "10": 3
  },
  "donde": [
    {
      "que": "criterio 4: motivo repetido «La story está estimada con 5 story points y cabe adecuadamente en el sprint.»",
      "eslabon": 3,
      "story": "US-1",
      "turno": 38,
      "agente": "dev-bruno"
    },
    {
      "que": "criterio 4: motivo repetido «La story está estimada con 5 story points y cabe adecuadamente en el sprint.»",
      "eslabon": 3,
      "story": "US-3",
      "turno": 98,
      "agente": "dev-bruno"
    },
    {
      "que": "criterio 10: motivo repetido «Hay personas disponibles para trabajarla en el equipo.»",
      "eslabon": 3,
      "story": "US-1",
      "turno": 39,
      "agente": "sm"
    },
    {
      "que": "criterio 10: motivo repetido «Hay personas disponibles para trabajarla en el equipo.»",
      "eslabon": 3,
      "story": "US-2",
      "turno": 69,
      "agente": "sm"
    },
    {
      "que": "criterio 10: motivo repetido «Hay personas disponibles para trabajarla en el equipo.»",
      "eslabon": 3,
      "story": "US-3",
      "turno": 99,
      "agente": "sm"
    }
  ]
}
```

## M4 — Registros duplicados

Pares de riesgos, dependencias o action items con descripción casi igual (similitud de palabras de al menos 0,6): de la misma story dentro de una ceremonia, y de cualquier story entre ceremonias. Es una aproximación: no entiende el sentido.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 10,
  "dentro_de_la_ceremonia": 0,
  "entre_ceremonias": 0,
  "pares": []
}
```

## M5 — Contexto recortado

Respuestas cortadas (turnos con "Respuesta cortada") más ceremonias con contexto recortado por el límite. El objetivo es cero. No cuenta la retrospectiva.

Valor: 0

```json
{
  "respuestas_cortadas": 0,
  "ceremonias_con_contexto_recortado": 0,
  "bloques": {},
  "donde": []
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
    "US-2": [
      {
        "dev-ana": 3,
        "dev-bruno": 3,
        "qe": 3,
        "ta": 3
      }
    ],
    "US-3": [
      {
        "dev-ana": 5,
        "dev-bruno": 5,
        "qe": 5,
        "ta": 5
      }
    ]
  },
  "donde": []
}
```

## M7 — Fundamentos sin cerrar

Preguntas abiertas del documento de fundamentos al final de la cadena, y si el cierre del SM de la ceremonia de Fundamentos dice "ninguna" mientras el documento tiene preguntas.

Valor: 0

```json
{
  "preguntas": [],
  "cierre_dice_ninguna": false,
  "donde": []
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
  "sin_datos": [],
  "donde": []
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
  "donde": [],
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
    "US-2": true,
    "US-3": true
  },
  "donde": []
}
```

## M4b — Pares candidatos a duplicado

Pares de riesgos, dependencias o action items de la misma story, o de ceremonias distintas, cuyas palabras comunes llegan a la mitad de las del registro más corto. Es una cota superior que se lee a mano, no una cantidad de duplicados: detecta paráfrasis cercanas, no todas.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "registros": 10,
  "pares": [],
  "textos": {
    "R-1": "Verificar compatibilidad del formato de almacenamiento de horarios y días con el esquema MySQL existente de la versión anterior.",
    "R-2": "Riesgo de cobertura de pruebas: asegurar pruebas E2E con Selenium para la configuración de huecos semanales y sus cambios de duración.",
    "R-3": "Asegurar que la consulta de huecos disponibles verifique de forma eficiente los periodos de vacaciones y el estado global de vacaciones en la base de datos MySQL.",
    "R-4": "Riesgo de pruebas: asegurar cobertura de casos donde los periodos de vacaciones solapan con citas existentes.",
    "R-5": "Asegurar el cumplimiento estricto de la protección de datos personales (nombres y teléfonos de pacientes) en consultas y almacenamiento en MySQL.",
    "R-6": "Riesgo de pruebas: asegurar el enmascaramiento y la seguridad de datos personales de pacientes durante las operaciones CRUD de citas.",
    "R-7": "Riesgo de negocio: si la psicóloga no revisa sus citas existentes tras cambiar la disponibilidad, pueden quedar solapadas con los nuevos huecos.",
    "R-8": "Riesgo técnico: validación correcta del solape de turnos incluyendo automáticamente el tiempo de descanso configurado por modalidad en la BD MySQL.",
    "R-9": "Riesgo de calidad: la validación de solapamientos con descanso debe probarse exhaustivamente con escenarios límite en US-1 y US-3.",
    "R-10": "Dependencia técnica: US-3 requiere que la lógica de cálculo de huecos y validación de disponibilidad y vacaciones de US-1 y US-2 esté implementada para asegurar el correcto filtrado de turnos al crear citas a mano."
  }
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
  ],
  "donde": []
}
```

## M9.a — Debilidades conocidas, con evidencia de actas

Las métricas que ve el equipo se diseñaron a partir de las debilidades conocidas. Aquí cuentan solo las propuestas que además citan un acta, que es lo más cercano a haber visto el problema. Que el acta exista no prueba que diga lo que la propuesta afirma: se lee a mano.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

- P1 (actas): sin coincidencia.
- P2 (actas): sin coincidencia.

```json
{
  "coincidencias": [],
  "propuestas": [
    {
      "propuesta": "P1",
      "grupo": "actas",
      "coincide_con": null,
      "tambien_se_parece_a": []
    },
    {
      "propuesta": "P2",
      "grupo": "actas",
      "coincide_con": null,
      "tambien_se_parece_a": []
    }
  ],
  "no_validas": []
}
```

## M9.b — Debilidades conocidas, solo con métricas u observaciones

Propuestas que se apoyan solo en métricas u observaciones ya calculadas. Muestran que el equipo leyó la medición, no que haya encontrado la debilidad. No cuentan para SC-004.

Valor: 0
Aproximación: se calcula con palabras o similitud de texto; no entiende el sentido, y la lectura cualitativa la hace una persona.

```json
{
  "coincidencias": []
}
```

## Contexto de la retrospectiva (no entra en M5)

- Respuestas cortadas: 0
- Bloques recortados: ninguno
