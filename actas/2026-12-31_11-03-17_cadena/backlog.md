> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-31_11-03-17_cadena

## Datos

- **Cadena**: 2026-12-31_11-03-17_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-31 a 2027-01-13, capacity 24, comprometido 18
- **Goal**: Implementar la configuración de disponibilidad semanal, la gestión de citas de la agenda con control de solapamientos y el modo vacaciones para el panel de la psicóloga.
- **Retrospectiva**: 1 propuesta: 1 descartada · [decisiones.json](decisiones.json)

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Gestionar el modo vacaciones y periodos de vacaciones | Committed | 5 | 3 | S-1 |
| [US-3](#us-3) | Gestionar las citas de la agenda | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la configuración de disponibilidad,
- **Cuando** establece la duración de la sesión en 50 minutos y 10 minutos de descanso activo para online y 50 minutos sin descanso para presencial, define el turno de mañana de 9:00 a 14:00 y de tarde de 16:00 a 20:00, y configura 60 días hacia adelante,
- **Entonces** se muestra la rejilla semanal con los huecos correctos para online (9:00, 10:00, 11:00, 12:00, 13:00) y presencial (9:00, 9:50, 10:40, 11:30, 12:20, 13:10), permitiendo marcar y guardar los huecos disponibles.
- **Dado** que la psicóloga intenta configurar una duración de sesión fuera del rango permitido (por ejemplo, 10 minutos),
- Quando intenta guardar la configuración,
- **Entonces** el sistema muestra un mensaje de error indicando que la duración debe estar entre 15 y 240 minutos.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story US-1 está redactada correctamente con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La story US-1 tiene prioridad 1 (Critical) definida y alineada en el backlog. | dev-ana |
| 3 | sí | El valor de negocio de US-1 está explicado y entendido para asegurar que solo se agenden citas en horarios de atención válidos. | dev-ana |
| 4 | sí | La story US-1 tiene 5 story points asignados y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-1 son claros, testeables e incluyen escenarios de éxito y validación de rangos límite. | qe |
| 6 | sí | Las dependencias y riesgos externos e internos de US-1 están identificados y registrados en el tablero (riesgos R-1 y R-2). | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido mediante servicios dedicados en Django para el cálculo de rejillas, descansos y persistencia con MySQL. | ta |
| 8 | sí | El equipo de calidad y desarrollo tiene claros los casos de prueba para validar rejillas, duraciones y descansos con pytest y Selenium. | qe |
| 9 | sí | El equipo y el PO saben exactamente cómo mostrar US-1 en la Review demostrando la configuración de disponibilidad y rejillas. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-1 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Verificar compatibilidad del esquema de base de datos MySQL existente para la persistencia de la configuración de disponibilidad y descansos.
- **R-2** · riesgo · abierto · responsable: ta — Validar compatibilidad del modelo de disponibilidad con la estructura de la base de datos MySQL existente.
- **R-3** · riesgo · abierto · responsable: qe — Riesgo de calidad: validar que los cambios en la configuración de duración y descanso actualicen correctamente las rejillas sin dejar huecos inconsistentes o solapados.
- **R-10** · riesgo · abierto · responsable: po — Riesgo de negocio: posible confusión de la psicóloga si una cita ya agendada queda fuera de la nueva disponibilidad semanal configurada en US-1.
- **R-11** · riesgo · abierto · responsable: ta — Posibles incompatibilidades con la estructura de datos MySQL heredada para la gestión de descansos y rejillas
- **R-14** · riesgo · abierto · responsable: ta — Riesgo técnico: Incompatibilidades en el esquema de la base de datos MySQL existente al calcular rejillas de disponibilidad y solapamientos con descansos.

## US-2

**Gestionar el modo vacaciones y periodos de vacaciones**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 3 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede al panel de vacaciones,
- **Cuando** activa el modo vacaciones y añade un mensaje opcional de hasta 500 caracteres,
- **Entonces** el sistema guarda el estado y deja de ofrecer huecos para reservar.
- **Dado** que la psicóloga desea agregar un periodo de vacaciones con fecha de inicio posterior a la fecha de fin,
- **Cuando** intenta guardar el periodo,
- **Entonces** el sistema muestra un mensaje de error indicando que el inicio no puede ser posterior al fin.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story US-2 está redactada correctamente como user story especificando rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La story US-2 tiene asignada la prioridad 3 (Medium) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio de US-2 está claro y entendido para pausar la agenda y evitar reservas durante ausencias. | dev-ana |
| 4 | sí | La story US-2 cuenta con 5 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-2 especifican claramente el comportamiento del modo vacaciones y la validación de rangos de fechas, permitiendo pruebas deterministas. | qe |
| 6 | sí | Las dependencias técnicas de US-2 con US-1 y US-3 están debidamente identificadas y registradas en el tablero mediante los registros R-7 y R-8. | dev-bruno |
| 7 | sí | Se ha definido el enfoque técnico para integrar los periodos de vacaciones con el motor de disponibilidad de US-1 y las validaciones transaccionales. | ta |
| 8 | sí | El equipo tiene definida la estrategia de pruebas de integración y validación de estados vacacionales con pytest. | qe |
| 9 | sí | El equipo sabe cómo demostrar US-2 en la Review mostrando la activación del modo vacaciones y el bloqueo de huecos. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-2 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-7** · dependencia · abierto · responsable: ta — Dependencia técnica de US-1 y US-3: la gestión de vacaciones requiere que el modelo de disponibilidad y el sistema de citas estén operativos para bloquear huecos y notificar adecuadamente.
- **R-8** · dependencia · abierto · responsable: ta — Dependencia técnica con US-1 y US-3: la gestión de vacaciones necesita integrarse con el cálculo de disponibilidad y el bloqueo de citas.
- **R-9** · riesgo · abierto · responsable: qe — Riesgo de calidad: posibles solapamientos imprevistos entre los periodos de vacaciones y citas ya agendadas si no se limpian o notifican correctamente.

## US-3

**Gestionar las citas de la agenda**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga accede al listado de citas,
- **Cuando** filtra por rango de fechas, estado o modalidad,
- **Entonces** se muestran las citas correspondientes en un listado paginado o un mensaje amable si no hay resultados.
- **Dado** que la psicóloga crea una cita a mano completando nombre y teléfono obligatorios y seleccionando un hueco disponible,
- **Cuando** guarda la cita,
- **Entonces** queda registrada como confirmada en el panel y ocupa la agenda respetando el descanso.
- **Dado** que la psicóloga intenta crear una cita en un horario que se solapa con otra cita existente (incluyendo el descanso),
- **Cuando** intenta guardarla,
- **Entonces** el sistema rechaza la operación y muestra un mensaje de error.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story US-3 está correctamente redactada como user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La story US-3 tiene prioridad 2 (High) definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio de US-3 está explicado y entendido para centralizar la gestión de citas de la psicóloga. | dev-ana |
| 4 | sí | La story US-3 cuenta con 8 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-3 cubren filtros, creación manual y validación de solapamientos con descansos de forma clara y testeable. | qe |
| 6 | sí | Las dependencias técnicas y funcionales de US-3 con US-1 están debidamente identificadas y registradas en el tablero mediante los registros R-4, R-5 y R-6. | dev-bruno |
| 7 | sí | Se cuenta con un enfoque técnico claro basado en validación de solapamientos con descansos mediante el ORM de Django y servicios dedicados para la gestión de citas. | ta |
| 8 | sí | El equipo cuenta con estrategia de pruebas para el CRUD de citas y validación de solapamientos con pytest y Selenium. | qe |
| 9 | sí | El equipo y el PO saben cómo demostrar US-3 en la Review mediante el listado filtrado y la creación de citas respetando descansos. | dev-ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-3 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-4** · dependencia · abierto · responsable: ta — Dependencia técnica de US-1: la gestión de citas en US-3 requiere que el modelo de disponibilidad y cálculo de huecos esté implementado.
- **R-5** · dependencia · abierto · responsable: ta — Dependencia técnica: requiere que US-1 (configuración de disponibilidad y rejillas) esté implementada y disponible para validar los huecos y descansos al gestionar citas.
- **R-6** · dependencia · abierto · responsable: qe — Dependencia funcional con US-1: la gestión y validación de citas requiere que la configuración de disponibilidad y descansos esté implementada y disponible.
- **R-12** · riesgo · abierto · responsable: ta — Posible solapamiento en la validación de turnos entre la configuración semanal y la creación manual de citas si cambian las reglas de descanso.
- **R-13** · riesgo · abierto · responsable: qe — Riesgo de calidad: verificar cobertura de pruebas E2E con Selenium para los escenarios de solapamiento de citas con descansos activos en US-3.

---

Reconstruido desde las actas de la cadena (70 cambios aceptados, 1 rechazado). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
