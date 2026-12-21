# Research: spec 006

Fuentes: actas y logs de las corridas `2026-12-06_11-51-51_cadena` (1), `2026-12-07_13-39-09_cadena` (2a) y `2026-12-08_11-21-34_cadena` (2b). Los números salen de un prototipo de lectura, sin modelo.

## R1. Qué pasa en el paso del DoR

- **Hallazgo**: en 9 de 9 pasos, Dev Ana registra sus seis criterios en un turno y Dev Bruno pasa. Ana consulta `ver_story` en casi todos los casos de 2a y 2b, pero solo en una story de la corrida 1.
- **Decisión**: separar en revisión cruzada, criterio 9 y registro con reparto fijo.
- **Alternativas**: reforzar el texto (ya se hizo en la 005 y no alcanzó); impedir `registrar_dor` según el paso (código sin causa demostrada).

## R2. Consultas al tablero

- **Hallazgo**: las actas no guardan lecturas. Los logs sí, y la cantidad de eventos `recibido` de la conversación `<ceremonia>/<agente>` coincide con la cantidad de turnos del agente en el acta, en las ceremonias revisadas de las tres corridas.
- **Decisión**: M3b.a une logs y actas por orden de turno.
- **Alternativas**: agregar las lecturas al acta (cambia el motor y no sirve para las corridas viejas).

## R3. Cómo traer las preguntas

- **Hallazgo**: `fundamentos` está en el contexto del Refinement y de la Planning, solo en el primer turno de cada agente. En 2a las tres preguntas siguieron abiertas con dueño PO.
- **Decisión**: paso de agenda con SM, PO y TA, seguido de un paso `documento`. El motor solo pasa "lo dicho en este paso", así que el TA tiene que estar donde se responde.
- **Alternativas**: bloque de contexto calculado por código (se puede evaluar si la agenda no alcanza; hoy no hay causa demostrada).

## R4. Dónde queda lo decidido en la Planning

- **Hallazgo**: la Planning no tiene paso `documento`; el motor ya lo admite y la cadena ya copia el documento de cualquier eslabón.
- **Decisión**: "Registrar respuestas" al inicio, después de las preguntas (no al final: el TA no vería lo respondido).

## R5. Similitud para M4b

Medidas probadas sobre los 8 registros de la corrida 1:

| Medida | Mejor par esperado | Resultado |
|---|---|---|
| Jaccard de palabras (la de M4) | 0,33 | con 0,6 no detecta nada |
| Jaccard de raíces sin palabras vacías | 0,31 | no separa de los pares distintos |
| Contención de raíces sin palabras vacías | 0,75 | con 0,5 y solo entre ceremonias, detecta R-5, R-6 y R-7 |

- **Decisión**: contención (palabras comunes sobre las del registro más corto), raíz de 5 letras, sin palabras vacías, umbral 0,5. R-8 (máximo 0,38) queda como falso negativo declarado.
- **Control negativo**: en 2a marca solo R-1 con R-7, que es un duplicado real. En 2b marca varios pares dudosos sobre un mismo tema: los tiene que juzgar una persona.
- **Decisión del usuario**: 3 de 4; cero falsos positivos solo en actas inventadas; en corridas reales, "pares candidatos" sin meta dura. Filtrar por tipo de registro se descartó: perdía R-7.

## R6. Reconocer una pregunta con dueño PO

- **Hallazgo**: los documentos usan formas distintas: `(Dueño: PO)` en 2a y 2b, y "Pregunta abierta al PO:" en la corrida 1.
- **Decisión**: M8 reconoce las dos. Las agendas fijan el formato `- P1: ... (Dueño: PO)` para las corridas nuevas.
- **Límite**: una pregunta que nunca figuró en ningún documento (corrida 2b) no se puede contar. Por eso M8 sale "no aplica" cuando Fundamentos tuvo turnos fallidos; de las tres corridas, solo 2b los tiene (2 fallas).

## R7. Turnos y cuota

- Turnos por cadena: 135, 144 y 151. Consultas al tablero y a otros agentes: 77, 91 y 100.
- Turnos nuevos: 20; compensación: -13 (solo el SM y una vuelta de Aportes). Estimación: 267 a 487 pedidos (plan, sección 1).
- Medido después: 250 en la cadena del 09/12; 212 a 255 en las cuatro cadenas con 3 stories.
- Turnos por story en el Refinement hoy: hasta 37 (el comentario de `cadena.yaml` dice 31).

## Valor antes (T013, 08/12/2026)

Medido con `uv run python -m equipo medir <id>`, sin modelo, antes de tocar agendas e instrucciones. M1 a M7 coinciden con `docs/informe-validacion.md`.

| Métrica | Corrida 1 | 2a | 2b |
|---|---|---|---|
| M3b.a consulta previa al registro | 7 de 30 (0,23) | 21 de 30 (0,70) | 21 de 30 (0,70) |
| M3b.b criterios de equipo hablados | 0 de 18 | 0 de 18 | 0 de 18 |
| M3b.c criterio 9 hablado | 0 de 3 | 0 de 3 | 0 de 3 |
| M4b pares candidatos (sin meta) | 5 | 1 | 6 |
| M8 preguntas del PO sin decidir | 2 | 3 | no aplica |

Se confirman las bases de SC-003 (21 de 30 y ceros) y de SC-005 (3 en 2a). La corrida 1 da 7 en M3b.a; el prototipo había estimado cerca de 8, y no afecta ninguna meta.

## Lectura manual de M4b

- **Corrida 1**: M4b marca 5 pares y son los 5 esperados (R-2/R-5, R-2/R-7, R-3/R-5, R-3/R-6, R-5/R-6).
- **Corrida 2b**: 6 pares leídos a mano: 2 duplicados reales (R-11/R-16 y R-15/R-17) y 4 falsas alarmas (R-3/R-4, R-6/R-15, R-6/R-17, R-10/R-16).
- **Conclusión**: M4b es una cota superior que se lee a mano, sin meta.
