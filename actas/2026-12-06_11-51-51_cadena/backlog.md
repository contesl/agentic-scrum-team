> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-06_11-51-51_cadena

## Datos

- **Cadena**: 2026-12-06_11-51-51_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-06 a 2026-12-19, capacity 24, comprometido 16
- **Goal**: Implementar la gestión de disponibilidad semanal, el modo vacaciones y la administración completa de citas en la agenda para la psicóloga.
- **Retrospectiva**: sin retrospectiva

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Configurar modo y periodos de vacaciones | Committed | 3 | 2 | S-1 |
| [US-3](#us-3) | Gestionar citas en la agenda | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: —

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la configuración de disponibilidad,
- **Cuando** establece la duración de la sesión en 50 minutos, un descanso activo de 10 minutos y un turno de mañana de 9:00 a 14:00 para online,
- **Entonces** se muestran los huecos 9:00, 10:00, 11:00, 12:00 y 13:00.
- **Dado** que la psicóloga está en la disponibilidad semanal,
- When establece la duración de la sesión en 50 minutos sin descanso y un turno de mañana de 9:00 a 14:00 para presencial,
- **Entonces** se muestran los huecos 9:00, 9:50, 10:40, 11:30, 12:20 y 13:10.
- **Dado** que la psicóloga configura la disponibilidad semanal,
- **Cuando** marca los huecos deseados y guarda,
- **Entonces** solo los huecos marcados quedan disponibles y se respeta el límite de días hacia adelante para reservar.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | dev-ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 1-Critical. | dev-ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y huecos semanales están articulados y entendidos por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 5 puntos y su tamaño es adecuado para completarse en un sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación definen claramente los escenarios de prueba para turnos, duraciones y descansos, siendo completamente testeables. | qe |
| 6 | sí | Las dependencias técnicas y de esquemas de datos han sido identificadas y registradas. | dev-ana |
| 7 | sí | Se cuenta con una solución técnica clara basada en Django y MySQL que cubre el cálculo de la rejilla semanal, turnos y descansos. | ta |
| 8 | sí | El equipo comprende cómo verificar los cálculos de huecos semanales mediante pruebas unitarias, de integración y validación en interfaz. | qe |
| 9 | sí | El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review. | dev-bruno |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para desarrollar US-1 en este ciclo. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Verificar compatibilidad de esquemas de disponibilidad existentes en MySQL de la versión anterior.
- **R-2** · action item · abierto · responsable: qe — Asegurar la cobertura de pruebas automatizadas E2E con Selenium para los cálculos complejos de huecos semanales y descansos.
- **R-7** · riesgo · abierto · responsable: qe — Riesgo de calidad en la validación de pruebas automatizadas para los descansos y huecos de disponibilidad.
- **R-8** · riesgo · abierto · responsable: ta — Riesgo técnico: asegurar que la integración entre la rejilla de disponibilidad de US-1 y la validación de solapamientos con descanso en US-3 funcione correctamente en MySQL.

## US-2

**Configurar modo y periodos de vacaciones**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: —

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo, mediante el modo vacaciones y periodos de vacaciones.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la gestión de vacaciones,
- **Cuando** activa el modo vacaciones con un mensaje opcional y guarda,
- **Entonces** se activa el indicador y no se ofrecen huecos para reservar.
- **Dado** que la psicóloga gestiona sus periodos de vacaciones,
- **Cuando** agrega un periodo con fecha de inicio y fecha de fin válidas (inicio no posterior al fin),
- **Entonces** el periodo queda registrado y los días incluidos no ofrecen huecos.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story posee formato estándar de user story detallando rol, acción y beneficio. | dev-ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 2-High. | dev-ana |
| 3 | sí | Los atributos de negocio sobre el modo vacaciones y periodos de pausa están entendidos por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 3 puntos y es adecuada para completarse en un sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación definen claramente el comportamiento del modo vacaciones y los periodos con validación de fechas, siendo testeables. | qe |
| 6 | sí | No se identificaron dependencias externas complejas para esta story. | dev-ana |
| 7 | sí | Solución técnica definida para el manejo del modo vacaciones y rangos de fechas en MySQL y Django. | ta |
| 8 | sí | El equipo comprende cómo verificar los periodos de vacaciones y la desactivación de huecos mediante pruebas unitarias e integración. | qe |
| 9 | sí | El equipo y el PO saben cómo demostrar la activación de vacaciones y la ausencia de huecos en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para llevar adelante US-2. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

Sin riesgos, dependencias ni action items registrados.

## US-3

**Gestionar citas en la agenda**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: —

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga gestiona sus citas,
- **Cuando** visualiza el listado,
- **Entonces** ve las citas paginadas con filtros por rango de fechas, estado y modalidad, o un mensaje amable si no hay citas.
- **Dado** que la psicóloga crea una cita a mano,
- **Cuando** completa nombre, teléfono, modalidad, fecha y hora válida según los huecos disponibles y reglas de solapamiento,
- **Entonces** la cita queda registrada con la hora de fin calculada automáticamente y estado pendiente o confirmado según corresponda.
- **Dado** que la psicóloga edita o elimina una cita,
- When modifica sus datos o confirma su eliminación,
- **Entonces** la cita se actualiza o pasa a estado cancelada liberando su horario.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | dev-ana |
| 2 | sí | La prioridad está claramente definida por el PO en 2-High. | dev-ana |
| 3 | sí | Los atributos de negocio sobre gestión de citas y reglas de solapamiento están claros y entendidos. | dev-ana |
| 4 | sí | La story está estimada en 8 puntos y su tamaño es adecuado para completarse en el sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación para el listado, creación, edición y eliminación de citas son claros y testeables. | qe |
| 6 | sí | Las dependencias de base de datos y validaciones de agenda han sido identificadas. | dev-ana |
| 7 | sí | Solución técnica definida para la gestión de citas, listados, filtros y validación de solapamientos con descansos. | ta |
| 8 | sí | El equipo comprende los escenarios de prueba para solapamientos, validaciones de fecha y operaciones CRUD de citas. | qe |
| 9 | sí | El equipo y el PO entienden cómo demostrar el listado de citas, filtros y operaciones CRUD en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para abordar US-3. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · riesgo · abierto · responsable: ta — Validar el rendimiento de la regla de solapamiento con descansos en consultas masivas de citas en MySQL.
- **R-4** · action item · abierto · responsable: qe — Validar escenarios de prueba con solapamientos complejos y paginación masiva de citas.
- **R-5** · riesgo · abierto · responsable: dev-ana — Riesgo de solapamiento y cálculo de huecos con descansos en US-1 y US-3
- **R-6** · riesgo · abierto · responsable: dev-bruno — Riesgo técnico en US-3: validar correctamente las reglas de solapamiento incluyendo el descanso activo de la modalidad.

---

Reconstruido desde las actas de la cadena (66 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
