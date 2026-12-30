> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-30_13-31-04_cadena

## Datos

- **Cadena**: 2026-12-30_13-31-04_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-30 a 2027-01-12, capacity 24, comprometido 13
- **Goal**: Configurar la disponibilidad semanal, las vacaciones y la gestión de citas de la psicóloga en PsicoCMS.
- **Retrospectiva**: 2 propuestas: 2 aprobadas · [decisiones.json](decisiones.json)

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Gestionar vacaciones y paradas de agenda | Committed | 3 | 2 | S-1 |
| [US-3](#us-3) | Gestionar las citas de la agenda | Committed | 5 | 2 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga está en el panel de configuración,
- **Cuando** ingresa la duración de la sesión (15-240 min), el descanso (0-120 min), los horarios de mañana y tarde y la cantidad de días hacia adelante para reservas,
- **Entonces** se genera y muestra la rejilla semanal con los huecos correctos según las reglas de cálculo.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está correctamente escrita con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida en el backlog como 1 (Critical). | dev-ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo para restringir y configurar la disponibilidad. | dev-ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables e incluyen los rangos y casos de cálculo de huecos. | qe |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en R-1 y R-2. | dev-bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con Python/Django, validación de solapamientos y cálculo de huecos semanales respetando la base MySQL previa. | ta |
| 8 | sí | El equipo tiene definido el plan de pruebas unitarias, de integración con pytest y E2E con Selenium. | qe |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review mediante la demostración del panel y la rejilla semanal. | dev-ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Verificar compatibilidad del formato de almacenamiento de horarios y días con el esquema MySQL existente de la versión anterior.
- **R-2** · riesgo · abierto · responsable: qe — Riesgo de cobertura de pruebas: asegurar pruebas E2E con Selenium para la configuración de huecos semanales y sus cambios de duración.
- **R-7** · riesgo · abierto · responsable: po — Riesgo de negocio: si la psicóloga no revisa sus citas existentes tras cambiar la disponibilidad, pueden quedar solapadas con los nuevos huecos.
- **R-9** · riesgo · abierto · responsable: qe — Riesgo de calidad: la validación de solapamientos con descanso debe probarse exhaustivamente con escenarios límite en US-1 y US-3.

## US-2

**Gestionar vacaciones y paradas de agenda**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga está en el panel de vacaciones,
- **Cuando** activa el modo vacaciones con un mensaje opcional y agrega periodos con fecha de inicio y fin,
- **Entonces** se guardan correctamente y se detiene la oferta de huecos para reservas en esas fechas.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está redactada como user story con rol, acción y valor. | dev-ana |
| 2 | sí | La prioridad está definida en el backlog como 2 (High). | dev-ana |
| 3 | sí | El valor de negocio está explicado y entendido para pausar la agenda por vacaciones o paradas. | dev-ana |
| 4 | sí | La story está estimada con 3 story points y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de vacaciones y periodos son claros y testeables. | qe |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en R-3 y R-4. | dev-bruno |
| 7 | sí | Existe diseño técnico de alto nivel para el almacenamiento y filtrado de periodos de vacaciones y modo vacaciones en Django/MySQL. | ta |
| 8 | sí | El equipo sabe cómo testear el flujo de vacaciones y su impacto en la disponibilidad de huecos. | qe |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review demostrando el panel de vacaciones y el bloqueo de huecos. | dev-ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-3** · riesgo · abierto · responsable: ta — Asegurar que la consulta de huecos disponibles verifique de forma eficiente los periodos de vacaciones y el estado global de vacaciones en la base de datos MySQL.
- **R-4** · riesgo · abierto · responsable: qe — Riesgo de pruebas: asegurar cobertura de casos donde los periodos de vacaciones solapan con citas existentes.

## US-3

**Gestionar las citas de la agenda**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga accede al listado de citas,
- **Cuando** visualiza, crea a mano con datos de nombre y teléfono, edita o elimina una cita validando los huecos disponibles y el solape con el descanso,
- **Entonces** la agenda se actualiza correctamente respetando todas las reglas de negocio y protegiendo los datos personales.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está redactada como user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida como 2 en el backlog. | dev-ana |
| 3 | sí | El valor de negocio para centralizar la gestión de citas y proteger datos personales está explicado y entendido. | dev-ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de gestión de citas son claros, testeables y cubren reglas de negocio y protección de datos. | qe |
| 6 | sí | Las dependencias y riesgos de seguridad y datos están identificados y registrados en R-5 y R-6. | dev-bruno |
| 7 | sí | Existe diseño técnico de alto nivel para el CRUD de citas, control de solapamientos con descansos y protección de datos personales en Django/MySQL. | ta |
| 8 | sí | El equipo comprende cómo testear las operaciones CRUD, validaciones de solapamiento, descansos y privacidad de datos. | qe |
| 9 | sí | El equipo y el PO saben cómo mostrarla en la Review demostrando el CRUD de citas y las validaciones. | dev-ana |
| 10 | sí | Hay personas disponibles para trabajarla en el equipo. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-5** · riesgo · abierto · responsable: ta — Asegurar el cumplimiento estricto de la protección de datos personales (nombres y teléfonos de pacientes) en consultas y almacenamiento en MySQL.
- **R-6** · riesgo · abierto · responsable: qe — Riesgo de pruebas: asegurar el enmascaramiento y la seguridad de datos personales de pacientes durante las operaciones CRUD de citas.
- **R-8** · riesgo · abierto · responsable: ta — Riesgo técnico: validación correcta del solape de turnos incluyendo automáticamente el tiempo de descanso configurado por modalidad en la BD MySQL.
- **R-10** · dependencia · abierto · responsable: ta — Dependencia técnica: US-3 requiere que la lógica de cálculo de huecos y validación de disponibilidad y vacaciones de US-1 y US-2 esté implementada para asegurar el correcto filtrado de turnos al crear citas a mano.

---

Reconstruido desde las actas de la cadena (67 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
