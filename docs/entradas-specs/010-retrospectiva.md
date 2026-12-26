Retrospectiva de la preparación: una novena ceremonia en la que el equipo revisa cómo trabajó en la cadena y propone mejoras a sus propias instrucciones y agendas, que la persona aprueba o descarta. Con ella el proyecto cierra el ciclo PDCA (planificar, hacer, verificar, actuar) y el README tiene que hacerlo notar.

## Contexto y objetivo
Hoy el ciclo de mejora lo cierra la persona: corre la cadena, mide con `equipo medir`, lee las actas, registra debilidades en `docs/debilidades-agentes.md` y corrige instrucciones y agendas (principio VI(b) de la constitución). El equipo no mira su propio trabajo.

**Objetivo:** que el equipo, al final de la cadena, revise sus actas, sus métricas y las observaciones del cierre y proponga pocas mejoras concretas, cada una con dueño y con el lugar exacto de las instrucciones o la agenda que tocaría. La persona decide cuáles se aplican (*human in the lead*): nada se cambia solo.

**Ciclo PDCA (requisito de documentación, ver Historia 5):**

| Etapa | Qué es en este proyecto |
|---|---|
| Plan (planificar) | Specs con Spec Kit, agendas de las ceremonias, Feature de entrada y Sprint Planning |
| Do (hacer) | La cadena de ceremonias que corre el equipo |
| Check (verificar) | `equipo medir`, `equipo verificar`, las observaciones de falla silenciosa y la lectura de las actas |
| Act (actuar) | **La retrospectiva**: el equipo propone mejoras y la persona aprueba cuáles se aplican a instrucciones y agendas |

Es una retrospectiva **de la preparación**, no la del sprint: el equipo todavía no construye ni hace Review. El segundo kit tendrá la retrospectiva del sprint completo.

Usuarios:
- El **usuario humano**, que lee las propuestas y decide cuáles aplicar.
- Los **seis agentes**, que participan con su rol, facilitados por el SM.

## Historia 1 (P1): la ceremonia de retrospectiva
Como equipo, queremos revisar al final de la cadena cómo trabajamos.

- Nueva agenda `ceremonias/retrospectiva.yaml`, facilitada por el SM, con pasos como: qué salió bien, qué no salió bien, qué cambiaríamos y acciones.
- Novena ceremonia de la cadena, después del Sprint Planning, activada por defecto en `ceremonias/cadena.yaml` y desactivable allí (para ahorrar cuota), con un comentario junto a la opción.
- Entradas del contexto: el resumen de la cadena, las métricas que `equipo medir` puede calcular desde las actas y las observaciones del cierre. Solo lectura: la retrospectiva no cambia stories ni sprints.
- Se corta y se continúa como las demás ceremonias si se agota la cuota.

## Historia 2 (P1): propuestas concretas, pendientes de aprobación
Como usuario, quiero propuestas que pueda aplicar o descartar, no reflexiones generales.

- El acta tiene una sección de propuestas. Cada propuesta indica: el problema observado y en qué acta o métrica se ve, el cambio propuesto, el archivo y la sección que tocaría (instrucciones de un rol, conocimiento o una agenda) y el dueño (el rol).
- Un máximo de propuestas por retrospectiva (por ejemplo, tres), para obligar a priorizar.
- Las propuestas quedan **pendientes**. La persona las aprueba o las descarta con un comando, con motivo al descartar. La decisión queda registrada a nombre del usuario. Aprobar no edita archivos: deja la propuesta lista para que la persona la aplique con el ciclo de siempre.
- Una propuesta sin evidencia (sin acta o métrica que la sostenga) se marca como tal.

## Historia 3 (P1): ¿el equipo encuentra lo que ya sabemos?
Como usuario, quiero saber si la retrospectiva detecta debilidades reales.

- Una métrica nueva compara las propuestas de la retrospectiva con las debilidades conocidas de `docs/debilidades-agentes.md` y cuenta cuántas coinciden (por ejemplo, la revisión del DoR poco exigente o los riesgos duplicados). Se lee a mano además del conteo, como M4b.
- No juzga la calidad de las propuestas: cuenta coincidencias con evidencia.

## Historia 4 (P1): todo lo que hoy funciona sigue funcionando
- La cadena con el modelo falso, la demo sin clave, `scripts/correr_experimento.py`, la verificación de integridad y las observaciones siguen funcionando con el eslabón nuevo; el guion del modelo falso incluye respuestas para la retrospectiva.
- Con la retrospectiva desactivada, la cadena termina igual que hoy.
- La sala limpia se mantiene: la agenda y las instrucciones no tienen pistas del dominio de la Feature.

## Historia 5 (P1): documentación y gobierno
- **README:** explicar en lenguaje simple que con la retrospectiva el proyecto **cierra el ciclo PDCA**, con la tabla Plan, Do, Check, Act de arriba, y que la etapa Act mantiene a la persona a cargo (el equipo propone, la persona decide). Ubicarlo donde se vea, por ejemplo en "Qué es" o en "Cómo fluye", y sumar la ceremonia al diagrama de la cadena.
- `docs/gobierno-ia.md`: la retrospectiva como evidencia de mejora continua (MEASURE 3 y MANAGE 4 de NIST; principio de confiabilidad), sin cambiar estados que no correspondan.
- `docs/ficha-del-sistema.md`: la ceremonia nueva, cómo aprobar o descartar propuestas y cómo desactivarla.
- `docs/diseno.md` y la hoja de ruta: la retrospectiva de la preparación hecha; la retrospectiva del sprint sigue en el segundo kit.

## Criterios de éxito
- SC-001: la cadena corre nueve eslabones con la retrospectiva activada y ocho con ella desactivada; las demás ceremonias terminan igual que antes.
- SC-002: cada propuesta del acta tiene problema, evidencia, cambio, archivo y sección, y dueño; no hay más que el máximo.
- SC-003: aprobar o descartar una propuesta queda registrado a nombre del usuario y no modifica archivos de instrucciones ni agendas.
- SC-004: en una corrida real, el equipo propone al menos una acción que coincide con una debilidad conocida, con evidencia.
- SC-005: el README explica el ciclo PDCA con la tabla de cuatro etapas y dice que la persona decide en la etapa Act.
- SC-006: sin dependencias nuevas; `uv run pytest`, `uv run ruff check .`, la demo y el CI en verde.

## Fuera de alcance
- Que los agentes editen sus instrucciones o agendas por su cuenta.
- La retrospectiva del sprint completo (segundo kit, después de construcción y Review).
- Juzgar con el modelo si una propuesta es buena.

## Preguntas para el plan
- Dónde se guardan las propuestas y su estado (en el acta y en `cadena.json`, o en el tablero) y qué comando las aprueba o descarta.
- Qué agentes hablan en cada paso y con qué presupuesto de turnos, para que entre en la cuota diaria.
- Cómo se calcula la coincidencia con las debilidades conocidas sin usar el modelo.
- Qué número de spec le toca y cómo queda la hoja de ruta.
