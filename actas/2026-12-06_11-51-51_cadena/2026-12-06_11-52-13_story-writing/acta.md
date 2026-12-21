# Acta: story-writing — 2026-12-06_11-52-13_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-06T11:52:13-03:00
- **Fin**: 2026-12-06T11:52:36-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 5 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-06_11-51-51_cadena (vuelta 1)
- **Contexto recortado por el límite**: fundamentos

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Configurar modo y periodos de vacaciones | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas en la agenda | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Decisiones y pendiente

Decisiones:
- Se crearon en el tablero las 3 user stories (US-1, US-2 y US-3) vinculadas a la Feature F-1 con estado New, estableciendo la base para la gestión de disponibilidad, vacaciones y agenda de citas de la psicóloga.

Pendiente:
- Responder a las preguntas abiertas marcadas con `[NEEDS CLARIFICATION]` sobre el impacto del modo vacaciones en la creación manual de citas, el estado inicial de las citas creadas a mano y el manejo de citas agendadas afectadas por cambios de configuración.
- Avanzar con el Prioritization y el Backlog Refinement para estimar las stories, completar los criterios del Definition of Ready y definir los detalles técnicos.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado las 3 user stories a partir de la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal.
- **US-2**: Configurar modo y periodos de vacaciones.
- **US-3**: Gestionar citas en la agenda.

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Cierre

_completo_

**#5 Scrum Master**: Decisiones:
- Se crearon en el tablero las 3 user stories (US-1, US-2 y US-3) vinculadas a la Feature F-1 con estado New, estableciendo la base para la gestión de disponibilidad, vacaciones y agenda de citas de la psicóloga.

Pendiente:
- Responder a las preguntas abiertas marcadas con `[NEEDS CLARIFICATION]` sobre el impacto del modo vacaciones en la creación manual de citas, el estado inicial de las citas creadas a mano y el manejo de citas agendadas afectadas por cambios de configuración.
- Avanzar con el Prioritization y el Backlog Refinement para estimar las stories, completar los criterios del Definition of Ready y definir los detalles técnicos.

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
| 2026-12-06T11:52:15-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad, Cuando establece la duración de la sesión en 50 minutos, un descanso activo de 10 minutos y un turno de mañana de 9:00 a 14:00 para online, Entonces se muestran los huecos 9:00, 10:00, 11:00, 12:00 y 13:00. Dado que la psicóloga está en la disponibilidad semanal, When establece la duración de la sesión en 50 minutos sin descanso y un turno de mañana de 9:00 a 14:00 para presencial, Entonces se muestran los huecos 9:00, 9:50, 10:40, 11:30, 12:20 y 13:10. Dado que la psicóloga configura la disponibilidad semanal, Cuando marca los huecos deseados y guarda, Entonces solo los huecos marcados quedan disponibles y se respeta el límite de días hacia adelante para reservar.; estado: — → New; tipo: — → —; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-06T11:52:17-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Configurar modo y periodos de vacaciones; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo, mediante el modo vacaciones y periodos de vacaciones.; criterios_aceptacion: — → Dado que la psicóloga accede a la gestión de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional y guarda, Entonces se activa el indicador y no se ofrecen huecos para reservar. Dado que la psicóloga gestiona sus periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fecha de fin válidas (inicio no posterior al fin), Entonces el periodo queda registrado y los días incluidos no ofrecen huecos.; estado: — → New; tipo: — → —; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-06T11:52:21-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar citas en la agenda; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga gestiona sus citas, Cuando visualiza el listado, Entonces ve las citas paginadas con filtros por rango de fechas, estado y modalidad, o un mensaje amable si no hay citas. Dado que la psicóloga crea una cita a mano, Cuando completa nombre, teléfono, modalidad, fecha y hora válida según los huecos disponibles y reglas de solapamiento, Entonces la cita queda registrada con la hora de fin calculada automáticamente y estado pendiente o confirmado según corresponda. Dado que la psicóloga edita o elimina una cita, When modifica sus datos o confirma su eliminación, Entonces la cita se actualiza o pasa a estado cancelada liberando su horario.; estado: — → New; tipo: — → —; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
