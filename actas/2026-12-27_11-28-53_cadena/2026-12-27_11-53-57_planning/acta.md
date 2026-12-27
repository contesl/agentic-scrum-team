> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: planning — 2026-12-27_11-53-57_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-27T11:53:57-03:00
- **Fin**: 2026-12-27T11:55:37-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 22 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-27_11-28-53_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Vacaciones | Committed | 3 | 3 | ninguno |
| US-3 | Gestionar las citas | Committed | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-27 al 2027-01-09, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas | 8 | no |
| US-2 | Vacaciones | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Quality Engineer | US-2 | aceptada | — |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se creó el sprint **S-1** (del 2026-12-27 al 2027-01-09) con una capacidad de 24 story points.
- Se compuerta cumplida al 100% (3 de 3 stories en Ready).
- Se comprometieron tres user stories al sprint con un total de 16 story points:
  - **US-1** (Configurar la disponibilidad semanal) - 5 SP
  - **US-3** (Gestionar las citas) - 8 SP
  - **US-2** (Vacaciones) - 3 SP
- Se estableció el **Sprint Goal**: "Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga."
- Se registraron los riesgos y dependencias técnicas identificados por el equipo de desarrollo, TA y QE.

**Pendiente**
- Ninguno. Todas las stories candidatas fueron comprometidas y el sprint quedó configurado correctamente.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó porque en una vuelta nadie agregó nada_

**#1 Scrum Master**: _(pasó)_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga puede seguir creando citas a mano en el panel si lo necesita.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que fue acordada y registrada por ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni cancelan automáticamente, pero la psicóloga recibe una advertencia para que las revise y gestione manualmente si corresponde.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se cumplió: 3 de 3 candidatas están en Ready (100 %), superando el umbral del 90 %. Podemos avanzar con la creación del sprint.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: El sprint S-1 ("Sprint 1") ha sido creado correctamente con las fechas del 2026-12-27 al 2027-01-09 y una capacity de 24 story points.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: Objetivo del sprint: Habilitar la gestión completa de disponibilidad, vacaciones y citas de la psicóloga en su panel privado para operar su agenda diaria.

Candidatas:
- US-1 — Configurar la disponibilidad semanal: Permite definir los huecos de atención y duración para las reservas.
- US-3 — Gestionar las citas: Permite a la psicóloga ver, crear, editar y eliminar citas en un solo lugar.
- US-2 — Vacaciones: Permite pausar la agenda y configurar periodos de vacaciones.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Ana** (registro): US-1 asignada y comprometida en el sprint S-1.

**#11 Dev Bruno**: Tomo: US-3

**#12 Dev Bruno** (registro): US-3 asignada al sprint S-1 y pasada a Committed.

**#13 Quality Engineer**: Tomo: US-2

**#14 Quality Engineer** (registro): US-2 asignada a S-1 y movida a Committed.

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#15 Product Owner**: _(pasó)_

**#16 Dev Ana**: _(pasó)_

**#17 Dev Bruno**: Riesgo técnico registrado en US-3 sobre la validación estricta de solapamiento con el descanso activo.

**#18 Quality Engineer**: Riesgo de prueba registrado en US-2 para asegurar el bloqueo correcto de huecos por vacaciones.

**#19 Tech Architect**: Registré la dependencia técnica entre US-3 y US-1 (R-15).

**#20 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#21 Scrum Master**: Sprint Goal registrado exitosamente en el sprint S-1: "Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga."

### Paso 9 — Cierre

_completo_

**#22 Scrum Master**: **Decisiones**
- Se creó el sprint **S-1** (del 2026-12-27 al 2027-01-09) con una capacidad de 24 story points.
- Se compuerta cumplida al 100% (3 de 3 stories en Ready).
- Se comprometieron tres user stories al sprint con un total de 16 story points:
  - **US-1** (Configurar la disponibilidad semanal) - 5 SP
  - **US-3** (Gestionar las citas) - 8 SP
  - **US-2** (Vacaciones) - 3 SP
- Se estableció el **Sprint Goal**: "Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga."
- Se registraron los riesgos y dependencias técnicas identificados por el equipo de desarrollo, TA y QE.

**Pendiente**
- Ninguno. Todas las stories candidatas fueron comprometidas y el sprint quedó configurado correctamente.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está correctamente redactada con el rol de psicóloga, la acción de configurar y el valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida en 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está claramente explicado y entendido por el equipo. | Dev Ana |
| 4 | sí | La story tiene asignados 5 story points y es adecuada para completarse en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables e incluyen casos límite y de error validados por el equipo. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos ya fueron identificados y registrados correctamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con principios, decisiones y estructura de datos compatible con la versión anterior. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración (pytest) y E2E (Selenium). | Quality Engineer |
| 9 | sí | El equipo sabe perfectamente cómo mostrarla en funcionamiento durante la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-1 durante el próximo sprint. | Scrum Master |

### US-2 — Vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está redactada con el rol, la acción y el valor de negocio correctos. | Dev Ana |
| 2 | sí | La prioridad está definida en 3 en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de pausar la agenda y gestionar los descansos está claro para todo el equipo. | Dev Ana |
| 4 | sí | La story tiene 3 story points asignados y entra holgadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de vacaciones y las validaciones de fechas y citas superpuestas son claros y testeables. | Quality Engineer |
| 6 | sí | Las dependencias con la US-1 y la US-3 están debidamente identificadas y registradas en el tablero. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de vacaciones y su impacto en las reservas y citas existentes. | Tech Architect |
| 8 | sí | El equipo comprende cómo probar el módulo de vacaciones y su impacto en las citas existentes mediante pruebas unitarias y de integración. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones funcionando en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-2 durante el próximo sprint. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está correctamente escrita con rol, acción y valor. | Dev Ana |
| 2 | sí | La prioridad está definida en 2 en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está claro y entendido por todo el equipo. | Dev Ana |
| 4 | sí | La story tiene asignados 8 story points y es adecuada para completarse en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación y casos límite de solapamiento y validación están claros y son verificables. | Quality Engineer |
| 6 | sí | Las dependencias funcionales y técnicas con la US-1 están debidamente identificadas y registradas. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de citas y validación de solapamientos con descanso activo. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear la gestión de citas y las validaciones mediante pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla funcionando en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-3 durante el próximo sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-27T11:54:17-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-27; fin: — → 2027-01-09; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-27T11:54:23-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-27T11:54:25-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-27T11:54:31-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-27T11:54:33-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-27T11:54:52-03:00 | Quality Engineer | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-27T11:54:54-03:00 | Quality Engineer | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-27T11:55:05-03:00 | Product Owner | crear_registro | US-1 | registro R-11: — → {"tipo": "riesgo", "descripcion": "Riesgo de negocio: Posible confusión inicial de la psicóloga al revisar citas existentes que queden fuera de la nueva disponibilidad tras la configuración semanal.", "responsable": "po", "estado": "abierto"} | aceptado |
| 2026-12-27T11:55:08-03:00 | Dev Ana | crear_registro | US-3 | registro R-12: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: asegurar el correcto cálculo de solapes incluyendo el descanso activo en las consultas a base de datos de MySQL con Django", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:55:12-03:00 | Dev Bruno | crear_registro | US-3 | registro R-13: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: la validación de solapamiento de citas debe incluir estrictamente el tiempo de descanso activo configurado para cada modalidad, tal como establece la regla de negocio.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:55:17-03:00 | Quality Engineer | crear_registro | US-2 | registro R-14: — → {"tipo": "riesgo", "descripcion": "Riesgo de prueba: validar que el modo vacaciones y los periodos bloqueen correctamente los huecos de reserva sin afectar las citas ya confirmadas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-27T11:55:23-03:00 | Tech Architect | crear_registro | US-3 | registro R-15: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica de US-3 respecto a US-1: la validación de la hora de inicio de las citas requiere que US-1 provea la lógica de cálculo de huecos semanales y la configuración de duración y descanso por modalidad.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:55:33-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga. | aceptado |
