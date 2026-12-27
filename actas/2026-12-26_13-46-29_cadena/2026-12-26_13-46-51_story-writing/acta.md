> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: story-writing — 2026-12-26_13-46-51_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-26T13:46:51-03:00
- **Fin**: 2026-12-26T13:47:46-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-26_13-46-29_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Vacaciones y parada de agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se crearon las user stories iniciales US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones y parada de agenda) y US-3 (Gestionar las citas) en estado Draft, vinculadas a la Feature F-1.

**Pendiente:**
- Resolver las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones, P2 sobre el estado inicial de citas a mano y P3 sobre citas existentes afectadas por cambios de configuración).
- Completar la priorización detallada y la preparación de las stories en las próximas ceremonias de Refinement.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado 3 user stories en estado Draft para la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal.
- **US-2**: Vacaciones y parada de agenda.
- **US-3**: Gestionar las citas.

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: Como Tech Architect, indico el diseño de bajo nivel necesario para estas stories y cómo se protegen los datos personales:

- **Protección de datos personales**: Nombres, teléfonos, emails y notas internas de pacientes se almacenan en tablas MySQL relacionales seguras, asociadas al modelo de Django, protegidas bajo autenticación obligatoria en `/acceso-psicologa` y limitadas exclusivamente al acceso mediante las rutas de `/panel-psicologa`. Le pedimos al PO que marque las stories como sensibles.
- **Diseño de bajo nivel por story**:
  - **US-1 (Configurar la disponibilidad)**: Requiere modelos en Django para la configuración semanal (duración, descanso, aperturas y cierres de mañana y tarde, días hacia adelante) y una tabla de huecos o lógica de generación dinámica basada en los intervalos descritos, asegurando validaciones en backend antes de persistir.
  - **US-2 (Vacaciones)**: Modelo para el interruptor de modo vacaciones y un modelo relacionado para periodos de fechas (inicio/fin). La lógica debe interceptar las consultas de disponibilidad y la creación de citas para bloquearlas cuando aplique.
  - **US-3 (Gestionar las citas)**: Modelo de Citas con relaciones a modalidad, fecha/hora de inicio, fin calculado (duración + descanso activo), nombre, teléfono, email, motivo, notas y estado. Requiere validación estricta de solapamiento en backend sumando el descanso configurado, incluso contra citas legacy en la base de datos.

**#3 Quality Engineer**: Como QE, reviso los criterios de aceptación y los flujos propuestos para las tres user stories. Tengo las siguientes observaciones sobre los casos de prueba y los criterios que faltan o necesitan mayor precisión:

- **US-1 (Configurar la disponibilidad semanal)**: Falta contemplar casos límite y de error en los selectores numéricos, como intentar guardar una duración fuera del rango permitido (ej. 14 minutos o 241 minutos), un descanso negativo o superior a 120 minutos, o solapamientos en los turnos (ej. cierre de la mañana posterior a la apertura de la tarde). Asimismo, es necesario probar el mensaje de advertencia al modificar la duración o el descanso con una configuración existente.
- **US-2 (Vacaciones y parada de agenda)**: Falta definir y probar el caso donde la fecha de inicio de un periodo de vacaciones es posterior a la fecha de fin, o fechas pasadas/inválidas. También se debe verificar el comportamiento del mensaje opcional al superar los 500 caracteres.
- **US-3 (Gestionar las citas)**: Es fundamental probar casos de error y solapamiento extremo: intentar agendar una cita exactamente al borde del descanso de otra cita existente (respetando la regla de que el descanso ocupa agenda), intentar crear una cita en un horario fuera de los huecos disponibles, y validar el comportamiento de los filtros del listado paginado (fechas, estado y modalidad) cuando no hay resultados (empty state).

Le pido al PO que marque las tres stories como sensibles debido al manejo de datos personales (nombre, teléfono, email y notas internas de pacientes), tal como indicó el TA.

**#4 Product Owner**: He actualizado las tres user stories (US-1, US-2 y US-3) para incorporar los casos de prueba y validaciones solicitados por el QE, y las he marcado como información sensible debido al manejo de datos personales de pacientes, cumpliendo con los fundamentos técnicos indicados por el TA.

**#5 Tech Architect**: _(pasó)_

**#6 Quality Engineer**: _(pasó)_

**#7 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura monolítica modular basada en Django (Python) y base de datos MySQL, respetando estrictamente el esquema de datos y la persistencia de la versión anterior de la aplicación.
- Seguridad y privacidad de datos personales: los datos de pacientes (nombre, teléfono, email, notas internas) y de la psicóloga se almacenan exclusivamente en tablas protegidas dentro de la base de datos MySQL y solo son accesibles bajo la ruta protegida `/panel-psicologa` previa autenticación en `/acceso-psicologa`.
- Cobertura de pruebas obligatoria: pruebas unitarias e de integración con pytest para validar la lógica de negocio crítica (cálculo de huecos, solapamientos, descansos y validaciones de turnos) y pruebas E2E con Selenium para los flujos principales del panel.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (unitarias para reglas de negocio y solapamientos, integración para persistencia en MySQL y E2E para flujos de la psicóloga en `/panel-psicologa`).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones:**
- Se crearon las user stories iniciales US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones y parada de agenda) y US-3 (Gestionar las citas) en estado Draft, vinculadas a la Feature F-1.

**Pendiente:**
- Resolver las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones, P2 sobre el estado inicial de citas a mano y P3 sobre citas existentes afectadas por cambios de configuración).
- Completar la priorización detallada y la preparación de las stories en las próximas ceremonias de Refinement.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Vacaciones y parada de agenda

Sin criterios registrados.

### US-3 — Gestionar las citas

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-26T13:47:04-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de sesión (15 a 240 min), el descanso (0 a 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (7 a 365), Entonces se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos. Dado que la rejilla semanal está generada, Cuando la psicóloga marca o desmarca los huecos y guarda, Entonces solo los huecos marcados quedan disponibles para reservas. Dado que la psicóloga cambia la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-26T13:47:08-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Vacaciones y parada de agenda; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y periodos de vacaciones.; criterios_aceptacion: — → Dado que la psicóloga accede a la sección de vacaciones, When activa el modo vacaciones con un mensaje opcional de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas de pacientes. Dado que la psicóloga gestiona los periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin (sin que el inicio sea posterior al fin) o borra uno existente, Entonces los días dentro de dicho periodo no ofrecen huecos para reserva.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-26T13:47:13-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados. Dado que la psicóloga crea una cita a mano, Cuando completa nombre, teléfono, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento, Entonces la cita queda registrada con la hora de fin calculada y los datos ingresados. Dado que la psicóloga edita o elimina una cita, Cuando modifica sus datos, horario o la cancela, Entonces el sistema valida el solape si cambia el horario y actualiza la agenda liberando el hueco correspondiente.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-26T13:47:32-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de sesión (15 a 240 min), el descanso (0 a 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (7 a 365), Entonces se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos. Dado que la rejilla semanal está generada, Cuando la psicóloga marca o desmarca los huecos y guarda, Entonces solo los huecos marcados quedan disponibles para reservas. Dado que la psicóloga cambia la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad. → Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de sesión (15 a 240 min), el descanso (0 a 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (7 a 365), Entonces se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos. Dado que la rejilla semanal está generada, Cuando la psicóloga marca o desmarca los huecos y guarda, Entonces solo los huecos marcados quedan disponibles para reservas. Dado que la psicóloga cambia la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad. Dado que la psicóloga ingresa valores inválidos (ej. duración menor a 15 o mayor a 240, descanso mayor a 120, o turnos cruzados), Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la configuración.; informacion_sensible: False → True | aceptado |
| 2026-12-26T13:47:34-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede a la sección de vacaciones, When activa el modo vacaciones con un mensaje opcional de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas de pacientes. Dado que la psicóloga gestiona los periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin (sin que el inicio sea posterior al fin) o borra uno existente, Entonces los días dentro de dicho periodo no ofrecen huecos para reserva. → Dado que la psicóloga accede a la sección de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas de pacientes. Dado que la psicóloga gestiona los periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin (sin que el inicio sea posterior al fin) o borra uno existente, Entonces los días dentro de dicho periodo no ofrecen huecos para reserva. Dado que la psicóloga intenta ingresar un periodo de vacaciones con fecha de inicio posterior al fin o un mensaje de modo vacaciones mayor a 500 caracteres, Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la operación.; informacion_sensible: False → True | aceptado |
| 2026-12-26T13:47:36-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados. Dado que la psicóloga crea una cita a mano, Cuando completa nombre, teléfono, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento, Entonces la cita queda registrada con la hora de fin calculada y los datos ingresados. Dado que la psicóloga edita o elimina una cita, Cuando modifica sus datos, horario o la cancela, Entonces el sistema valida el solape si cambia el horario y actualiza la agenda liberando el hueco correspondiente. → Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados. Dado que la psicóloga crea una cita a mano, Cuando completa nombre, teléfono, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento, Entonces la cita queda registrada con la hora de fin calculada y los datos ingresados. Dado que la psicóloga edita o elimina una cita, Cuando modifica sus datos, horario o la cancela, Entonces el sistema valida el solape si cambia el horario y actualiza la agenda liberando el hueco correspondiente. Dado que existe una cita existente con descanso activo, Cuando se intenta agendar otra cita dentro del intervalo de descanso o solapada, Entonces el sistema rechaza la cita y muestra un error, permitiendo agendar justo al finalizar el descanso.; informacion_sensible: False → True | aceptado |
