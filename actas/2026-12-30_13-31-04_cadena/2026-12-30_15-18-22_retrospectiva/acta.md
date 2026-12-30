> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: retrospectiva — 2026-12-30_15-18-22_retrospectiva

## Datos de la corrida

- **Ceremonia**: retrospectiva
- **Objetivo**: Revisar cómo trabajó el equipo al preparar el sprint: qué salió bien, qué no y qué cambiaría en su forma de trabajar.
- **Inicio**: 2026-12-30T15:18:22-03:00
- **Fin**: 2026-12-30T15:19:27-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 22 turnos por ceremonia; vueltas por discusión (Qué cambiaríamos: 1)
- **Turnos usados**: 20 de 22
- **Cómo terminó**: completa
- **Cadena**: 2026-12-30_13-31-04_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Propuestas

Las decide la persona, con `uv run python -m equipo propuestas ver <id_cadena>`: nada se cambia solo.

### P1 — pendiente

- **Problema**: Falta de variedad y especificidad en los motivos al registrar el Definition of Ready (DoR).
- **Evidencia principal**: M3
- **Evidencia**: E3 (eslabón 3 de la cadena, Backlog Refinement #1: acta 2026-12-30_13-32-45_refinement/acta.md); M3 (métrica «DoR con variedad»: 0.90)
- **Cambio**: Actualizar el conocimiento de los desarrolladores para exigir motivos específicos y variados al registrar los criterios del DoR, evitando duplicaciones.
- **Archivo**: roles/dev/conocimiento/definition-of-ready.md, sección «Definition of Ready (DoR)»
- **Dueño**: dev

### P2 — pendiente

- **Problema**: Ausencia de casos de error o límite en los escenarios de los criterios de aceptación iniciales.
- **Evidencia principal**: M2
- **Evidencia**: E1 (eslabón 1 de la cadena, Story Writing #1: acta 2026-12-30_13-31-28_story-writing/acta.md); M2 (métrica «Criterios de aceptación con caso de error o límite»: 0.00)
- **Cambio**: Incorporar en las guías del PO la obligatoriedad de incluir al menos un caso de error o límite en los criterios de aceptación durante la escritura de stories.
- **Archivo**: roles/po/instrucciones.md, sección «Tus responsabilidades»
- **Dueño**: po

## Decisiones y pendiente

**Decisiones**
- Se destacó como positivo el cumplimiento del 100% en la compuerta del Sprint Planning (E7) y que todas las candidatas alcanzaran Ready en el Refinement (E3).
- Se propusieron mejoras orientadas a aumentar la variedad en los motivos del DoR y a incluir casos de error o límite en los criterios de aceptación.

**Pendiente**
- Revisar y decidir sobre las propuestas de mejora P1 y P2 planteadas por el equipo.

## Conversación

### Paso 1 — Qué salió bien

_completo_

**#1 Scrum Master**: Como Scrum Master, destaco que la Sprint Planning (E7) alcanzó el 100% de cumplimiento en la compuerta, superando el umbral esperado y logrando que todas las stories candidatas llegaran a Ready en el Backlog Refinement (E3).

**#2 Product Owner**: Funcionó muy bien la colaboración temprana en las ceremonias (E0 a E3), lo que permitió que todas las stories alcanzaran el estado Ready sin pendientes y cumplir con éxito la planificación del S-1 (E7).

**#3 Dev Ana**: Funcionó muy bien el trabajo colaborativo en el refinamiento, logrando que el 100% de las candidatas llegaran a Ready (M3b.a), y la fluidez en el Sprint Planning con el modelo pull para armar el Sprint S-1.

**#4 Dev Bruno**: Funcionó muy bien el trabajo colaborativo en el refinamiento y la planificación, logrando que todas las stories analizadas alcanzaran el estado Ready y cumplieran con el DoR de forma ordenada.

**#5 Quality Engineer**: Funcionó muy bien la colaboración temprana del equipo y el cumplimiento del DoR, aunque debemos mejorar la inclusión de casos de error o límite en los criterios de aceptación (M2).

**#6 Tech Architect**: Funcionó muy bien la colaboración técnica en el refinamiento y la planificación, logrando cumplir el 100 % del DoR (M3b.a = 1.00) y completar el Sprint S-1 con las 3 stories listas.

### Paso 2 — Qué no salió bien

_completo_

**#7 Scrum Master**: En el Backlog Refinement (E3), la métrica M3 (DoR con variedad) quedó en 0.90 debido a la repetición de motivos en los criterios 4 y 10, lo que indica falta de especificidad en la justificación de los puntos y la disponibilidad del equipo.

**#8 Product Owner**: No salió bien el nivel de decisiones registradas en el tablero por parte del PO (M1: 0.00), ya que no se editó el contenido de las stories durante el Refinement.

**#9 Dev Ana**: M2 estuvo en 0.00 porque los escenarios de las user stories en E1 no incluyeron casos de error o límite.

**#10 Dev Bruno**: No salió bien la métrica M1 (Decisiones registradas en el tablero: 0.00), ya que no se registraron ediciones de contenido del PO en el tablero durante el refinamiento.

**#11 Quality Engineer**: M2 quedó en 0.00 porque los escenarios iniciales no incluyeron casos de error o límite en los criterios de aceptación.

**#12 Tech Architect**: No salió bien que las decisiones en el tablero no se registraron (M1 = 0.00), lo que indica que faltó reflejar formalmente las decisiones del PO durante el refinamiento.

### Paso 3 — Qué cambiaríamos

_terminó por su límite de vueltas_

**#13 Scrum Master**: Propondría reforzar en las guías de refinamiento la necesidad de redactar motivos más variados y específicos en el DoR (mejorando M3) y asegurar que el PO registre formalmente las decisiones en el tablero (M1).

**#14 Product Owner**: Propondría ajustar las instrucciones del rol PO para recordar explícitamente la importancia de registrar y editar las decisiones en el tablero durante el refinamiento, mejorando la métrica M1.

**#15 Dev Ana**: Propondría actualizar las instrucciones de Story Writing y Refinement para asegurar que los criterios de aceptación y los motivos del DoR incluyan casos de error, límite y mayor variedad, mejorando M2 y M3.

**#16 Dev Bruno**: Propondría actualizar las instrucciones del Backlog Refinement y las guías de los Devs para exigir mayor variedad y especificidad en los motivos del DoR al registrar el criterio 4, mejorando así la métrica M3.

**#17 Quality Engineer**: Propondría actualizar las instrucciones de Story Writing para exigir explícitamente casos de error y límite en los criterios de aceptación, mejorando la métrica M2.

**#18 Tech Architect**: Propondría actualizar las instrucciones de Backlog Refinement y las guías de los Devs para asegurar que los motivos del DoR sean específicos y variados, evitando duplicaciones (M3) y registrando formalmente las decisiones (M1).

### Paso 4 — Acciones

_completo_

**#19 Scrum Master**: Propuesta:
Problema: Falta de variedad y especificidad en los motivos al registrar el Definition of Ready (DoR).
Evidencia principal: M3
Evidencia: E3, M3
Cambio: Actualizar el conocimiento de los desarrolladores para exigir motivos específicos y variados al registrar los criterios del DoR, evitando duplicaciones.
Archivo: roles/dev/conocimiento/definition-of-ready.md
Sección: Definition of Ready (DoR)
Dueño: dev

Propuesta:
Problema: Ausencia de casos de error o límite en los escenarios de los criterios de aceptación iniciales.
Evidencia principal: M2
Evidencia: E1, M2
Cambio: Incorporar en las guías del PO la obligatoriedad de incluir al menos un caso de error o límite en los criterios de aceptación durante la escritura de stories.
Archivo: roles/po/instrucciones.md
Sección: Tus responsabilidades
Dueño: po

### Paso 5 — Cierre

_completo_

**#20 Scrum Master**: **Decisiones**
- Se destacó como positivo el cumplimiento del 100% en la compuerta del Sprint Planning (E7) y que todas las candidatas alcanzaran Ready en el Refinement (E3).
- Se propusieron mejoras orientadas a aumentar la variedad en los motivos del DoR y a incluir casos de error o límite en los criterios de aceptación.

**Pendiente**
- Revisar y decidir sobre las propuestas de mejora P1 y P2 planteadas por el equipo.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
