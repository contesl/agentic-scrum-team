> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: story-writing — 2026-12-31_11-03-29_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-31T11:03:29-03:00
- **Fin**: 2026-12-31T11:04:26-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar el modo vacaciones y periodos de vacaciones | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas de la agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Se cerró el Story Writing con tres user stories creadas en estado Draft: US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar el modo vacaciones y periodos de vacaciones) y US-3 (Gestionar las citas de la agenda).

Pendiente:
- Resolver las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones en citas manuales, P2 sobre el estado inicial de citas manuales y P3 sobre citas afectadas por cambios de configuración).
- Avanzar a la ceremonia de Prioritization para definir las prioridades de las stories y llevarlas a Prioritized.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado las 3 user stories en estado Draft a partir de la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal.
- **US-2**: Gestionar el modo vacaciones y periodos de vacaciones.
- **US-3**: Gestionar las citas de la agenda (marcada como información sensible por contener datos personales de pacientes).

Además, respondo a las preguntas abiertas de negocio:
- P1 (Modo vacaciones y citas a mano): decido que el modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano en el panel para evitar solapamientos y respetar el descanso total de la agenda.
- P2 (Estado inicial de una cita creada a mano): decido que queda en estado "confirmada" por defecto, ya que al ser acordada directamente por la psicóloga no requiere validación posterior.
- P3 (Citas existentes al cambiar la configuración): decido que las citas ya agendadas que queden fuera de la disponibilidad o dentro de periodos de vacaciones se mantienen vigentes en la base de datos y en el listado, pero se avisa a la psicóloga para que las gestione si es necesario.

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Se cerró el Story Writing con tres user stories creadas en estado Draft: US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar el modo vacaciones y periodos de vacaciones) y US-3 (Gestionar las citas de la agenda).

Pendiente:
- Resolver las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones en citas manuales, P2 sobre el estado inicial de citas manuales y P3 sobre citas afectadas por cambios de configuración).
- Avanzar a la ceremonia de Prioritization para definir las prioridades de las stories y llevarlas a Prioritized.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar el modo vacaciones y periodos de vacaciones

Sin criterios registrados.

### US-3 — Gestionar las citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-31T11:03:33-03:00 | Product Owner | editar_story | — | {"story": "US-3", "titulo": null, "descripcion": null, "criterios_aceptacion": null, "tipo": null, "informacion_sensible": true, "prioridad": null} | rechazado: No existe la story US-3. |
| 2026-12-31T11:03:41-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad, Cuando establece la duración de la sesión en 50 minutos y 10 minutos de descanso activo para online y 50 minutos sin descanso para presencial, define el turno de mañana de 9:00 a 14:00 y de tarde de 16:00 a 20:00, y configura 60 días hacia adelante, Entonces se muestra la rejilla semanal con los huecos correctos para online (9:00, 10:00, 11:00, 12:00, 13:00) y presencial (9:00, 9:50, 10:40, 11:30, 12:20, 13:10), permitiendo marcar y guardar los huecos disponibles. Dado que la psicóloga intenta configurar una duración de sesión fuera del rango permitido (por ejemplo, 10 minutos), Quando intenta guardar la configuración, Entonces el sistema muestra un mensaje de error indicando que la duración debe estar entre 15 y 240 minutos.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-31T11:03:42-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Gestionar el modo vacaciones y periodos de vacaciones; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones y añade un mensaje opcional de hasta 500 caracteres, Entonces el sistema guarda el estado y deja de ofrecer huecos para reservar. Dado que la psicóloga desea agregar un periodo de vacaciones con fecha de inicio posterior a la fecha de fin, Cuando intenta guardar el periodo, Entonces el sistema muestra un mensaje de error indicando que el inicio no puede ser posterior al fin.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-31T11:03:51-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas de la agenda; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga accede al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces se muestran las citas correspondientes en un listado paginado o un mensaje amable si no hay resultados. Dado que la psicóloga crea una cita a mano completando nombre y teléfono obligatorios y seleccionando un hueco disponible, Cuando guarda la cita, Entonces queda registrada como confirmada en el panel y ocupa la agenda respetando el descanso. Dado que la psicóloga intenta crear una cita en un horario que se solapa con otra cita existente (incluyendo el descanso), Cuando intenta guardarla, Entonces el sistema rechaza la operación y muestra un mensaje de error.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
