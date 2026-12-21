# Acta: prioritization — 2026-12-09_18-44-07_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en Draft y decidir si pasa a Prioritized o a Dropped, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-09T18:44:07-03:00
- **Fin**: 2026-12-09T18:46:34-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-09_18-42-45_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Prioritized | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y periodos de pausa | Prioritized | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas y agenda con datos de pacientes | Prioritized | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

**Decisiones**
- Se aprobaron y priorizaron las historias: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-3 (Gestionar citas y agenda con datos de pacientes, prioridad 1) y US-2 (Gestionar vacaciones y periodos de pausa, prioridad 2). Todas permanecen en estado `Prioritized` a la espera del Backlog Refinement.

**Pendiente**
- Responder las preguntas abiertas del PO: P1 (impacto del modo vacaciones sobre citas creadas a mano), P2 (estado inicial de citas creadas a mano) y P3 (manejo de citas agendadas que queden fuera de la nueva disponibilidad o en vacaciones).

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo priorizar US-1 (Configurar la disponibilidad semanal) con prioridad 1, ya que es el cimiento de todo el recorrido de reservas y agenda. US-3 (Gestionar citas y agenda) también va con prioridad 1 porque maneja la operación principal de la psicóloga y almacena datos personales sensibles de los pacientes. US-2 (Gestionar vacaciones) va con prioridad 2 ya que es una funcionalidad complementaria de pausa para la agenda.

### Paso 2 — Opiniones

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Prioritized, prioridad 1
US-3: Prioritized, prioridad 1
US-2: Prioritized, prioridad 2

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobaron y priorizaron las historias: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-3 (Gestionar citas y agenda con datos de pacientes, prioridad 1) y US-2 (Gestionar vacaciones y periodos de pausa, prioridad 2). Todas permanecen en estado `Prioritized` a la espera del Backlog Refinement.

**Pendiente**
- Responder las preguntas abiertas del PO: P1 (impacto del modo vacaciones sobre citas creadas a mano), P2 (estado inicial de citas creadas a mano) y P3 (manejo de citas agendadas que queden fuera de la nueva disponibilidad o en vacaciones).

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y periodos de pausa

Sin criterios registrados.

### US-3 — Gestionar citas y agenda con datos de pacientes

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-09T18:44:19-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-09T18:44:34-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 2 | aceptado |
| 2026-12-09T18:44:46-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 1 | aceptado |
| 2026-12-09T18:45:55-03:00 | Product Owner | cambiar_estado | US-1 | estado: Draft → Prioritized | aceptado |
| 2026-12-09T18:46:09-03:00 | Product Owner | cambiar_estado | US-3 | estado: Draft → Prioritized | aceptado |
| 2026-12-09T18:46:25-03:00 | Product Owner | cambiar_estado | US-2 | estado: Draft → Prioritized | aceptado |
