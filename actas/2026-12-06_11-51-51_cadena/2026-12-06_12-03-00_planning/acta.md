# Acta: planning — 2026-12-06_12-03-00_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-06T12:03:00-03:00
- **Fin**: 2026-12-06T12:04:42-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 20 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-06_11-51-51_cadena (vuelta 1)
- **Contexto recortado por el límite**: fundamentos, requerimientos

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | In Progress | 1 | 5 | ninguno |
| US-2 | Configurar modo y periodos de vacaciones | In Progress | 2 | 3 | ninguno |
| US-3 | Gestionar citas en la agenda | In Progress | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-06 al 2026-12-19, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Implementar la gestión de disponibilidad semanal, el modo vacaciones y la administración completa de citas en la agenda para la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-2 | Configurar modo y periodos de vacaciones | 3 | no |
| US-3 | Gestionar citas en la agenda | 8 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Dev Ana | US-2 | aceptada | — |

## Decisiones y pendiente

**Decisiones**
- **Compuerta:** Cumplida con 3 de 3 candidatas (100 %) en Ready.
- **Sprint:** Creado el S-1 (del 2026-12-06 al 2026-12-19) con una capacidad de 24 story points.
- **Compromiso:** Se comprometieron 16 story points (US-1: 5 sp, US-2: 3 sp, US-3: 8 sp) tomadas a In Progress.
- **Sprint Goal:** "Implementar la gestión de disponibilidad semanal, el modo vacaciones y la administración completa de citas en la agenda para la psicóloga."
- **Riesgos:** Se registraron riesgos técnicos y de calidad sobre el cálculo de huecos, solapamientos con descansos y cobertura de pruebas (R-5 a R-8).

**Pendiente**
- Ningún ítem pendiente para el inicio del desarrollo.

## Conversación

### Paso 1 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#1 Scrum Master**: La compuerta se ha cumplido con éxito: 3 de 3 candidatas (100 %) están en Ready (superando el umbral del 90 %).

**#2 Product Owner**: _(pasó)_

### Paso 2 — Creación del sprint

_completo_

**#3 Scrum Master**: Sprint S-1 creado con éxito.

### Paso 3 — Objetivo y candidatas

_completo_

**#4 Product Owner**: El objetivo de este primer sprint es poner en marcha el panel privado de la psicóloga con la configuración base de su disponibilidad, la gestión de vacaciones y la administración completa de su agenda de citas.

Las stories candidatas son:
- US-1 (Configurar la disponibilidad semanal): prioridad 1, 5 SP. Es la base indispensable para definir cuándo atiende y qué huecos ofrecer.
- US-2 (Configurar modo y periodos de vacaciones): prioridad 2, 3 SP. Permite bloquear la agenda en ausencias.
- US-3 (Gestionar citas en la agenda): prioridad 2, 8 SP. Cubre el listado, creación, edición y eliminación de citas respetando las reglas de disponibilidad, vacaciones y solapamiento.

### Paso 4 — Pull

_completo_

**#5 Dev Ana**: Tomo: US-1

**#6 Dev Ana** (registro): US-1 asignada a S-1 y movida a In Progress.

**#7 Dev Bruno**: Tomo: US-3

**#8 Dev Bruno** (registro): US-3 asignada al sprint S-1 y movida a In Progress.

**#9 Quality Engineer**: _(pasó)_

**#10 Tech Architect**: _(pasó)_

**#11 Dev Ana**: Tomo: US-2

**#12 Dev Ana** (registro): US-2 asignada a S-1 y movida a In Progress.

### Paso 5 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#13 Product Owner**: Como riesgo de negocio, debemos asegurar que las reglas complejas de solapamiento y el cálculo de la rejilla con descansos (US-1 y US-3) queden perfectamente alineadas con la expectativa de la psicóloga para evitar errores al agendar.

**#14 Dev Ana**: Registré el riesgo R-5 en US-3 sobre el cálculo de huecos y solapamientos. ¡Avanzamos!

**#15 Dev Bruno**: Registré el riesgo R-6 sobre la validación de solapamientos con descansos activos en US-3.

**#16 Quality Engineer**: Registré el riesgo de calidad R-7 en US-1 sobre la cobertura de pruebas para los descansos y huecos.

**#17 Tech Architect**: Registré el riesgo técnico R-8 en US-1 sobre la integración entre la rejilla de disponibilidad y la validación de solapamientos en MySQL.

**#18 Scrum Master**: _(pasó)_

### Paso 6 — Registro del sprint goal

_completo_

**#19 Scrum Master**: Sprint goal registrado en S-1.

### Paso 7 — Cierre

_completo_

**#20 Scrum Master**: **Decisiones**
- **Compuerta:** Cumplida con 3 de 3 candidatas (100 %) en Ready.
- **Sprint:** Creado el S-1 (del 2026-12-06 al 2026-12-19) con una capacidad de 24 story points.
- **Compromiso:** Se comprometieron 16 story points (US-1: 5 sp, US-2: 3 sp, US-3: 8 sp) tomadas a In Progress.
- **Sprint Goal:** "Implementar la gestión de disponibilidad semanal, el modo vacaciones y la administración completa de citas en la agenda para la psicóloga."
- **Riesgos:** Se registraron riesgos técnicos y de calidad sobre el cálculo de huecos, solapamientos con descansos y cobertura de pruebas (R-5 a R-8).

**Pendiente**
- Ningún ítem pendiente para el inicio del desarrollo.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 1-Critical. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y huecos semanales están articulados y entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 5 puntos y su tamaño es adecuado para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación definen claramente los escenarios de prueba para turnos, duraciones y descansos, siendo completamente testeables. | Quality Engineer |
| 6 | sí | Las dependencias técnicas y de esquemas de datos han sido identificadas y registradas. | Dev Ana |
| 7 | sí | Se cuenta con una solución técnica clara basada en Django y MySQL que cubre el cálculo de la rejilla semanal, turnos y descansos. | Tech Architect |
| 8 | sí | El equipo comprende cómo verificar los cálculos de huecos semanales mediante pruebas unitarias, de integración y validación en interfaz. | Quality Engineer |
| 9 | sí | El equipo y el PO entienden cómo demostrar la configuración de disponibilidad y la rejilla semanal en la Review. | Dev Bruno |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para desarrollar US-1 en este ciclo. | Scrum Master |

### US-2 — Configurar modo y periodos de vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story posee formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad en el backlog está claramente definida por el PO en 2-High. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre el modo vacaciones y periodos de pausa están entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 3 puntos y es adecuada para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación definen claramente el comportamiento del modo vacaciones y los periodos con validación de fechas, siendo testeables. | Quality Engineer |
| 6 | sí | No se identificaron dependencias externas complejas para esta story. | Dev Ana |
| 7 | sí | Solución técnica definida para el manejo del modo vacaciones y rangos de fechas en MySQL y Django. | Tech Architect |
| 8 | sí | El equipo comprende cómo verificar los periodos de vacaciones y la desactivación de huecos mediante pruebas unitarias e integración. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo demostrar la activación de vacaciones y la ausencia de huecos en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para llevar adelante US-2. | Scrum Master |

### US-3 — Gestionar citas en la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story cuenta con formato estándar de user story detallando rol, acción y beneficio. | Dev Ana |
| 2 | sí | La prioridad está claramente definida por el PO en 2-High. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre gestión de citas y reglas de solapamiento están claros y entendidos. | Dev Ana |
| 4 | sí | La story está estimada en 8 puntos y su tamaño es adecuado para completarse en el sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación para el listado, creación, edición y eliminación de citas son claros y testeables. | Quality Engineer |
| 6 | sí | Las dependencias de base de datos y validaciones de agenda han sido identificadas. | Dev Ana |
| 7 | sí | Solución técnica definida para la gestión de citas, listados, filtros y validación de solapamientos con descansos. | Tech Architect |
| 8 | sí | El equipo comprende los escenarios de prueba para solapamientos, validaciones de fecha y operaciones CRUD de citas. | Quality Engineer |
| 9 | sí | El equipo y el PO entienden cómo demostrar el listado de citas, filtros y operaciones CRUD en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado (SM, PO, TA, QE y Devs) para abordar US-3. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-06T12:03:08-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-06; fin: — → 2026-12-19; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-06T12:03:15-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-06T12:03:15-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → In Progress | aceptado |
| 2026-12-06T12:03:35-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-06T12:03:37-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → In Progress | aceptado |
| 2026-12-06T12:03:54-03:00 | Dev Ana | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-06T12:03:54-03:00 | Dev Ana | cambiar_estado | US-2 | estado: Ready → In Progress | aceptado |
| 2026-12-06T12:03:59-03:00 | Dev Ana | crear_registro | US-3 | registro R-5: — → {"tipo": "riesgo", "descripcion": "Riesgo de solapamiento y cálculo de huecos con descansos en US-1 y US-3", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-06T12:04:03-03:00 | Dev Bruno | crear_registro | US-3 | registro R-6: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico en US-3: validar correctamente las reglas de solapamiento incluyendo el descanso activo de la modalidad.", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-06T12:04:07-03:00 | Quality Engineer | crear_registro | US-1 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad en la validación de pruebas automatizadas para los descansos y huecos de disponibilidad.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-06T12:04:10-03:00 | Tech Architect | crear_registro | US-1 | registro R-8: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: asegurar que la integración entre la rejilla de disponibilidad de US-1 y la validación de solapamientos con descanso en US-3 funcione correctamente en MySQL.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-06T12:04:36-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar la gestión de disponibilidad semanal, el modo vacaciones y la administración completa de citas en la agenda para la psicóloga. | aceptado |
