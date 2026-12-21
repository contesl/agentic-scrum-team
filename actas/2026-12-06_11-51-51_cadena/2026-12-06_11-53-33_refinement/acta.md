# Acta: refinement — 2026-12-06_11-53-33_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-06T11:53:33-03:00
- **Fin**: 2026-12-06T12:02:58-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 140 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Definition of Ready: 1)
- **Turnos usados**: 95 de 140
- **Cómo terminó**: completa
- **Cadena**: 2026-12-06_11-51-51_cadena (vuelta 1)
- **Contexto recortado por el límite**: fundamentos

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-2 | Configurar modo y periodos de vacaciones | Ready | 2 | 3 | ninguno |
| US-3 | Gestionar citas en la agenda | Ready | 2 | 8 | ninguno |

## Decisiones y pendiente

**Decisiones**
- Se revisaron, estimaron y completaron los 10 criterios del Definition of Ready para US-1, US-2 y US-3.
- Se pasaron exitosamente a estado **Ready** las user stories US-1 (5 story points), US-2 (3 story points) y US-3 (8 story points).
- Se registraron los riesgos y action items técnicos necesarios para las stories.

**Pendiente**
- Ninguna user story quedó pendiente de refinamiento; todas las candidatas están listas para la planificación del sprint.

## Conversación

### Paso 1 — Presentación de candidatas

_completo_

**#1 Product Owner**: Presento las stories candidatas para este refinamiento, ordenadas por prioridad:

- **US-1 (Prioridad 1)**: Configurar la disponibilidad semanal. Busca permitir a la psicóloga definir duración de sesiones, descansos, turnos y huecos semanales, base para las reservas.
- **US-2 (Prioridad 2)**: Configurar modo y periodos de vacaciones. Busca permitir pausar la agenda y definir periodos sin atención.
- **US-3 (Prioridad 2)**: Gestionar citas en la agenda. Busca proveer el CRUD completo de citas de la psicóloga respetando huecos, turnos y solapamientos.

Todas las stories han sido pasadas a estado *Refining*.

### Paso 2 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

**#4 Quality Engineer**: _(pasó)_

**#5 Dev Ana**: _(pasó)_

**#6 Dev Bruno**: _(pasó)_

**#7 Scrum Master**: _(pasó)_

### Paso 3.1 — Aclaración — US-1

_terminó porque en una vuelta nadie agregó nada_

**#8 Product Owner**: US-1 busca que la psicóloga configure de forma independiente la disponibilidad para consultas online y presenciales (duración, descansos, turnos y huecos semanales), además de los días límite de reserva anticipada, asegurando que solo se agenden citas en horarios válidos. Los criterios de aceptación definen los cálculos exactos para los huecos de los turnos según la modalidad. Quedo a disposición del equipo para cualquier duda sobre los requisitos de negocio.

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

**#11 Quality Engineer**: _(pasó)_

**#12 Tech Architect**: _(pasó)_

**#13 Scrum Master**: _(pasó)_

**#14 Product Owner**: _(pasó)_

**#15 Dev Ana**: _(pasó)_

**#16 Dev Bruno**: _(pasó)_

**#17 Quality Engineer**: _(pasó)_

**#18 Tech Architect**: _(pasó)_

**#19 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-1

_completo_

**#20 Dev Ana**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos semanales según modalidad, descansos y turnos, la interfaz de selección y sus pruebas asociadas.

**#21 Dev Bruno**: Estimación: 8
Justificación: Implica implementar la lógica compleja de cálculo de huecos semanales diferenciando modalidad online y presencial, turnos, descansos activos y los avisos de revisión al cambiar la configuración, además de las pruebas unitarias y de integración obligatorias con pytest.

**#22 Quality Engineer**: Estimación: 5
La story requiere implementar lógica de cálculo de huecos con múltiples variables (duración, descansos, turnos) y la interfaz de rejilla semanal, además de sus respectivas pruebas unitarias y de integración con pytest y Selenium.

**#23 Tech Architect**: Estimación: 5
La lógica para calcular la rejilla semanal, separar modalidades, aplicar turnos y descansos con validaciones en Django y MySQL requiere desarrollo e integración de pruebas robustas, pero es acotada.

**#24 Dev Ana** (registro): Listo, estimación registrada para US-1 (5 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 8 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#25 Tech Architect**: Registré el riesgo R-1 sobre la compatibilidad de los esquemas de disponibilidad en MySQL.

**#26 Dev Ana**: _(pasó)_

**#27 Dev Bruno**: _(pasó)_

**#28 Quality Engineer**: He registrado el action item R-2 para asegurar la cobertura de pruebas E2E con Selenium en los cálculos de huecos.

**#29 Product Owner**: _(pasó)_

**#30 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-1

_terminó por su límite de vueltas_

**#31 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-1.

**#32 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-1.

**#33 Dev Ana**: _(pasó)_

**#34 Dev Bruno**: _(pasó)_

**#35 Scrum Master**: He registrado el criterio 10 del DoR de US-1 como cumplido: el equipo cuenta con el staffing adecuado para el desarrollo.

### Paso 3.5 — Ready — US-1

_completo_

**#36 Scrum Master**: US-1 cumple con todos los 10 criterios del DoR y tiene sus story points asignados, por lo que ha sido movida a Ready.

### Paso 3.1 — Aclaración — US-2

_terminó porque en una vuelta nadie agregó nada_

**#37 Product Owner**: US-2 permite a la psicóloga pausar la agenda mediante un interruptor de modo vacaciones (con mensaje opcional para pacientes) y registrar periodos de vacaciones por fecha de inicio y fin. Durante estos periodos y con el modo activo, no se ofrecen huecos para reservar. Sobre la duda de si el modo vacaciones impide también a la psicóloga crear citas a mano en el panel: la decisión de negocio es que **el modo vacaciones y los periodos de vacaciones solo detienen las reservas automáticas de los pacientes**; la psicóloga mantiene la libertad de crear citas a mano en su panel si lo necesita (por ejemplo, una atención excepcional acordada de forma interna).

**#38 Dev Ana**: _(pasó)_

**#39 Dev Bruno**: _(pasó)_

**#40 Quality Engineer**: _(pasó)_

**#41 Tech Architect**: _(pasó)_

**#42 Scrum Master**: _(pasó)_

**#43 Product Owner**: _(pasó)_

**#44 Dev Ana**: _(pasó)_

**#45 Dev Bruno**: _(pasó)_

**#46 Quality Engineer**: _(pasó)_

**#47 Tech Architect**: _(pasó)_

**#48 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-2

_completo_

**#49 Dev Ana**: Estimación: 3
Justificación: Implica la adición del interruptor de modo vacaciones, la gestión de rangos de fechas y la validación en el motor de reservas. Relativamente simple.

**#50 Dev Bruno**: Estimación: 5
Justificación: Requiere implementar el manejo de rangos de fechas de vacaciones, el interruptor de modo vacaciones con mensaje y validar que se bloqueen exclusivamente las reservas de pacientes sin restringir la carga manual de la psicóloga, más pruebas unitarias y de integración.

**#51 Quality Engineer**: Estimación: 3
La story es acotada e incluye la gestión del interruptor de vacaciones y los periodos por fecha, con su respectiva cobertura de pruebas unitarias y de integración.

**#52 Tech Architect**: Estimación: 3
Es una historia acotada que involucra un interruptor de estado y la gestión de periodos con validación de fechas en la base de datos, además de sus respectivas pruebas unitarias y de integración.

**#53 Dev Ana** (registro): Listo, estimación registrada para US-2 (3 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 5 |
| Quality Engineer | 3 |
| Tech Architect | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-2

_terminó porque en una vuelta nadie agregó nada_

**#54 Tech Architect**: _(pasó)_

**#55 Dev Ana**: _(pasó)_

**#56 Dev Bruno**: _(pasó)_

**#57 Quality Engineer**: _(pasó)_

**#58 Product Owner**: _(pasó)_

**#59 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-2

_terminó por su límite de vueltas_

**#60 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-2.

**#61 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-2.

**#62 Dev Ana**: _(pasó)_

**#63 Dev Bruno**: _(pasó)_

**#64 Scrum Master**: He registrado el criterio 10 del DoR de US-2 como cumplido: el equipo cuenta con el staffing adecuado para el desarrollo.

### Paso 3.5 — Ready — US-2

_completo_

**#65 Scrum Master**: US-2 cumple con todos los 10 criterios del DoR y tiene sus story points asignados, por lo que ha sido movida a Ready.

[Respuesta cortada: los datos consultados no entran en el contexto del modelo.]

### Paso 3.1 — Aclaración — US-3

_terminó porque en una vuelta nadie agregó nada_

**#66 Product Owner**: US-3 cubre la gestión completa de citas (ver listado paginado con filtros, crear, editar y eliminar). Respecto a las dos dudas abiertas en la Feature:
1. **¿En qué estado queda una cita creada a mano?** Queda directamente en estado **confirmada**, ya que al ser acordada y cargada por la propia psicóloga en su panel, se asume que está confirmada de entrada (a diferencia de las reservas de pacientes que podrían requerir confirmación).
2. **¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?** La regla de negocio es que **las citas existentes no se eliminan ni modifican automáticamente**; se mantienen agendadas y la psicóloga podrá gestionarlas (cancelarlas o reasignarlas) de forma manual desde su listado de citas si lo considera necesario.

**#67 Dev Ana**: _(pasó)_

**#68 Dev Bruno**: _(pasó)_

**#69 Quality Engineer**: _(pasó)_

**#70 Tech Architect**: _(pasó)_

**#71 Scrum Master**: _(pasó)_

**#72 Product Owner**: _(pasó)_

**#73 Dev Ana**: _(pasó)_

**#74 Dev Bruno**: _(pasó)_

**#75 Quality Engineer**: _(pasó)_

**#76 Tech Architect**: _(pasó)_

**#77 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-3

_completo_

**#78 Dev Ana**: Estimación: 8
Justificación: Abarca CRUD completo de citas, listado paginado, filtros avanzados y validaciones de solapamiento en la agenda, requiriendo un esfuerzo mayor y pruebas robustas.

**#79 Dev Bruno**: Estimación: 8
Justificación: Abarca listado paginado con filtros, creación, edición y eliminación de citas, incluyendo la regla de estado confirmado por defecto y su integración con la agenda y pruebas completas.

**#80 Quality Engineer**: Estimación: 5
La story abarca operaciones CRUD completas sobre citas, validaciones de solapamiento y filtrado/paginación, requiriendo pruebas unitarias, de integración y de interfaz exhaustivas.

**#81 Tech Architect**: Estimación: 8
Implica el listado paginado con filtros, la lógica compleja de validación de solapamientos incluyendo descansos y la gestión completa (crear, editar, eliminar) en Django con pruebas exhaustivas.

**#82 Dev Ana** (registro): Listo, estimación registrada para US-3 (8 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 8 |
| Dev Bruno | 8 |
| Quality Engineer | 5 |
| Tech Architect | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#83 Tech Architect**: Registré el riesgo R-3 sobre el rendimiento de la validación de solapamientos con descansos.

**#84 Dev Ana**: _(pasó)_

**#85 Dev Bruno**: _(pasó)_

**#86 Quality Engineer**: He registrado el action item R-4 para validar los casos de prueba con solapamientos y paginación en US-3.

**#87 Product Owner**: _(pasó)_

**#88 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-3

_terminó por su límite de vueltas_

**#89 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-3.

**#90 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-3.

**#91 Dev Ana**: _(pasó)_

**#92 Dev Bruno**: _(pasó)_

**#93 Scrum Master**: He registrado el criterio 10 del DoR de US-3 como cumplido: el equipo cuenta con el staffing adecuado para el desarrollo.

### Paso 3.5 — Ready — US-3

_completo_

**#94 Scrum Master**: US-3 cumple con todos los 10 criterios del DoR y tiene sus story points asignados, por lo que ha sido movida a Ready.

[Respuesta cortada: los datos consultados no entran en el contexto del modelo.]

[Respuesta cortada: los datos consultados no entran en el contexto del modelo.]

### Paso 4 — Cierre

_completo_

**#95 Scrum Master**: **Decisiones**
- Se revisaron, estimaron y completaron los 10 criterios del Definition of Ready para US-1, US-2 y US-3.
- Se pasaron exitosamente a estado **Ready** las user stories US-1 (5 story points), US-2 (3 story points) y US-3 (8 story points).
- Se registraron los riesgos y action items técnicos necesarios para las stories.

**Pendiente**
- Ninguna user story quedó pendiente de refinamiento; todas las candidatas están listas para la planificación del sprint.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 1-Critical. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y huecos semanales están articulados y entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 5 puntos y su tamaño es adecuado para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación definen claramente los escenarios de prueba para turnos, duraciones y descansos, siendo completamente testeables. | Quality Engineer |
| 6 | sí | Las dependencias técnicas y de esquemas de datos han sido identificadas y registradas. | Dev Ana |
| 7 | sí | Se cuenta con una solución técnica clara basada en Django y MySQL que cubre el cálculo de la rejilla semanal, turnos y descansos. | Tech Architect |
| 8 | sí | El equipo comprende cómo verificar los cálculos de huecos semanales mediante pruebas unitarias, de integración y validación en interfaz. | Quality Engineer |
| 9 | sí | El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review. | Dev Bruno |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para desarrollar US-1 en este ciclo. | Scrum Master |

### US-2 — Configurar modo y periodos de vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story posee formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 2-High. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre el modo vacaciones y periodos de pausa están entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 3 puntos y es adecuada para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación definen claramente el comportamiento del modo vacaciones y los periodos con validación de fechas, siendo testeables. | Quality Engineer |
| 6 | sí | No se identificaron dependencias externas complejas para esta story. | Dev Ana |
| 7 | sí | Solución técnica definida para el manejo del modo vacaciones y rangos de fechas en MySQL y Django. | Tech Architect |
| 8 | sí | El equipo comprende cómo verificar los periodos de vacaciones y la desactivación de huecos mediante pruebas unitarias e integración. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo demostrar la activación de vacaciones y la ausencia de huecos en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para llevar adelante US-2. | Scrum Master |

### US-3 — Gestionar citas en la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad está claramente definida por el PO en 2-High. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre gestión de citas y reglas de solapamiento están claros y entendidos. | Dev Ana |
| 4 | sí | La story está estimada en 8 puntos y su tamaño es adecuado para completarse en el sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación para el listado, creación, edición y eliminación de citas son claros y testeables. | Quality Engineer |
| 6 | sí | Las dependencias de base de datos y validaciones de agenda han sido identificadas. | Dev Ana |
| 7 | sí | Solución técnica definida para la gestión de citas, listados, filtros y validación de solapamientos con descansos. | Tech Architect |
| 8 | sí | El equipo comprende los escenarios de prueba para solapamientos, validaciones de fecha y operaciones CRUD de citas. | Quality Engineer |
| 9 | sí | El equipo y el PO entienden cómo demostrar el listado de citas, filtros y operaciones CRUD en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para abordar US-3. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-06T11:53:37-03:00 | Product Owner | cambiar_estado | US-1 | estado: Approved → Refining | aceptado |
| 2026-12-06T11:53:38-03:00 | Product Owner | cambiar_estado | US-2 | estado: Approved → Refining | aceptado |
| 2026-12-06T11:53:40-03:00 | Product Owner | cambiar_estado | US-3 | estado: Approved → Refining | aceptado |
| 2026-12-06T11:55:23-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-06T11:55:31-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Verificar compatibilidad de esquemas de disponibilidad existentes en MySQL de la versión anterior.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-06T11:55:40-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "action item", "descripcion": "Asegurar la cobertura de pruebas automatizadas E2E con Selenium para los cálculos complejos de huecos semanales y descansos.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-06T11:55:48-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación definen claramente los escenarios de prueba para turnos, duraciones y descansos, siendo completamente testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T11:55:50-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo verificar los cálculos de huecos semanales mediante pruebas unitarias, de integración y validación en interfaz.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T11:55:54-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Se cuenta con una solución técnica clara basada en Django y MySQL que cubre el cálculo de la rejilla semanal, turnos y descansos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-06T11:55:59-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story cuenta con formato estándar de user story detallando rol, acción y beneficio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:08-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad en el backlog está claramente definida por el PO en 1-Critical.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:12-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre disponibilidad y huecos semanales están articulados y entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:47-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 puntos y su tamaño es adecuado para completarse en un sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:49-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas y de esquemas de datos han sido identificadas y registradas.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:51-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:56:55-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 9: {"cumplido": true, "motivo": "El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review.", "agente": "dev-ana", "rol": "Dev"} → {"cumplido": true, "motivo": "El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-06T11:57:02-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para desarrollar US-1 en este ciclo.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-06T11:57:06-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-06T11:57:49-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-06T11:58:40-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación definen claramente el comportamiento del modo vacaciones y los periodos con validación de fechas, siendo testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T11:58:42-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo verificar los periodos de vacaciones y la desactivación de huecos mediante pruebas unitarias e integración.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T11:58:47-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Solución técnica definida para el manejo del modo vacaciones y rangos de fechas en MySQL y Django.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-06T11:58:51-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story posee formato estándar de user story detallando rol, acción y beneficio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:58:53-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad en el backlog está claramente definida por el PO en 2-High.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:58:56-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre el modo vacaciones y periodos de pausa están entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:58:58-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 3 puntos y es adecuada para completarse en un sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:59:00-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "No se identificaron dependencias externas complejas para esta story.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:59:02-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben cómo demostrar la activación de vacaciones y la ausencia de huecos en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T11:59:46-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para llevar adelante US-2.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-06T11:59:52-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
| 2026-12-06T12:00:45-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-06T12:00:51-03:00 | Tech Architect | crear_registro | US-3 | registro R-3: — → {"tipo": "riesgo", "descripcion": "Validar el rendimiento de la regla de solapamiento con descansos en consultas masivas de citas en MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-06T12:01:01-03:00 | Quality Engineer | crear_registro | US-3 | registro R-4: — → {"tipo": "action item", "descripcion": "Validar escenarios de prueba con solapamientos complejos y paginación masiva de citas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-06T12:01:44-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación para el listado, creación, edición y eliminación de citas son claros y testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T12:01:46-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende los escenarios de prueba para solapamientos, validaciones de fecha y operaciones CRUD de citas.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-06T12:01:52-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Solución técnica definida para la gestión de citas, listados, filtros y validación de solapamientos con descansos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-06T12:01:57-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story cuenta con formato estándar de user story detallando rol, acción y beneficio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:01:59-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está claramente definida por el PO en 2-High.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:02:01-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre gestión de citas y reglas de solapamiento están claros y entendidos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:02:03-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 8 puntos y su tamaño es adecuado para completarse en el sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:02:05-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias de base de datos y validaciones de agenda han sido identificadas.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:02:08-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO entienden cómo demostrar el listado de citas, filtros y operaciones CRUD en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-06T12:02:47-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para abordar US-3.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-06T12:02:52-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
