> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-08_11-21-34_cadena

## Datos

- **Cadena**: 2026-12-08_11-21-34_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-08 a 2026-12-21, capacity 24, comprometido 18
- **Goal**: Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones.
- **Retrospectiva**: sin retrospectiva

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Vacaciones | Committed | 5 | 3 | S-1 |
| [US-3](#us-3) | Gestionar las citas | Committed | 8 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

**Escenario: Configurar duración y descansos**

- **Dado** que la psicóloga está en el panel de disponibilidad semanal
- **Cuando** ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde
- **Entonces** se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar

**Escenario: Validación de rangos inválidos**

- **Dado** que la psicóloga configura la disponibilidad semanal
- **Cuando** ingresa una duración fuera de rango (menor a 15 o mayor a 240 minutos) o un descanso negativo o superior a 120 minutos
- **Entonces** el sistema muestra un mensaje de error y no permite guardar

**Escenario: Validación de turnos cruzados**

- **Dado** que la psicóloga configura los turnos de atención
- **Cuando** el cierre de la mañana es posterior al inicio de la tarde o la apertura de la tarde es anterior al cierre de la mañana
- **Entonces** el sistema rechaza la configuración con un error claro

**Escenario: Guardar sin huecos seleccionados**

- **Dado** que la rejilla semanal muestra los huecos calculados
- Quando la psicóloga intenta guardar sin haber marcado ningún hueco disponible
- **Entonces** el sistema advierte que no hay huecos activos y solicita marcar al menos uno o confirma la desactivación de la agenda para esa modalidad

**Escenario: Hueco que coincide con el cierre del turno**

- **Dado** que se configuran los turnos de atención
- Quando un hueco calculado finaliza exactamente a la hora de cierre del turno
- **Entonces** el hueco se muestra y se incluye válidamente en la rejilla sin desbordar el horario de cierre

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story con rol, objetivo y valor de negocio bien definidos. | dev-ana |
| 2 | sí | La prioridad está definida claramente como 1-Critical en el backlog de la feature F-1. | dev-ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y gestión de huecos fueron explicados por el PO y entendidos por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación son claros, estructurados en formato Dado/Cuando/Entonces e incluyen validaciones y casos límite testeables. | qe |
| 6 | sí | Se identificaron las dependencias técnicas internas con la base de datos MySQL y encriptación de datos sensibles. | dev-ana |
| 7 | sí | Se cuenta con una solución técnica clara de alto nivel basada en arquitectura modular Django/Python y almacenamiento seguro en MySQL. | ta |
| 8 | sí | El equipo comprende la estrategia de pruebas, abarcando pytest para la lógica y Selenium para la interfaz del panel. | qe |
| 9 | sí | El equipo comprende cómo demostrar la funcionalidad en la Review mostrando la configuración de turnos y la rejilla interactiva. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado de desarrollo, arquitectura, testing y producto para abordar la US-1. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Validar el rendimiento de la consulta y renderizado de la rejilla semanal con la encriptación de datos sensibles habilitada.
- **R-2** · action item · abierto · responsable: dev-ana — Validar que la interfaz web sea responsive y fácil de usar para la psicóloga en dispositivos móviles y de escritorio
- **R-3** · riesgo · abierto · responsable: dev-bruno — Verificar casos de solape de turnos y límites horarios en los cálculos de la rejilla semanal
- **R-4** · action item · abierto · responsable: qe — Asegurar cobertura de pruebas automatizadas con pytest y Selenium para todos los casos límite de cálculo de rejilla y validación de turnos.
- **R-13** · riesgo · abierto · responsable: po — Riesgo de negocio: Posible confusión de la psicóloga si cambia la duración de la sesión y debe reconfigurar los huecos manuales sin previo aviso visual claro.
- **R-14** · riesgo · abierto · responsable: ta — Riesgo de latencia adicional por el cifrado AES-256 en consultas frecuentes de configuración y citas

## US-2

**Vacaciones**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 3 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

**Escenario: Registrar periodo de vacaciones**

- **Dado** que la psicóloga accede a la gestión de vacaciones
- **Cuando** selecciona un rango de fechas válido (desde y hasta) sin solaparse con citas existentes
- **Entonces** el periodo de vacaciones queda registrado y se bloquea la agenda para esos días

**Escenario: Error por fechas de vacaciones invertidas**

- **Dado** que la psicóloga configura un periodo de vacaciones
- **Cuando** ingresa una fecha de inicio posterior a la fecha de fin
- **Entonces** el sistema muestra un error y rechaza el registro

**Escenario: Conflicto con citas existentes**

- **Dado** que la psicóloga intenta registrar vacaciones en un rango donde ya existen citas confirmadas
- Когда intenta guardar el periodo vacacional
- **Entonces** el sistema advierte el conflicto con las citas existentes y solicita reprogramarlas o cancelarlas antes de confirmar las vacaciones

**Escenario: Vacaciones colindantes con citas**

- **Dado** que existen citas previas o posteriores al periodo vacacional
- **Cuando** se configuran las vacaciones cuyo inicio coincide exactamente con el fin de una cita o fin coincide con el inicio de otra
- **Entonces** el sistema permite el registro de vacaciones sin alterar ni solapar las citas colindantes

**Escenario: Eliminación de periodo vacacional y recálculo**

- **Dado** que existe un periodo de vacaciones registrado
- **Cuando** la psicóloga elimina el periodo vacacional
- **Entonces** el sistema recalcula y restablece la disponibilidad de huecos según la configuración semanal sin dejar estados inconsistentes

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story US-2 tiene formato estándar de user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida claramente como 3 en el backlog de la feature F-1. | dev-ana |
| 3 | sí | Los atributos de negocio sobre el paro de agenda y vacaciones fueron explicados por el PO y entendidos por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación de US-2 son claros, testeables y cubren los casos principales, de error y de conflicto con citas. | qe |
| 6 | sí | Se identificó la dependencia técnica de US-2 con US-1 (disponibilidad semanal) para aplicar los bloqueos correctamente. | dev-ana |
| 7 | sí | Se cuenta con una solución técnica de alto nivel para la gestión de vacaciones y su impacto en la disponibilidad. | ta |
| 8 | sí | El equipo comprende cómo testear la gestión de vacaciones, los solapamientos y el recálculo de disponibilidad mediante pruebas automatizadas. | qe |
| 9 | sí | El equipo comprende cómo demostrar la gestión de vacaciones y su impacto en la agenda durante la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado para desarrollar y verificar la historia de vacaciones US-2. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-9** · dependencia · abierto · responsable: ta — Dependencia técnica: US-2 depende de US-1 (disponibilidad semanal) para aplicar correctamente los bloqueos de vacaciones sobre los huecos existentes.
- **R-10** · action item · abierto · responsable: dev-ana — Implementar pruebas unitarias para validar el recálculo de disponibilidad al eliminar periodos de vacaciones en US-2
- **R-11** · riesgo · abierto · responsable: dev-bruno — Verificar que la eliminación de un periodo vacacional no genere estados inconsistentes en la agenda concurrente
- **R-12** · action item · abierto · responsable: qe — Diseñar casos de prueba automatizados para verificar los conflictos de vacaciones con citas confirmadas y el recálculo correcto de huecos.
- **R-16** · riesgo · abierto · responsable: qe — Riesgo de prueba: validar que el recálculo automático de disponibilidad al registrar o eliminar periodos de vacaciones en US-2 no deje huecos inconsistentes o corrompidos en la agenda semanal.

## US-3

**Gestionar las citas**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar my agenda en un solo lugar.

### Criterios de aceptación

**Escenario: Listar y crear citas**

- **Dado** que la psicóloga accede a la gestión de citas
- **Cuando** consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida
- **Entonces** la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado

**Escenario: Protección de datos sensibles**

- **Dado** que se registran datos personales del paciente (nombre, teléfono, email) en las citas
- **Cuando** se almacenan en la base de datos o se generan logs y respuestas de error
- **Entonces** los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error

**Escenario: Error por solapamiento de citas**

- **Dado** que existe una cita confirmada en un horario determinado (incluyendo el descanso configurado)
- Quando la psicóloga intenta crear o editar otra cita que se solapa total o parcialmente con ese intervalo
- **Entonces** el sistema rechaza la operación con un mensaje claro de conflicto de agenda

**Escenario: Validación de datos obligatorios al editar**

- **Dado** que la psicóloga edita una cita existente
- **Cuando** deja vacíos los campos obligatorios (nombre o teléfono) o introduce un formato inválido
- **Entonces** el sistema muestra un error y no guarda los cambios

**Escenario: Cita justo al finalizar el descanso**

- **Dado** que existe una cita previa con su periodo de descanso activo
- **Cuando** se intenta crear una nueva cita cuyo inicio coincide exactamente con el fin del descanso de la anterior
- **Entonces** el sistema permite la creación de la nueva cita sin generar conflictos de solapamiento

**Escenario: Concurrencia en creación de citas**

- **Dado** que múltiples solicitudes intentan agendar una cita en el mismo hueco disponible simultáneamente
- **Cuando** el sistema procesa las peticiones concurrentes
- **Entonces** aplica la restricción de solapamiento garantizando que solo una cita sea creada con éxito y las demás sean rechazadas por conflicto

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story US-3 cumple con el formato estándar de user story (rol, acción y valor de negocio). | dev-ana |
| 2 | sí | La prioridad está definida claramente como 2 en el backlog de la feature F-1. | dev-ana |
| 3 | sí | Los atributos de negocio sobre el flujo de citas y protección de datos fueron explicados por el PO y comprendidos por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 8 story points, tamaño adecuado para completarse en un sprint. | dev-ana |
| 5 | sí | Los criterios de aceptación de US-3 están redactados en formato Dado/Cuando/Entonces, cubriendo CRUD, solapamientos, descansos y protección de datos sensibles. | qe |
| 6 | sí | Se identificó la dependencia técnica con la disponibilidad semanal (US-1) y la infraestructura de base de datos MySQL con cifrado AES-256. | dev-ana |
| 7 | sí | Se cuenta con una solución técnica de alto nivel para la gestión de citas y validación de solapamientos con descansos. | ta |
| 8 | sí | El equipo comprende la estrategia de pruebas, abarcando validaciones de concurrencia, enmascaramiento y pruebas con pytest y Selenium. | qe |
| 9 | sí | El equipo comprende cómo demostrar la gestión de citas, validación de solapamientos y protección de datos en la Review. | dev-ana |
| 10 | sí | El equipo cuenta con el staffing adecuado para desarrollar y probar la gestión de citas de US-3. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-5** · dependencia · abierto · responsable: ta — Dependencia técnica: US-3 depende de la correcta persistencia y cálculo de la disponibilidad semanal definida en US-1 para validar los huecos de las citas.
- **R-6** · action item · abierto · responsable: dev-ana — Desarrollar pruebas de concurrencia y validación del cifrado AES-256 para la gestión de citas
- **R-7** · riesgo · abierto · responsable: dev-bruno — Validar la correcta aplicación y enmascaramiento del cifrado AES-256 en logs y respuestas de error para US-3
- **R-8** · action item · abierto · responsable: qe — Diseñar casos de prueba automatizados en pytest para verificar el rechazo de solapamientos con descansos y la ausencia de exposición de datos sensibles en logs.
- **R-15** · riesgo · abierto · responsable: ta — Posible latencia adicional en consultas concurrentes de gestión de citas y validación de solapamientos debido al cifrado AES-256 en base de datos.
- **R-17** · riesgo · abierto · responsable: ta — Riesgo técnico: Posible impacto en el rendimiento de consultas y validaciones concurrentes de citas (US-3) debido al cifrado AES-256 en columnas de datos personales.

---

Reconstruido desde las actas de la cadena (82 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
