> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: planning — 2026-12-26_14-00-58_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-26T14:00:58-03:00
- **Fin**: 2026-12-26T14:02:23-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 22 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-26_13-46-29_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Vacaciones y parada de agenda | Committed | 3 | 3 | ninguno |
| US-3 | Gestionar las citas | Committed | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-26 al 2027-01-08, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas | 8 | no |
| US-2 | Vacaciones y parada de agenda | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Quality Engineer | US-2 | aceptada | — |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se creó el Sprint 1 (S-1) con vigencia del 2026-12-26 al 2027-01-08 y una capacidad de 24 story points.
- Se cumplió la compuerta con un 100% de las stories en Ready (US-1, US-2 y US-3).
- Se comprometieron 3 stories en el sprint por un total de 16 story points: US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP).
- Se definió el Sprint Goal: "Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga."
- Se registraron riesgos y dependencias técnicas asociadas a las stories (R-8, R-9 y R-10).

**Pendiente**
- Ninguno.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó porque en una vuelta nadie agregó nada_

**#1 Scrum Master**: _(pasó)_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura monolítica modular basada en Django (Python) y base de datos MySQL, respetando estrictamente el esquema de datos y la persistencia de la versión anterior de la aplicación.
- Seguridad y privacidad de datos personales: los datos de pacientes (nombre, teléfono, email, notas internas) y de la psicóloga se almacenan exclusivamente en tablas protegidas dentro de la base de datos MySQL y solo son accesibles bajo la ruta protegida `/panel-psicologa` previa autenticación en `/acceso-psicologa`.
- Cobertura de pruebas obligatoria: pruebas unitarias e de integración con pytest para validar la lógica de negocio crítica (cálculo de huecos, solapamientos, descansos y validaciones de turnos) y pruebas E2E con Selenium para los flujos principales del panel.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (unitarias para reglas de negocio y solapamientos, integración para persistencia en MySQL y E2E para flujos de la psicóloga en `/panel-psicologa`).
- P1: El modo vacaciones detiene las reservas de pacientes pero no impide que la psicóloga cree citas a mano en el panel, ya que ella puede tener excepciones o acuerdos directos.
- P2: Una cita creada a mano queda directamente en estado "confirmada", dado que la psicóloga la está registrando tras acordarla directamente.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia para que pueda revisarlas y gestionarlas manualmente.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes)*

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se cumplió: hay 3 de 3 candidatas en Ready (100%), superando el umbral del 90%. Podemos avanzar con la planificación.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: Sprint creado exitosamente con id S-1.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: El objetivo del Sprint 1 es habilitar el núcleo de la agenda de la psicóloga permitiéndole configurar sus horarios y gestionar sus citas y periodos de vacaciones.

Candidatas propuestas:
- US-1 (Configurar la disponibilidad semanal): Es la base fundamental para definir los huecos de atención y que el sistema sepa cuándo se puede agendar.
- US-3 (Gestionar las citas): Permite a la psicóloga llevar el control operativo diario de sus citas en un solo lugar.
- US-2 (Vacaciones y parada de agenda): Permite pausar la agenda y los huecos cuando la psicóloga no se encuentra disponible.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Ana** (registro): US-1 asignada y movida a Committed.

**#11 Dev Bruno**: Tomo: US-3

**#12 Dev Bruno** (registro): US-3 asignada y pasada a Committed.

**#13 Quality Engineer**: Tomo: US-2

**#14 Quality Engineer** (registro): Listo, US-2 asignada a S-1 y movida a Committed.

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#15 Product Owner**: _(pasó)_

**#16 Dev Ana**: Registrada la dependencia técnica de la base de datos heredada en US-1 (R-8).

**#17 Dev Bruno**: Riesgo R-9 registrado para US-3 sobre la validación de solapamientos con el tiempo de descanso.

**#18 Quality Engineer**: Registrado el riesgo R-10 en US-2 sobre las pruebas E2E de validación de vacaciones.

**#19 Tech Architect**: _(pasó)_

**#20 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#21 Scrum Master**: Sprint goal registrado para S-1: "Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga."

### Paso 9 — Cierre

_completo_

**#22 Scrum Master**: **Decisiones**
- Se creó el Sprint 1 (S-1) con vigencia del 2026-12-26 al 2027-01-08 y una capacidad de 24 story points.
- Se cumplió la compuerta con un 100% de las stories en Ready (US-1, US-2 y US-3).
- Se comprometieron 3 stories en el sprint por un total de 16 story points: US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP).
- Se definió el Sprint Goal: "Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga."
- Se registraron riesgos y dependencias técnicas asociadas a las stories (R-8, R-9 y R-10).

**Pendiente**
- Ninguno.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende perfectamente. | Dev Ana |
| 4 | sí | La story está estimada con 5 story points y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación están completos, son claros y cubren casos límite y de error. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en la story. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado en los fundamentos técnicos para la configuración de la disponibilidad. | Tech Architect |
| 8 | sí | El equipo tiene claros los escenarios de prueba unitaria, de integración y E2E necesarios para validar la configuración de disponibilidad. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la configuración de disponibilidad y rejilla en la Review. | Dev Ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-1 durante el sprint. | Scrum Master |

### US-2 — Vacaciones y parada de agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | Tiene prioridad 3 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | Dev Ana |
| 4 | sí | La story US-2 está estimada con 3 story points y cabe en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren casos límite, validaciones de caracteres y bloqueo de huecos por vacaciones. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos de US-2 con US-1 y US-3 están correctamente identificados y registrados. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado para la gestión de vacaciones y parada de agenda, incluyendo índices en MySQL y validación de rangos. | Tech Architect |
| 8 | sí | El equipo tiene definidos los escenarios de prueba unitaria y de integración para validar el bloqueo de agenda por vacaciones y mensajes de error. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el modo vacaciones y la parada de agenda en la Review. | Dev Ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-2 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está redactada claramente como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | Tiene prioridad 2 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | Dev Ana |
| 4 | sí | La story US-3 está estimada con 8 story points y cabe en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, verificables y cubren casos límite, solapamientos, validaciones y borrado. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos de US-3 están correctamente identificados y registrados. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido y documentado para la gestión de citas, validación de solapamientos con descansos y persistencia en MySQL. | Tech Architect |
| 8 | sí | El equipo tiene definidos los escenarios de prueba unitaria, integración y E2E para validar gestión de citas, solapes y descansos. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la gestión de citas y su agenda en la Review. | Dev Ana |
| 10 | sí | El equipo y los recursos están disponibles para trabajar en US-3 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-26T14:01:10-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-26; fin: — → 2027-01-08; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-26T14:01:20-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-26T14:01:25-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-26T14:01:37-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-26T14:01:38-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-26T14:01:42-03:00 | Quality Engineer | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-26T14:01:45-03:00 | Quality Engineer | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-26T14:01:51-03:00 | Dev Ana | crear_registro | US-1 | registro R-8: — → {"tipo": "dependencia", "descripcion": "Dependencia de la base de datos MySQL con el esquema heredado para guardar y leer la configuración de disponibilidad y citas", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T14:01:56-03:00 | Dev Bruno | crear_registro | US-3 | registro R-9: — → {"tipo": "riesgo", "descripcion": "Validar que la regla de solapamiento considere correctamente el tiempo de descanso activo definido en US-1 al crear y editar citas en US-3", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T14:01:59-03:00 | Quality Engineer | crear_registro | US-2 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad en US-2: asegurar pruebas E2E con Selenium para la validación de solapamientos entre periodos de vacaciones y la oferta de huecos.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-26T14:02:05-03:00 | Tech Architect | crear_registro | US-1 | registro R-11: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica entre el cálculo de huecos de US-1 y la validación de solapamientos de US-3", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T14:02:15-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Configurar la disponibilidad semanal, gestionar las citas y controlar las vacaciones en el panel privado de la psicóloga. | aceptado |
