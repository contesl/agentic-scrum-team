# Acta: story-writing — 2026-12-07_13-40-35_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-07T13:40:35-03:00
- **Fin**: 2026-12-07T13:41:26-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-07_13-39-09_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y paradas de agenda | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas de la agenda | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se crearon las user stories US-1 (configurar disponibilidad semanal), US-2 (gestionar vacaciones) y US-3 (gestionar citas) en estado New para la Feature F-1.

**Pendiente**
- Resolver las preguntas abiertas del PO sobre el modo vacaciones, el estado inicial de las citas creadas a mano y el comportamiento ante cambios de configuración con citas existentes.
- Trabajar las stories en la siguiente ceremonia de Prioritization y Backlog Refinement.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado 3 user stories en el estado New a partir de la Feature F-1:
1. **US-1**: Configurar la disponibilidad semanal (Business, no sensible).
2. **US-2**: Gestionar vacaciones y paradas de agenda (Business, no sensible).
3. **US-3**: Gestionar citas de la agenda (Business, marcada con **información sensible** por contener datos de pacientes como nombre y teléfono).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos

- Arquitectura monolítica estándar en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y reutilizar la estructura existente de configuración, citas y vacaciones.
- Validación estricta en la capa de negocio (servicios o modelos de Django) para la regla de solapamiento de turnos, considerando el descanso activo según la modalidad.
- Cobertura de pruebas obligatoria mediante pytest para validaciones unitarias e integración de la lógica de huecos, y Selenium para la automatización E2E del panel en `/panel-psicologa`.
- Protección de datos personales: los datos de pacientes (nombre y teléfono) almacenados en las citas se protegen mediante el control de acceso estricto del panel privado (`/panel-psicologa`) que requiere sesión iniciada (`/acceso-psicologa`). El PO marcará como sensibles las stories que involucren estos datos.

# Decisiones

- Se utilizará la autenticación estándar de Django ajustada al usuario de desarrollo bajo `/acceso-psicologa`.
- Se implementarán pruebas unitarias y de integración con pytest para el cálculo de huecos, solapamientos con descanso y vistas del panel.
- Se realizarán pruebas E2E con Selenium para los flujos principales del panel de la psicóloga.
- Se utilizarán fixtures en pytest para simular y respetar la estructura de datos existente en MySQL.

# Preguntas abiertas y riesgos

- Riesgo técnico: ¿Cómo impactará el recálculo masivo de huecos semanales en la performance si se modifican los parámetros de duración o descanso con citas existentes? (Dueño: TA)
- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se crearon las user stories US-1 (configurar disponibilidad semanal), US-2 (gestionar vacaciones) y US-3 (gestionar citas) en estado New para la Feature F-1.

**Pendiente**
- Resolver las preguntas abiertas del PO sobre el modo vacaciones, el estado inicial de las citas creadas a mano y el comportamiento ante cambios de configuración con citas existentes.
- Trabajar las stories en la siguiente ceremonia de Prioritization y Backlog Refinement.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y paradas de agenda

Sin criterios registrados.

### US-3 — Gestionar citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-07T13:40:45-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga está en la sección de configuración de disponibilidad Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante Entonces se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados; estado: — → New; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-07T13:40:52-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Gestionar vacaciones y paradas de agenda; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y la gestión de periodos de vacaciones.; criterios_aceptacion: — → Dado que la psicóloga accede al panel de vacaciones Cuando activa el modo vacaciones con un mensaje opcional y agrega periodos de inicio y fin válidos Entonces el sistema detiene la oferta de huecos para reservas y permite gestionar los periodos sin solapes incorrectos; estado: — → New; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-07T13:40:59-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar citas de la agenda; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga está en el panel de citas con datos de nombre y teléfono de pacientes Cuando lista, crea a mano, edita o elimina citas respetando las reglas de solapamiento y huecos disponibles Entonces las operaciones se registran correctamente en la agenda privada mostrando la información de forma segura y accesible; estado: — → New; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
