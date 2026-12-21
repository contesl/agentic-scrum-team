# Acta: prioritization — 2026-12-06_11-52-36_prioritization

## Datos de la corrida

- **Ceremonia**: prioritization
- **Objetivo**: Asignar prioridad a cada story en New y decidir si pasa a Approved o a Removed, partiendo de la prioridad de la Feature y de las dependencias técnicas que señalan el TA y el QE.
- **Inicio**: 2026-12-06T11:52:36-03:00
- **Fin**: 2026-12-06T11:53:33-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 16 turnos por ceremonia; vueltas por discusión (Opiniones: 1)
- **Turnos usados**: 6 de 16
- **Cómo terminó**: completa
- **Cadena**: 2026-12-06_11-51-51_cadena (vuelta 1)
- **Contexto recortado por el límite**: fundamentos

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Approved | 1 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Configurar modo y periodos de vacaciones | Approved | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas en la agenda | Approved | 2 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

**Decisiones**
- Se aprobaron y priorizaron tres user stories en la Feature F-1: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-2 (Configurar modo y periodos de vacaciones, prioridad 2) y US-3 (Gestionar citas en la agenda, prioridad 2).

**Pendiente**
- Resolver las preguntas abiertas planteadas en la descripción (alcance del modo vacaciones sobre citas manuales, estado inicial de citas creadas a mano, y manejo de citas existentes fuera de horario o en vacaciones).
- Realizar las sesiones de Backlog Refinement para estimar las stories, completar los criterios del DoR y dejarlas listas para el desarrollo.

## Conversación

### Paso 1 — Propuesta de prioridades

_completo_

**#1 Product Owner**: Asigno prioridad 1 a US-1 (configurar disponibilidad semanal) y US-3 (gestionar citas) por ser el núcleo operativo indispensable de la agenda, y prioridad 2 a US-2 (vacaciones) como funcionalidad complementaria.

### Paso 2 — Opiniones

_terminó por su límite de vueltas_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: Como QE, desde el punto de vista de las dependencias de prueba, US-1 (Configurar la disponibilidad semanal) debe estar probada antes que US-3 (Gestionar las citas), ya que la validación de los huecos disponibles y el cálculo del solape (incluyendo el descanso) en la gestión de citas dependen directamente de que la configuración semanal funcione correctamente.

Paso.

**#4 Product Owner**: Tomo la sugerencia del QE: ajusto la prioridad de US-3 a 2 para que US-1 (disponibilidad) sea la única en prioridad 1, asegurando el orden correcto de desarrollo y pruebas.

### Paso 3 — Decisión

_completo_

**#5 Product Owner**: US-1: Approved, prioridad 1
US-2: Approved, prioridad 2
US-3: Approved, prioridad 2

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobaron y priorizaron tres user stories en la Feature F-1: US-1 (Configurar la disponibilidad semanal, prioridad 1), US-2 (Configurar modo y periodos de vacaciones, prioridad 2) y US-3 (Gestionar citas en la agenda, prioridad 2).

**Pendiente**
- Resolver las preguntas abiertas planteadas en la descripción (alcance del modo vacaciones sobre citas manuales, estado inicial de citas creadas a mano, y manejo de citas existentes fuera de horario o en vacaciones).
- Realizar las sesiones de Backlog Refinement para estimar las stories, completar los criterios del DoR y dejarlas listas para el desarrollo.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Configurar modo y periodos de vacaciones

Sin criterios registrados.

### US-3 — Gestionar citas en la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-06T11:52:39-03:00 | Product Owner | editar_story | US-1 | prioridad: 3 → 1 | aceptado |
| 2026-12-06T11:52:41-03:00 | Product Owner | editar_story | US-3 | prioridad: 3 → 1 | aceptado |
| 2026-12-06T11:52:42-03:00 | Product Owner | editar_story | US-2 | prioridad: 3 → 2 | aceptado |
| 2026-12-06T11:52:50-03:00 | Product Owner | editar_story | US-3 | prioridad: 1 → 2 | aceptado |
| 2026-12-06T11:52:53-03:00 | Product Owner | cambiar_estado | US-1 | estado: New → Approved | aceptado |
| 2026-12-06T11:52:55-03:00 | Product Owner | cambiar_estado | US-2 | estado: New → Approved | aceptado |
| 2026-12-06T11:52:57-03:00 | Product Owner | cambiar_estado | US-3 | estado: New → Approved | aceptado |
