> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: planning — 2026-12-31_11-37-41_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-31T11:37:41-03:00
- **Fin**: 2026-12-31T11:39:00-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 21 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Gestionar el modo vacaciones y periodos de vacaciones | Committed | 3 | 5 | ninguno |
| US-3 | Gestionar las citas de la agenda | Committed | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-31 al 2027-01-13, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 18
- **Sprint goal**: Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas de la agenda | 8 | no |
| US-2 | Gestionar el modo vacaciones y periodos de vacaciones | 5 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | rechazada | ya está en el sprint |
| Dev Bruno | US-3 | aceptada | — |
| Tech Architect | US-2 | rechazada | ya está en el sprint |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se creó el Sprint 1 (S-1) con una capacidad de 24 story points, fechas del 2026-12-31 al 2027-01-13 y el Sprint Goal acordado: "Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga."
- Se validó el cumplimiento de la compuerta (100% de las candidatas en Ready).
- Se comprometieron tres user stories al sprint: US-1 (5 SP), US-3 (8 SP) y US-2 (5 SP), totalizando 18 story points comprometidos.
- Se registraron los riesgos técnicos y de calidad asociados a las stories (incluyendo validación de solapamientos, cobertura E2E e incompatibilidades con MySQL).

**Pendiente**
- Ninguno. Todas las stories candidatas fueron comprometidas exitosamente al Sprint 1.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: _(pasó)_

**#2 Product Owner**: P1: decido: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
P2: decido: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
P3: decido: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

# Preguntas abiertas y riesgos
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se cumplió: 3 de 3 candidatas están en Ready (100%), superando el umbral del 90%. Podemos avanzar con la creación del sprint.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: Se ha creado el Sprint 1 (id: S-1) con fecha de inicio 2026-12-31, fin 2027-01-13 y capacity de 24 story points.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: Objetivo del sprint: Establecer los cimientos operativos de la agenda de la psicóloga permitiendo configurar la disponibilidad semanal, gestionar las citas y administrar los periodos de vacaciones.

Candidatas en orden de prioridad:
- US-1 (Configurar la disponibilidad semanal): Es fundamental para definir los huecos de atención antes de agendar cualquier cita.
- US-3 (Gestionar las citas de la agenda): Permite llevar el control diario de las citas de los pacientes en un solo lugar.
- US-2 (Gestionar el modo vacaciones y periodos de vacaciones): Permite pausar la agenda y bloquear periodos en los que no se atiende.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Bruno**: Tomo: US-3

**#11 Dev Bruno** (registro): Listo, US-3 asignada al sprint S-1 y movida a Committed.

**#12 Quality Engineer**: _(pasó)_

**#13 Tech Architect**: Tomo: US-2

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#14 Product Owner**: _(pasó)_

**#15 Dev Ana**: _(pasó)_

**#16 Dev Bruno**: Riesgo técnico registrado en US-3 sobre la validación de solapamientos con las reglas de descanso.

**#17 Quality Engineer**: He registrado el riesgo de calidad R-13 en US-3 para asegurar la cobertura E2E de los solapamientos con descansos.

**#18 Tech Architect**: Riesgo R-14 registrado en US-1 sobre posibles incompatibilidades en el esquema de la base de datos MySQL al calcular rejillas y descansos.

**#19 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#20 Scrum Master**: Se ha registrado con éxito el Sprint Goal en el Sprint S-1: "Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga."

### Paso 9 — Cierre

_completo_

**#21 Scrum Master**: **Decisiones**
- Se creó el Sprint 1 (S-1) con una capacidad de 24 story points, fechas del 2026-12-31 al 2027-01-13 y el Sprint Goal acordado: "Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga."
- Se validó el cumplimiento de la compuerta (100% de las candidatas en Ready).
- Se comprometieron tres user stories al sprint: US-1 (5 SP), US-3 (8 SP) y US-2 (5 SP), totalizando 18 story points comprometidos.
- Se registraron los riesgos técnicos y de calidad asociados a las stories (incluyendo validación de solapamientos, cobertura E2E e incompatibilidades con MySQL).

**Pendiente**
- Ninguno. Todas las stories candidatas fueron comprometidas exitosamente al Sprint 1.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-1 está redactada correctamente con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-1 tiene prioridad 1 (Critical) definida y alineada en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-1 está explicado y entendido para asegurar que solo se agenden citas en horarios de atención válidos. | Dev Ana |
| 4 | sí | La story US-1 tiene 5 story points asignados y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-1 son claros, testeables e incluyen escenarios de éxito y validación de rangos límite. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos externos e internos de US-1 están identificados y registrados en el tablero (riesgos R-1 y R-2). | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido mediante servicios dedicados en Django para el cálculo de rejillas, descansos y persistencia con MySQL. | Tech Architect |
| 8 | sí | El equipo de calidad y desarrollo tiene claros los casos de prueba para validar rejillas, duraciones y descansos con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo y el PO saben exactamente cómo mostrar US-1 en la Review demostrando la configuración de disponibilidad y rejillas. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-1 durante el sprint. | Scrum Master |

### US-2 — Gestionar el modo vacaciones y periodos de vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-2 está redactada correctamente como user story especificando rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-2 tiene asignada la prioridad 3 (Medium) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-2 está claro y entendido para pausar la agenda y evitar reservas durante ausencias. | Dev Ana |
| 4 | sí | La story US-2 cuenta con 5 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 especifican claramente el comportamiento del modo vacaciones y la validación de rangos de fechas, permitiendo pruebas deterministas. | Quality Engineer |
| 6 | sí | Las dependencias técnicas de US-2 con US-1 y US-3 están debidamente identificadas y registradas en el tablero mediante los registros R-7 y R-8. | Dev Bruno |
| 7 | sí | Se ha definido el enfoque técnico para integrar los periodos de vacaciones con el motor de disponibilidad de US-1 y las validaciones transaccionales. | Tech Architect |
| 8 | sí | El equipo tiene definida la estrategia de pruebas de integración y validación de estados vacacionales con pytest. | Quality Engineer |
| 9 | sí | El equipo sabe cómo demostrar US-2 en la Review mostrando la activación del modo vacaciones y el bloqueo de huecos. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-2 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas de la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-3 está correctamente redactada como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-3 tiene prioridad 2 (High) definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-3 está explicado y entendido para centralizar la gestión de citas de la psicóloga. | Dev Ana |
| 4 | sí | La story US-3 cuenta con 8 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 cubren filtros, creación manual y validación de solapamientos con descansos de forma clara y testeable. | Quality Engineer |
| 6 | sí | Las dependencias técnicas y funcionales de US-3 con US-1 están debidamente identificadas y registradas en el tablero mediante los registros R-4, R-5 y R-6. | Dev Bruno |
| 7 | sí | Se cuenta con un enfoque técnico claro basado en validación de solapamientos con descansos mediante el ORM de Django y servicios dedicados para la gestión de citas. | Tech Architect |
| 8 | sí | El equipo cuenta con estrategia de pruebas para el CRUD de citas y validación de solapamientos con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo demostrar US-3 en la Review mediante el listado filtrado y la creación de citas respetando descansos. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-3 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-31T11:37:53-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-31; fin: — → 2027-01-13; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-31T11:37:58-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-31T11:38:00-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-31T11:38:03-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-31T11:38:05-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-31T11:38:11-03:00 | Tech Architect | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-31T11:38:12-03:00 | Tech Architect | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-31T11:38:33-03:00 | Product Owner | crear_registro | US-1 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo de negocio: posible confusión de la psicóloga si una cita ya agendada queda fuera de la nueva disponibilidad semanal configurada en US-1.", "responsable": "po", "estado": "abierto"} | aceptado |
| 2026-12-31T11:38:44-03:00 | Dev Ana | crear_registro | US-1 | registro R-11: — → {"tipo": "riesgo", "descripcion": "Posibles incompatibilidades con la estructura de datos MySQL heredada para la gestión de descansos y rejillas", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:38:47-03:00 | Dev Bruno | crear_registro | US-3 | registro R-12: — → {"tipo": "riesgo", "descripcion": "Posible solapamiento en la validación de turnos entre la configuración semanal y la creación manual de citas si cambian las reglas de descanso.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:38:50-03:00 | Quality Engineer | crear_registro | US-3 | registro R-13: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: verificar cobertura de pruebas E2E con Selenium para los escenarios de solapamiento de citas con descansos activos en US-3.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-31T11:38:52-03:00 | Tech Architect | crear_registro | US-1 | registro R-14: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: Incompatibilidades en el esquema de la base de datos MySQL existente al calcular rejillas de disponibilidad y solapamientos con descansos.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:38:57-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga. | aceptado |
