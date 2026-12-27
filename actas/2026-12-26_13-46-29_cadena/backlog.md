> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-26_13-46-29_cadena

## Datos

- **Cadena**: 2026-12-26_13-46-29_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-26 a 2027-01-08, capacity 24, comprometido 16
- **Goal**: Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga.
- **Retrospectiva**: no quedó ninguna propuesta

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Vacaciones y parada de agenda | Committed | 3 | 3 | S-1 |
| [US-3](#us-3) | Gestionar las citas | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la configuración de disponibilidad en el panel,
- **Cuando** define la duración de sesión (entre 15 y 240 min), el descanso (entre 0 y 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (entre 7 y 365),
- **Entonces** se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos.
- **Dado** que la rejilla semanal está generada,
- **Cuando** la psicóloga marca o desmarca los huecos y guarda,
- **Entonces** solo los huecos marcados quedan disponibles para reservas.
- **Dado** que la psicóloga cambia la duración o el descanso de una modalidad,
- **Cuando** guarda los cambios,
- **Entonces** se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad.
- **Dado** que la psicóloga ingresa valores límite (ej. duración exacta de 15 o 240 minutos, descanso exacto de 0 o 120 minutos, o días de reserva de 7 o 365),
- **Cuando** guarda,
- **Entonces** el sistema acepta y procesa correctamente la configuración.
- **Dado** que la psicóloga ingresa valores fuera de rango (ej. duración de 14 o 241 minutos, descanso mayor a 120 minutos, días de reserva menores a 7 o mayores a 365, o turnos cruzados donde la tarde abre antes de cerrar la mañana),
- **Cuando** intenta guardar,
- **Entonces** el sistema muestra un mensaje de error claro y rechaza la configuración.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | dev-ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende perfectamente. | dev-ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación están completos, son claros y cubren casos límite y de error. | qe |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en la story. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado en los fundamentos técnicos para la configuración de la disponibilidad. | ta |
| 8 | sí | El equipo tiene claros los escenarios de prueba unitaria, de integración y E2E necesarios para validar la configuración de disponibilidad. | qe |
| 9 | sí | El equipo sabe cómo mostrar la configuración de disponibilidad y rejilla en la Review. | dev-ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-1 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Asegurar que el esquema de base de datos MySQL existente soporte los nuevos campos de configuración por modalidad sin alterar datos previos.
- **R-2** · riesgo · abierto · responsable: qe — Validar mediante pruebas de integración que los datos de configuración se persistan correctamente en MySQL respetando el esquema anterior.
- **R-8** · dependencia · abierto · responsable: ta — Dependencia de la base de datos MySQL con el esquema heredado para guardar y leer la configuración de disponibilidad y citas
- **R-11** · dependencia · abierto · responsable: ta — Dependencia técnica entre el cálculo de huecos de US-1 y la validación de solapamientos de US-3

## US-2

**Vacaciones y parada de agenda**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 3 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y periodos de vacaciones.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la sección de vacaciones,
- **Cuando** activa el modo vacaciones con un mensaje opcional (desde vacío hasta exactamente 500 caracteres),
- **Entonces** se detiene la oferta de huecos para reservas de pacientes.
- **Dado** que la psicóloga gestiona los periodos de vacaciones,
- **Cuando** agrega un periodo con fecha de inicio y fin válidas (incluyendo periodos de un solo día donde inicio es igual a fin, y sin que el inicio sea posterior al fin) o borra uno existente,
- **Entonces** los días dentro de dicho periodo no ofrecen huecos para reserva.
- **Dado** que la psicóloga intenta ingresar un periodo de vacaciones con fecha de inicio posterior al fin o un mensaje de modo vacaciones mayor a 500 caracteres (ej. 501 caracteres),
- **Cuando** intenta guardar,
- **Entonces** el sistema muestra un mensaje de error claro y rechaza la operación.
- **Dado** que existen periodos de vacaciones o el modo vacaciones está activo,
- **Cuando** un paciente intenta agendar o el sistema valida huecos,
- **Entonces** los días afectados quedan bloqueados sin ofrecer disponibilidad.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | dev-ana |
| 2 | sí | Tiene prioridad 3 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | dev-ana |
| 4 | sí | La story US-2 está estimada con 3 story points y cabe en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren casos límite, validaciones de caracteres y bloqueo de huecos por vacaciones. | qe |
| 6 | sí | Las dependencias y riesgos de US-2 con US-1 y US-3 están correctamente identificados y registrados. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado para la gestión de vacaciones y parada de agenda, incluyendo índices en MySQL y validación de rangos. | ta |
| 8 | sí | El equipo tiene definidos los escenarios de prueba unitaria y de integración para validar el bloqueo de agenda por vacaciones y mensajes de error. | qe |
| 9 | sí | El equipo sabe cómo mostrar el modo vacaciones y la parada de agenda en la Review. | dev-ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-2 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-6** · dependencia · abierto · responsable: ta — Dependencia técnica con US-1 y US-3: el bloqueo de agenda por vacaciones requiere que los cálculos de huecos y validación de citas consideren los periodos de parada configurados.
- **R-7** · riesgo · abierto · responsable: qe — Verificar mediante pruebas de integración que la activación del modo vacaciones y los periodos bloqueen correctamente la generación de huecos para reservas.
- **R-10** · riesgo · abierto · responsable: qe — Riesgo de calidad en US-2: asegurar pruebas E2E con Selenium para la validación de solapamientos entre periodos de vacaciones y la oferta de huecos.

## US-3

**Gestionar las citas**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga ingresa al listado de citas,
- **Cuando** filtra por rango de fechas, estado o modalidad,
- **Entonces** visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados.
- **Dado** que la psicóloga crea una cita a mano,
- **Cuando** completa nombre y teléfono obligatorios, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento,
- **Entonces** la cita queda registrada como "confirmada", con la hora de fin calculada y los datos ingresados.
- **Dado** que existe una cita existente con descanso activo,
- **Cuando** se intenta agendar otra cita dentro del intervalo de descanso o solapada,
- **Entonces** el sistema rechaza la cita y muestra un error, permitiendo agendar justo al finalizar el descanso.
- **Dado** que la psicóloga intenta crear una cita fuera de los huecos disponibles o faltando datos obligatorios (nombre o teléfono),
- **Cuando** intenta guardar,
- **Entonces** el sistema muestra un mensaje de error claro y rechaza la cita.
- **Dado** que la psicóloga edita una cita modificando datos que no son el horario (como notas o estado),
- **Cuando** guarda,
- **Entonces** se actualiza sin revalidar el horario; pero si modifica el día, hora o modalidad, el sistema aplica las mismas reglas de validación de huecos y solapamiento.
- **Dado** que la psicóloga elimina una cita,
- **Cuando** confirma la acción en la ventana de confirmación,
- **Entonces** la cita pasa a "cancelada", deja de aparecer en el listado y su horario queda libre.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | dev-ana |
| 2 | sí | Tiene prioridad 2 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | dev-ana |
| 4 | sí | La story US-3 está estimada con 8 story points y cabe en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, verificables y cubren casos límite, solapamientos, validaciones y borrado. | qe |
| 6 | sí | Las dependencias y riesgos técnicos de US-3 están correctamente identificados y registrados. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado para la gestión de citas, validación de solapamientos con descansos y persistencia en MySQL. | ta |
| 8 | sí | El equipo tiene definidos los escenarios de prueba unitaria, integración y E2E para validar gestión de citas, solapes y descansos. | qe |
| 9 | sí | El equipo sabe cómo mostrar la gestión de citas y su agenda en la Review. | dev-ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-3 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · dependencia · abierto · responsable: ta — Dependencia técnica con US-1: la gestión de citas requiere que la configuración de disponibilidad semanal y descansos esté implementada y accesible en la base de datos.
- **R-4** · riesgo · abierto · responsable: dev-bruno — Verificar que el motor de solapamientos con descansos activos funcione correctamente con las citas migradas de la versión anterior que no guardan el descanso explícitamente.
- **R-5** · riesgo · abierto · responsable: qe — Validar con pruebas E2E que el flujo de agendamiento y rechazo por solape con descanso funcione correctamente en la interfaz.
- **R-9** · riesgo · abierto · responsable: ta — Validar que la regla de solapamiento considere correctamente el tiempo de descanso activo definido en US-1 al crear y editar citas en US-3

---

Reconstruido desde las actas de la cadena (73 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
