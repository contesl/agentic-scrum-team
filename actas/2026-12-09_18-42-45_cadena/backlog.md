> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Backlog: 2026-12-09_18-42-45_cadena

## Datos

- **Cadena**: 2026-12-09_18-42-45_cadena (terminada) · [resumen](resumen.md)
- **Feature**: F-1 — Disponibilidad y citas en el panel de la psicóloga. (prioridad 3)
- **Sprint**: S-1 "Sprint 1", 2026-12-09 a 2026-12-22, capacity 24, comprometido 16
- **Goal**: Configurar la disponibilidad semanal, gestionar las citas con control de solapamiento y manejar los periodos de vacaciones de la psicóloga.
- **Retrospectiva**: sin retrospectiva

## Resumen

| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | Configurar la disponibilidad semanal | Committed | 5 | 1 | S-1 |
| [US-2](#us-2) | Gestionar vacaciones y periodos de pausa | Committed | 3 | 2 | S-1 |
| [US-3](#us-3) | Gestionar citas y agenda con datos de pacientes | Committed | 8 | 1 | S-1 |

## US-1

**Configurar la disponibilidad semanal**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

### Criterios de aceptación

- **Dado** que la psicóloga accede a la configuración de disponibilidad en su panel privado,
- **Cuando** define la duración de la sesión en online y presencial, el descanso entre sesiones, los turnos de mañana y tarde y los días de reserva hacia adelante,
- **Entonces** se genera y muestra la rejilla semanal con los huecos calculados correctamente, asegurando que un hueco solo aparezca si la sesión completa termina antes o justo en el cierre del turno y que los huecos parciales inválidos por descanso activo no se generen.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está escrita con el formato correcto de user story (rol, acción y valor de negocio). | dev-ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende claramente. | dev-ana |
| 4 | sí | La story está estimada en 5 story points y cabe perfectamente dentro de la capacidad del sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren los casos de cálculo de huecos con duración y descanso. | qe |
| 6 | sí | Las dependencias y riesgos técnicos de desarrollo han sido identificados y registrados correctamente. | dev-bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel basado en vistas y formularios robustos de Django para la validación de turnos, duraciones, descansos y cálculo de la rejilla semanal. | ta |
| 8 | sí | El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración y E2E con pytest y Selenium. | qe |
| 9 | sí | El equipo sabe cómo mostrar la configuración y rejilla semanal en la Review. | dev-ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-1 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-1** · riesgo · abierto · responsable: ta — Riesgo técnico: la generación dinámica de la rejilla semanal con múltiples combinaciones de duración y descanso puede requerir optimización de consultas en MySQL para evitar latencia en el panel.
- **R-2** · action item · abierto · responsable: dev-bruno — Verificar la correcta validación de superposiciones de turnos y el cálculo con descanso activo para evitar huecos inválidos al configurar la disponibilidad semanal.
- **R-3** · action item · abierto · responsable: qe — Verificar con pruebas E2E (Selenium) que el aviso de revisión de huecos aparezca correctamente al modificar la duración o el descanso.

## US-2

**Gestionar vacaciones y periodos de pausa**

- **Estado**: Committed · **Story points**: 3 · **Prioridad**: 2 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: no · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y la gestión de periodos de vacaciones.

### Criterios de aceptación

- **Dado** que la psicóloga desea pausar su atención mediante el modo vacaciones o periodos de vacaciones,
- **Cuando** activa el modo vacaciones o intenta agregar periodos de inicio y fin,
- **Entonces** el sistema valida que el inicio no sea posterior al fin (rechazando los incorrectos con error claro) y detiene la oferta de huecos para reserva durante dichos periodos.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está redactada correctamente como user story especificando rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida como 2 (High) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo entiende la importancia de pausar la agenda. | dev-ana |
| 4 | sí | La story está estimada en 3 story points y cabe perfectamente en la capacidad del sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren validación de fechas y pausa de huecos. | qe |
| 6 | sí | Las dependencias, riesgos (R-8) y action items (R-7, R-9) están identificados y registrados correctamente. | dev-bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel basado en la persistencia de rangos de fechas de pausa en el modelo de datos para invalidar dinámicamente la generación de huecos. | ta |
| 8 | sí | El equipo comprende cómo testear US-2 mediante pruebas funcionales de rangos y validación de huecos bloqueados. | qe |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la pausa de vacaciones y la validación de fechas en la Review. | dev-ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-2 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-7** · action item · abierto · responsable: dev-ana — Verificar que la activación de vacaciones bloquee correctamente la generación de huecos y la toma de citas en US-3.
- **R-8** · riesgo · abierto · responsable: ta — Riesgo técnico: posibles solapamientos o conflictos con citas ya confirmadas al activar periodos de vacaciones en US-2.
- **R-9** · action item · abierto · responsable: qe — Validar mediante pruebas de integración que la activación de vacaciones impida correctamente la reserva de nuevos huecos y maneje avisos si existen citas previas.

## US-3

**Gestionar citas y agenda con datos de pacientes**

- **Estado**: Committed · **Story points**: 8 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: — · **Tipo**: Business

### Historia de usuario

> Como psicóloga, quiero ver, crear, editar y eliminar mis citas de forma segura para llevar mi agenda en un solo lugar.

### Criterios de aceptación

- **Dado** que la psicóloga gestiona sus citas en el panel privado con autenticación HTTPS,
- When consulta el listado, crea, edita o elimina citas con datos personales de pacientes,
- Then el sistema aplica estrictamente la regla de solapamiento considerando el descanso activo (rechazando turnos que crucen el intervalo de descanso de una cita anterior) y respeta la privacidad de los datos personales.

### Definition of Ready

| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | La story está correctamente redactada como user story con rol, acción y valor de negocio. | dev-ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | dev-ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende claramente. | dev-ana |
| 4 | sí | La story está estimada en 8 story points y cabe perfectamente dentro de la capacidad del sprint. | dev-bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros y verificables, cubriendo CRUD, solapamiento con descanso activo y privacidad. | qe |
| 6 | sí | Las dependencias técnicas con US-1 y los registros de riesgos y action items han sido identificados correctamente. | dev-bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel respaldado por la arquitectura de Django, garantizando acceso privado bajo autenticación HTTPS y protección de datos personales. | ta |
| 8 | sí | El equipo entiende cómo testear US-3 mediante pruebas unitarias, de integración y E2E (Selenium). | qe |
| 9 | sí | El equipo sabe cómo mostrar la gestión segura de citas y solapamientos en la Review. | dev-ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-3 durante el próximo sprint. | sm |

Excepciones: ninguna.

### Riesgos, dependencias y action items

- **R-4** · dependencia · abierto · responsable: ta — Dependencia técnica: US-3 depende del correcto funcionamiento del cálculo de huecos y de la configuración de disponibilidad semanal establecida en US-1.
- **R-5** · action item · abierto · responsable: dev-ana — Verificar la validación estricta de solapamientos con descanso activo al crear o editar citas en la agenda.
- **R-6** · action item · abierto · responsable: qe — Verificar mediante pruebas de seguridad e integración que los datos personales de pacientes en US-3 se almacenen y transmitan cifrados y bajo estricto control de acceso.
- **R-10** · riesgo · abierto · responsable: ta — Riesgo de sobrecarga en consultas MySQL por cálculo dinámico de solapamientos con descanso.
- **R-11** · riesgo · abierto · responsable: ta — Riesgo técnico: sobrecarga de consultas en MySQL al validar solapamiento con descanso si no se indexan correctamente los campos de fecha, hora y modalidad.
- **R-12** · riesgo · abierto · responsable: qe — Riesgo de prueba: la validación del solapamiento con descanso activo puede generar falsos positivos si los datos previos de la base no incluyen el campo de descanso.
- **R-13** · riesgo · abierto · responsable: ta — Riesgo técnico: la regla de solapamiento que incluye el descanso activo debe aplicarse de forma consistente sobre las citas previas heredadas de la base de datos MySQL, evitando inconsistencias horarias.

---

Reconstruido desde las actas de la cadena (72 cambios aceptados, 0 rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias.
