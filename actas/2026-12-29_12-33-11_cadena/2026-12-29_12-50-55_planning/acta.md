> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: planning — 2026-12-29_12-50-55_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-29T12:50:55-03:00
- **Fin**: 2026-12-29T12:52:21-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 22 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-29_12-33-11_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Gestionar vacaciones y paradas de agenda | Committed | 2 | 3 | ninguno |
| US-3 | Gestionar las citas y la agenda | Committed | 1 | 5 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-29 al 2027-01-11, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 13
- **Sprint goal**: Implementar la configuración de disponibilidad semanal, la gestión de citas con control de solapamiento y descanso activo, y el modo vacaciones para la agenda de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas y la agenda | 5 | no |
| US-2 | Gestionar vacaciones y paradas de agenda | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Tech Architect | US-2 | rechazada | ya está en el sprint |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- **Compuerta:** Se cumplió con éxito (100% de las candidatas en Ready, superando el umbral del 90%).
- **Sprint S-1:** Creado con capacidad de 24 story points (del 2026-12-29 al 2027-01-11).
- **Compromiso:** Se comprometieron 13 story points (US-1: 5 SP, US-3: 5 SP, US-2: 3 SP), quedando 11 SP disponibles.
- **Sprint Goal:** "Implementar la configuración de disponibilidad semanal, la gestión de citas con control de solapamiento y descanso activo, y el modo vacaciones para la agenda de la psicóloga."
- **Riesgos y dependencias:** Se registraron la dependencia técnica (R-5) y los riesgos técnicos/de calidad (R-6, R-7, R-8) asociados a solapamiento, descanso activo y cifrado de datos.

**Pendiente**
- Ningún tema pendiente; el equipo inicia la ejecución de las stories comprometidas en el Sprint 1.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó porque en una vuelta nadie agregó nada_

**#1 Scrum Master**: _(pasó)_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que al ser acordada de forma directa (por ejemplo, por teléfono), no requiere un paso posterior de aprobación.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones conservan su estado y horario actual en la base de datos, pero se le muestra un aviso destacado a la psicóloga en su panel para que pueda revisarlas, reubicarlas o cancelarlas manualmente si corresponde.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes en este momento)*

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se cumplió: hay 3 de 3 candidatas en Ready (100%), superando el umbral del 90%. Podemos avanzar.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: Sprint S-1 creado exitosamente.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: Objetivo del sprint: Habilitar la gestión completa de la agenda de la psicóloga (configuración de disponibilidad, periodos de vacaciones y administración de citas) en el panel privado.

Candidatas:
- US-1 (Prioridad 1, 5 SP): Permite definir los horarios, duración y descansos de las sesiones para habilitar los huecos de reserva.
- US-3 (Prioridad 1, 5 SP): Permite ver, crear, editar y eliminar citas respetando reglas de solapamiento.
- US-2 (Prioridad 2, 3 SP): Permite pausar la agenda mediante el modo vacaciones y periodos específicos.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Ana** (registro): US-1 asignada y comprometida en el sprint S-1.

**#11 Dev Bruno**: Tomo: US-3

**#12 Dev Bruno** (registro): US-3 asignada al sprint S-1 y cambiada a Committed correctamente.

**#13 Quality Engineer**: _(pasó)_

**#14 Tech Architect**: Tomo: US-2

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#15 Product Owner**: _(pasó)_

**#16 Dev Ana**: Registrada la dependencia técnica (R-5) en US-1.

**#17 Dev Bruno**: Riesgo registrado (R-6) en US-3 sobre la validación de solapamiento con descanso activo.

**#18 Quality Engineer**: Riesgo de calidad registrado (R-7) en US-3 sobre la cobertura de casos límite en los solapamientos con descanso activo.

**#19 Tech Architect**: Riesgo técnico registrado (R-8) en US-3 sobre la persistencia y cifrado de datos en MySQL.

**#20 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#21 Scrum Master**: Sprint Goal registrado correctamente en S-1.

### Paso 9 — Cierre

_completo_

**#22 Scrum Master**: **Decisiones**
- **Compuerta:** Se cumplió con éxito (100% de las candidatas en Ready, superando el umbral del 90%).
- **Sprint S-1:** Creado con capacidad de 24 story points (del 2026-12-29 al 2027-01-11).
- **Compromiso:** Se comprometieron 13 story points (US-1: 5 SP, US-3: 5 SP, US-2: 3 SP), quedando 11 SP disponibles.
- **Sprint Goal:** "Implementar la configuración de disponibilidad semanal, la gestión de citas con control de solapamiento y descanso activo, y el modo vacaciones para la agenda de la psicóloga."
- **Riesgos y dependencias:** Se registraron la dependencia técnica (R-5) y los riesgos técnicos/de calidad (R-6, R-7, R-8) asociados a solapamiento, descanso activo y cifrado de datos.

**Pendiente**
- Ningún tema pendiente; el equipo inicia la ejecución de las stories comprometidas en el Sprint 1.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está escrita correctamente como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo comprende perfectamente. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren casos límite y de error. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en el tablero. | Dev Bruno |
| 7 | sí | Existe una solución técnica clara basada en Django, MySQL y la lógica de negocio para la generación de huecos y control de descansos. | Tech Architect |
| 8 | sí | El equipo cuenta con el enfoque de pruebas automatizadas con pytest y Selenium para validar la rejilla y los huecos. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la configuración de disponibilidad y la rejilla semanal en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad completa del equipo para trabajar en la US-1 durante el sprint. | Scrum Master |

### US-2 — Gestionar vacaciones y paradas de agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente estructurada como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | Tiene prioridad 2 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 3 story points y cabe perfectamente en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables e incluyen casos límite para el mensaje de vacaciones y las fechas. | Quality Engineer |
| 6 | sí | No se identifican dependencias externas complejas para la US-2. | Dev Bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia y control de vacaciones y bloqueos de agenda en Django y MySQL. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear la funcionalidad de vacaciones, paradas de agenda y sus validaciones de errores. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones y bloqueos en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-2 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas y la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está redactada correctamente como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, verificables e incluyen validaciones de solapamiento y protección de datos. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos de la US-3 están identificados y registrados en el tablero. | Dev Bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia, validación de solapamientos y protección de datos personales en la gestión de citas mediante Django y MySQL. | Tech Architect |
| 8 | sí | El equipo tiene claro el enfoque para testear la gestión de citas, solapamientos y seguridad de datos sensibles. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la gestión de citas y validaciones en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-3 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-29T12:51:07-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-29; fin: — → 2027-01-11; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-29T12:51:13-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-29T12:51:14-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-29T12:51:18-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-29T12:51:19-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-29T12:51:23-03:00 | Tech Architect | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-29T12:51:24-03:00 | Tech Architect | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-29T12:51:30-03:00 | Dev Ana | crear_registro | US-1 | registro R-5: — → {"tipo": "dependencia", "descripcion": "Dependencia del módulo de citas y vacaciones respecto a la correcta persistencia de la disponibilidad horaria semanal configurada en US-1.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-29T12:51:33-03:00 | Dev Bruno | crear_registro | US-3 | registro R-6: — → {"tipo": "riesgo", "descripcion": "Validación estricta de solapamiento con descanso activo en MySQL para US-3", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-29T12:51:36-03:00 | Quality Engineer | crear_registro | US-3 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: posibles casos límite en la validación de solapamientos con descansos activos que no estén cubiertos por las pruebas unitarias.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-29T12:51:57-03:00 | Tech Architect | crear_registro | US-3 | registro R-8: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: dependencia de la capa de persistencia en MySQL para respetar la configuración preexistente y el cifrado de datos de pacientes en US-3 y US-2.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-29T12:52:17-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar la configuración de disponibilidad semanal, la gestión de citas con control de solapamiento y descanso activo, y el modo vacaciones para la agenda de la psicóloga. | aceptado |
