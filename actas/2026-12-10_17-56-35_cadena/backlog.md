> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-10_17-56-35_cadena

## Datos

- **Cadena**: 2026-12-10_17-56-35_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-10 a 2026-12-23, capacity 24, comprometido 16
- **Goal**: Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado
- **Retrospectiva**: sin retrospectiva

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Vacaciones | Committed | 3 | 2 | S-1 |
| [US-3](#us-3) | Gestionar las citas | Committed | 8 | 1 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la configuración de disponibilidad en el panel,
- **Cuando** define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo, 0 a 120 min), los horarios de mañana y tarde y el horizonte de días (7 a 365),
- **Entonces** se valida que los valores estén en rango y, si son válidos, se genera y muestra la rejilla semanal con los huecos correspondientes.
- **Dado** que la psicóloga visualiza la rejilla semanal,
- **Cuando** hace clic para marcar o desmarcar huecos y guarda,
- **Entonces** solo los huecos marcados quedan disponibles y se advierte si debe revisar cambios por modificar duración o descanso.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está escrita con el formato correcto de user story (rol, acción y valor de negocio). | dev-ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo para asegurar que solo se agenden citas en horarios reales. | dev-ana |
| 4 | sí | La story está estimada en 5 story points y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren validaciones de rango y rejilla semanal. | qe |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados adecuadamente. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con arquitectura monolítica Django sobre Python y MySQL, validaciones estrictas en backend y cobertura de pruebas pytest/Selenium. | ta |
| 8 | sí | El equipo definió la estrategia de pruebas unitarias con pytest y E2E con Selenium para validar los huecos y configuraciones. | qe |
| 9 | sí | El equipo sabe cómo mostrar el panel de configuración y la rejilla semanal interactiva en la Review. | dev-ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-1 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Riesgo técnico: posibles inconsistencias en el cálculo de huecos si los datos de configuración previos en MySQL tienen formatos de hora legacy.
- **R-2** · riesgo · abierto · responsable: qe — Riesgo de calidad: Se requiere asegurar datos de prueba específicos para cubrir todos los casos borde de solapamiento y descanso en la rejilla semanal.

## US-2

**Vacaciones**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede al panel de vacaciones,
- **Cuando** activa el interruptor de modo vacaciones e ingresa opcionalmente un mensaje de hasta 500 caracteres (o intenta ingresar más de 500 caracteres recibiendo un error),
- **Entonces** se detiene la oferta de huecos para reservas mientras esté activo.
- **Dado** que la psicóloga gestiona periodos de vacaciones,
- **Cuando** agrega un periodo con fecha de inicio y fin válidas (inicio no posterior al fin, sin solapamientos inválidos y validando conflicto con citas existentes) o borra uno existente,
- **Entonces** los días dentro de ese periodo dejan de ofrecer huecos y se muestran junto al modo vacaciones.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está escrita con el rol, acción y valor de negocio adecuados para las vacaciones. | dev-ana |
| 2 | sí | La prioridad está definida en el backlog como 2. | dev-ana |
| 3 | sí | El valor de negocio está explicado y entendido (pausar la agenda y evitar reservas en ausencias). | dev-ana |
| 4 | sí | La story US-2 cuenta con 3 story points asignados y encaja adecuadamente en un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren validación de caracteres, periodos e inhibición de huecos. | qe |
| 6 | sí | Las dependencias técnicas con citas y disponibilidad están identificadas y registradas en R-6. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-2 basado en la gestión de periodos vacacionales y la invalidación eficiente de huecos con consultas optimizadas en MySQL. | ta |
| 8 | sí | El equipo tiene definida la estrategia de pruebas automatizadas y validación de flujos de vacaciones. | qe |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el interruptor de vacaciones y los periodos bloqueando huecos). | dev-ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-2 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-6** · dependencia · abierto · responsable: ta — Dependencia técnica: US-2 depende de la estructura de base de datos de citas y de la disponibilidad semanal para validar conflictos y solapamientos de vacaciones.
- **R-7** · riesgo · abierto · responsable: ta — Riesgo técnico: validación de conflictos entre periodos vacacionales y citas confirmadas preexistentes en MySQL.
- **R-8** · riesgo · abierto · responsable: qe — Riesgo de calidad: Se requiere verificar con pruebas automatizadas que la desactivación del modo vacaciones restablezca inmediatamente la oferta correcta de huecos.
- **R-11** · riesgo · abierto · responsable: qe — Riesgo de calidad: la activación del modo vacaciones en US-2 debe reflejarse inmediatamente en la invalidación de huecos para evitar reservas concurrentes.

## US-3

**Gestionar las citas**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga ingresa al listado de citas,
- **Cuando** filtra por rango de fechas válido, estado o modalidad (o maneja rangos inválidos mostrando el error correspondiente),
- **Entonces** visualiza la tabla paginada con el detalle de cada cita o un mensaje amable ("empty state") si no hay resultados.
- **Dado** que la psicóloga crea o edita una cita a mano,
- **Cuando** completa nombre, teléfono, modalidad, fecha y hora (elegida estrictamente entre los huecos disponibles y sin solaparse con otra cita ni con el descanso activo),
- **Entonces** la cita queda registrada como "confirmada" y aplica correctamente la duración y el descanso.
- **Dado** que la psicóloga gestiona el estado o elimina una cita,
- **Cuando** cambia su estado (pendiente, confirmada, cancelada, realizada, no asistió) o confirma su cancelación,
- **Entonces** la cita se actualiza y su franja horaria (incluyendo descanso) queda liberada si se cancela o elimina.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está correctamente escrita con rol (psicóloga), acción (ver, crear, editar y eliminar citas) y valor de negocio (llevar la agenda en un solo lugar). | dev-ana |
| 2 | sí | La prioridad está definida en el backlog como 1 (Critical). | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende (centralizar la gestión de citas y evitar solapamientos). | dev-ana |
| 4 | sí | La story US-3 está estimada en 8 story points y es adecuada para ser abordada en un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, cubren filtrado, creación sin solapamiento y gestión de estados con liberación de huecos. | qe |
| 6 | sí | Las dependencias técnicas con US-1 y los riesgos de concurrencia están identificados y registrados. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-3 basado en la validación estricta de solapamientos con descanso activo y consultas transaccionales en MySQL. | ta |
| 8 | sí | El equipo tiene clara la estrategia de pruebas con pytest y Selenium para validar el flujo completo de gestión de citas y concurrencia. | qe |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el listado con filtros, alta/edición sin solapamientos y liberación de horarios). | dev-ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-3 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · dependencia · abierto · responsable: ta — Dependencia técnica: US-3 requiere que US-1 (Configurar la disponibilidad semanal) esté implementada para validar correctamente los huecos y turnos disponibles al agendar o gestionar citas.
- **R-4** · riesgo · abierto · responsable: ta — Riesgo técnico: posibles condiciones de carrera en la validación de solapamientos concurrentes al crear o editar citas en MySQL.
- **R-5** · riesgo · abierto · responsable: qe — Riesgo de calidad: Se requiere planificar escenarios de prueba de integración y E2E para validar la liberación correcta de huecos y descansos al cancelar citas.
- **R-9** · riesgo · abierto · responsable: po — Riesgo de negocio: posible impacto si las citas existentes migradas de la versión anterior contienen solapes previos que la nueva regla de descanso deba rechazar de forma estricta.
- **R-10** · riesgo · abierto · responsable: ta — Riesgo técnico: Posibles condiciones de carrera en MySQL al validar simultáneamente solapes y descansos activos en consultas masivas de citas migradas.
- **R-12** · riesgo · abierto · responsable: ta — Validación estricta de la regla de solapamiento en MySQL con descanso activo para evitar condiciones de carrera en citas migradas.

---

Reconstruido desde las actas de la cadena (71 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
