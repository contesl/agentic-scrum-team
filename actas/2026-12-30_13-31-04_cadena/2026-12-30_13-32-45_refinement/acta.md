> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: refinement — 2026-12-30_13-32-45_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-30T13:32:45-03:00
- **Fin**: 2026-12-30T13:44:56-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 102 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-30_13-31-04_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-2 | Gestionar vacaciones y paradas de agenda | Ready | 2 | 3 | ninguno |
| US-3 | Gestionar las citas de la agenda | Ready | 2 | 5 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se revisaron y completaron los criterios del DoR y las estimaciones para las stories US-1, US-2 y US-3, las cuales quedaron aprobadas y pasaron al estado **Ready**.
- US-1 (Configurar la disponibilidad semanal): 5 story points, DoR completo.
- US-2 (Gestionar vacaciones y paradas de agenda): 3 story points, DoR completo.
- US-3 (Gestionar las citas de la agenda): 5 story points, DoR completo.

**Pendiente**
- Ninguna story candidata quedó pendiente; todas las analizadas alcanzaron el estado Ready para el próximo Sprint Planning.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

**#2 Product Owner**: P1: decido: el modo vacaciones solo detiene las reservas de pacientes; la psicóloga siempre puede crear citas a mano si lo necesita.
P2: decido: una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la acuerda y la registra ella misma.
P3: decido: las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni se modifican automáticamente, pero la psicóloga recibe una advertencia en el panel para revisarlas y gestionarlas manualmente.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Lenguaje Python con framework web Django y base de datos MySQL, respetando estrictamente el esquema de datos y la configuración previa de la versión anterior.
- Validación robusta de solapamiento de turnos que incluye automáticamente el tiempo de descanso configurado por modalidad.
- Protección de datos personales (nombres y teléfonos de los pacientes en las citas): cifrado en tránsito mediante HTTPS, control de acceso estricto al panel protegido por `/acceso-psicologa` y buenas prácticas de seguridad en Django para almacenamiento y consultas, requiriendo que el PO marque las stories correspondientes como sensibles.
- Estándares de testing obligatorios:
  - Pruebas unitarias con `pytest` para la lógica de cálculo de huecos y solapamientos.
  - Pruebas de integración con `pytest` para vistas y modelos en Django.
  - Pruebas E2E con `Selenium` para los flujos críticos del panel.
  - Uso de fixtures para simular datos previos y escenarios de vacaciones y citas.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas de pacientes; la psicóloga siempre puede crear citas a mano si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la acuerda y la registra ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni se modifican automáticamente, pero la psicóloga recibe una advertencia en el panel para revisarlas y gestionarlas manualmente.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas para este refinamiento:
- **US-1**: Configurar la disponibilidad semanal. Permite definir la duración de sesiones, descansos, turnos y rejilla semanal. (Pasada a Refining).
- **US-2**: Gestionar vacaciones y paradas de agenda. Permite activar el modo vacaciones y configurar periodos sin atención. (Pasada a Refining).
- **US-3**: Gestionar las citas de la agenda. Permite ver, crear a mano, editar y eliminar citas validando solapes y descansos. (Pasada a Refining).

### Paso 4 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

**#8 Quality Engineer**: _(pasó)_

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

### Paso 5.1 — Aclaración — US-1

_terminó porque en una vuelta nadie agregó nada_

**#11 Product Owner**: _(pasó)_

**#12 Dev Ana**: _(pasó)_

**#13 Dev Bruno**: _(pasó)_

**#14 Quality Engineer**: Para US-1, propongo los siguientes casos límite y de error para los criterios de aceptación:
- Duración de sesión en el límite inferior y superior (15 y 240 minutos) y valores fuera de rango (14 y 241 minutos).
- Descanso en 0 y 120 minutos, y valores fuera de rango.
- Solapamiento de turnos (apertura y cierre de mañana y tarde con horarios inválidos o invertidos).

**#15 Tech Architect**: Como TA, propongo validar técnicamente que el cálculo de los huecos maneje correctamente los redondeos y los límites exactos de los turnos de mañana y tarde, asegurando que ningún hueco supere el horario de cierre del turno.

**#16 Product Owner**: _(pasó)_

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 5
Justificación: Implica calcular la rejilla semanal combinando turnos, duración y descansos, además de las validaciones de rangos y avisos al cambiar la configuración. Con pytest cubrimos la lógica y la integración, así que entra bien en el sprint.

**#22 Dev Bruno**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos con duraciones y descansos variables, la rejilla semanal, la interfaz de configuración y su persistencia en base de datos con pruebas unitarias y E2E.

**#23 Quality Engineer**: Estimación: 5
Justificación: Incluye la lógica de cálculo de huecos, la interfaz de configuración y la cobertura completa de pruebas unitarias y de integración con pytest.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos semanales según la duración y el descanso por modalidad, manejar la interfaz de configuración y asegurar la persistencia en MySQL con pruebas unitarias e integración en pytest.

**#25 Dev Ana** (registro): Estimación registrada con éxito (5 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#26 Tech Architect**: He registrado el riesgo técnico R-1 sobre la compatibilidad del esquema MySQL. Paso.

**#27 Dev Ana**: _(pasó)_

**#28 Dev Bruno**: _(pasó)_

**#29 Quality Engineer**: He registrado el riesgo de pruebas R-2. Paso.

**#30 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#31 Dev Ana**: Criterio 4: cumplido (tiene story points 5 asignados y cabe perfectamente en un sprint).
Criterio 6: cumplido (las dependencias y riesgos técnicos están identificados y registrados en R-1 y R-2).

**#32 Dev Bruno**: Coincido totalmente con Dev Ana. El criterio 4 está cumplido ya que la story tiene 5 story points asignados y cabe sin problema en un sprint. El criterio 6 también está cumplido, ya que las dependencias y los riesgos técnicos se encuentran debidamente identificados y registrados en los ítems R-1 y R-2.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#33 Product Owner**: Para US-1, explico los criterios que me corresponden:
- Criterio 1 (formato): la story está escrita como "Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo".
- Criterio 2 (prioridad): tiene prioridad 1 (Critical), asegurando que sea la base de toda la agenda.
- Criterio 3 (valor de negocio): permite configurar con precisión los huecos de atención reales, evitando solapamientos y asegurando que las reservas públicas y manuales se ajusten a la disponibilidad de la psicóloga.
- Criterio 9 (Review): en la Review quiero ver funcionando el panel donde la psicóloga ingresa la duración, descansos y horarios, y cómo se genera automáticamente la rejilla semanal con los huecos disponibles listos para ser marcados o desmarcados con un clic.

**#34 Dev Ana**: Criterio 1: cumplido (la story está redactada correctamente con rol, acción y valor de negocio).
Criterio 2: cumplido (tiene prioridad 1 en el tablero, alineada y crítica).
Criterio 3: cumplido (el valor de negocio de restringir y organizar la disponibilidad está claro y lo entendemos).
Criterio 9: cumplido (en la Review podremos mostrar el panel de configuración de horarios y duración, y cómo se genera la rejilla interactiva de huecos semanales).

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#35 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-1. Paso.

**#36 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-1. Paso.

**#37 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR como cumplidos para US-1. Paso.

**#38 Dev Bruno**: He registrado los criterios 4 y 6 del DoR como cumplidos para US-1. Paso.

**#39 Scrum Master**: He registrado el criterio 10 del DoR como cumplido para US-1. Paso.

### Paso 5.7 — Ready — US-1

_completo_

**#40 Scrum Master**: US-1 cumple los 10 criterios del DoR y tiene story points, por lo que ha sido movida a Ready. Paso.

### Paso 5.1 — Aclaración — US-2

_terminó porque en una vuelta nadie agregó nada_

**#41 Product Owner**: _(pasó)_

**#42 Dev Ana**: _(pasó)_

**#43 Dev Bruno**: _(pasó)_

**#44 Quality Engineer**: Para US-2, propongo los siguientes casos límite y de error:
- Mensaje opcional de vacaciones excediendo los 500 caracteres (error).
- Periodo de vacaciones con fecha de inicio posterior a la fecha de fin (error).
- Periodo de vacaciones con fecha de inicio igual a la fecha de fin (caso límite válido de 1 día).

**#45 Tech Architect**: Como TA, propongo validar técnicamente que el impacto del modo vacaciones y los periodos de vacaciones filtre correctamente las consultas de huecos en la base de datos MySQL sin afectar el rendimiento de la rejilla.

**#46 Product Owner**: _(pasó)_

**#47 Dev Ana**: _(pasó)_

**#48 Dev Bruno**: _(pasó)_

**#49 Quality Engineer**: _(pasó)_

**#50 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#51 Dev Ana**: Estimación: 3
Justificación: Implementar la activación/desactivación del modo vacaciones y el bloqueo de franjas por fechas es sencillo sobre la estructura existente de US-1. Con tests unitarios y de integración cubre bien el esfuerzo y cabe de sobra en el sprint.

**#52 Dev Bruno**: Estimación: 3
Justificación: Requiere implementar el interruptor de modo vacaciones, la gestión de periodos con validación de fechas (inicio no posterior al fin) y el filtrado de huecos, incluyendo pruebas unitarias y E2E.

**#53 Quality Engineer**: Estimación: 3
Justificación: Incluye el desarrollo del interruptor de vacaciones, la gestión de periodos con validación de fechas y las pruebas unitarias y E2E correspondientes.

**#54 Tech Architect**: Estimación: 3
Justificación: Implementar el interruptor de modo vacaciones, la gestión de periodos (con validación de fechas y longitudes) y la exclusión de huecos requiere desarrollo moderado en Django, consultas eficientes y sus respectivas pruebas unitarias y de integración.

**#55 Dev Ana** (registro): Estimación registrada con éxito (3 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 3 |
| Quality Engineer | 3 |
| Tech Architect | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#56 Tech Architect**: He registrado el riesgo técnico R-3 sobre la eficiencia en la verificación de periodos de vacaciones. Paso.

**#57 Dev Ana**: _(pasó)_

**#58 Dev Bruno**: _(pasó)_

**#59 Quality Engineer**: He registrado el riesgo R-4. Paso.

**#60 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#61 Dev Ana**: Criterio 4: cumplido (tiene 3 story points asignados y cabe perfectamente en el sprint).
Criterio 6: cumplido (las dependencias y riesgos técnicos están identificados y registrados en R-3 y R-4).

**#62 Dev Bruno**: Coincido con Dev Ana. El criterio 4 está cumplido ya que la story cuenta con 3 story points asignados y cabe perfectamente en el sprint. El criterio 6 también está cumplido, ya que las dependencias y los riesgos técnicos asociados están correctamente identificados y registrados en R-3 y R-4.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#63 Product Owner**: Para US-2, explico los criterios que me corresponden:
- Criterio 1 (formato): la story está escrita como "Como psicóloga, quiero poder parar la agenda cuando no atiendo".
- Criterio 2 (prioridad): tiene prioridad 2 (High), permitiendo gestionar periodos sin atención de forma complementaria a la disponibilidad semanal.
- Criterio 3 (valor de negocio): garantiza que la psicóloga pueda pausar su agenda por vacaciones o paradas imprevistas, evitando que los pacientes reserven turnos en días que no estará disponible.
- Criterio 9 (Review): en la Review quiero ver funcionando la activación del modo vacaciones con un mensaje opcional y el registro de periodos de inicio y fin, mostrando claramente que en esas fechas ya no se ofrecen huecos para reserva.

**#64 Dev Ana**: Criterio 1: cumplido (la story está redactada como user story con rol, acción y valor).
Criterio 2: cumplido (tiene prioridad 2 en el tablero, alineada).
Criterio 3: cumplido (el valor de negocio de pausar la agenda por vacaciones está claro).
Criterio 9: cumplido (en la Review podremos mostrar el panel de vacaciones, la activación del modo, los periodos y la verificación de que no se muestran huecos).

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#65 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-2. Paso.

**#66 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-2. Paso.

**#67 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR como cumplidos para US-2. Paso.

**#68 Dev Bruno**: He registrado los criterios 4 y 6 del DoR como cumplidos para US-2. Paso.

**#69 Scrum Master**: He registrado el criterio 10 del DoR como cumplido para US-2. Paso.

### Paso 5.7 — Ready — US-2

_completo_

**#70 Scrum Master**: US-2 cumple los 10 criterios del DoR y tiene story points, por lo que ha sido movida a Ready. Paso.

### Paso 5.1 — Aclaración — US-3

_terminó porque en una vuelta nadie agregó nada_

**#71 Product Owner**: _(pasó)_

**#72 Dev Ana**: _(pasó)_

**#73 Dev Bruno**: _(pasó)_

**#74 Quality Engineer**: Para US-3, propongo los siguientes casos límite y de error:
- Intentar crear una cita en un horario que colisiona exactamente con otra cita existente (error).
- Intentar crear una cita dentro del periodo de descanso entre sesiones (error).
- Creación de cita con formato de teléfono inválido o nombre vacío (error).

**#75 Tech Architect**: Como TA, propongo validar técnicamente que la validación de solapamientos en la creación manual de citas considere correctamente el tiempo de descanso configurado y mantenga la protección de datos personales de los pacientes exigida.

**#76 Product Owner**: _(pasó)_

**#77 Dev Ana**: _(pasó)_

**#78 Dev Bruno**: _(pasó)_

**#79 Quality Engineer**: _(pasó)_

**#80 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#81 Dev Ana**: Estimación: 5
Justificación: Gestionar el CRUD completo de citas con validación de solapamientos, descansos y restricciones de agenda requiere lógica robusta y pruebas exhaustivas, por lo que 5 story points reflejan adecuadamente el esfuerzo.

**#82 Dev Bruno**: Estimación: 5
Justificación: Involucra la interfaz de gestión manual de citas, validación de solapamientos y descansos, persistencia segura y pruebas unitarias e integración.

**#83 Quality Engineer**: Estimación: 5
Justificación: Abarca las operaciones CRUD completas de citas, validación rigurosa de huecos y descansos, protección de datos sensibles y pruebas exhaustivas.

**#84 Tech Architect**: Estimación: 5
Justificación: Implica desarrollar el CRUD de citas en la agenda, la validación estricta de solapamientos con descansos, el marcado automático en estado confirmado para citas manuales y el manejo seguro de datos personales de pacientes en MySQL con pruebas unitarias y de integración.

**#85 Dev Ana** (registro): Estimación registrada con éxito (5 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#86 Tech Architect**: He registrado el riesgo técnico R-5 sobre la protección de datos personales de pacientes en US-3. Paso.

**#87 Dev Ana**: _(pasó)_

**#88 Dev Bruno**: _(pasó)_

**#89 Quality Engineer**: He registrado el riesgo R-6. Paso.

**#90 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#91 Dev Ana**: Criterio 4: cumplido (tiene 5 story points asignados y cabe en el sprint).
Criterio 6: cumplido (los riesgos técnicos y dependencias de datos están identificados en R-5 y R-6).

**#92 Dev Bruno**: Coincido con Dev Ana. El criterio 4 está cumplido ya que la story tiene 5 story points asignados y cabe perfectamente en el sprint. El criterio 6 también está cumplido, ya que los riesgos técnicos y las dependencias relativas a la gestión y seguridad de datos están identificados y registrados en R-5 y R-6.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#93 Product Owner**: Para US-3, explico los criterios que me corresponden:
- Criterio 1 (formato): la story está escrita como "Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar".
- Criterio 2 (prioridad): tiene prioridad 2 (High), permitiendo administrar las citas de la agenda de forma prioritaria.
- Criterio 3 (valor de negocio): centraliza la gestión operativa de las citas (creación, edición, visualización y eliminación) protegiendo los datos personales y evitando solapamientos o conflictos con los descansos.
- Criterio 9 (Review): en la Review quiero ver funcionando la visualización de la agenda, la creación manual de una cita con datos de nombre y teléfono, y su correcta edición o eliminación respetando las reglas de negocio.

**#94 Dev Ana**: Criterio 1: cumplido (está redactada correctamente como user story).
Criterio 2: cumplido (prioridad 2 en el tablero).
Criterio 3: cumplido (el valor de negocio de centralizar el CRUD de citas y proteger datos personales está claro).
Criterio 9: cumplido (en la Review demostraremos la visualización, creación manual, edición y eliminación de citas).

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#95 Quality Engineer**: He registrado los criterios 5 y 8 del DoR como cumplidos para US-3. Paso.

**#96 Tech Architect**: He registrado el criterio 7 del DoR como cumplido para US-3. Paso.

**#97 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR como cumplidos para US-3. Paso.

**#98 Dev Bruno**: He registrado los criterios 4 y 6 del DoR como cumplidos para US-3. Paso.

**#99 Scrum Master**: He registrado el criterio 10 del DoR como cumplido para US-3. Paso.

### Paso 5.7 — Ready — US-3

_completo_

**#100 Scrum Master**: US-3 cumple los 10 criterios del DoR y tiene story points, por lo que ha sido movida a Ready. Paso.

### Paso 6 — Actualizar fundamentos

_completo_

**#101 Tech Architect**: # Principios técnicos
- Lenguaje Python con framework web Django y base de datos MySQL, respetando estrictamente el esquema de datos y la configuración previa de la versión anterior.
- Validación robusta de solapamiento de turnos que incluye automáticamente el tiempo de descanso configurado por modalidad.
- Protección de datos personales (nombres y teléfonos de los pacientes en las citas): cifrado en tránsito mediante HTTPS, control de acceso estricto al panel protegido por `/acceso-psicologa` y buenas prácticas de seguridad en Django para almacenamiento y consultas, requiriendo que el PO marque las stories correspondientes como sensibles.
- Estándares de testing obligatorios:
  - Pruebas unitarias con `pytest` para la lógica de cálculo de huecos y solapamientos.
  - Pruebas de integración con `pytest` para vistas y modelos en Django.
  - Pruebas E2E con `Selenium` para los flujos críticos del panel.
  - Uso de fixtures para simular datos previos y escenarios de vacaciones y citas.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas de pacientes; la psicóloga siempre puede crear citas a mano si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la acuerda y la registra ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni se modifican automáticamente, pero la psicóloga recibe una advertencia en el panel para revisarlas y gestionarlas manualmente.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)

### Paso 7 — Cierre

_completo_

**#102 Scrum Master**: **Decisiones**
- Se revisaron y completaron los criterios del DoR y las estimaciones para las stories US-1, US-2 y US-3, las cuales quedaron aprobadas y pasaron al estado **Ready**.
- US-1 (Configurar la disponibilidad semanal): 5 story points, DoR completo.
- US-2 (Gestionar vacaciones y paradas de agenda): 3 story points, DoR completo.
- US-3 (Gestionar las citas de la agenda): 5 story points, DoR completo.

**Pendiente**
- Ninguna story candidata quedó pendiente; todas las analizadas alcanzaron el estado Ready para el próximo Sprint Planning.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente escrita con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 1 (Critical). | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo para restringir y configurar la disponibilidad. | Dev Ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables e incluyen los rangos y casos de cálculo de huecos. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en R-1 y R-2. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con Python/Django, validación de solapamientos y cálculo de huecos semanales respetando la base MySQL previa. | Tech Architect |
| 8 | sí | El equipo tiene definido el plan de pruebas unitarias, de integración con pytest y E2E con Selenium. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review mediante la demostración del panel y la rejilla semanal. | Dev Ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | Scrum Master |

### US-2 — Gestionar vacaciones y paradas de agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está redactada como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 2 (High). | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido para pausar la agenda por vacaciones o paradas. | Dev Ana |
| 4 | sí | La story está estimada con 3 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de vacaciones y periodos son claros y testeables. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en R-3 y R-4. | Dev Bruno |
| 7 | sí | Existe diseño técnico de alto nivel para el almacenamiento y filtrado de periodos de vacaciones y modo vacaciones en Django/MySQL. | Tech Architect |
| 8 | sí | El equipo sabe cómo testear el flujo de vacaciones y su impacto en la disponibilidad de huecos. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review demostrando el panel de vacaciones y el bloqueo de huecos. | Dev Ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | Scrum Master |

### US-3 — Gestionar las citas de la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está redactada como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida como 2 en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio para centralizar la gestión de citas y proteger datos personales está explicado y entendido. | Dev Ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de gestión de citas son claros, testeables y cubren reglas de negocio y protección de datos. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos de seguridad y datos están identificados y registrados en R-5 y R-6. | Dev Bruno |
| 7 | sí | Existe diseño técnico de alto nivel para el CRUD de citas, control de solapamientos con descansos y protección de datos personales en Django/MySQL. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear las operaciones CRUD, validaciones de solapamiento, descansos y privacidad de datos. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review demostrando el CRUD de citas y las validaciones. | Dev Ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-30T13:33:21-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-30T13:33:25-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-30T13:33:26-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-30T13:34:37-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-30T13:34:47-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Verificar compatibilidad del formato de almacenamiento de horarios y días con el esquema MySQL existente de la versión anterior.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-30T13:35:06-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Riesgo de cobertura de pruebas: asegurar pruebas E2E con Selenium para la configuración de huecos semanales y sus cambios de duración.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-30T13:35:40-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, verificables e incluyen los rangos y casos de cálculo de huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:35:42-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene definido el plan de pruebas unitarias, de integración con pytest y E2E con Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:35:54-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido con Python/Django, validación de solapamientos y cálculo de huecos semanales respetando la base MySQL previa.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-30T13:36:11-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está correctamente escrita con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:17-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en el backlog como 1 (Critical).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:28-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y entendido por el equipo para restringir y configurar la disponibilidad.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:35-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben cómo mostrarla en la Review mediante la demostración del panel y la rejilla semanal.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:42-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada con 5 story points y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:44-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos están identificados y registrados en R-1 y R-2.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:36:53-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles para trabajarla en el equipo.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-30T13:36:59-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-30T13:37:48-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-30T13:38:08-03:00 | Tech Architect | crear_registro | US-2 | registro R-3: — → {"tipo": "riesgo", "descripcion": "Asegurar que la consulta de huecos disponibles verifique de forma eficiente los periodos de vacaciones y el estado global de vacaciones en la base de datos MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-30T13:38:22-03:00 | Quality Engineer | crear_registro | US-2 | registro R-4: — → {"tipo": "riesgo", "descripcion": "Riesgo de pruebas: asegurar cobertura de casos donde los periodos de vacaciones solapan con citas existentes.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-30T13:38:48-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de vacaciones y periodos son claros y testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:39:06-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo sabe cómo testear el flujo de vacaciones y su impacto en la disponibilidad de huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:39:12-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe diseño técnico de alto nivel para el almacenamiento y filtrado de periodos de vacaciones y modo vacaciones en Django/MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-30T13:39:26-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está redactada como user story con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:39:30-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en el backlog como 2 (High).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:39:32-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y entendido para pausar la agenda por vacaciones o paradas.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:39:39-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben cómo mostrarla en la Review demostrando el panel de vacaciones y el bloqueo de huecos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:39:46-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada con 3 story points y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:39:50-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos están identificados y registrados en R-3 y R-4.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:40:20-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles para trabajarla en el equipo.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-30T13:40:29-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
| 2026-12-30T13:41:53-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 5 | aceptado |
| 2026-12-30T13:41:57-03:00 | Tech Architect | crear_registro | US-3 | registro R-5: — → {"tipo": "riesgo", "descripcion": "Asegurar el cumplimiento estricto de la protección de datos personales (nombres y teléfonos de pacientes) en consultas y almacenamiento en MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-30T13:42:15-03:00 | Quality Engineer | crear_registro | US-3 | registro R-6: — → {"tipo": "riesgo", "descripcion": "Riesgo de pruebas: asegurar el enmascaramiento y la seguridad de datos personales de pacientes durante las operaciones CRUD de citas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-30T13:43:19-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de gestión de citas son claros, testeables y cubren reglas de negocio y protección de datos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:43:23-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo testear las operaciones CRUD, validaciones de solapamiento, descansos y privacidad de datos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-30T13:43:32-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe diseño técnico de alto nivel para el CRUD de citas, control de solapamientos con descansos y protección de datos personales en Django/MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-30T13:43:42-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está redactada como user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:43:44-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida como 2 en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:43:46-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio para centralizar la gestión de citas y proteger datos personales está explicado y entendido.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:43:48-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben cómo mostrarla en la Review demostrando el CRUD de citas y las validaciones.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-30T13:44:11-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada con 5 story points y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:44:18-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos de seguridad y datos están identificados y registrados en R-5 y R-6.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-30T13:44:32-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles para trabajarla en el equipo.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-30T13:44:46-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
