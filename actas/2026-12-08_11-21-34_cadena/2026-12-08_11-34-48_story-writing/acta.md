# Acta: story-writing — 2026-12-08_11-34-48_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-08T11:34:48-03:00
- **Fin**: 2026-12-08T11:36:53-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-08_11-21-34_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Vacaciones | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas | New | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones) y US-3 (Gestionar las citas) en estado New con prioridad 3.

Pendiente:
- Resolver las preguntas abiertas sobre el modo vacaciones, el estado inicial de citas creadas a mano y el comportamiento de citas existentes ante cambios de configuración.
- Realizar las siguientes ceremonias (Refinement, Prioritization, Planning) para estimar, completar el DoR y planificar el sprint.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado en el tablero las 3 user stories correspondientes a la Feature F-1 (Disponibilidad y citas en el panel de la psicóloga):

- **US-1**: Configurar la disponibilidad semanal (Business)
- **US-2**: Vacaciones (Business)
- **US-3**: Gestionar las citas (Business, marcada como información sensible por incluir nombre y teléfono de pacientes).

### Paso 2 — Revisión

_terminó por su límite de vueltas_

**#2 Tech Architect**: Como Tech Architect, respecto al diseño de bajo nivel y la protección de datos personales en esta Feature:

1. **Datos personales**: La información de los pacientes (nombre, teléfono, email) almacenada en las citas debe marcarse como sensible en el modelo de datos (AES-256 en reposo) y tratarse conforme al principio técnico de cifrado. Solicito al PO marcar las historias correspondientes como sensibles.
2. **Diseño de bajo nivel**:
   - **US-1**: Modelado de disponibilidad semanal con tablas de configuración por modalidad, cálculo dinámico de huecos en Django considerando los intervalos y descansos.
   - **US-2**: Modelo de períodos de vacaciones y flag de modo vacaciones con middleware o validación previa en la lógica de turnos.
   - **US-3**: Modelo de citas con validación de solapamiento que incluya el cálculo de descanso y restricciones de disponibilidad.

Paso.

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: He marcado también US-1 y US-2 como información sensible según la indicación del TA sobre el tratamiento de datos y protección en reposo (AES-256). US-3 ya había sido creada con información sensible.

**#5 Tech Architect**: _(pasó)_

**#6 Quality Engineer**: US-3 maneja datos personales de pacientes (nombre, teléfono, email) en las citas. Requiero que los criterios de aceptación incluyan pruebas específicas de encriptación/desencriptación en reposo (AES-256) y validación de que no se expongan datos sensibles en los logs ni en las respuestas de error. Paso.

**#7 Product Owner**: He actualizado los criterios de aceptación de la US-3 para incluir expresamente la validación de encriptación en reposo (AES-256) y la protección contra exposición de datos personales en logs y respuestas de error, tal como solicitó el QE.

### Paso 3 — Actualizar fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura modular y desacoplada para garantizar escalabilidad y fácil mantenimiento.
- Cifrado de datos personales en tránsito y en reposo (AES-256 para almacenamiento y TLS 1.3 para transporte) para cumplir con normativas de privacidad.
- Trazabilidad y logging centralizado de eventos y accesos para auditoría de seguridad.

# Decisiones
- Se utilizará almacenamiento en base de datos relacional con encriptación a nivel de columna para los campos de datos personales (identificados por el PO para ser marcados como sensibles), aplicándose a US-1, US-2 y US-3.
- Autenticación y autorización basada en tokens JWT con control de acceso basado en roles (RBAC).

# Preguntas abiertas y riesgos
- **Riesgo 1**: Latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes. (Dueño: TA)
- **Pregunta 1**: ¿Cuál será la política exacta de retención y purga de los datos personales almacenados? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: Decisiones:
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones) y US-3 (Gestionar las citas) en estado New con prioridad 3.

Pendiente:
- Resolver las preguntas abiertas sobre el modo vacaciones, el estado inicial de citas creadas a mano y el comportamiento de citas existentes ante cambios de configuración.
- Realizar las siguientes ceremonias (Refinement, Prioritization, Planning) para estimar, completar el DoR y planificar el sprint.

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
| 2026-12-08T11:35:30-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Escenario: Configurar duración y descansos Dado que la psicóloga está en el panel de disponibilidad semanal Cuando ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde Entonces se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar; estado: — → New; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-08T11:35:33-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Vacaciones; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Escenario: Activar modo vacaciones Dado que la psicóloga está en el panel de vacaciones Cuando activa el modo vacaciones con un mensaje opcional y guarda Entonces la agenda se detiene y no se ofrecen huecos para reservar Escenario: Gestionar periodos de vacaciones Dado que la psicóloga está en la sección de periodos Quando agrega o borra un periodo con fecha de inicio y fin válidas Entonces los días dentro del periodo quedan bloqueados sin huecos de reserva; estado: — → New; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-08T11:35:35-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar my agenda en un solo lugar.; criterios_aceptacion: — → Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado; estado: — → New; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-08T11:36:01-03:00 | Product Owner | editar_story | US-1 | informacion_sensible: False → True | aceptado |
| 2026-12-08T11:36:03-03:00 | Product Owner | editar_story | US-2 | informacion_sensible: False → True | aceptado |
| 2026-12-08T11:36:38-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado → Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado Escenario: Protección de datos sensibles Dado que se registran datos personales del paciente (nombre, teléfono, email) en las citas Cuando se almacenan en la base de datos o se generan logs y respuestas de error Entonces los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error | aceptado |
