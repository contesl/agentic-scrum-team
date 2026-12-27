> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-07_13-39-09_cadena

## Datos

- **Cadena**: 2026-12-07_13-39-09_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-07 a 2026-12-20, capacity 24, comprometido 16
- **Goal**: Implementar la configuración de disponibilidad semanal, la gestión integral de citas con reglas de solapamiento y descanso, y la parada de agenda por vacaciones para el panel de la psicóloga.
- **Retrospectiva**: sin retrospectiva

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Gestionar vacaciones y paradas de agenda | Committed | 3 | 3 | S-1 |
| [US-3](#us-3) | Gestionar citas de la agenda | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga está en la sección de configuración de disponibilidad
- Когда define la duración de la sesión (online y presencial entre 15 y 240 min), el descanso (activo/inactivo de 0 a 120 min), los turnos de mañana y tarde, y los días de reserva hacia adelante
- **Entonces** se genera y muestra la rejilla semanal de lunes a domingo con los huecos correctos según las reglas de duración y descanso, y puede guardarlos marcados o desmarcados

**Caso límite / Error:**

- Si se ingresa una duración menor a 15 o mayor a 240 minutos, o un descanso menor a 0 o mayor a 120 minutos, el sistema muestra un mensaje de error y rechaza el valor.
- Si el cierre de un turno es anterior o igual a su apertura, o la apertura de la tarde es anterior o igual al cierre de la mañana, el sistema rechaza la configuración con un mensaje claro.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story cumple perfectamente con el formato estándar de user story (Como / quiero / para). | dev-ana |
| 2 | sí | Tiene la prioridad 1-Critical claramente definida en el backlog. | dev-ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y huecos están perfectamente articulados y entendidos por el equipo. | dev-ana |
| 4 | sí | Está estimada en 5 story points y entra holgadamente en el sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación son claros, detallados y testeables, incluyendo los casos límite de rangos y solapamientos. | qe |
| 6 | sí | Las dependencias técnicas y de equipo han sido identificadas y analizadas con el TA. | dev-ana |
| 7 | sí | Existe la solución técnica de alto nivel documentada en los fundamentos técnicos sobre la arquitectura Django, MySQL y validaciones de turnos. | ta |
| 8 | sí | El equipo entiende cómo testear la generación de huecos y validaciones mediante pruebas unitarias con pytest y E2E con Selenium. | qe |
| 9 | sí | El equipo entiende cómo demostrar el funcionamiento de la rejilla semanal y las validaciones en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-1. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Riesgo técnico: impacto en rendimiento al recalcular masivamente los huecos semanales con citas existentes al cambiar duración o descanso.
- **R-2** · action item · abierto · responsable: qe — Asegurar cobertura de pruebas automáticas (pytest y E2E con Selenium) para las validaciones de huecos y turnos de US-1
- **R-7** · riesgo · abierto · responsable: ta — Impacto en rendimiento por recálculo masivo de huecos semanales al cambiar parámetros de duración o descanso
- **R-9** · riesgo · abierto · responsable: qe — Riesgo de calidad en pruebas E2E con Selenium debido a la sincronización de tiempos en el panel de la psicóloga y el solapamiento con descanso.

## US-2

**Gestionar vacaciones y paradas de agenda**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 3 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y la gestión de periodos de vacaciones.

### Criterios de aceptación

- **Dado** que la psicóloga accede al panel de vacaciones
- **Cuando** activa el modo vacaciones con un mensaje opcional (máximo 500 caracteres) o gestiona periodos de vacaciones (inicio y fin)
- **Entonces** el sistema detiene la oferta de huecos de reserva y permite listar y borrar periodos

**Casos límite / Error:**

- Si la fecha de fin de un periodo de vacaciones es anterior a la fecha de inicio, el sistema muestra un mensaje de error y rechaza el registro.
- Si se intenta registrar un periodo de vacaciones que se solapa con otro periodo existente, el sistema muestra un mensaje de error.
- Si el mensaje de modo vacaciones supera los 500 caracteres, el sistema exige recortarlo antes de guardar.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story (Como / quiero / para) definido correctamente. | dev-ana |
| 2 | sí | Tiene prioridad 3-Medium clara en el backlog de la feature. | dev-ana |
| 3 | sí | Los atributos de negocio sobre gestión de vacaciones y modo parada están claros y entendidos por el equipo. | dev-ana |
| 4 | sí | Está estimada en 3 story points y cabe holgadamente en el sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación son claros e incluyen casos límite de validación de fechas, solapamientos y longitud de caracteres. | qe |
| 6 | sí | Las dependencias técnicas con US-1 se encuentran identificadas y registradas adecuadamente. | dev-ana |
| 7 | sí | Existe la solución técnica de alto nivel documentada para la gestión de vacaciones, paradas y bloqueo de huecos asociados en la base de datos. | ta |
| 8 | sí | El equipo entiende cómo testear el bloqueo de agenda por vacaciones y las validaciones de error mediante pytest y Selenium. | qe |
| 9 | sí | El equipo entiende cómo demostrar el funcionamiento del modo vacaciones y paradas en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-2. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-5** · dependencia · abierto · responsable: ta — Dependencia técnica: US-2 depende de la estructura de disponibilidad semanal para asegurar que los periodos de vacaciones bloqueen correctamente los huecos de reserva.
- **R-6** · action item · abierto · responsable: qe — Diseñar casos de prueba automatizados para verificar que el bloqueo de huecos por vacaciones se aplique correctamente en el motor de reservas

## US-3

**Gestionar citas de la agenda**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga está en el panel de citas y existen huecos configurados
- **Cuando** gestiona el listado, creación a mano, edición o eliminación de citas
- **Entonces** las operaciones se realizan y reflejan correctamente en la agenda

**Casos límite / Error:**

- Si se intenta crear una cita en un horario que no es un hueco disponible, en un periodo de vacaciones, o que se solape con otra cita existente (incluyendo el descanso activo), el sistema rechaza la creación con un mensaje claro.
- Si se intenta editar el horario de una cita a un intervalo ocupado o no disponible, el sistema rechaza el cambio y mantiene el anterior.
- Los datos personales (nombre y teléfono) solo son accesibles desde el panel privado autenticado (/panel-psicologa).

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story (Como / quiero / para) bien definido. | dev-ana |
| 2 | sí | Tiene prioridad 2-High clara en el backlog de la feature. | dev-ana |
| 3 | sí | Los atributos de negocio sobre gestión de citas y protección de datos personales están perfectamente articulados y entendidos. | dev-ana |
| 4 | sí | Está estimada en 8 story points y cabe adecuadamente en el sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación son claros, testeables e incluyen los casos límite de solapamiento, huecos inválidos y protección de datos personales. | qe |
| 6 | sí | Las dependencias con US-1 han sido identificadas y registradas correctamente. | dev-ana |
| 7 | sí | Existe la solución técnica de alto nivel validada para la gestión de citas, control de solapamientos con descanso y protección de datos en el panel privado. | ta |
| 8 | sí | El equipo entiende cómo testear la gestión de citas, solapamientos y la seguridad de datos mediante pruebas unitarias y E2E con Selenium. | qe |
| 9 | sí | El equipo entiende cómo demostrar la gestión de citas, solapamientos y privacidad en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado y disponible para desarrollar US-3. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · dependencia · abierto · responsable: ta — Dependencia técnica: US-3 depende de la disponibilidad semanal configurada en US-1 para validar los huecos disponibles al crear o editar citas.
- **R-4** · action item · abierto · responsable: qe — Diseñar casos de prueba específicos para validar el control de acceso estricto a datos personales (nombre y teléfono) en el panel privado de citas
- **R-8** · riesgo · abierto · responsable: ta — Riesgo de solapamiento en citas existentes si se modifican los descansos o la duración de la sesión sin validación estricta en la capa de servicio.
- **R-10** · riesgo · abierto · responsable: ta — Riesgo técnico: la validación de solapamientos con descanso en US-3 y la parada de agenda en US-2 deben integrarse sin inconsistencias con los huecos calculados en US-1

---

Reconstruido desde las actas de la cadena (70 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
