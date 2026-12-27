> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: story-writing — 2026-12-27_11-29-14_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-27T11:29:14-03:00
- **Fin**: 2026-12-27T11:30:08-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-27_11-28-53_cadena (vuelta 1)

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
- Se definieron y crearon las user stories iniciales en estado Draft: US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones) y US-3 (Gestionar las citas), todas con prioridad 3-Medium.

**Pendiente**
- Responder las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones y la creación manual de citas, P2 sobre el estado inicial de citas creadas a mano, y P3 sobre el impacto de cambios de configuración en citas agendadas).
- Enviar las stories a la ceremonia de Prioritization y posterior Backlog Refinement para completar estimaciones y criterios del DoR.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado 3 user stories en estado Draft para la Feature F-1:
- US-1: Configurar la disponibilidad semanal
- US-2: Vacaciones
- US-3: Gestionar las citas (marcada como sensible por incluir datos personales de pacientes).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: Señalo el diseño de bajo nivel para las stories:
- **US-1**: Requiere un modelo en Django para la configuración (duración, descanso, turnos por modalidad y días hacia adelante) y una vista con lógica de negocio para generar y persistir la rejilla semanal de huecos disponibles.
- **US-2**: Requiere modelos para el estado del "Modo vacaciones" y los "Periodos de vacaciones" (fechas de inicio y fin, mensaje opcional), con lógica en las validaciones de turnos para bloquear la generación de huecos.
- **US-3**: Requiere un modelo de citas vinculado a la base MySQL existente, con validaciones en backend para el solape estricto (sumando el descanso configurado), paginación y filtros en vistas de Django, asegurando la protección de datos personales (nombres y teléfonos de pacientes).

Le pido al PO que marque la **US-3** (Gestionar las citas) como sensible, ya que trata datos personales (nombre, teléfono y email de pacientes).

**#3 Quality Engineer**: Como QE, reviso los criterios de aceptación y la propuesta técnica. Dado que el TA ya identificó la necesidad de proteger los datos personales en la **US-3**, solicito al PO que marque la US-3 como sensible. 

Respecto a las pruebas, destaco que la **US-1** requiere validar casos límite en la generación de huecos (por ejemplo, turnos que no alcancen para una sesión completa, descanso activo vs. inactivo, y el aviso al modificar la duración). En la **US-3**, es crítico probar el solape estricto con el descanso y la validación de estados y horarios al editar citas.

Paso.

**#4 Product Owner**: _(pasó)_

**#5 Tech Architect**: _(pasó)_

**#6 Quality Engineer**: _(pasó)_

**#7 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones**
- Se definieron y crearon las user stories iniciales en estado Draft: US-1 (Configurar la disponibilidad semanal), US-2 (Vacaciones) y US-3 (Gestionar las citas), todas con prioridad 3-Medium.

**Pendiente**
- Responder las preguntas abiertas con dueño asignadas al PO (P1 sobre el modo vacaciones y la creación manual de citas, P2 sobre el estado inicial de citas creadas a mano, y P3 sobre el impacto de cambios de configuración en citas agendadas).
- Enviar las stories a la ceremonia de Prioritization y posterior Backlog Refinement para completar estimaciones y criterios del DoR.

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
| 2026-12-27T11:29:16-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga está en el panel de configuración, Cuando define la duración de la sesión (15 a 240 min), el descanso (0 a 120 min, activable), los turnos de mañana y tarde, y la cantidad de días hacia adelante (7 a 365), Entonces se genera y muestra la rejilla semanal con los huecos correspondientes y se guardan al hacer clic en guardar.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-27T11:29:18-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Vacaciones; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo.; criterios_aceptacion: — → Dado que la psicóloga está en el panel de vacaciones, Cuando activa el modo vacaciones con mensaje opcional y agrega periodos de inicio y fin, Entonces se detiene la oferta de huecos para reservas y se respetan los periodos seleccionados.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-27T11:29:21-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar las citas; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga accede al listado de citas, Cuando crea una cita manual con nombre, teléfono, modalidad, fecha y hora válida según huecos y solapamiento, la edita o la elimina, Entonces la cita se registra, actualiza o cancela correctamente en el sistema.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-27T11:29:30-03:00 | Product Owner | editar_story | US-3 | informacion_sensible: True → True | aceptado |
