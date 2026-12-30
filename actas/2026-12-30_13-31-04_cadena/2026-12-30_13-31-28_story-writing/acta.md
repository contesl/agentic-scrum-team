> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: story-writing — 2026-12-30_13-31-28_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-30T13:31:28-03:00
- **Fin**: 2026-12-30T13:31:56-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-30_13-31-04_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y paradas de agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar las citas de la agenda | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y paradas de agenda) y US-3 (Gestionar las citas de la agenda) en estado Draft, con prioridad 3.

**Pendiente**
- Responder las preguntas abiertas con dueño (PO):
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?
- Iniciar el proceso de refinamiento y estimación de las stories en la próxima ceremonia.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado las 3 user stories en estado Draft a partir de la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal
- **US-2**: Gestionar vacaciones y paradas de agenda
- **US-3**: Gestionar las citas de la agenda (marcada como sensible por contener datos personales de los pacientes: nombres y teléfonos).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: _(pasó)_

**#3 Quality Engineer**: _(pasó)_

**#4 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Lenguaje Python con framework web Django y base de datos MySQL, respetando estrictamente el esquema de datos y la configuración previa de la versión anterior.
- Validación robusta de solapamiento de turnos que incluye automáticamente el tiempo de descanso configurado por modalidad.
- Protección de datos personales (nombres y teléfonos de los pacientes en las citas): cifrado en tránsito mediante HTTPS, control de acceso estricto al panel protegido por `/acceso-psicologa` y buenas prácticas de seguridad en Django para almacenamiento y consultas, requiriendo que el PO marque las stories correspondientes como sensibles.
- Estándares de testing obligatorios:
  - Pruebas unitarias con `pytest` para la lógica de cálculo de huecos y solapamientos.
  - Pruebas de integración con `pytest` para vistas y modelos en Django.
  - Pruebas E2E con `Selenium` para los flujos críticos del panel.
  - Uso de fixtures para simular datos previos y escenarios de vacaciones y citas.

# Decisiones
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y paradas de agenda) y US-3 (Gestionar las citas de la agenda) en estado Draft, con prioridad 3.

**Pendiente**
- Responder las preguntas abiertas con dueño (PO):
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?
- Iniciar el proceso de refinamiento y estimación de las stories en la próxima ceremonia.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y paradas de agenda

Sin criterios registrados.

### US-3 — Gestionar las citas de la agenda

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-30T13:31:31-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga está en el panel de configuración, Cuando ingresa la duración de la sesión (15-240 min), el descanso (0-120 min), los horarios de mañana y tarde y la cantidad de días hacia adelante para reservas, Entonces se genera y muestra la rejilla semanal con los huecos correctos según las reglas de cálculo.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-30T13:31:33-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Gestionar vacaciones y paradas de agenda; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Dado que la psicóloga está en el panel de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional y agrega periodos con fecha de inicio y fin, Entonces se guardan correctamente y se detiene la oferta de huecos para reservas en esas fechas.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-30T13:31:35-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas de la agenda; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga accede al listado de citas, Cuando visualiza, crea a mano con datos de nombre y teléfono, edita o elimina una cita validando los huecos disponibles y el solape con el descanso, Entonces la agenda se actualiza correctamente respetando todas las reglas de negocio y protegiendo los datos personales.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
