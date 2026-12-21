# Acta: story-writing — 2026-12-09_18-43-05_story-writing

## Datos de la corrida

- **Ceremonia**: story-writing
- **Objetivo**: Partir la Feature en user stories con descripción y criterios de aceptación (vuelta 1) o corregir las que quedaron en Refining con lo que les falta para el Definition of Ready (vuelta 2), con el diseño de bajo nivel del TA y la mirada de testeabilidad del QE.
- **Inicio**: 2026-12-09T18:43:05-03:00
- **Fin**: 2026-12-09T18:44:07-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Revisión: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-09_18-42-45_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-2 | Gestionar vacaciones y periodos de pausa | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| US-3 | Gestionar citas y agenda con datos de pacientes | Draft | 3 | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y periodos de pausa) y US-3 (Gestionar citas y agenda con datos de pacientes), todas en estado Draft y prioridad 3.

**Pendiente:**
- Resolver las preguntas abiertas con el PO:
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?
- Estimar los story points y revisar los criterios del Definition of Ready (DoR) para las stories en las próximas ceremonias de Refinement.

## Conversación

### Paso 1 — Escritura

_completo_

**#1 Product Owner**: He creado las 3 user stories en estado Draft a partir de la Feature F-1:
- **US-1**: Configurar la disponibilidad semanal.
- **US-2**: Gestionar vacaciones y periodos de pausa.
- **US-3**: Gestionar citas y agenda con datos de pacientes (marcada como sensible por incluir datos personales).

### Paso 2 — Revisión

_terminó porque en una vuelta nadie agregó nada_

**#2 Tech Architect**: Como Tech Architect, reviso la Feature y los fundamentos técnicos. 

Para US-1, US-2 y US-3, el diseño de bajo nivel requiere:
- **Modelos en Django:** Modelos para `ConfiguracionSemanal`, `Turno`, `ModoVacaciones`, `PeriodoVacaciones` y `Cita`, asegurando compatibilidad con la estructura de MySQL de la versión anterior.
- **Lógica de validación:** Un servicio de validación de agenda que calcule dinámicamente los huecos disponibles (sumando duración y descanso) y evalúe la regla de solapamiento estricta (incluyendo el descanso activo y considerando citas existentes).
- **Protección de datos personales:** Los datos de contacto de los pacientes (nombre, teléfono, email) en US-3 se protegen mediante el acceso restringido al panel bajo `/panel-psicologa` (autenticación obligatoria) y uso de HTTPS. Pido al PO que marque la story US-3 como **sensible**.

Paso.

**#3 Quality Engineer**: Para US-1, US-2 y US-3, los criterios de aceptación actuales cubren los flujos principales, pero propongo los siguientes casos límite y de error para garantizar la calidad:

- **US-1 (Configuración semanal):** Agregar un caso límite donde el descanso activo reduce el último hueco de modo que no alcance a cerrar exactamente en el horario de cierre del turno, asegurando que no se genere un hueco parcial inválido.
- **US-2 (Vacaciones):** Agregar un caso de prueba para intentar crear un periodo de vacaciones con fecha de inicio posterior a la fecha de fin, validando que el sistema rechace la acción y muestre un error claro.
- **US-3 (Gestión de citas):** Agregar un caso de prueba donde se intenta agendar una cita exactamente en el minuto final de otra cita existente que tiene descanso activo, verificando que el sistema aplique correctamente la regla de solapamiento y rechace el turno.

**#4 Product Owner**: He actualizado las tres stories incorporando los casos límite y de error propuestos por el QE:
- **US-1**: Validación para evitar huecos parciales inválidos por descanso activo.
- **US-2**: Validación de que el inicio del periodo de vacaciones no sea posterior al fin.
- **US-3**: Validación estricta del solapamiento considerando el descanso activo.
Además, he marcado formalmente a **US-3** como `informacion_sensible: true` siguiendo la recomendación del TA para proteger los datos personales de los pacientes.

**#5 Tech Architect**: _(pasó)_

**#6 Quality Engineer**: _(pasó)_

**#7 Product Owner**: _(pasó)_

### Paso 3 — Actualizar fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura basada en Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Separación estricta de responsabilidades utilizando vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y reglas de solapamiento.
- Protección de datos personales (nombre, teléfono, email de los pacientes almacenados en las citas): acceso restringido exclusivamente al panel privado bajo `/panel-psicologa` con autenticación obligatoria en `/acceso-psicologa`, y cifrado en tránsito mediante HTTPS. El PO deberá marcar como sensibles las user stories que gestionen estos datos personales.
- Estándares de testing:
  1. Pruebas unitarias (`pytest`): Cobertura mínima del 80% en lógica de negocio (cálculo de huecos, validación de turnos y solapamiento de citas con descanso).
  2. Pruebas de integración (`pytest`): Validación de consultas y transacciones con MySQL, asegurando compatibilidad con los datos previos.
  3. Pruebas End-to-End (`Selenium`): Casos automatizados para los flujos críticos (configuración semanal, modo vacaciones, gestión de citas).
  4. Fixtures y evidencias: Datos de prueba predecibles para escenarios límite y generación obligatoria de reportes de ejecución.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (cobertura del 80%, pytest, Selenium y evidencias de ejecución).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones:**
- Se crearon las user stories US-1 (Configurar la disponibilidad semanal), US-2 (Gestionar vacaciones y periodos de pausa) y US-3 (Gestionar citas y agenda con datos de pacientes), todas en estado Draft y prioridad 3.

**Pendiente:**
- Resolver las preguntas abiertas con el PO:
  - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
  - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
  - P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?
- Estimar los story points y revisar los criterios del Definition of Ready (DoR) para las stories en las próximas ceremonias de Refinement.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

Sin criterios registrados.

### US-2 — Gestionar vacaciones y periodos de pausa

Sin criterios registrados.

### US-3 — Gestionar citas y agenda con datos de pacientes

Sin criterios registrados.

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-09T18:43:08-03:00 | Product Owner | crear_story | US-1 | feature: — → F-1; titulo: — → Configurar la disponibilidad semanal; descripcion: — → Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.; criterios_aceptacion: — → Dado que la psicóloga accede a la configuración de disponibilidad en su panel privado, Cuando define la duración de la sesión en online (ej. 50 min) y en presencial (ej. 50 min), el descanso entre sesiones (ej. 10 min activo para online y sin descanso para presencial), los turnos de mañana y tarde y los días de reserva hacia adelante (ej. 60 días), Entonces se genera y muestra correctamente la rejilla semanal de lunes a domingo con los huecos calculados según las reglas, y al guardar quedan disponibles únicamente los huecos marcados.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-09T18:43:13-03:00 | Product Owner | crear_story | US-2 | feature: — → F-1; titulo: — → Gestionar vacaciones y periodos de pausa; descripcion: — → Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y la gestión de periodos de vacaciones.; criterios_aceptacion: — → Dado que la psicóloga desea pausar su atención mediante el modo vacaciones o periodos de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional o agrega periodos de inicio y fin (con validación de que el inicio no sea posterior al fin), Entonces el sistema impide ofrecer huecos para reservar durante dichos periodos y muestra correctamente los paneles correspondientes.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → False; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-09T18:43:16-03:00 | Product Owner | crear_story | US-3 | feature: — → F-1; titulo: — → Gestionar citas y agenda con datos de pacientes; descripcion: — → Como psicóloga, quiero ver, crear, editar y eliminar mis citas de forma segura para llevar mi agenda en un solo lugar.; criterios_aceptacion: — → Dado que la psicóloga gestiona sus citas en el panel privado, Cuando consulta el listado paginado con filtros o crea/edita una cita ingresando datos personales del paciente (nombre, teléfono, email) bajo autenticación HTTPS, Entonces la cita se registra de forma segura aplicando las reglas de solapamiento con descanso y respetando la privacidad de los datos personales.; estado: — → Draft; tipo: — → Business; informacion_sensible: — → True; prioridad: — → 3; story_points: — → —; riesgo: — → —; sprint: — → —; asignada_a: — → —; bloqueada: — → False; motivo_bloqueo: — → —; excepcion_dor: — → False; motivo_excepcion_dor: — → — | aceptado |
| 2026-12-09T18:43:25-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga accede a la configuración de disponibilidad en su panel privado, Cuando define la duración de la sesión en online (ej. 50 min) y en presencial (ej. 50 min), el descanso entre sesiones (ej. 10 min activo para online y sin descanso para presencial), los turnos de mañana y tarde y los días de reserva hacia adelante (ej. 60 días), Entonces se genera y muestra correctamente la rejilla semanal de lunes a domingo con los huecos calculados según las reglas, y al guardar quedan disponibles únicamente los huecos marcados. → Dado que la psicóloga accede a la configuración de disponibilidad en su panel privado, Cuando define la duración de la sesión en online y presencial, el descanso entre sesiones, los turnos de mañana y tarde y los días de reserva hacia adelante, Entonces se genera y muestra la rejilla semanal con los huecos calculados correctamente, asegurando que un hueco solo aparezca si la sesión completa termina antes o justo en el cierre del turno y que los huecos parciales inválidos por descanso activo no se generen. | aceptado |
| 2026-12-09T18:43:29-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga desea pausar su atención mediante el modo vacaciones o periodos de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional o agrega periodos de inicio y fin (con validación de que el inicio no sea posterior al fin), Entonces el sistema impide ofrecer huecos para reservar durante dichos periodos y muestra correctamente los paneles correspondientes. → Dado que la psicóloga desea pausar su atención mediante el modo vacaciones o periodos de vacaciones, Cuando activa el modo vacaciones o intenta agregar periodos de inicio y fin, Entonces el sistema valida que el inicio no sea posterior al fin (rechazando los incorrectos con error claro) y detiene la oferta de huecos para reserva durante dichos periodos. | aceptado |
| 2026-12-09T18:43:42-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga gestiona sus citas en el panel privado, Cuando consulta el listado paginado con filtros o crea/edita una cita ingresando datos personales del paciente (nombre, teléfono, email) bajo autenticación HTTPS, Entonces la cita se registra de forma segura aplicando las reglas de solapamiento con descanso y respetando la privacidad de los datos personales. → Dado que la psicóloga gestiona sus citas en el panel privado con autenticación HTTPS, When consulta el listado, crea, edita o elimina citas con datos personales de pacientes, Then el sistema aplica estrictamente la regla de solapamiento considerando el descanso activo (rechazando turnos que crucen el intervalo de descanso de una cita anterior) y respeta la privacidad de los datos personales.; informacion_sensible: True → True | aceptado |
