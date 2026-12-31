> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: prioritization — 2026-12-31_11-04-27_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en Draft y decidir si pasa a Prioritized o a Dropped, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-31T11:04:27-03:00
- **Fin**: 2026-12-31T11:04:40-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Prioritized | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar el modo vacaciones y periodos de vacaciones | Prioritized | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas de la agenda | Prioritized | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

Decisiones:
- Stories aprobadas en la ceremonia (con su prioridad):
  - US-1 — Configurar la disponibilidad semanal (Prioridad 1)
  - US-3 — Gestionar las citas de la agenda (Prioridad 2)
  - US-2 — Gestionar el modo vacaciones y periodos de vacaciones (Prioridad 3)
- No se removió ninguna story.

Pendiente:
- Quedaron sin decidir en el tablero los story points y el cumplimiento del Definition of Ready de las tres stories aprobadas, para ser revisadas en la siguiente ceremonia de Refinement.

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo el siguiente orden de prioridades basado en el valor de negocio y las dependencias lógicas:
- US-1 (Configurar la disponibilidad semanal): Prioridad 1. Es la base indispensable sobre la cual operan las citas y las reservas.
- US-3 (Gestionar las citas de la agenda): Prioridad 2. Depende directamente de la disponibilidad configurada para validar los huecos y solapamientos.
- US-2 (Gestionar el modo vacaciones y periodos de vacaciones): Prioridad 3. Complementa la agenda permitiendo bloquear periodos de inactividad.

### Paso 2 — Opiniones

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Prioritized, prioridad 1
US-3: Prioritized, prioridad 2
US-2: Prioritized, prioridad 3

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Stories aprobadas en la ceremonia (con su prioridad):
  - US-1 — Configurar la disponibilidad semanal (Prioridad 1)
  - US-3 — Gestionar las citas de la agenda (Prioridad 2)
  - US-2 — Gestionar el modo vacaciones y periodos de vacaciones (Prioridad 3)
- No se removió ninguna story.

Pendiente:
- Quedaron sin decidir en el tablero los story points y el cumplimiento del Definition of Ready de las tres stories aprobadas, para ser revisadas en la siguiente ceremonia de Refinement.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar el modo vacaciones y periodos de vacaciones

Sin criterios registrados.

### US-3 — Gestionar las citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-31T11:04:29-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-31T11:04:29-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 3 | aceptado |
| 2026-12-31T11:04:30-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 2 | aceptado |
| 2026-12-31T11:04:36-03:00 | Product Owner | cambiar_estado | US-1 | estado: Draft → Prioritized | aceptado |
| 2026-12-31T11:04:36-03:00 | Product Owner | cambiar_estado | US-3 | estado: Draft → Prioritized | aceptado |
| 2026-12-31T11:04:36-03:00 | Product Owner | cambiar_estado | US-2 | estado: Draft → Prioritized | aceptado |
