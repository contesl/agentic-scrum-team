# Acta: prioritization — 2026-12-07_13-41-26_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en New y decidir si pasa a Approved o a Removed, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-07T13:41:26-03:00
- **Fin**: 2026-12-07T13:42:04-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-07_13-39-09_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Approved | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y paradas de agenda | Approved | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas de la agenda | Approved | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

Decisiones:
- Se aprobaron las stories US-1 (prioridad 1), US-3 (prioridad 2) y US-2 (prioridad 3) asociadas a la Feature F-1.

Pendiente:
- Quedan pendientes las preguntas abiertas sobre el modo vacaciones, el estado inicial de citas creadas a mano y el comportamiento de citas agendadas ante cambios de configuración.
- Ninguna story cuenta aún con story points ni con criterios del DoR cumplidos para la siguiente fase.

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo el siguiente orden de prioridades alineado con la Feature F-1 (Disponibilidad y citas en el panel de la psicóloga): US-1 con prioridad 1 (es la base indispensable ya que define la disponibilidad horaria), US-3 con prioridad 2 (gestionar citas sobre esa disponibilidad) y US-2 con prioridad 3 (vacaciones y paradas de agenda).

### Paso 2 — Opiniones

_terminó por su límite de vueltas_

**#2 Tech Architect**: US-1 y US-3 deben ir antes que US-2 porque configurar la disponibilidad y gestionar citas son la base del funcionamiento del panel; US-2 (vacaciones) depende de que la disponibilidad y la validación de citas ya estén resueltas. El orden actual del backlog es coherente con esto. Paso.

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Approved, prioridad 1
US-3: Approved, prioridad 2
US-2: Approved, prioridad 3

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Se aprobaron las stories US-1 (prioridad 1), US-3 (prioridad 2) y US-2 (prioridad 3) asociadas a la Feature F-1.

Pendiente:
- Quedan pendientes las preguntas abiertas sobre el modo vacaciones, el estado inicial de citas creadas a mano y el comportamiento de citas agendadas ante cambios de configuración.
- Ninguna story cuenta aún con story points ni con criterios del DoR cumplidos para la siguiente fase.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y paradas de agenda

Sin criterios registrados.

### US-3 — Gestionar citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-07T13:41:28-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-07T13:41:31-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 2 | aceptado |
| 2026-12-07T13:41:33-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 3 | aceptado |
| 2026-12-07T13:41:52-03:00 | Product Owner | cambiar_estado | US-1 | estado: New → Approved | aceptado |
| 2026-12-07T13:41:54-03:00 | Product Owner | cambiar_estado | US-3 | estado: New → Approved | aceptado |
| 2026-12-07T13:41:56-03:00 | Product Owner | cambiar_estado | US-2 | estado: New → Approved | aceptado |
