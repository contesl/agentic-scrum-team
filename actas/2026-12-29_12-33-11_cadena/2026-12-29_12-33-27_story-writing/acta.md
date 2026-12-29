> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: story-writing — 2026-12-29_12-33-27_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-29T12:33:27-03:00
- **Fin**: 2026-12-29T12:34:43-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-29_12-33-11_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y paradas de agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas y la agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se definieron y crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y paradas de agenda) y US-3 (Gestionar las citas y la agenda) en estado Draft.

**Pendiente**
- Responder las preguntas abiertas con dueño (PO) planteadas en el documento de fundamentos técnicos (P2 sobre el estado inicial de citas creadas a mano y P3 sobre el impacto de cambios de configuración en citas agendadas).
- Realizar las siguientes ceremonias (Prioritization, Refinement, etc.) para estimar las stories, completar los criterios del DoR y avanzar con la planificación.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado 3 user stories en estado Draft para la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal.
- **US-2**: Gestionar vacaciones y paradas de agenda.
- **US-3**: Gestionar las citas y la agenda (marcada como información sensible por tratar datos personales de pacientes).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: Como TA, reviso los requerimientos técnicos y señalo para cada story el diseño de bajo nivel y lo que falta:

- **US-1 (Configurar la disponibilidad semanal)**: Requiere modelo en Django para guardar la configuración por modalidad (duración, descanso activo/inactivo, turnos de mañana/tarde, días hacia adelante) y la rejilla de huecos semanales generados. Falta definir la estructura exacta de la tabla de disponibilidad en MySQL y la lógica de validación de los rangos horarios.
- **US-2 (Gestionar vacaciones)**: Requiere modelos en Django para el estado del modo vacaciones (con mensaje opcional) y los periodos de vacaciones (fechas de inicio y fin). Falta definir la validación cruzada para impedir crear citas o reservas durante estos periodos.
- **US-3 (Gestionar las citas y la agenda)**: Requiere modelo de citas en MySQL vinculado a la psicóloga, con validación estricta de solapamiento de intervalos (incluyendo el descanso activo) y comprobación contra la disponibilidad semanal y periodos de vacaciones. Como la story trata directamente datos personales (nombre, teléfono, email de los pacientes), solicito al PO que marque US-3 como sensible en el tablero, aplicando la protección definida en los fundamentos técnicos.

Paso.

**#3 Quality Engineer**: Como QE, reviso los criterios de aceptación y aporto lo siguiente:

- **US-1**: Faltan casos de prueba para límites de los campos (ej. duración de sesión de 14 o 245 minutos, descanso negativo o mayor a 120 minutos, y días hacia adelante menores a 7 o mayores a 365). Se deben probar casos donde el cierre de la tarde no sea posterior a la apertura o la apertura de la tarde no sea posterior al cierre de la mañana.
- **US-2**: Falta definir casos de prueba para cuando la fecha de inicio de vacaciones es posterior a la fecha de fin, y verificar que el mensaje opcional respete el límite de 500 caracteres (casos con 500 y 501 caracteres).
- **US-3**: Al tratar datos personales (nombre, teléfono, email), confirmo que el PO debe marcar US-3 como sensible. Faltan casos de prueba para el solapamiento con el descanso activo (ej. cita nueva que colisiona con el tiempo de descanso de la anterior) y validación de campos obligatorios vacíos (nombre y teléfono).

**#4 Product Owner**: He actualizado los criterios de aceptación de US-1 y US-2 para incorporar los límites y validaciones señalados por el QE, y marqué US-3 como sensible (`informacion_sensible: true`) incorporando los controles de protección de datos personales solicitados por el TA.

**#5 Tech Architect**: _(pasó)_

**#6 Quality Engineer**: _(pasó)_

**#7 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.

# Preguntas abiertas y riesgos
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones**
- Se definieron y crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y paradas de agenda) y US-3 (Gestionar las citas y la agenda) en estado Draft.

**Pendiente**
- Responder las preguntas abiertas con dueño (PO) planteadas en el documento de fundamentos técnicos (P2 sobre el estado inicial de citas creadas a mano y P3 sobre el impacto de cambios de configuración en citas agendadas).
- Realizar las siguientes ceremonias (Prioritization, Refinement, etc.) para estimar las stories, completar los criterios del DoR y avanzar con la planificación.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y paradas de agenda

Sin criterios registrados.

### US-3 — Gestionar las citas y la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-29T12:33:30-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad en su panel, Cuando define los turnos, la duración y el descanso por modalidad y marca los huecos en la rejilla semanal, Entonces se guardan correctamente los huecos disponibles según las reglas definidas.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-29T12:33:31-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Gestionar vacaciones y paradas de agenda; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones o agrega un periodo de vacaciones, Entonces se bloquea la reserva de huecos y la creación manual de citas durante ese tiempo.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-29T12:33:34-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas y la agenda; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga accede a la gestión de citas en su panel, Cuando crea, edita, lista o elimina una cita validando el solapamiento y la disponibilidad, Entonces la agenda se actualiza correctamente y los datos personales quedan protegidos.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-29T12:33:57-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga accede a la configuración de disponibilidad en su panel, Cuando define los turnos, la duración y el descanso por modalidad y marca los huecos en la rejilla semanal, Entonces se guardan correctamente los huecos disponibles según las reglas definidas. → Dado que la psicóloga configura la disponibilidad semanal, Cuando ingresa una duración entre 15 y 240 min, un descanso entre 0 y 120 min, turnos válidos y días hacia adelante entre 7 y 365, Entonces se guardan correctamente los huecos disponibles. Y si ingresa valores fuera de rango o turnos inválidos, Entonces el sistema muestra un mensaje de error claro.; informacion_sensible: False → False | aceptado |
| 2026-12-29T12:33:59-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones o agrega un periodo de vacaciones, Entonces se bloquea la reserva de huecos y la creación manual de citas durante ese tiempo. → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones con un mensaje de hasta 500 caracteres o agrega un periodo con fecha de inicio anterior o igual a la fin, Entonces se guarda correctamente y se bloquea la agenda. Y si la fecha de inicio es posterior al fin o el mensaje supera los 500 caracteres, Entonces el sistema muestra un error.; informacion_sensible: False → False | aceptado |
| 2026-12-29T12:34:00-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga accede a la gestión de citas en su panel, Cuando crea, edita, lista o elimina una cita validando el solapamiento y la disponibilidad, Entonces la agenda se actualiza correctamente y los datos personales quedan protegidos. → Dado que la psicóloga gestiona las citas en su panel y US-3 contiene datos personales protegidos, Cuando crea, edita o elimina una cita validando campos obligatorios, solapamientos estrictos (incluyendo el descanso activo) y disponibilidad, Entonces la agenda se actualiza correctamente y los datos se almacenan protegidos.; informacion_sensible: True → True | aceptado |
