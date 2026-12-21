# Acta: refinement — 2026-12-10_17-58-12_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-10T17:58:12-03:00
- **Fin**: 2026-12-10T18:12:41-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 126 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-10_17-56-35_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas | Ready | 1 | 8 | ninguno |
| US-2 | Vacaciones | Ready | 2 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

### Decisiones
- Se completó exitosamente el Backlog Refinement para las tres stories de la Feature F-1.
- **US-1 (Configurar la disponibilidad semanal)**: Cumplió los 10 criterios del DoR, cuenta con 5 story points y fue movida a Ready.
- **US-3 (Gestionar las citas)**: Cumplió los 10 criterios del DoR, cuenta con 8 story points y fue movida a Ready.
- **US-2 (Vacaciones)**: Cumplió los 10 criterios del DoR, cuenta con 3 story points y fue movida a Ready.
- El 100% de las candidatas del backlog de esta sesión han quedado en estado Ready para la próxima Sprint Planning.

### Pendiente
- Ninguna. Todas las stories candidatas del refinamiento alcanzaron el estado Ready con su DoR completo y estimación definida.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)

**#2 Product Owner**: P1: decido: el modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
P2: decido: una cita creada a mano en el panel queda directamente en estado "confirmada".
P3: decido: las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.
- P1: El modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

# Preguntas abiertas y riesgos
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas en orden de prioridad:
- US-1 (Prioridad 1): Configurar la disponibilidad semanal. Permite definir la duración, descansos, turnos y huecos de atención.
- US-3 (Prioridad 1): Gestionar las citas. Permite listar, crear, editar y eliminar citas aplicando las reglas de solapamiento y huecos.
- US-2 (Prioridad 2): Vacaciones. Permite activar el modo vacaciones y configurar periodos sin atención.

Todas han sido pasadas a Refining.

### Paso 4 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

**#8 Quality Engineer**: _(pasó)_

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

### Paso 5.1 — Aclaración — US-1

_terminó por su límite de vueltas_

**#11 Product Owner**: _(pasó)_

**#12 Dev Ana**: _(pasó)_

**#13 Dev Bruno**: _(pasó)_

**#14 Quality Engineer**: Para el criterio de la duración de la sesión y el descanso, propongo probar con valores límite (duración de 15 y 240 minutos, descanso de 0 y 120 minutos) y valores fuera de rango (por ejemplo, 14 minutos o 241 minutos) para verificar el rechazo. Para los turnos, probar con solapamiento entre mañana y tarde y cierre anterior a la apertura.

**#15 Tech Architect**: _(pasó)_

**#16 Product Owner**: Actualicé los criterios de aceptación de US-1 para explicitar la validación de los valores en los rangos permitidos (duración, descanso y turnos) tal como sugirió el QE.

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: Como TA, propongo validar a nivel técnico que el cálculo de la rejilla semanal en Django maneje correctamente los límites de la zona horaria y la generación masiva de huecos sin sobrecargar la consulta a MySQL, especialmente cuando la duración y el descanso generan un número elevado de intervalos por día.

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 3
Justificación: Implica calcular lógica de turnos y huecos semanales con descansos, además de la persistencia y la interfaz, con una complejidad moderada pero acotada.

**#22 Dev Bruno**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos semanales según la duración y el descanso (activo o inactivo), las validaciones de turnos, el almacenamiento de la configuración y la cobertura de pruebas unitarias y de integración con pytest.

**#23 Quality Engineer**: Estimación: 5
Justificación: Incluye la lógica de cálculo de huecos con solapamiento y descanso, la interfaz de configuración y la cobertura completa de pruebas unitarias y E2E con pytest y Selenium.

**#24 Tech Architect**: Estimación: 5
Justificación: Requiere implementar la lógica de cálculo de huecos con turnos y descansos activos en Django, persistencia en MySQL y validación de rangos, incluyendo la cobertura completa de pruebas unitarias, de integración y E2E con Selenium.

**#25 Dev Ana**: Estimé 3 porque la lógica de generación de huecos es directa y reutilizable, pero entiendo que cubrir todas las validaciones de turnos, los casos borde y las pruebas (unitarias y Selenium) puede llevar un poco más de esfuerzo. Me alruedo a 5 si el equipo lo ve más seguro.

**#26 Dev Bruno**: Estimé 5 porque debemos asegurar la validación estricta en backend de los rangos de duración y descanso, las restricciones de turnos de mañana y tarde, la generación correcta de la rejilla semanal y las pruebas con pytest y Selenium.

**#27 Quality Engineer**: _(pasó)_

**#28 Tech Architect**: Apoyo la estimación de 5 puntos: la complejidad técnica radica en la combinación de las restricciones de turnos, el cálculo dinámico con descanso activo y la automatización robusta de pruebas E2E con Selenium para asegurar que no queden inconsistencias en la base de datos de MySQL.

**#29 Dev Ana**: Estimación: 5
Justificación: Me sumo al consenso de 5 puntos para asegurar una cobertura completa de pruebas E2E y las validaciones de backend.

**#30 Dev Bruno**: Estimación: 5
Justificación: Mismo puntaje; la complejidad de la validación de turnos y las pruebas E2E con Selenium justifican los 5 puntos para asegurar calidad y robustez.

**#31 Quality Engineer**: Estimación: 5
Justificación: Coincido en que 5 puntos es adecuado para cubrir con rigor las validaciones en backend, la rejilla semanal y las pruebas unitarias y E2E necesarias.

**#32 Tech Architect**: Estimación: 5
Justificación: Tras la discusión y considerando las validaciones estrictas en backend y la cobertura completa con pytest y Selenium, 5 puntos es el esfuerzo adecuado para asegurar calidad y robustez.

**#33 Dev Ana** (registro): Listo, ya registré los 5 story points en US-1.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 3 | 5 |
| Dev Bruno | 5 | 5 |
| Quality Engineer | 5 | 5 |
| Tech Architect | 5 | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#34 Tech Architect**: He registrado el riesgo técnico R-1 sobre posibles inconsistencias con formatos legacy en MySQL. No tengo más registros que agregar. Paso.

**#35 Dev Ana**: _(pasó)_

**#36 Dev Bruno**: _(pasó)_

**#37 Quality Engineer**: Registré el riesgo R-2 para asegurar los datos de prueba necesarios para los casos borde de solapamiento y descanso. Paso.

**#38 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#39 Dev Ana**: Criterio 4: cumplido, la story ya tiene asignados 5 story points.
Criterio 6: cumplido, las dependencias y riesgos técnicos están identificados en los registros.

**#40 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido porque la story cuenta con 5 story points asignados, y el criterio 6 está cumplido ya que se identificaron los riesgos y dependencias técnicas pertinentes.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#41 Product Owner**: Para US-1 (Configurar la disponibilidad semanal):
- Criterio 1 (Formato): Está escrita como user story siguiendo exactamente la estructura "Como psicóloga, quiero definir la duración...".
- Criterio 2 (Prioridad): Tiene la prioridad 1 (Critical), alineada con la necesidad de definir la disponibilidad antes de que funcionen las reservas y citas.
- Criterio 3 (Valor de negocio): Permite a la psicóloga controlar con precisión sus huecos de atención y descansos para evitar solapamientos y citas fuera de horario.
- Criterio 9 (Demostración en Review): En la Review quiero ver funcionando el panel donde se configuran los turnos, duraciones y descansos, y cómo la rejilla semanal muestra y permite marcar o desmarcar los huecos disponibles.

**#42 Dev Ana**: - Criterio 1: Coincide. Está escrita correctamente con formato de user story.
- Criterio 2: Coincide. Su prioridad es 1, tal como figura en el tablero.
- Criterio 3: Lo entiendo perfectamente; el valor es claro para asegurar que la agenda refleje los horarios reales de atención de la psicóloga.
- Criterio 9: Entendido. En la Review mostraremos el panel de configuración y la generación de la rejilla semanal interactiva.

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#43 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-1 como cumplidos. Paso.

**#44 Tech Architect**: He registrado el criterio 7 del DoR para US-1 como cumplido. Paso.

**#45 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-1 como cumplidos. Paso.

**#46 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-1 como cumplidos.

**#47 Scrum Master**: He registrado el criterio 10 del DoR para US-1 como cumplido. Paso.

### Paso 5.7 — Ready — US-1

_completo_

**#48 Scrum Master**: US-1 cumple los 10 criterios del DoR y tiene 5 story points asignados. Ha sido movida a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó por su límite de vueltas_

**#49 Product Owner**: _(pasó)_

**#50 Dev Ana**: _(pasó)_

**#51 Dev Bruno**: _(pasó)_

**#52 Quality Engineer**: Para US-3 (Gestionar las citas), propongo verificar los siguientes casos límite y de error:
1. **Filtros y paginación:** Probar con rangos de fechas inválidos (ej. fecha fin anterior a fecha inicio) y cuando no existen citas (verificar el mensaje amable o empty state).
2. **Creación/Edición con solapamiento y descanso:** Intentar agendar una cita en un horario que se solape exactamente con el período de descanso activo de una cita anterior.
3. **Estados y eliminación:** Intentar cambiar el estado de una cita a un valor no permitido o verificar que al cancelar/eliminar una cita, su franja horaria (incluyendo el descanso) quede inmediatamente disponible para nuevas reservas.

**#53 Tech Architect**: Como TA, propongo verificar a nivel técnico que la validación de solapamiento en backend (incluyendo el descanso activo para citas migradas o nuevas) maneje correctamente las consultas concurrentes en MySQL sin generar condiciones de carrera cuando se agendan o editan citas de forma simultánea.

**#54 Product Owner**: Actualicé los criterios de aceptación de US-3 para incorporar las validaciones de rangos de fechas en filtros, la exclusión estricta por solapamiento y descanso activo, y la liberación de la franja horaria al cancelar o eliminar, según los comentarios del QE y el TA.

**#55 Dev Ana**: _(pasó)_

**#56 Dev Bruno**: _(pasó)_

**#57 Quality Engineer**: _(pasó)_

**#58 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#59 Dev Ana**: Estimación: 5
Justificación: Gestionar el CRUD completo de citas con filtros, validaciones de solapamiento, descanso activo y estados múltiples requiere un esfuerzo moderado tanto en backend como en frontend. 5 puntos es adecuado.

**#60 Dev Bruno**: Estimación: 8
Justificación: Incluye listado con filtros, creación con validación de huecos y solapamiento con descanso activo, edición y cancelación, además de la complejidad de pruebas unitarias, de integración y Selenium.

**#61 Quality Engineer**: Estimación: 8
Justificación: Implica CRUD completo de citas, manejo complejo de concurrencia y solapamiento con descanso activo en backend, filtros avanzados y pruebas exhaustivas (unitarias y Selenium) de flujos críticos de agenda.

**#62 Tech Architect**: Estimación: 8
Justificación: Implica implementar la gestión completa de citas (listado, filtros, paginación, creación manual confirmada y cancelación), asegurando reglas de solapamiento con descanso activo y concurrencia en MySQL, además de la cobertura de pruebas unitarias, de integración y Selenium.

**#63 Dev Ana**: Propuse 5 porque la lógica de CRUD y filtros es estándar y reutiliza componentes, pero entiendo que con las validaciones estrictas de solapamiento, descanso activo y estados múltiples, 8 puntos es más realista para cubrir todas las pruebas y casos borde.

**#64 Dev Bruno**: Estimé 8 porque la lógica de backend para validar el solapamiento estricto considerando el descanso activo, junto con las pruebas E2E en Selenium para el flujo completo de gestión (crear, editar, cancelar), requiere un esfuerzo considerable.

**#65 Quality Engineer**: _(pasó)_

**#66 Tech Architect**: Apoyo la estimación de 8 puntos: la complejidad de asegurar la integridad transaccional en MySQL ante solapamientos y descansos activos, sumada a la validación de filtros y pruebas E2E con Selenium, justifica completamente ese esfuerzo.

**#67 Dev Ana**: Estimación: 8
Justificación: Acuerdo con el equipo en que 8 puntos refleja mejor la complejidad de las validaciones de solapamiento, descansos y pruebas E2E.

**#68 Dev Bruno**: Estimación: 8
Justificación: Mismo puntaje; la complejidad de la lógica de solapamiento con descanso activo, los múltiples estados y las pruebas E2E justifican los 8 puntos.

**#69 Quality Engineer**: Estimación: 8
Justificación: Mantengo los 8 puntos para asegurar que la cobertura de pruebas E2E, manejo de estados y validación de solapamientos con descanso activo se realicen con total rigor.

**#70 Tech Architect**: Estimación: 8
Justificación: Tras la discusión y evaluando la complejidad de las validaciones de solapamiento con descanso activo y la cobertura de pruebas, 8 puntos es el esfuerzo adecuado.

**#71 Dev Ana** (registro): He registrado los 8 story points para US-3 en el tablero. Paso.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 5 | 8 |
| Dev Bruno | 8 | 8 |
| Quality Engineer | 8 | 8 |
| Tech Architect | 8 | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#72 Tech Architect**: He registrado la dependencia técnica R-3 en US-3 respecto a US-1. Paso.

**#73 Dev Ana**: He registrado el riesgo técnico R-4 sobre concurrencia y solapamientos en US-3. Paso.

**#74 Dev Bruno**: _(pasó)_

**#75 Quality Engineer**: He registrado el riesgo de calidad R-5 en US-3 para asegurar la cobertura de pruebas en la cancelación y liberación de huecos. Paso.

**#76 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#77 Dev Ana**: Criterio 4: cumplido (la story ya cuenta con 8 story points y está acotada para el sprint). Criterio 6: cumplido (las dependencias externas y técnicas están identificadas en los registros del tablero).

**#78 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que US-3 tiene 8 story points asignados y cabe en el sprint, y el criterio 6 está cumplido porque las dependencias y riesgos técnicos están debidamente registrados.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#79 Product Owner**: Para US-3 (Gestionar las citas):
- Criterio 1 (Formato): Está redactada correctamente como user story ("Como psicóloga, quiero ver, crear, editar y eliminar mis citas...").
- Criterio 2 (Prioridad): Tiene prioridad 1 (Critical), indispensable para el funcionamiento operativo diario de la agenda.
- Criterio 3 (Valor de negocio): Permite a la psicóloga concentrar toda la gestión de su agenda en un único lugar, evitando errores de solapamiento y facilitando la cancelación y liberación de huecos.
- Criterio 9 (Demostración en Review): En la Review quiero ver funcionando el listado de citas con filtros y paginación, el alta/edición validando los huecos y descansos, y cómo la cancelación libera el horario correctamente.

**#80 Dev Ana**: - Criterio 1: Coincide; está redactada como user story con rol, acción y valor.
- Criterio 2: Coincide; tiene prioridad 1 (Critical) en el tablero.
- Criterio 3: Coincide; el valor de negocio de centralizar la gestión de la agenda y evitar solapamientos es claro.
- Criterio 9: Coincide; en la Review te mostraremos el listado paginado con filtros, la creación y edición validando huecos y descansos, y la correcta liberación de la franja horaria al cancelar citas.

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#81 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-3 como cumplidos. Paso.

**#82 Tech Architect**: He registrado el criterio 7 del DoR para US-3 como cumplido. Paso.

**#83 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-3 como cumplidos. Paso.

**#84 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-3 como cumplidos.

**#85 Scrum Master**: He registrado el criterio 10 del DoR para US-3 como cumplido. Paso.

### Paso 5.7 — Ready — US-3

_completo_

**#86 Scrum Master**: US-3 cumple los 10 criterios del DoR y tiene 8 story points asignados. Ha sido movida a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó por su límite de vueltas_

**#87 Product Owner**: _(pasó)_

**#88 Dev Ana**: _(pasó)_

**#89 Dev Bruno**: _(pasó)_

**#90 Quality Engineer**: Para US-2 (Vacaciones), propongo verificar los siguientes casos límite y de error:
1. **Modo vacaciones y mensaje:** Probar ingresando un mensaje que supere exactamente los 500 caracteres (ej. 501 caracteres) para verificar la validación de longitud máxima, y probar activando el modo vacaciones sin mensaje (opcional).
2. **Periodos de vacaciones:** Probar ingresando un periodo con fecha de inicio posterior a la fecha de fin (error), y periodos que se solapen total o parcialmente con vacaciones ya registradas o con citas ya agendadas.

**#91 Tech Architect**: Como TA, propongo verificar a nivel técnico que al registrar un periodo vacacional que se solape con citas existentes, el backend en Django devuelva un error controlado o una advertencia clara, y que la consulta por rangos en MySQL gestione correctamente los índices de fechas para evitar bloqueos en tablas con alto volumen.

**#92 Product Owner**: Actualicé los criterios de aceptación de US-2 para contemplar la validación del límite de 500 caracteres en el mensaje de vacaciones y la validación de solapamientos o conflictos con citas existentes, de acuerdo con los aportes del QE y el TA.

**#93 Dev Ana**: _(pasó)_

**#94 Dev Bruno**: _(pasó)_

**#95 Quality Engineer**: _(pasó)_

**#96 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#97 Dev Ana**: Estimación: 3
Justificación: La gestión de periodos de vacaciones y el mensaje de ausencia es un flujo acotado que reutiliza componentes de fechas y validaciones estándar.

**#98 Dev Bruno**: Estimación: 5
Justificación: Implica la gestión de periodos vacacionales, validación de solapamientos con citas y mensaje opcional, lo cual se alinea bien con un esfuerzo moderado.

**#99 Quality Engineer**: Estimación: 3
Justificación: Implica la implementación del interruptor de modo vacaciones, el manejo de periodos con validación de fechas y solapamientos con citas, y su respectiva cobertura de pruebas unitarias y de interfaz.

**#100 Tech Architect**: Estimación: 3
Justificación: Implica la gestión de periodos vacacionales y modo vacaciones con validaciones de rangos, longitud de mensaje y conflictos con citas existentes, respaldado por pruebas unitarias y con Selenium.

**#101 Dev Ana**: Propuse 3 porque los componentes de fechas y validaciones de texto son sencillos, pero entiendo que con las validaciones cruzadas contra citas existentes y solapamientos de periodos que mencionó el TA, 5 puntos puede dar más margen para asegurar robustez.

**#102 Dev Bruno**: Estimé 5 por la complejidad de validar los solapamientos de periodos vacacionales con las citas ya agendadas y asegurar que las pruebas cubran todos los casos de error. Sin embargo, si el equipo prefiere alinear con 3 y reutilizar validaciones existentes, puedo sumarme al consenso.

**#103 Quality Engineer**: Mantuve 3 puntos porque la lógica de vacaciones y periodos es acotada y reutiliza validaciones de fechas del sistema; con una buena cobertura de pruebas unitarias y de integración se puede resolver holgadamente en ese esfuerzo.

**#104 Tech Architect**: Apoyo la estimación de 3 puntos: al reutilizar los componentes de validación de rangos y fechas, el esfuerzo es directo y manejable dentro de ese rango.

**#105 Dev Ana**: Estimación: 3
Justificación: Me sumo al consenso del equipo de 3 puntos, apoyando la reutilización de componentes de validación de fechas.

**#106 Dev Bruno**: Estimación: 3
Justificación: Me sumo al consenso del equipo (3 puntos) al validar que se pueden reutilizar las validaciones de rangos y fechas existentes.

**#107 Quality Engineer**: Estimación: 3
Justificación: Confirmo 3 puntos, ya que con el consenso del equipo y la reutilización de validaciones de fechas el esfuerzo está bien acotado para su desarrollo y testing.

**#108 Tech Architect**: Estimación: 3
Justificación: Tras escuchar al equipo y confirmar la reutilización de componentes de validación, 3 puntos es el esfuerzo adecuado.

**#109 Dev Ana** (registro): He registrado los 3 story points para US-2 en el tablero. Paso.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 3 | 3 |
| Dev Bruno | 5 | 3 |
| Quality Engineer | 3 | 3 |
| Tech Architect | 3 | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#110 Tech Architect**: He registrado la dependencia técnica R-6 en US-2. Paso.

**#111 Dev Ana**: He registrado el riesgo técnico R-7 sobre conflictos de vacaciones con citas preexistentes en US-2. Paso.

**#112 Dev Bruno**: _(pasó)_

**#113 Quality Engineer**: He registrado el riesgo de calidad R-8 en US-2 para asegurar la verificación automatizada del restablecimiento de huecos al desactivar las vacaciones. Paso.

**#114 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#115 Dev Ana**: Criterio 4: cumplido (la story tiene 3 story points asignados y encaja perfectamente en un sprint). Criterio 6: cumplido (las dependencias con citas y disponibilidad están identificadas en el registro R-6).

**#116 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que la story cuenta con 3 story points asignados y es adecuada para el sprint, y el criterio 6 está cumplido porque las dependencias técnicas están debidamente identificadas en los registros.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#117 Product Owner**: Para US-2 (Vacaciones):
- Criterio 1 (Formato): Está escrita correctamente como user story ("Como psicóloga, quiero poder parar la agenda cuando no atiendo...").
- Criterio 2 (Prioridad): Tiene prioridad 2, ya que es fundamental para pausar la oferta de turnos en periodos de descanso de la profesional.
- Criterio 3 (Valor de negocio): Permite a la psicóloga gestionar fácilmente ausencias y vacaciones para evitar reservas en momentos en los que no prestará servicio.
- Criterio 9 (Demostración en Review): En la Review quiero ver funcionando el interruptor de modo vacaciones con su mensaje opcional y el gestor de periodos de vacaciones bloqueando adecuadamente la generación de huecos.

**#118 Dev Ana**: - Criterio 1: Coincide; está redactada como user story con rol, acción y valor.
- Criterio 2: Coincide; tiene prioridad 2 en el tablero.
- Criterio 3: Coincide; el valor de negocio de pausar la agenda y evitar reservas en ausencias es claro.
- Criterio 9: Coincide; en la Review te mostraremos el interruptor de modo vacaciones con su mensaje y el gestor de periodos bloqueando la generación de huecos.

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#119 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-2 como cumplidos. Paso.

**#120 Tech Architect**: He registrado el criterio 7 del DoR para US-2 como cumplido. Paso.

**#121 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-2 como cumplidos. Paso.

**#122 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-2 como cumplidos.

**#123 Scrum Master**: He registrado el criterio 10 del DoR para US-2 como cumplido. Paso.

### Paso 5.7 — Ready — US-2

_completo_

**#124 Scrum Master**: US-2 cumple los 10 criterios del DoR y tiene 3 story points asignados. Ha sido movida a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#125 Tech Architect**: # Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.
- P1: El modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

# Preguntas abiertas y riesgos
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 7 — Cierre

_completo_

**#126 Scrum Master**: ### Decisiones
- Se completó exitosamente el Backlog Refinement para las tres stories de la Feature F-1.
- **US-1 (Configurar la disponibilidad semanal)**: Cumplió los 10 criterios del DoR, cuenta con 5 story points y fue movida a Ready.
- **US-3 (Gestionar las citas)**: Cumplió los 10 criterios del DoR, cuenta con 8 story points y fue movida a Ready.
- **US-2 (Vacaciones)**: Cumplió los 10 criterios del DoR, cuenta con 3 story points y fue movida a Ready.
- El 100% de las candidatas del backlog de esta sesión han quedado en estado Ready para la próxima Sprint Planning.

### Pendiente
- Ninguna. Todas las stories candidatas del refinamiento alcanzaron el estado Ready con su DoR completo y estimación definida.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está escrita con el formato correcto de user story (rol, acción y valor de negocio). | Dev Ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo para asegurar que solo se agenden citas en horarios reales. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren validaciones de rango y rejilla semanal. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados adecuadamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con arquitectura monolítica Django sobre Python y MySQL, validaciones estrictas en backend y cobertura de pruebas pytest/Selenium. | Tech Architect |
| 8 | sí | El equipo definió la estrategia de pruebas unitarias con pytest y E2E con Selenium para validar los huecos y configuraciones. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el panel de configuración y la rejilla semanal interactiva en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-1 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente escrita con rol (psicóloga), acción (ver, crear, editar y eliminar citas) y valor de negocio (llevar la agenda en un solo lugar). | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 1 (Critical). | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende (centralizar la gestión de citas y evitar solapamientos). | Dev Ana |
| 4 | sí | La story US-3 está estimada en 8 story points y es adecuada para ser abordada en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, cubren filtrado, creación sin solapamiento y gestión de estados con liberación de huecos. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con US-1 y los riesgos de concurrencia están identificados y registrados. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-3 basado en la validación estricta de solapamientos con descanso activo y consultas transaccionales en MySQL. | Tech Architect |
| 8 | sí | El equipo tiene clara la estrategia de pruebas con pytest y Selenium para validar el flujo completo de gestión de citas y concurrencia. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el listado con filtros, alta/edición sin solapamientos y liberación de horarios). | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-3 durante el sprint. | Scrum Master |

### US-2 — Vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está escrita con el rol, acción y valor de negocio adecuados para las vacaciones. | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 2. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido (pausar la agenda y evitar reservas en ausencias). | Dev Ana |
| 4 | sí | La story US-2 cuenta con 3 story points asignados y encaja adecuadamente en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren validación de caracteres, periodos e inhibición de huecos. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con citas y disponibilidad están identificadas y registradas en R-6. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-2 basado en la gestión de periodos vacacionales y la invalidación eficiente de huecos con consultas optimizadas en MySQL. | Tech Architect |
| 8 | sí | El equipo tiene definida la estrategia de pruebas automatizadas y validación de flujos de vacaciones. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el interruptor de vacaciones y los periodos bloqueando huecos). | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-2 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-10T17:58:38-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-10T17:58:42-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-10T17:58:44-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-10T17:59:21-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo, 0 a 120 min), los horarios de mañana y tarde y el horizonte de días (7 a 365), Entonces se genera y muestra la rejilla semanal con los huecos válidos según las reglas de los turnos. Dado que la psicóloga visualiza la rejilla semanal, Cuando hace clic para marcar o desmarcar huecos y guarda, Entonces solo los huecos marcados quedan disponibles y se advierte si debe revisar cambios por modificar duración o descanso. → Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo, 0 a 120 min), los horarios de mañana y tarde y el horizonte de días (7 a 365), Entonces se valida que los valores estén en rango y, si son válidos, se genera y muestra la rejilla semanal con los huecos correspondientes. Dado que la psicóloga visualiza la rejilla semanal, Cuando hace clic para marcar o desmarcar huecos y guarda, Entonces solo los huecos marcados quedan disponibles y se advierte si debe revisar cambios por modificar duración o descanso. | aceptado |
| 2026-12-10T18:00:42-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-10T18:00:52-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: posibles inconsistencias en el cálculo de huecos si los datos de configuración previos en MySQL tienen formatos de hora legacy.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:01:12-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: Se requiere asegurar datos de prueba específicos para cubrir todos los casos borde de solapamiento y descanso en la rejilla semanal.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-10T18:02:01-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, verificables y cubren validaciones de rango y rejilla semanal.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:02:02-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo definió la estrategia de pruebas unitarias con pytest y E2E con Selenium para validar los huecos y configuraciones.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:02:19-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido con arquitectura monolítica Django sobre Python y MySQL, validaciones estrictas en backend y cobertura de pruebas pytest/Selenium.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-10T18:02:43-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está escrita con el formato correcto de user story (rol, acción y valor de negocio).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:02:52-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida como 1 (Critical) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:02:59-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y entendido por el equipo para asegurar que solo se agenden citas en horarios reales.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:03:06-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar el panel de configuración y la rejilla semanal interactiva en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:03:19-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:03:26-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos están identificados y registrados adecuadamente.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:03:38-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad del equipo asignado para trabajar en US-1 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-10T18:03:41-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-10T18:04:06-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza la tabla paginada con el detalle de cada cita o un mensaje amable si no hay resultados. Dado que la psicóloga crea o edita una cita a mano, Cuando completa nombre, teléfono, modalidad, fecha, hora (elegida entre los huecos válidos sin solapamiento) y datos opcionales, Entonces la cita queda registrada correctamente aplicando las reglas de duración y descanso. Dado que la psicóloga gestiona el estado o elimina una cita, Cuando cambia su estado o confirma su cancelación, Entonces la cita se actualiza o su horario queda liberado según corresponda. → Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas válido, estado o modalidad (o maneja rangos inválidos mostrando el error correspondiente), Entonces visualiza la tabla paginada con el detalle de cada cita o un mensaje amable ("empty state") si no hay resultados. Dado que la psicóloga crea o edita una cita a mano, Cuando completa nombre, teléfono, modalidad, fecha y hora (elegida estrictamente entre los huecos disponibles y sin solaparse con otra cita ni con el descanso activo), Entonces la cita queda registrada como "confirmada" y aplica correctamente la duración y el descanso. Dado que la psicóloga gestiona el estado o elimina una cita, Cuando cambia su estado (pendiente, confirmada, cancelada, realizada, no asistió) o confirma su cancelación, Entonces la cita se actualiza y su franja horaria (incluyendo descanso) queda liberada si se cancela o elimina. | aceptado |
| 2026-12-10T18:05:27-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-10T18:05:46-03:00 | Tech Architect | crear_registro | US-3 | registro R-3: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-3 requiere que US-1 (Configurar la disponibilidad semanal) esté implementada para validar correctamente los huecos y turnos disponibles al agendar o gestionar citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:05:49-03:00 | Dev Ana | crear_registro | US-3 | registro R-4: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: posibles condiciones de carrera en la validación de solapamientos concurrentes al crear o editar citas en MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:05:54-03:00 | Quality Engineer | crear_registro | US-3 | registro R-5: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: Se requiere planificar escenarios de prueba de integración y E2E para validar la liberación correcta de huecos y descansos al cancelar citas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-10T18:06:42-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 son claros, cubren filtrado, creación sin solapamiento y gestión de estados con liberación de huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:06:47-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene clara la estrategia de pruebas con pytest y Selenium para validar el flujo completo de gestión de citas y concurrencia.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:06:54-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel para US-3 basado en la validación estricta de solapamientos con descanso activo y consultas transaccionales en MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-10T18:07:01-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está correctamente escrita con rol (psicóloga), acción (ver, crear, editar y eliminar citas) y valor de negocio (llevar la agenda en un solo lugar).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:03-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en el backlog como 1 (Critical).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:08-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende (centralizar la gestión de citas y evitar solapamientos).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:14-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrarla en la Review (demostrando el listado con filtros, alta/edición sin solapamientos y liberación de horarios).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:20-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-3 está estimada en 8 story points y es adecuada para ser abordada en un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:39-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas con US-1 y los riesgos de concurrencia están identificados y registrados.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:07:46-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad del equipo asignado para trabajar en US-3 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-10T18:07:50-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-10T18:08:40-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede al panel de vacaciones, Cuando activa el interruptor de modo vacaciones y opcionalmente añade un mensaje de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas mientras esté activo. Dado que la psicóloga gestiona periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin válidas (inicio no posterior al fin) o borra uno existente, Entonces los días dentro de ese periodo dejan de ofrecer huecos y se muestran junto al modo vacaciones. → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el interruptor de modo vacaciones e ingresa opcionalmente un mensaje de hasta 500 caracteres (o intenta ingresar más de 500 caracteres recibiendo un error), Entonces se detiene la oferta de huecos para reservas mientras esté activo. Dado que la psicóloga gestiona periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin válidas (inicio no posterior al fin, sin solapamientos inválidos y validando conflicto con citas existentes) o borra uno existente, Entonces los días dentro de ese periodo dejan de ofrecer huecos y se muestran junto al modo vacaciones. | aceptado |
| 2026-12-10T18:09:51-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-10T18:10:02-03:00 | Tech Architect | crear_registro | US-2 | registro R-6: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-2 depende de la estructura de base de datos de citas y de la disponibilidad semanal para validar conflictos y solapamientos de vacaciones.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:10:05-03:00 | Dev Ana | crear_registro | US-2 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: validación de conflictos entre periodos vacacionales y citas confirmadas preexistentes en MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:10:13-03:00 | Quality Engineer | crear_registro | US-2 | registro R-8: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: Se requiere verificar con pruebas automatizadas que la desactivación del modo vacaciones restablezca inmediatamente la oferta correcta de huecos.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-10T18:10:57-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 son claros, verificables y cubren validación de caracteres, periodos e inhibición de huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:11:02-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene definida la estrategia de pruebas automatizadas y validación de flujos de vacaciones.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-10T18:11:19-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel para US-2 basado en la gestión de periodos vacacionales y la invalidación eficiente de huecos con consultas optimizadas en MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-10T18:11:32-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está escrita con el rol, acción y valor de negocio adecuados para las vacaciones.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:11:35-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en el backlog como 2.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:11:40-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y entendido (pausar la agenda y evitar reservas en ausencias).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:11:41-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrarla en la Review (demostrando el interruptor de vacaciones y los periodos bloqueando huecos).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-10T18:11:47-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-2 cuenta con 3 story points asignados y encaja adecuadamente en un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:11:50-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas con citas y disponibilidad están identificadas y registradas en R-6.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-10T18:12:06-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad del equipo asignado para trabajar en US-2 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-10T18:12:21-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
