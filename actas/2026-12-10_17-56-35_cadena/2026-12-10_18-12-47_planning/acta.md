# Acta: planning — 2026-12-10_18-12-47_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-10T18:12:47-03:00
- **Fin**: 2026-12-10T18:14:40-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 21 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-10_17-56-35_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Vacaciones | Committed | 2 | 3 | ninguno |
| US-3 | Gestionar las citas | Committed | 1 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-10 al 2026-12-23, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas | 8 | no |
| US-2 | Vacaciones | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | rechazada | ya está en el sprint |
| Dev Bruno | US-3 | aceptada | — |
| Quality Engineer | US-2 | aceptada | — |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se creó el Sprint 1 (S-1) con vigencia del 2026-12-10 al 2026-12-23 y una capacidad de 24 story points.
- Se compuerta cumplida al 100% (3 de 3 stories en Ready).
- Se comprometieron US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP), sumando 16 SP comprometidos (8 SP disponibles).
- Se estableció el Sprint Goal: "Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado".

**Pendiente**
- Ningún ítem pendiente; inicio de la ejecución del desarrollo de las historias comprometidas en el Sprint 1.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - Riesgo técnico (TA): La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

**#2 Product Owner**: P1: decido: El modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
P2: decido: Una cita creada a mano en el panel queda directamente en estado "confirmada".
P3: decido: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.
- P1: El modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

# Preguntas abiertas y riesgos
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se ha cumplido: hay 3 de 3 candidatas en Ready (100 %), superando el umbral requerido del 90 %.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: Sprint S-1 creado con éxito.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: Objetivo del sprint: Habilitar la gestión completa de disponibilidad, vacaciones y citas en el panel privado de la psicóloga para operar su agenda de forma segura y sin solapes.

Candidatas:
- US-1 (Configurar la disponibilidad semanal): Es la base del sistema; define los huecos de atención obligatorios para agendar.
- US-3 (Gestionar las citas): Permite ver, crear, editar y eliminar citas respetando las reglas de negocio y los huecos configurados.
- US-2 (Vacaciones): Permite detener la agenda y pausar reservas o citas nuevas cuando la psicóloga no atiende.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Bruno**: Tomo: US-3

**#11 Dev Bruno** (registro): US-3 asignada a S-1 y movida a Committed.

**#12 Quality Engineer**: Tomo: US-2

**#13 Quality Engineer** (registro): Listo, US-2 asignada a S-1 y movida a Committed.

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#14 Product Owner**: Sprint goal acordado: "Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado".

Registré un riesgo de negocio (R-9) en US-3 relativo al impacto de citas migradas con posibles solapes previos frente a la nueva regla de descanso.

**#15 Dev Ana**: _(pasó)_

**#16 Dev Bruno**: _(pasó)_

**#17 Quality Engineer**: Riesgo de calidad registrado (R-11) sobre la invalidación inmediata de huecos al activar el modo vacaciones. Paso.

**#18 Tech Architect**: Registré el riesgo técnico R-12 en US-3 sobre la validación de solapamiento en MySQL con descanso activo. Paso.

**#19 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#20 Scrum Master**: Sprint goal registrado en S-1: "Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado".

### Paso 9 — Cierre

_completo_

**#21 Scrum Master**: **Decisiones**
- Se creó el Sprint 1 (S-1) con vigencia del 2026-12-10 al 2026-12-23 y una capacidad de 24 story points.
- Se compuerta cumplida al 100% (3 de 3 stories en Ready).
- Se comprometieron US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP), sumando 16 SP comprometidos (8 SP disponibles).
- Se estableció el Sprint Goal: "Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado".

**Pendiente**
- Ningún ítem pendiente; inicio de la ejecución del desarrollo de las historias comprometidas en el Sprint 1.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está escrita con el formato correcto de user story (rol, acción y valor de negocio). | Dev Ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo para asegurar que solo se agenden citas en horarios reales. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren validaciones de rango y rejilla semanal. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados adecuadamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con arquitectura monolítica Django sobre Python y MySQL, validaciones estrictas en backend y cobertura de pruebas pytest/Selenium. | Tech Architect |
| 8 | sí | El equipo definió la estrategia de pruebas unitarias con pytest y E2E con Selenium para validar los huecos y configuraciones. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el panel de configuración y la rejilla semanal interactiva en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-1 durante el sprint. | Scrum Master |

### US-2 — Vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está escrita con el rol, acción y valor de negocio adecuados para las vacaciones. | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 2. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido (pausar la agenda y evitar reservas en ausencias). | Dev Ana |
| 4 | sí | La story US-2 cuenta con 3 story points asignados y encaja adecuadamente en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren validación de caracteres, periodos e inhibición de huecos. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con citas y disponibilidad están identificadas y registradas en R-6. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-2 basado en la gestión de periodos vacacionales y la invalidación eficiente de huecos con consultas optimizadas en MySQL. | Tech Architect |
| 8 | sí | El equipo tiene definida la estrategia de pruebas automatizadas y validación de flujos de vacaciones. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el interruptor de vacaciones y los periodos bloqueando huecos). | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-2 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente escrita con rol (psicóloga), acción (ver, crear, editar y eliminar citas) y valor de negocio (llevar la agenda en un solo lugar). | Dev Ana |
| 2 | sí | La prioridad está definida en el backlog como 1 (Critical). | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende (centralizar la gestión de citas y evitar solapamientos). | Dev Ana |
| 4 | sí | La story US-3 está estimada en 8 story points y es adecuada para ser abordada en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, cubren filtrado, creación sin solapamiento y gestión de estados con liberación de huecos. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con US-1 y los riesgos de concurrencia están identificados y registrados. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel para US-3 basado en la validación estricta de solapamientos con descanso activo y consultas transaccionales en MySQL. | Tech Architect |
| 8 | sí | El equipo tiene clara la estrategia de pruebas con pytest y Selenium para validar el flujo completo de gestión de citas y concurrencia. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla en la Review (demostrando el listado con filtros, alta/edición sin solapamientos y liberación de horarios). | Dev Ana |
| 10 | sí | Hay disponibilidad del equipo asignado para trabajar en US-3 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-10T18:13:06-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-10; fin: — → 2026-12-23; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-10T18:13:19-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-10T18:13:22-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-10T18:13:38-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-10T18:13:39-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-10T18:13:48-03:00 | Quality Engineer | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-10T18:13:50-03:00 | Quality Engineer | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-10T18:13:57-03:00 | Product Owner | crear_registro | US-3 | registro R-9: — → {"tipo": "riesgo", "descripcion": "Riesgo de negocio: posible impacto si las citas existentes migradas de la versión anterior contienen solapes previos que la nueva regla de descanso deba rechazar de forma estricta.", "responsable": "po", "estado": "abierto"} | aceptado |
| 2026-12-10T18:14:10-03:00 | Dev Bruno | crear_registro | US-3 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: Posibles condiciones de carrera en MySQL al validar simultáneamente solapes y descansos activos en consultas masivas de citas migradas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:14:18-03:00 | Quality Engineer | crear_registro | US-2 | registro R-11: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: la activación del modo vacaciones en US-2 debe reflejarse inmediatamente en la invalidación de huecos para evitar reservas concurrentes.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-10T18:14:27-03:00 | Tech Architect | crear_registro | US-3 | registro R-12: — → {"tipo": "riesgo", "descripcion": "Validación estricta de la regla de solapamiento en MySQL con descanso activo para evitar condiciones de carrera en citas migradas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-10T18:14:33-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Permitir a la psicóloga configurar su disponibilidad, gestionar sus vacaciones y administrar sus citas de forma segura y sin solapes desde su panel privado | aceptado |
