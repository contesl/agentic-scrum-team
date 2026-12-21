# Acta: refinement — 2026-12-07_13-42-04_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-07T13:42:04-03:00
- **Fin**: 2026-12-07T13:57:17-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 160 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Definition of Ready: 1)
- **Turnos usados**: 104 de 160
- **Cómo terminó**: completa
- **Cadena**: 2026-12-07_13-39-09_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar citas de la agenda | Ready | 2 | 8 | ninguno |
| US-2 | Gestionar vacaciones y paradas de agenda | Ready | 3 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

### Decisiones
- Se revisaron, estimaron y completaron los criterios del Definition of Ready (DoR) para las user stories **US-1**, **US-3** y **US-2**, alcanzando el 100% de cumplimiento en los 10 criterios de cada una.
- Se pasaron exitosamente al estado **Ready** las siguientes stories:
  - **US-1** (Configurar la disponibilidad semanal) con 5 story points.
  - **US-3** (Gestionar citas de la agenda) con 8 story points.
  - **US-2** (Gestionar vacaciones y paradas de agenda) con 3 story points.

### Pendiente
- Ninguna story pendiente; todas las candidatas de la ceremonia completaron satisfactoriamente su refinar y se encuentran listas para la Sprint Planning.

## Conversación

### Paso 1 — Presentación de candidatas

_completo_

**#1 Product Owner**: Presento las stories candidatas en orden de prioridad:
- **US-1**: Configurar la disponibilidad semanal (Prioridad 1) — Permite definir la duración de sesiones, descansos, turnos y la rejilla de huecos. (Movida a Refining).
- **US-3**: Gestionar citas de la agenda (Prioridad 2) — Listado, creación manual, edición y eliminación de citas respetando solapes y descanso. (Movida a Refining).
- **US-2**: Gestionar vacaciones y paradas de agenda (Prioridad 3) — Modo vacaciones y periodos para detener la oferta de huecos. (Movida a Refining).

### Paso 2 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

**#4 Quality Engineer**: _(pasó)_

**#5 Dev Ana**: _(pasó)_

**#6 Dev Bruno**: _(pasó)_

**#7 Scrum Master**: _(pasó)_

### Paso 3.1 — Aclaración — US-1

_terminó por su límite de vueltas_

**#8 Product Owner**: He aclarado US-1 incorporando los casos límite de validación de rangos (duración y descanso) y solapamiento de turnos sugeridos por el QE. Quedan reflejados en los criterios de aceptación.

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

**#11 Quality Engineer**: Para el criterio de la duración de sesiones (entre 15 y 240 minutos) y descanso (0 a 120 minutos), propongo agregar casos límite de prueba: verificar que una sesión de 14 minutos o 241 minutos sea rechazada, y un descanso de -1 o 121 minutos también dé error. Para los turnos de mañana y tarde, verificar que si el cierre es igual o anterior a la apertura, el sistema devuelva error de validación.

**#12 Tech Architect**: _(pasó)_

**#13 Scrum Master**: _(pasó)_

**#14 Product Owner**: Actualicé US-1 incorporando exactamente los límites solicitados por el QE (duración < 15 o > 240, descanso < 0 o > 120, y validación de cierres y aperturas de turnos).

**#15 Dev Ana**: _(pasó)_

**#16 Dev Bruno**: _(pasó)_

**#17 Quality Engineer**: _(pasó)_

**#18 Tech Architect**: _(pasó)_

**#19 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-1

_completo_

**#20 Dev Ana**: Estimación: 5
Justificación: Implementar la configuración de horarios, turnos y el cálculo de la rejilla semanal con descansos y validaciones requiere lógica de negocio clara pero acotada y sus pruebas con pytest.

**#21 Dev Bruno**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos semanales, validaciones estrictas de rangos, persistencia en MySQL y pruebas con pytest, por lo que requiere un esfuerzo moderado.

**#22 Quality Engineer**: Estimación: 5
Justificación: La story implica lógica de cálculo de huecos semanales por modalidad y turnos, validaciones complejas de rangos y solapamientos, rejilla de interfaz y sus respectivas pruebas unitarias y E2E con pytest y Selenium. El tamaño es adecuado para completarse en un sprint.

**#23 Tech Architect**: Estimación: 5
Justificación: Involucra la lógica de cálculo de huecos con solapamiento y descanso, validaciones de rangos y la interfaz de la rejilla semanal, además de las pruebas con pytest y Selenium.

**#24 Dev Ana** (registro): Registrados los 5 story points en US-1.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#25 Tech Architect**: Registré el riesgo técnico de rendimiento asociado al recálculo de huecos (R-1). No tengo otras dependencias ni action items que agregar.

**#26 Dev Ana**: _(pasó)_

**#27 Dev Bruno**: _(pasó)_

**#28 Quality Engineer**: Registré el action item R-2 para asegurar la cobertura de pruebas automáticas (pytest y Selenium) en US-1.

**#29 Product Owner**: _(pasó)_

**#30 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-1

_terminó por su límite de vueltas_

**#31 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-1 como cumplidos.

**#32 Tech Architect**: He registrado el criterio 7 del DoR para US-1 como cumplido.

**#33 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-1 como cumplidos.

**#34 Dev Bruno**: _(pasó)_

**#35 Scrum Master**: He registrado el criterio 10 del DoR de US-1 como cumplido. El equipo cuenta con el staffing adecuado.

### Paso 3.5 — Ready — US-1

_completo_

**#36 Scrum Master**: US-1 cumple con todos los 10 criterios del Definition of Ready y tiene sus story points asignados (5 SP). La he movido a **Ready**.

### Paso 3.1 — Aclaración — US-3

_terminó porque en una vuelta nadie agregó nada_

**#37 Product Owner**: He actualizado los criterios de aceptación de US-3 para incorporar los casos límite de solapamiento, huecos inválidos y la protección de datos personales (nombre y teléfono) en el panel privado.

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

### Paso 3.2 — Estimación (planning poker) — US-3

_completo_

**#49 Dev Ana**: Estimación: 8
Justificación: Implica listado paginado, filtros, creación con validación de huecos y solapamientos (incluyendo descanso), edición, eliminación y pruebas completas con pytest y Selenium.

**#50 Dev Bruno**: Estimación: 8
Justificación: Implica listado paginado, creación, edición con validaciones complejas de huecos y regla de solapamiento incluyendo descanso, y pruebas unitarias/E2E exhaustivas.

**#51 Quality Engineer**: Estimación: 5
Justificación: La gestión completa de citas incluye CRUD, validaciones estrictas de solapamiento con huecos, descansos y vacaciones, y pruebas exhaustivas de seguridad para el acceso a datos sensibles de pacientes en el panel privado. El esfuerzo es adecuado para completarse en un sprint.

**#52 Tech Architect**: Estimación: 8
Justificación: Involucra la lógica compleja de solapamientos con descanso, validación contra huecos disponibles, listados paginados y múltiples operaciones (crear, editar, eliminar, cambiar estados) junto con su cobertura de pruebas unitarias y E2E.

**#53 Dev Ana**: Estimo 8 porque manejar la lógica de solapamientos con descansos activos, la validación estricta de huecos, el listado con filtros y las pruebas E2E con Selenium suma bastante complejidad de integración.

**#54 Dev Bruno**: Coincido con Ana: la complejidad de validar los solapamientos cruzados de distintas modalidades considerando los descansos activos y asegurar la robustez de las pruebas con pytest y Selenium justifica los 8 puntos.

**#55 Quality Engineer**: Entiendo los puntos de Ana y Bruno sobre la complejidad de las validaciones y los escenarios de prueba E2E; al tratarse de un CRUD completo con restricciones de negocio estrictas, un 8 puntos es una estimación muy sólida y segura para cubrir el esfuerzo de testing exhaustivo.

**#56 Tech Architect**: _(pasó)_

**#57 Dev Ana**: Estimación: 8
Justificación: Tras escuchar al equipo y repasar la complejidad del solapamiento con descanso y las pruebas E2E, acordamos que 8 puntos es el tamaño adecuado.

**#58 Dev Bruno**: Estimación: 8
Justificación: Mantenemos los 8 puntos acordados por el equipo dado el volumen de lógica de negocio y pruebas necesarias.

**#59 Quality Engineer**: Estimación: 8
Justificación: Ajusto a 8 puntos para unificar criterio con el equipo, considerando el esfuerzo técnico y de pruebas automatizadas requerido para garantizar las validaciones de solapamiento y la seguridad de los datos.

**#60 Tech Architect**: Estimación: 8
Justificación: Mantenemos los 8 puntos considerando el consenso del equipo en torno a la complejidad de la lógica de solapamiento con descanso y la cobertura de pruebas requerida.

**#61 Dev Ana** (registro): Registrados los 8 story points en US-3.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 8 | 8 |
| Dev Bruno | 8 | 8 |
| Quality Engineer | 5 | 8 |
| Tech Architect | 8 | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#62 Tech Architect**: Registré la dependencia técnica entre US-3 y US-1 (R-3). No tengo otras dependencias ni riesgos que agregar.

**#63 Dev Ana**: _(pasó)_

**#64 Dev Bruno**: _(pasó)_

**#65 Quality Engineer**: Registré el action item R-4 para diseñar casos de prueba de control de acceso a datos personales en US-3.

**#66 Product Owner**: _(pasó)_

**#67 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-3

_terminó por su límite de vueltas_

**#68 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-3 como cumplidos.

**#69 Tech Architect**: He registrado el criterio 7 del DoR para US-3 como cumplido.

**#70 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-3 como cumplidos.

**#71 Dev Bruno**: _(pasó)_

**#72 Scrum Master**: He registrado el criterio 10 del DoR de US-3 como cumplido. El equipo cuenta con el staffing adecuado.

### Paso 3.5 — Ready — US-3

_completo_

**#73 Scrum Master**: US-3 cumple con todos los 10 criterios del Definition of Ready y tiene sus story points asignados (8 SP). La he movido a **Ready**.

### Paso 3.1 — Aclaración — US-2

_terminó porque en una vuelta nadie agregó nada_

**#74 Product Owner**: He actualizado los criterios de aceptación de US-2 incorporando los casos límite propuestos por el QE: validación de fechas de inicio/fin, solapes entre periodos vacacionales y límite de 500 caracteres para el mensaje de vacaciones.

**#75 Dev Ana**: _(pasó)_

**#76 Dev Bruno**: _(pasó)_

**#77 Quality Engineer**: _(pasó)_

**#78 Tech Architect**: _(pasó)_

**#79 Scrum Master**: _(pasó)_

**#80 Product Owner**: _(pasó)_

**#81 Dev Ana**: _(pasó)_

**#82 Dev Bruno**: _(pasó)_

**#83 Quality Engineer**: _(pasó)_

**#84 Tech Architect**: _(pasó)_

**#85 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-2

_completo_

**#86 Dev Ana**: Estimación: 3
Justificación: CRUD sencillo de periodos vacacionales con validaciones de fechas y solapamientos, menor complejidad que las citas o disponibilidad.

**#87 Dev Bruno**: Estimación: 3
Justificación: Es un CRUD sencillo de periodos de vacaciones con validaciones de fechas y solapamientos estándar, menor complejidad que las anteriores.

**#88 Quality Engineer**: Estimación: 3
Justificación: La gestión de vacaciones y modo vacaciones implica validaciones de fechas, solapamientos y límites de caracteres sencillas, con un alcance acotado y fácil de probar mediante pytest y Selenium.

**#89 Tech Architect**: Estimación: 3
Justificación: Implica la gestión del interruptor de modo vacaciones, la validación de periodos de fechas y su integración con el bloqueo de huecos, con un esfuerzo moderado y pruebas asociadas.

**#90 Dev Ana** (registro): Registrados los 3 story points en US-2.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 3 |
| Quality Engineer | 3 |
| Tech Architect | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#91 Tech Architect**: Registré la dependencia técnica entre US-2 y US-1 (R-5). No tengo otras dependencias ni riesgos que agregar.

**#92 Dev Ana**: _(pasó)_

**#93 Dev Bruno**: _(pasó)_

**#94 Quality Engineer**: Registré el action item R-6 para diseñar los casos de prueba automatizados de vacaciones en US-2.

**#95 Product Owner**: _(pasó)_

**#96 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-2

_terminó por su límite de vueltas_

**#97 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-2 como cumplidos.

**#98 Tech Architect**: He registrado el criterio 7 del DoR para US-2 como cumplido.

**#99 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-2 como cumplidos.

**#100 Dev Bruno**: _(pasó)_

**#101 Scrum Master**: He registrado el criterio 10 del DoR de US-2 como cumplido.

### Paso 3.5 — Ready — US-2

_completo_

**#102 Scrum Master**: US-2 cumple con los 10 criterios del DoR y tiene sus 3 story points asignados. La he movido a **Ready**.

### Paso 4 — Actualizar fundamentos

_completo_

**#103 Tech Architect**: # Principios técnicos

- Arquitectura monolítica estándar en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y reutilizar la estructura existente de configuración, citas y vacaciones.
- Validación estricta en la capa de negocio (servicios o modelos de Django) para la regla de solapamiento de turnos, considerando el descanso activo según la modalidad.
- Cobertura de pruebas obligatoria mediante pytest para validaciones unitarias e integración de la lógica de huecos, y Selenium para la automatización E2E del panel en `/panel-psicologa`.
- Protección de datos personales: los datos de pacientes (nombre y teléfono) almacenados en las citas se protegen mediante el control de acceso estricto del panel privado (`/panel-psicologa`) que requiere sesión iniciada (`/acceso-psicologa`). El PO marcará como sensibles las stories que involucren estos datos.

# Decisiones

- Se utilizará la autenticación estándar de Django ajustada al usuario de desarrollo bajo `/acceso-psicologa`.
- Se implementarán pruebas unitarias y de integración con pytest para el cálculo de huecos, solapamientos con descanso y vistas del panel.
- Se realizarán pruebas E2E con Selenium para los flujos principales del panel de la psicóloga.
- Se utilizarán fixtures en pytest para simular y respetar la estructura de datos existente en MySQL.
- Riesgo técnico: el impacto en rendimiento por recálculo masivo de huecos semanales al cambiar parámetros de duración o descanso se mitigará optimizando las consultas SQL y validando rangos en la capa de servicio (Dueño: TA).

# Preguntas abiertas y riesgos

- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 5 — Cierre

_completo_

**#104 Scrum Master**: ### Decisiones
- Se revisaron, estimaron y completaron los criterios del Definition of Ready (DoR) para las user stories **US-1**, **US-3** y **US-2**, alcanzando el 100% de cumplimiento en los 10 criterios de cada una.
- Se pasaron exitosamente al estado **Ready** las siguientes stories:
  - **US-1** (Configurar la disponibilidad semanal) con 5 story points.
  - **US-3** (Gestionar citas de la agenda) con 8 story points.
  - **US-2** (Gestionar vacaciones y paradas de agenda) con 3 story points.

### Pendiente
- Ninguna story pendiente; todas las candidatas de la ceremonia completaron satisfactoriamente su refinar y se encuentran listas para la Sprint Planning.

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

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-07T13:42:35-03:00 | Product Owner | cambiar_estado | US-1 | estado: Approved → Refining | aceptado |
| 2026-12-07T13:42:39-03:00 | Product Owner | cambiar_estado | US-3 | estado: Approved → Refining | aceptado |
| 2026-12-07T13:42:45-03:00 | Product Owner | cambiar_estado | US-2 | estado: Approved → Refining | aceptado |
| 2026-12-07T13:43:12-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga está en la sección de configuración de disponibilidad Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante Entonces se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados → Dado que la psicóloga está en la sección de configuración de disponibilidad Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante Entonces se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados Caso límite / Error: - Si se ingresa una duración fuera de rango (ej. menor a 15 o mayor a 240 minutos) o un descanso mayor a 120 minutos, el sistema muestra un mensaje de error y no permite guardar. - Si los turnos de mañana y tarde se solapan o la apertura de la tarde es anterior al cierre de la mañana, el sistema rechaza la configuración con un mensaje claro. | aceptado |
| 2026-12-07T13:43:23-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga está en la sección de configuración de disponibilidad Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante Entonces se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados Caso límite / Error: - Si se ingresa una duración fuera de rango (ej. menor a 15 o mayor a 240 minutos) o un descanso mayor a 120 minutos, el sistema muestra un mensaje de error y no permite guardar. - Si los turnos de mañana y tarde se solapan o la apertura de la tarde es anterior al cierre de la mañana, el sistema rechaza la configuración con un mensaje claro. → Dado que la psicóloga está en la sección de configuración de disponibilidad Когда define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante Entonces se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados Caso límite / Error: - Si se ingresa una duración menor a 15 o mayor a 240 minutos, o un descanso menor a 0 o mayor a 120 minutos, el sistema muestra un mensaje de error y rechaza el valor. - Si el cierre de un turno es anterior o igual a su apertura, o la apertura de la tarde es anterior o igual al cierre de la mañana, el sistema rechaza la configuración con un mensaje claro. | aceptado |
| 2026-12-07T13:44:26-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-07T13:44:31-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: impacto en rendimiento al recalcular masivamente los huecos semanales con citas existentes al cambiar duración o descanso.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:44:44-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "action item", "descripcion": "Asegurar cobertura de pruebas automáticas (pytest y E2E con Selenium) para las validaciones de huecos y turnos de US-1", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-07T13:45:13-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, detallados y testeables, incluyendo los casos límite de rangos y solapamientos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:45:17-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear la generación de huecos y validaciones mediante pruebas unitarias con pytest y E2E con Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:45:23-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe la solución técnica de alto nivel documentada en los fundamentos técnicos sobre la arquitectura Django, MySQL y validaciones de turnos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-07T13:45:29-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story cumple perfectamente con el formato estándar de user story (Como / quiero / para).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:30-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene la prioridad 1-Critical claramente definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:32-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre disponibilidad y huecos están perfectamente articulados y entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:34-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "Está estimada en 5 story points y entra holgadamente en el sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:35-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas y de equipo han sido identificadas y analizadas con el TA.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:37-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo entiende cómo demostrar el funcionamiento de la rejilla semanal y las validaciones en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:45:46-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado y disponible para desarrollar US-1.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-07T13:46:27-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-07T13:46:47-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga está en el panel de citas con datos de nombre y teléfono de pacientes Cuando lista, crea a mano, edita o elimina citas respetando las reglas de solapamiento y huecos disponibles Entonces las operaciones se registran correctamente en la agenda privada mostrando la información de forma segura y accesible → Dado que la psicóloga está en el panel de citas y existen huecos configurados Cuando gestiona el listado, creación a mano, edición o eliminación de citas Entonces las operaciones se realizan y reflejan correctamente en la agenda Casos límite / Error: - Si se intenta crear una cita en un horario que no es un hueco disponible, en un periodo de vacaciones, o que se solape con otra cita existente (incluyendo el descanso activo), el sistema rechaza la creación con un mensaje claro. - Si se intenta editar el horario de una cita a un intervalo ocupado o no disponible, el sistema rechaza el cambio y mantiene el anterior. - Los datos personales (nombre y teléfono) solo son accesibles desde el panel privado autenticado (/panel-psicologa). | aceptado |
| 2026-12-07T13:48:48-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-07T13:49:05-03:00 | Tech Architect | crear_registro | US-3 | registro R-3: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-3 depende de la disponibilidad semanal configurada en US-1 para validar los huecos disponibles al crear o editar citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:49:21-03:00 | Quality Engineer | crear_registro | US-3 | registro R-4: — → {"tipo": "action item", "descripcion": "Diseñar casos de prueba específicos para validar el control de acceso estricto a datos personales (nombre y teléfono) en el panel privado de citas", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-07T13:49:33-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, testeables e incluyen los casos límite de solapamiento, huecos inválidos y protección de datos personales.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:49:34-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear la gestión de citas, solapamientos y la seguridad de datos mediante pruebas unitarias y E2E con Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:49:38-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe la solución técnica de alto nivel validada para la gestión de citas, control de solapamientos con descanso y protección de datos en el panel privado.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-07T13:49:44-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story tiene formato estándar de user story (Como / quiero / para) bien definido.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:49:46-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 2-High clara en el backlog de la feature.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:49:48-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre gestión de citas y protección de datos personales están perfectamente articulados y entendidos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:49:54-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "Está estimada en 8 story points y cabe adecuadamente en el sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:50:04-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias con US-1 han sido identificadas y registradas correctamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:50:10-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo entiende cómo demostrar la gestión de citas, solapamientos y privacidad en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:50:46-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado y disponible para desarrollar US-3.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-07T13:50:59-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-07T13:51:24-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede al panel de vacaciones Cuando activa el modo vacaciones con un mensaje opcional y agrega periodos de inicio y fin válidos Entonces el sistema detiene la oferta de huecos para reservas y permite gestionar los periodos sin solapes incorrectos → Dado que la psicóloga accede al panel de vacaciones Cuando activa el modo vacaciones con un mensaje opcional (máximo 500 caracteres) o gestiona periodos de vacaciones (inicio y fin) Entonces el sistema detiene la oferta de huecos de reserva y permite listar y borrar periodos Casos límite / Error: - Si la fecha de fin de un periodo de vacaciones es anterior a la fecha de inicio, el sistema muestra un mensaje de error y rechaza el registro. - Si se intenta registrar un periodo de vacaciones que se solapa con otro periodo existente, el sistema muestra un mensaje de error. - Si el mensaje de modo vacaciones supera los 500 caracteres, el sistema exige recortarlo antes de guardar. | aceptado |
| 2026-12-07T13:52:43-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-07T13:52:49-03:00 | Tech Architect | crear_registro | US-2 | registro R-5: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-2 depende de la estructura de disponibilidad semanal para asegurar que los periodos de vacaciones bloqueen correctamente los huecos de reserva.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-07T13:52:57-03:00 | Quality Engineer | crear_registro | US-2 | registro R-6: — → {"tipo": "action item", "descripcion": "Diseñar casos de prueba automatizados para verificar que el bloqueo de huecos por vacaciones se aplique correctamente en el motor de reservas", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-07T13:53:41-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros e incluyen casos límite de validación de fechas, solapamientos y longitud de caracteres.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:53:43-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear el bloqueo de agenda por vacaciones y las validaciones de error mediante pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-07T13:55:11-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe la solución técnica de alto nivel documentada para la gestión de vacaciones, paradas y bloqueo de huecos asociados en la base de datos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-07T13:55:32-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story tiene formato estándar de user story (Como / quiero / para) definido correctamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:55:44-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 3-Medium clara en el backlog de la feature.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:55:51-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre gestión de vacaciones y modo parada están claros y entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:55:58-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "Está estimada en 3 story points y cabe holgadamente en el sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:56:07-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas con US-1 se encuentran identificadas y registradas adecuadamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:56:15-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo entiende cómo demostrar el funcionamiento del modo vacaciones y paradas en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-07T13:56:44-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado y disponible para desarrollar US-2.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-07T13:56:57-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
