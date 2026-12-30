> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: prioritization — 2026-12-30_13-31-56_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en Draft y decidir si pasa a Prioritized o a Dropped, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-30T13:31:56-03:00
- **Fin**: 2026-12-30T13:32:44-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-30_13-31-04_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Prioritized | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y paradas de agenda | Prioritized | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas de la agenda | Prioritized | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

**Decisiones**
- Se aprobaron y priorizaron tres user stories en el backlog bajo la Feature F-1: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-2 (Gestionar vacaciones y paradas de agenda, prioridad 2) y US-3 (Gestionar las citas de la agenda, prioridad 2).

**Pendiente**
- Responder por parte del PO las preguntas abiertas sobre el negocio:
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Realizar las siguientes ceremonias (Story Writing / Refinement) para detallar, estimar y completar el Definition of Ready de las stories.

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo el siguiente orden de prioridades basado en el valor de negocio de la Feature F-1:
- US-1 (Configurar la disponibilidad semanal) con prioridad 1, ya que es el cimiento necesario para que exista cualquier hueco.
- US-3 (Gestionar las citas de la agenda) con prioridad 1, ya que permite operar las citas sobre esos huecos y contiene información sensible de pacientes.
- US-2 (Gestionar vacaciones y paradas de agenda) con prioridad 2, como complemento indispensable para bloquear fechas.

### Paso 2 — Opiniones

_terminó por su límite de vueltas_

**#2 Tech Architect**: US-1 y US-3 tienen ambas prioridad 1, pero técnicamente US-1 (configurar la disponibilidad semanal) es un prerrequisito indispensable para US-3, ya que la creación y validación de citas a mano depende directamente de los huecos calculados en la disponibilidad. Sugiero mantener US-1 antes que US-3 en el orden de prioridades. Paso.

**#3 Quality Engineer**: Como Quality Engineer, concuerdo con el TA: US-1 es un prerrequisito técnico de US-3 porque la validación de huecos y solapamientos en la gestión de citas depende de que la disponibilidad semanal esté implementada y probada primero. 

Paso.

**#4 Product Owner**: Tomando en cuenta la dependencia técnica señalada por el TA y el QE, ajusto la prioridad de US-3 a 2 para asegurar que US-1 (disponibilidad) sea desarrollada y priorizada primero.

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Prioritized, prioridad 1
US-2: Prioritized, prioridad 2
US-3: Prioritized, prioridad 2

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobaron y priorizaron tres user stories en el backlog bajo la Feature F-1: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-2 (Gestionar vacaciones y paradas de agenda, prioridad 2) y US-3 (Gestionar las citas de la agenda, prioridad 2).

**Pendiente**
- Responder por parte del PO las preguntas abiertas sobre el negocio:
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Realizar las siguientes ceremonias (Story Writing / Refinement) para detallar, estimar y completar el Definition of Ready de las stories.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y paradas de agenda

Sin criterios registrados.

### US-3 — Gestionar las citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-30T13:32:01-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-30T13:32:04-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 2 | aceptado |
| 2026-12-30T13:32:05-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 1 | aceptado |
| 2026-12-30T13:32:21-03:00 | Product Owner | editar_story | US-3 | prioridad: 1 → 2 | aceptado |
| 2026-12-30T13:32:24-03:00 | Product Owner | cambiar_estado | US-1 | estado: Draft → Prioritized | aceptado |
| 2026-12-30T13:32:26-03:00 | Product Owner | cambiar_estado | US-2 | estado: Draft → Prioritized | aceptado |
| 2026-12-30T13:32:27-03:00 | Product Owner | cambiar_estado | US-3 | estado: Draft → Prioritized | aceptado |
