> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-27_11-28-53_cadena

## Datos

- **Cadena**: 2026-12-27_11-28-53_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-27 a 2027-01-09, capacity 24, comprometido 16
- **Goal**: Implementar la configuración de disponibilidad semanal, la gestión completa de citas con validación de solapamiento y descanso, y el modo vacaciones para el panel de la psicóloga.
- **Retrospectiva**: 1 propuesta: 1 descartada · [decisiones.json](decisiones.json)

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Vacaciones | Committed | 3 | 3 | S-1 |
| [US-3](#us-3) | Gestionar las citas | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga está en el panel de configuración,
- **Cuando** define la duración de la sesión (15 a 240 min), el descanso (0 a 120 min, activable), los turnos de mañana y tarde, y la cantidad de días hacia adelante (7 a 365),
- **Entonces** se genera y muestra la rejilla semanal con los huecos correspondientes y se guardan al hacer clic en guardar.

**Criterios de validación y límites:**

- Duración fuera de rango (menor a 15 o mayor a 240 min) muestra mensaje de error.
- Turnos con cierre anterior a apertura o apertura de tarde anterior al cierre de mañana muestran error.
- Si se modifica la duración o el descanso, se muestra un aviso para revisar y remarcar los huecos de esa modalidad.
- Los huecos que superen el cierre del turno se descartan correctamente.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La user story está correctamente redactada con el rol de psicóloga, la acción de configurar y el valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida en 1 (Critical) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está claramente explicado y entendido por el equipo. | dev-ana |
| 4 | sí | La story tiene asignados 5 story points y es adecuada para completarse en un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables e incluyen casos límite y de error validados por el equipo. | qe |
| 6 | sí | Las dependencias y riesgos técnicos ya fueron identificados y registrados correctamente. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con principios, decisiones y estructura de datos compatible con la versión anterior. | ta |
| 8 | sí | El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración (pytest) y E2E (Selenium). | qe |
| 9 | sí | El equipo sabe perfectamente cómo mostrarla en funcionamiento durante la Review. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-1 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Asegurar compatibilidad con la estructura de la base de datos MySQL existente de la versión anterior para la configuración de disponibilidad.
- **R-2** · riesgo · abierto · responsable: qe — Riesgo de calidad: validar correctamente el cálculo de huecos y descarte de excedentes con descansos activos y inactivos mediante pytest.
- **R-11** · riesgo · abierto · responsable: po — Riesgo de negocio: Posible confusión inicial de la psicóloga al revisar citas existentes que queden fuera de la nueva disponibilidad tras la configuración semanal.

## US-2

**Vacaciones**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 3 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga está en el panel de vacaciones,
- **Cuando** activa el modo vacaciones con mensaje opcional y agrega periodos de inicio y fin,
- **Entonces** se detiene la oferta de huecos para reservas y se respetan los periodos seleccionados.

**Casos límite y validaciones:**

- Fechas de inicio posteriores a la fecha de fin muestran un mensaje de error.
- Si existen citas confirmadas dentro del rango de fechas de vacaciones, el sistema emite una advertencia para que la psicóloga pueda gestionarlas.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La user story está redactada con el rol, la acción y el valor de negocio correctos. | dev-ana |
| 2 | sí | La prioridad está definida en 3 en el backlog. | dev-ana |
| 3 | sí | El valor de negocio de pausar la agenda y gestionar los descansos está claro para todo el equipo. | dev-ana |
| 4 | sí | La story tiene 3 story points asignados y entra holgadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de vacaciones y las validaciones de fechas y citas superpuestas son claros y testeables. | qe |
| 6 | sí | Las dependencias con la US-1 y la US-3 están debidamente identificadas y registradas en el tablero. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de vacaciones y su impacto en las reservas y citas existentes. | ta |
| 8 | sí | El equipo comprende cómo probar el módulo de vacaciones y su impacto en las citas existentes mediante pruebas unitarias y de integración. | qe |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones funcionando en la Review. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-2 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-7** · dependencia · abierto · responsable: ta — La US-2 depende de la estructura de fechas y citas implementada en US-1 y US-3 para la validación de solapamiento con periodos vacacionales.
- **R-8** · dependencia · abierto · responsable: ta — Dependencia con US-3 (Gestionar las citas): la validación de citas en el periodo de vacaciones requiere acceso al módulo de citas.
- **R-9** · dependencia · abierto · responsable: dev-bruno — Dependencia con US-3 (Gestionar las citas) para verificar citas existentes al registrar el periodo de vacaciones.
- **R-10** · riesgo · abierto · responsable: qe — Riesgo de calidad: falta de cobertura en pruebas de integración para el impacto de las vacaciones sobre citas ya agendadas (US-3).
- **R-14** · riesgo · abierto · responsable: qe — Riesgo de prueba: validar que el modo vacaciones y los periodos bloqueen correctamente los huecos de reserva sin afectar las citas ya confirmadas.

## US-3

**Gestionar las citas**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga accede al listado de citas,
- **Cuando** crea una cita manual con nombre, teléfono, modalidad, fecha y hora válida según huecos y solapamiento, la edita o la elimina,
- **Entonces** la cita se registra, actualiza o cancela correctamente en el sistema.

**Casos límite y validaciones:**

- Intento de crear o editar una cita fuera de los huecos disponibles o en un horario que se solape con otra cita (incluyendo el tiempo de descanso activo de la modalidad) es rechazado con error.
- Campos obligatorios (nombre, teléfono, modalidad) vacíos o inválidos muestran mensaje de error.
- Las citas creadas a mano quedan en estado "confirmada".

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La user story está correctamente escrita con rol, acción y valor. | dev-ana |
| 2 | sí | La prioridad está definida en 2 en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está claro y entendido por todo el equipo. | dev-ana |
| 4 | sí | La story tiene asignados 8 story points y es adecuada para completarse en un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación y casos límite de solapamiento y validación están claros y son verificables. | qe |
| 6 | sí | Las dependencias funcionales y técnicas con la US-1 están debidamente identificadas y registradas. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de citas y validación de solapamientos con descanso activo. | ta |
| 8 | sí | El equipo comprende cómo testear la gestión de citas y las validaciones mediante pytest y Selenium. | qe |
| 9 | sí | El equipo sabe cómo mostrarla funcionando en la Review. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-3 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · dependencia · abierto · responsable: ta — La US-3 depende de la lógica de disponibilidad y cálculo de huecos implementada en la US-1.
- **R-4** · dependencia · abierto · responsable: ta — Dependencia técnica con US-1: la gestión de citas requiere que la disponibilidad semanal y el cálculo de huecos estén implementados.
- **R-5** · dependencia · abierto · responsable: dev-bruno — Dependencia funcional y de datos con US-1 (Configurar la disponibilidad semanal) para el cálculo de huecos y solapamientos.
- **R-6** · riesgo · abierto · responsable: qe — Riesgo de calidad: complejidad en la prueba E2E de flujos concurrentes de gestión de citas y solapamientos con Selenium.
- **R-12** · riesgo · abierto · responsable: ta — Riesgo técnico: asegurar el correcto cálculo de solapes incluyendo el descanso activo en las consultas a base de datos de MySQL con Django
- **R-13** · riesgo · abierto · responsable: ta — Riesgo técnico: la validación de solapamiento de citas debe incluir estrictamente el tiempo de descanso activo configurado para cada modalidad, tal como establece la regla de negocio.
- **R-15** · dependencia · abierto · responsable: ta — Dependencia técnica de US-3 respecto a US-1: la validación de la hora de inicio de las citas requiere que US-1 provea la lógica de cálculo de huecos semanales y la configuración de duración y descanso por modalidad.

---

Reconstruido desde las actas de la cadena (75 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
