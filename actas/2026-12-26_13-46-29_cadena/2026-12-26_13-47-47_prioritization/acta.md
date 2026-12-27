> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: prioritization — 2026-12-26_13-47-47_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en Draft y decidir si pasa a Prioritized o a Dropped, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-26T13:47:47-03:00
- **Fin**: 2026-12-26T13:48:42-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-26_13-46-29_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Prioritized | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Vacaciones y parada de agenda | Prioritized | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas | Prioritized | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

**Decisiones**
- Se aprobaron las historias de usuario US-1 (Configurar la disponibilidad semanal, prioridad 1), US-3 (Gestionar las citas, prioridad 2) y US-2 (Vacaciones y parada de agenda, prioridad 3). Todas quedaron en estado Prioritized sin story points, listas para ser refinadas en la siguiente ceremonia.

**Pendiente**
- Responder las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones, P2 sobre el estado inicial de citas creadas a mano y P3 sobre citas existentes afectadas por cambios de configuración).

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Propongo priorizar US-1 (Configurar la disponibilidad semanal) con prioridad 1, ya que define los huecos sobre los que opera toda la agenda; US-3 (Gestionar las citas) con prioridad 2, por ser el núcleo operativo diario de la psicóloga; y US-2 (Vacaciones y parada de agenda) con prioridad 3, como funcionalidad de apoyo.

US-1: Prioritized, prioridad 1
US-3: Prioritized, prioridad 2
US-2: Prioritized, prioridad 3

### Paso 2 — Opiniones

_terminó por su límite de vueltas_

**#2 Tech Architect**: Desde el punto de vista técnico, US-1 (Configurar la disponibilidad semanal) debe implementarse y completarse primero, ya que el cálculo de huecos, la duración de las sesiones y los descansos configurados en US-1 son una dependencia estricta y obligatoria para validar las horas de inicio de las citas en US-3 (Gestionar las citas). Asimismo, US-2 (Vacaciones) condiciona la disponibilidad de huecos en US-3, por lo que su lógica de bloqueo debe estar integrada o alineada con la de US-1 antes de cerrar la gestión completa de citas.

Paso.

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Prioritized, prioridad 1
US-3: Prioritized, prioridad 2
US-2: Prioritized, prioridad 3

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobaron las historias de usuario US-1 (Configurar la disponibilidad semanal, prioridad 1), US-3 (Gestionar las citas, prioridad 2) y US-2 (Vacaciones y parada de agenda, prioridad 3). Todas quedaron en estado Prioritized sin story points, listas para ser refinadas en la siguiente ceremonia.

**Pendiente**
- Responder las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones, P2 sobre el estado inicial de citas creadas a mano y P3 sobre citas existentes afectadas por cambios de configuración).

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Vacaciones y parada de agenda

Sin criterios registrados.

### US-3 — Gestionar las citas

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-26T13:47:49-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-26T13:47:51-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 2 | aceptado |
| 2026-12-26T13:47:54-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 3 | aceptado |
| 2026-12-26T13:47:57-03:00 | Product Owner | cambiar_estado | US-1 | estado: Draft → Prioritized | aceptado |
| 2026-12-26T13:48:00-03:00 | Product Owner | cambiar_estado | US-3 | estado: Draft → Prioritized | aceptado |
| 2026-12-26T13:48:02-03:00 | Product Owner | cambiar_estado | US-2 | estado: Draft → Prioritized | aceptado |
