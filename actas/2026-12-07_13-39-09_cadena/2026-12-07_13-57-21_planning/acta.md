# Acta: planning — 2026-12-07_13-57-21_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-07T13:57:21-03:00
- **Fin**: 2026-12-07T13:59:30-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 19 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-07_13-39-09_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | In Progress | 1 | 5 | ninguno |
| US-2 | Gestionar vacaciones y paradas de agenda | In Progress | 3 | 3 | ninguno |
| US-3 | Gestionar citas de la agenda | In Progress | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-07 al 2026-12-20, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar citas de la agenda | 8 | no |
| US-2 | Gestionar vacaciones y paradas de agenda | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Tech Architect | US-2 | aceptada | — |

## Decisiones y pendiente

**Decisiones:**
- Se cumplió la compuerta con el 100% de las stories candidatas en *Ready*.
- Se creó el sprint **S-1** (del 2026-12-07 al 2026-12-20) con una *capacity* de 24 story points.
- Se comprometieron las tres stories del backlog (**US-1**, **US-3** y **US-2**), totalizando 16 story points y dejando 8 disponibles.
- Se definió el Sprint Goal: *"Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga."*
- Las tres stories fueron tomadas por el equipo (*In Progress*).

**Pendiente:**
- Resolver las preguntas abiertas del PO respecto al impacto del modo vacaciones y cambios de configuración sobre las citas creadas a mano o ya agendadas.

## Conversación

### Paso 1 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#1 Scrum Master**: La compuerta se ha cumplido con éxito: el 100 % de las candidatas (3 de 3) se encuentran en Ready, superando el umbral requerido del 90 %. Las stories preparadas son US-1, US-3 y US-2. Continuamos con la creación del sprint.

**#2 Product Owner**: _(pasó)_

### Paso 2 — Creación del sprint

_completo_

**#3 Scrum Master**: He creado exitosamente el sprint S-1 ("Sprint 1", del 2026-12-07 al 2026-12-20, capacity 24).

### Paso 3 — Objetivo y candidatas

_completo_

**#4 Product Owner**: El objetivo del Sprint 1 es entregar la base operativa del panel de la psicóloga para configurar su disponibilidad semanal y gestionar citas y vacaciones de forma integrada.

Candidatas seleccionadas:
- US-1 (Configurar la disponibilidad semanal): Es la base fundamental para calcular y ofrecer huecos de atención válidos.
- US-3 (Gestionar citas de la agenda): Permite a la psicóloga llevar el control operativo diario de sus citas sobre los huecos configurados.
- US-2 (Gestionar vacaciones y paradas de agenda): Permite pausar la agenda y bloquear periodos de inactividad de forma complementaria.

### Paso 4 — Pull

_completo_

**#5 Dev Ana**: Tomo: US-1

**#6 Dev Ana** (registro): US-1 asignada y movida a In Progress.

**#7 Dev Bruno**: Tomo: US-3

**#8 Dev Bruno** (registro): US-3 asignada al sprint S-1 y movida a In Progress.

**#9 Quality Engineer**: _(pasó)_

**#10 Tech Architect**: Tomo: US-2

**#11 Tech Architect** (registro): US-2 asignada a S-1 y movida a In Progress.

### Paso 5 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#12 Product Owner**: Riesgo de negocio: si la psicóloga cambia su configuración de disponibilidad con citas ya agendadas, debemos asegurar que las reglas de negocio sobre huecos afectados se comuniquen claramente para evitar solapamientos imprevistos.

**#13 Dev Ana**: Riesgo técnico registrado (R-7) sobre el rendimiento en el recálculo de huecos.

**#14 Dev Bruno**: _(pasó)_

**#15 Quality Engineer**: Registrado riesgo de calidad (R-9) en US-1 sobre la sincronización de las pruebas E2E con Selenium para el cálculo de huecos con descanso.

**#16 Tech Architect**: Riesgo técnico registrado (R-10) en US-3 sobre la integración entre solapamientos con descanso y la parada de agenda de US-2 con los huecos de US-1.

**#17 Scrum Master**: _(pasó)_

### Paso 6 — Registro del sprint goal

_completo_

**#18 Scrum Master**: He registrado el Sprint Goal en el sprint S-1: "Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga."

### Paso 7 — Cierre

_completo_

**#19 Scrum Master**: **Decisiones:**
- Se cumplió la compuerta con el 100% de las stories candidatas en *Ready*.
- Se creó el sprint **S-1** (del 2026-12-07 al 2026-12-20) con una *capacity* de 24 story points.
- Se comprometieron las tres stories del backlog (**US-1**, **US-3** y **US-2**), totalizando 16 story points y dejando 8 disponibles.
- Se definió el Sprint Goal: *"Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga."*
- Las tres stories fueron tomadas por el equipo (*In Progress*).

**Pendiente:**
- Resolver las preguntas abiertas del PO respecto al impacto del modo vacaciones y cambios de configuración sobre las citas creadas a mano o ya agendadas.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story cumple perfectamente con el formato estándar de user story (Como / quiero / para). | Dev Ana |
| 2 | sí | Tiene la prioridad 1-Critical claramente definida en el backlog. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y huecos están perfectamente articulados y entendidos por el equipo. | Dev Ana |
| 4 | sí | Está estimada en 5 story points y entra holgadamente en el sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación son claros, detallados y testeables, incluyendo los casos límite de rangos y solapamientos. | Quality Engineer |
| 6 | sí | Las dependencias técnicas y de equipo han sido identificadas y analizadas con el TA. | Dev Ana |
| 7 | sí | Existe la solución técnica de alto nivel documentada en los fundamentos técnicos sobre la arquitectura Django, MySQL y validaciones de turnos. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear la generación de huecos y validaciones mediante pruebas unitarias con pytest y E2E con Selenium. | Quality Engineer |
| 9 | sí | El equipo entiende cómo demostrar el funcionamiento de la rejilla semanal y las validaciones en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-1. | Scrum Master |

### US-2 — Gestionar vacaciones y paradas de agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story (Como / quiero / para) definido correctamente. | Dev Ana |
| 2 | sí | Tiene prioridad 3-Medium clara en el backlog de la feature. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre gestión de vacaciones y modo parada están claros y entendidos por el equipo. | Dev Ana |
| 4 | sí | Está estimada en 3 story points y cabe holgadamente en el sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación son claros e incluyen casos límite de validación de fechas, solapamientos y longitud de caracteres. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con US-1 se encuentran identificadas y registradas adecuadamente. | Dev Ana |
| 7 | sí | Existe la solución técnica de alto nivel documentada para la gestión de vacaciones, paradas y bloqueo de huecos asociados en la base de datos. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear el bloqueo de agenda por vacaciones y las validaciones de error mediante pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo entiende cómo demostrar el funcionamiento del modo vacaciones y paradas en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-2. | Scrum Master |

### US-3 — Gestionar citas de la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story (Como / quiero / para) bien definido. | Dev Ana |
| 2 | sí | Tiene prioridad 2-High clara en el backlog de la feature. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre gestión de citas y protección de datos personales están perfectamente articulados y entendidos. | Dev Ana |
| 4 | sí | Está estimada en 8 story points y cabe adecuadamente en el sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación son claros, testeables e incluyen los casos límite de solapamiento, huecos inválidos y protección de datos personales. | Quality Engineer |
| 6 | sí | Las dependencias con US-1 han sido identificadas y registradas correctamente. | Dev Ana |
| 7 | sí | Existe la solución técnica de alto nivel validada para la gestión de citas, control de solapamientos con descanso y protección de datos en el panel privado. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear la gestión de citas, solapamientos y la seguridad de datos mediante pruebas unitarias y E2E con Selenium. | Quality Engineer |
| 9 | sí | El equipo entiende cómo demostrar la gestión de citas, solapamientos y privacidad en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-3. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-07T13:57:30-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-07; fin: — → 2026-12-20; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-07T13:57:59-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-07T13:58:02-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → In Progress | aceptado |
| 2026-12-07T13:58:10-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-07T13:58:11-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → In Progress | aceptado |
| 2026-12-07T13:58:26-03:00 | Tech Architect | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-07T13:58:27-03:00 | Tech Architect | cambiar_estado | US-2 | estado: Ready → In Progress | aceptado |
| 2026-12-07T13:58:32-03:00 | Dev Ana | crear_registro | US-1 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Impacto en rendimiento por recálculo masivo de huecos semanales al cambiar parámetros de duración o descanso", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:58:39-03:00 | Dev Bruno | crear_registro | US-3 | registro R-8: — → {"tipo": "riesgo", "descripcion": "Riesgo de solapamiento en citas existentes si se modifican los descansos o la duración de la sesión sin validación estricta en la capa de servicio.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:58:51-03:00 | Quality Engineer | crear_registro | US-1 | registro R-9: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad en pruebas E2E con Selenium debido a la sincronización de tiempos en el panel de la psicóloga y el solapamiento con descanso.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-07T13:59:00-03:00 | Tech Architect | crear_registro | US-3 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: la validación de solapamientos con descanso en US-3 y la parada de agenda en US-2 deben integrarse sin inconsistencias con los huecos calculados en US-1", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:59:17-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga. | aceptado |
