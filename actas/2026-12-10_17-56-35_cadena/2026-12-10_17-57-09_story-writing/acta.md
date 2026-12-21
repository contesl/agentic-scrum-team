# Acta: story-writing — 2026-12-10_17-57-09_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-10T17:57:09-03:00
- **Fin**: 2026-12-10T17:57:39-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-10_17-56-35_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Vacaciones | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se crearon las tres user stories iniciales del panel de la psicóloga (US-1: Configurar la disponibilidad semanal, US-2: Vacaciones y US-3: Gestionar las citas) en estado Draft, con prioridad 3.
- Se identificaron las preguntas abiertas sobre el negocio que requieren definición del PO (comportamiento del modo vacaciones para citas manuales, estado inicial de citas manuales y manejo de citas existentes ante cambios de configuración).

**Pendiente**
- Responder las preguntas abiertas con dueño (PO) pendientes en las historias (P1, P2 y P3).
- Completar la refinación, estimación y cumplimiento del Definition of Ready (DoR) para las stories en las próximas ceremonias.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado 3 user stories en estado Draft a partir de la Feature F-1:
1. **US-1**: Configurar la disponibilidad semanal
2. **US-2**: Vacaciones
3. **US-3**: Gestionar las citas (marcada como sensible por incluir datos personales de pacientes como nombre y teléfono).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se crearon las tres user stories iniciales del panel de la psicóloga (US-1: Configurar la disponibilidad semanal, US-2: Vacaciones y US-3: Gestionar las citas) en estado Draft, con prioridad 3.
- Se identificaron las preguntas abiertas sobre el negocio que requieren definición del PO (comportamiento del modo vacaciones para citas manuales, estado inicial de citas manuales y manejo de citas existentes ante cambios de configuración).

**Pendiente**
- Responder las preguntas abiertas con dueño (PO) pendientes en las historias (P1, P2 y P3).
- Completar la refinación, estimación y cumplimiento del Definition of Ready (DoR) para las stories en las próximas ceremonias.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Vacaciones

Sin criterios registrados.

### US-3 — Gestionar las citas

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-10T17:57:11-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo, 0 a 120 min), los horarios de mañana y tarde y el horizonte de días (7 a 365), Entonces se genera y muestra la rejilla semanal con los huecos válidos según las reglas de los turnos. Dado que la psicóloga visualiza la rejilla semanal, Cuando hace clic para marcar o desmarcar huecos y guarda, Entonces solo los huecos marcados quedan disponibles y se advierte si debe revisar cambios por modificar duración o descanso.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-10T17:57:14-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Vacaciones; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el interruptor de modo vacaciones y opcionalmente añade un mensaje de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas mientras esté activo. Dado que la psicóloga gestiona periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin válidas (inicio no posterior al fin) o borra uno existente, Entonces los días dentro de ese periodo dejan de ofrecer huecos y se muestran junto al modo vacaciones.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-10T17:57:17-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza la tabla paginada con el detalle de cada cita o un mensaje amable si no hay resultados. Dado que la psicóloga crea o edita una cita a mano, Cuando completa nombre, teléfono, modalidad, fecha, hora (elegida entre los huecos válidos sin solapamiento) y datos opcionales, Entonces la cita queda registrada correctamente aplicando las reglas de duración y descanso. Dado que la psicóloga gestiona el estado o elimina una cita, Cuando cambia su estado o confirma su cancelación, Entonces la cita se actualiza o su horario queda liberado según corresponda.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
