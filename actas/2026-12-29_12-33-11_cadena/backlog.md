> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-29_12-33-11_cadena

## Datos

- **Cadena**: 2026-12-29_12-33-11_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-29 a 2027-01-11, capacity 24, comprometido 13
- **Goal**: Implementar la configuración de disponibilidad semanal, la gestión de citas con control de solapamiento y descanso activo, y el modo vacaciones para la agenda de la psicóloga.
- **Retrospectiva**: 1 propuesta: 1 descartada · [decisiones.json](decisiones.json)

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Gestionar vacaciones y paradas de agenda | Committed | 3 | 2 | S-1 |
| [US-3](#us-3) | Gestionar las citas y la agenda | Committed | 5 | 1 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga configura la disponibilidad semanal,
- **Cuando** ingresa una duración entre 15 y 240 min, un descanso entre 0 y 120 min, turnos válidos y días hacia adelante entre 7 y 365,
- **Entonces** se guardan correctamente los huecos disponibles. Y si ingresa valores fuera de rango (como duración menor a 15 o mayor a 240, o descanso mayor a 120) o turnos inválidos donde el cierre no es posterior a la apertura, Entonces el sistema muestra un mensaje de error claro.
- **Dado** que la psicóloga genera la rejilla semanal,
- **Cuando** un hueco calculado termina después del cierre exacto del turno,
- **Entonces** el sistema excluye dicho hueco de la oferta.
- **Dado** que la psicóloga modifica la duración o el descanso de una modalidad,
- **Cuando** guarda los cambios,
- **Entonces** el sistema emite un aviso claro exigiendo la revisión y revalidación de los huecos de esa modalidad.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | Está escrita correctamente como user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo comprende perfectamente. | dev-ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren casos límite y de error. | qe |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en el tablero. | dev-bruno |
| 7 | sí | Existe una solución técnica clara basada en Django, MySQL y la lógica de negocio para la generación de huecos y control de descansos. | ta |
| 8 | sí | El equipo cuenta con el enfoque de pruebas automatizadas con pytest y Selenium para validar la rejilla y los huecos. | qe |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la configuración de disponibilidad y la rejilla semanal en la Review. | dev-ana |
| 10 | sí | Hay disponibilidad completa del equipo para trabajar en la US-1 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Verificar compatibilidad de zonas horarias y formato de almacenamiento de horas en MySQL para los huecos de disponibilidad.
- **R-2** · riesgo · abierto · responsable: qe — Riesgo de calidad: posibles discrepancias en el cálculo de huecos con descansos activos si los husos horarios o formatos de hora no están estandarizados en el backend.
- **R-5** · dependencia · abierto · responsable: ta — Dependencia del módulo de citas y vacaciones respecto a la correcta persistencia de la disponibilidad horaria semanal configurada en US-1.

## US-2

**Gestionar vacaciones y paradas de agenda**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede al panel de vacaciones,
- **Cuando** activa el modo vacaciones con un mensaje de hasta 500 caracteres o agrega un periodo con fecha de inicio anterior o igual a la fin,
- **Entonces** se guarda correctamente y se bloquea la agenda. Y si la fecha de inicio es posterior al fin o el mensaje supera los 500 caracteres, Entonces el sistema muestra un error.
- **Dado** que se definen límites de texto y fechas,
- **Cuando** se ingresa un mensaje exactamente de 500 caracteres o un periodo con fecha de inicio igual a la de fin,
- **Entonces** el sistema lo acepta y procesa correctamente. Y si el mensaje tiene 501 caracteres o la fecha de inicio es posterior al fin, Entonces el sistema rechaza la entrada con un mensaje claro.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está correctamente estructurada como user story con rol, acción y valor. | dev-ana |
| 2 | sí | Tiene prioridad 2 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo. | dev-ana |
| 4 | sí | La story está estimada en 3 story points y cabe perfectamente en un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables e incluyen casos límite para el mensaje de vacaciones y las fechas. | qe |
| 6 | sí | No se identifican dependencias externas complejas para la US-2. | dev-bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia y control de vacaciones y bloqueos de agenda en Django y MySQL. | ta |
| 8 | sí | El equipo comprende cómo testear la funcionalidad de vacaciones, paradas de agenda y sus validaciones de errores. | qe |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones y bloqueos en la Review. | dev-ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-2 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

Sin riesgos, dependencias ni action items registrados.

## US-3

**Gestionar las citas y la agenda**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga gestiona las citas en su panel y US-3 contiene datos personales protegidos,
- **Cuando** crea, edita o elimina una cita validando campos obligatorios, solapamientos estrictos (incluyendo el descanso activo) y disponibilidad,
- **Entonces** la agenda se actualiza correctamente y los datos se almacenan protegidos. Y si intenta agendar una cita que se solapa exactamente con otra o cae dentro del descanso activo, o si omite campos obligatorios (como paciente o modalidad), Entonces el sistema muestra un error claro y rechaza la operación.
- **Dado** que la información de las citas es confidencial,
- **Cuando** se listan, visualizan o eliminan,
- **Entonces** el sistema valida que estén protegidas contra accesos no autorizados.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | Está redactada correctamente como user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | dev-ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, verificables e incluyen validaciones de solapamiento y protección de datos. | qe |
| 6 | sí | Las dependencias y riesgos técnicos de la US-3 están identificados y registrados en el tablero. | dev-bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia, validación de solapamientos y protección de datos personales en la gestión de citas mediante Django y MySQL. | ta |
| 8 | sí | El equipo tiene claro el enfoque para testear la gestión de citas, solapamientos y seguridad de datos sensibles. | qe |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la gestión de citas y validaciones en la Review. | dev-ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-3 durante el sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · riesgo · abierto · responsable: ta — Asegurar la encriptación y control de acceso robusto para los datos personales sensibles de los pacientes en las citas.
- **R-4** · riesgo · abierto · responsable: qe — Riesgo de calidad: posibles fallas en la validación de solapamientos complejos y tiempos de descanso al concurrir múltiples reservas simultáneas sobre la misma agenda.
- **R-6** · riesgo · abierto · responsable: ta — Validación estricta de solapamiento con descanso activo en MySQL para US-3
- **R-7** · riesgo · abierto · responsable: qe — Riesgo de calidad: posibles casos límite en la validación de solapamientos con descansos activos que no estén cubiertos por las pruebas unitarias.
- **R-8** · riesgo · abierto · responsable: ta — Riesgo técnico: dependencia de la capa de persistencia en MySQL para respetar la configuración preexistente y el cifrado de datos de pacientes en US-3 y US-2.

---

Reconstruido desde las actas de la cadena (70 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
