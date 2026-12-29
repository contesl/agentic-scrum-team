> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: retrospectiva — 2026-12-29_12-52-21_retrospectiva

## Datos de la corrida

- **Ceremonia**: retrospectiva
- **Objetivo**: Revisar cómo trabajó el equipo al preparar el sprint: qué salió bien, qué no y qué cambiaría en su forma de trabajar.
- **Inicio**: 2026-12-29T12:52:21-03:00
- **Fin**: 2026-12-29T12:53:41-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 22 turnos por ceremonia; vueltas por discusión (Qué cambiaríamos: 1)
- **Turnos usados**: 20 de 22
- **Cómo terminó**: completa
- **Cadena**: 2026-12-29_12-33-11_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Propuestas

Las decide la persona, con `uv run python -m equipo propuestas ver <id_cadena>`: nada se cambia solo.

### P1 — pendiente

- **Problema**: La métrica de DoR con variedad (M3) no alcanzó el 1.0 (quedó en 0.93) y se detectaron pares candidatos a duplicado (M4b: 2) en el refinamiento.
- **Evidencia**: E3 (eslabón 3 de la cadena, Backlog Refinement #1: acta 2026-12-29_12-35-08_refinement/acta.md); M3 (métrica «DoR con variedad»: 0.9333333333333333); M4b (métrica «Pares candidatos a duplicado»: 2)
- **Cambio**: Agregar un recordatorio explícito para revisar la diversidad de registros del DoR y evitar duplicados antes de finalizar el refinamiento.
- **Archivo**: ceremonias/refinement.yaml, sección «Registro del DoR»
- **Dueño**: sm

## Decisiones y pendiente

Decisiones:
- El equipo destacó la excelente colaboración y sincronización en E3 y E7, logrando que el 100% de las candidatas llegaran a Ready cumpliendo el DoR y el Sprint Goal del Sprint 1.
- Se propuso reforzar la revisión cruzada de registros en el refinamiento para mejorar la diversidad del DoR (M3) y evitar pares duplicados (M4b).

Pendiente:
- Evaluar la incorporación de la propuesta P1 en `ceremonias/refinement.yaml` para los siguientes ciclos.

## Conversación

### Paso 1 — Qué salió bien

_completo_

**#1 Scrum Master**: El equipo logró una excelente alineación y colaboración en el Refinement (E3) y Sprint Planning (E7), cumpliendo con holgura la compuerta de Ready (100 %) y dejando el Sprint 1 listo para la ejecución.

**#2 Product Owner**: Funcionó excelente la colaboración interdisciplinaria en el Refinement (E3) y la planificación del Sprint 1 (E7), logrando que el 100% de las stories llegaran a Ready cumpliendo el DoR y alineándose perfectamente al objetivo del sprint.

**#3 Dev Ana**: Excelente sincronización en E3 (Backlog Refinement) y E7 (Sprint Planning), logrando que todas las candidatas llegaran a Ready (M3b.a: 1.0) y cumpliendo con el sprint goal sin fricciones.

**#4 Dev Bruno**: Excelente colaboración en el refinamiento y planificación (E3 y E7); el equipo logró dejar todas las stories candidatas listas y cumpliendo el DoR, manteniendo una buena estimación y control de capacidad. M1 y M6 en 1.0 reflejan decisiones claras y alineadas.

**#5 Quality Engineer**: El equipo funcionó muy bien al asegurar la calidad desde el refinamiento, cumpliendo con gran rigor los criterios del DoR (M3 y M3b.a), lo que facilitó que todas las candidatas llegaran a Ready sin fricciones.

**#6 Tech Architect**: Gran trabajo en la definición de la solución técnica inicial y en el cumplimiento estricto del DoR en el Refinement, lo que permitió alcanzar el 100 % de candidatas en Ready para el Sprint 1.

### Paso 2 — Qué no salió bien

_completo_

**#7 Scrum Master**: En el Sprint Planning (E7) hubo un rechazo por parte del sistema, y la métrica M3 (DoR con variedad) quedó en 0.93, lo que muestra que podemos mejorar la diversidad en los registros del DoR.

**#8 Product Owner**: No salió bien que quedaron pares candidatos a duplicado (M4b: 2), lo que demuestra que debemos afinar la detección de duplicados en la escritura de historias.

**#9 Dev Ana**: En E7 tuvimos 1 rechazo en el tablero, y el indicador M4b muestra 2 pares candidatos a duplicado, lo que indica que debemos afinar la unicidad de los registros.

**#10 Dev Bruno**: M3b muestra un valor de 0.933 debido a pequeños desvíos en la verificación de DoR, evidenciando que debemos ser más rigurosos en la revisión conjunta de los criterios antes del registro final.

**#11 Quality Engineer**: M3 (DoR con variedad: 0.93) muestra que todavía hay margen para mejorar la diversidad y completitud en la validación inicial de los criterios del DoR por parte de todos los roles responsables.

**#12 Tech Architect**: En E3 (Backlog Refinement #1), la métrica M3 (DoR con variedad) quedó en 0.933, evidenciando que algunos criterios del DoR no tuvieron la variedad de validación esperada entre los roles.

### Paso 3 — Qué cambiaríamos

_terminó por su límite de vueltas_

**#13 Scrum Master**: Mantendríamos las agendas actuales ya que permitieron una fluidez excelente, pero reforzaríamos la revisión de pares en el refinamiento para mejorar M3 y evitar duplicados (M4b).

**#14 Product Owner**: _(pasó)_

**#15 Dev Ana**: Propondría agregar una breve guía en el refinement sobre la revisión cruzada de registros para evitar los pares duplicados (M4b) y mantener M3 siempre en 1.0.

**#16 Dev Bruno**: Propondría reforzar en `refinement-dev.md` una validación rápida previa sobre los registros existentes para asegurar la diversidad (M3) y evitar duplicados (M4b) antes de consolidar el DoR.

**#17 Quality Engineer**: Propondría añadir una nota en `refinement-qe.md` para recordar verificar activamente que los criterios 5 y 8 mantengan una validación robusta y diversa, ayudando a mejorar M3 en el próximo ciclo.

**#18 Tech Architect**: Propondría añadir una nota en `refinement-ta.md` para asegurar que el registro del criterio 7 y las dependencias técnicas se coordinen mejor en equipo, mejorando la métrica M3 y evitando registros duplicados.

### Paso 4 — Acciones

_completo_

**#19 Scrum Master**: Propuesta:
Problema: La métrica de DoR con variedad (M3) no alcanzó el 1.0 (quedó en 0.93) y se detectaron pares candidatos a duplicado (M4b: 2) en el refinamiento.
Evidencia: E3, M3, M4b
Cambio: Agregar un recordatorio explícito para revisar la diversidad de registros del DoR y evitar duplicados antes de finalizar el refinamiento.
Archivo: ceremonias/refinement.yaml
Sección: Registro del DoR
Dueño: sm

### Paso 5 — Cierre

_completo_

**#20 Scrum Master**: Decisiones:
- El equipo destacó la excelente colaboración y sincronización en E3 y E7, logrando que el 100% de las candidatas llegaran a Ready cumpliendo el DoR y el Sprint Goal del Sprint 1.
- Se propuso reforzar la revisión cruzada de registros en el refinamiento para mejorar la diversidad del DoR (M3) y evitar pares duplicados (M4b).

Pendiente:
- Evaluar la incorporación de la propuesta P1 en `ceremonias/refinement.yaml` para los siguientes ciclos.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
