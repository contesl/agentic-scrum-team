# Acta: prioritization — 2026-12-08_11-36-53_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en New y decidir si pasa a Approved o a Removed, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-08T11:36:53-03:00
- **Fin**: 2026-12-08T11:38:19-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-08_11-21-34_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Approved | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Vacaciones | Approved | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas | Approved | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

**Decisiones**
- Se aprobaron las historias US-1 (Configurar la disponibilidad semanal) con prioridad 1, US-3 (Gestionar las citas) con prioridad 2 y US-2 (Vacaciones) con prioridad 3.

**Pendiente**
- Quedaron preguntas abiertas de negocio sin resolver en el detalle de las historias (por ejemplo, el comportamiento del modo vacaciones al crear citas a mano, el estado inicial de una cita creada manualmente y el manejo de citas agendadas fuera de la nueva configuración).
- Todas las historias aprobadas quedaron pendientes de estimación y cumplimiento del DoR para la siguiente ceremonia de Refinement.

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo priorizar US-1 (Configurar la disponibilidad semanal) con prioridad 1 por ser la base sobre la cual opera todo el sistema de turnos; US-3 (Gestionar las citas) con prioridad 2 para permitir la operación diaria de la agenda; y US-2 (Vacaciones) con prioridad 3 como complemento de control de la disponibilidad.

### Paso 2 — Opiniones

_terminó por su límite de vueltas_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: US-3 (Gestionar las citas) depende lógicamente de US-1 (Configurar la disponibilidad semanal), ya que las citas a mano requieren elegir la hora entre los huecos disponibles generados por la configuración semanal. Sugiero mantener la prioridad 1 para US-1 y US-3, y la prioridad 2 para US-2 (Vacaciones).

**#4 Product Owner**: _(pasó)_

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Approved, prioridad 1
US-3: Approved, prioridad 2
US-2: Approved, prioridad 3

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobaron las historias US-1 (Configurar la disponibilidad semanal) con prioridad 1, US-3 (Gestionar las citas) con prioridad 2 y US-2 (Vacaciones) con prioridad 3.

**Pendiente**
- Quedaron preguntas abiertas de negocio sin resolver en el detalle de las historias (por ejemplo, el comportamiento del modo vacaciones al crear citas a mano, el estado inicial de una cita creada manualmente y el manejo de citas agendadas fuera de la nueva configuración).
- Todas las historias aprobadas quedaron pendientes de estimación y cumplimiento del DoR para la siguiente ceremonia de Refinement.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Vacaciones

Sin criterios registrados.

### US-3 — Gestionar las citas

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-08T11:36:55-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-08T11:36:58-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 2 | aceptado |
| 2026-12-08T11:37:02-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 3 | aceptado |
| 2026-12-08T11:38:11-03:00 | Product Owner | cambiar_estado | US-1 | estado: New → Approved | aceptado |
| 2026-12-08T11:38:12-03:00 | Product Owner | cambiar_estado | US-3 | estado: New → Approved | aceptado |
| 2026-12-08T11:38:14-03:00 | Product Owner | cambiar_estado | US-2 | estado: New → Approved | aceptado |
