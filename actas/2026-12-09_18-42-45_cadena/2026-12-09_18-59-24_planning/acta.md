# Acta: planning — 2026-12-09_18-59-24_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-09T18:59:24-03:00
- **Fin**: 2026-12-09T19:00:59-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Preguntas con dueño: 1, Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 22 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-09_18-42-45_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Committed | 1 | 5 | ninguno |
| US-2 | Gestionar vacaciones y periodos de pausa | Committed | 2 | 3 | ninguno |
| US-3 | Gestionar citas y agenda con datos de pacientes | Committed | 1 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-09 al 2026-12-22, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 16
- **Sprint goal**: Configurar la disponibilidad semanal, gestionar las citas con control de solapamiento y manejar los periodos de vacaciones de la psicóloga.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar citas y agenda con datos de pacientes | 8 | no |
| US-2 | Gestionar vacaciones y periodos de pausa | 3 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Tech Architect | US-2 | rechazada | ya está en el sprint |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- **Compuerta:** Se cumplió con un 100% (3 de 3 candidatas en Ready), superando el umbral del 90%.
- **Sprint creado:** Se creó el Sprint 1 (S-1) con un total de 16 story points comprometidos sobre una capacidad de 24 (8 disponibles).
- **Stories comprometidas:** US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP).
- **Sprint Goal:** "Configurar la disponibilidad semanal, gestionar las citas con control de solapamiento y manejar los periodos de vacaciones de la psicóloga."
- **Riesgos y registros:** Se registraron riesgos técnicos y de prueba vinculados a la validación de solapamientos con descanso y la compatibilidad con datos previos en MySQL.

**Pendiente**
- Ninguno. Todas las historias candidatas fueron comprometidas y el sprint quedó configurado correctamente.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: P2: El modo vacaciones solo detiene las reservas de pacientes, la psicóloga puede seguir creando citas a mano si lo necesita explícitamente.
P3: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada".
P4: Las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones se mantienen inalteradas en la base de datos, pero se le muestra una advertencia visible a la psicóloga en el panel para que las revise o gestione.

**#2 Product Owner**: P1: decido: El modo vacaciones solo detiene las reservas de pacientes, permitiendo que la psicóloga continúe creando citas a mano si lo requiere.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Separación estricta de responsabilidades utilizando vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y reglas de solapamiento.
- Protección de datos personales (nombre, teléfono, email de los pacientes almacenados en las citas): acceso restringido exclusivamente al panel privado bajo `/panel-psicologa` con autenticación obligatoria en `/acceso-psicologa`, y cifrado en tránsito mediante HTTPS. El PO deberá marcar como sensibles las user stories que gestionen estos datos personales.
- Estándares de testing:
  1. Pruebas unitarias (`pytest`): Cobertura mínima del 80% en lógica de negocio (cálculo de huecos, validación de turnos y solapamiento de citas con descanso).
  2. Pruebas de integración (`pytest`): Validación de consultas y transacciones con MySQL, asegurando compatibilidad con los datos previos.
  3. Pruebas End-to-End (`Selenium`): Casos automatizados para los flujos críticos (configuración semanal, modo vacaciones, gestión de citas).
  4. Fixtures y evidencias: Datos de prueba predecibles para escenarios límite y generación obligatoria de reportes de ejecución.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (cobertura del 80%, pytest, Selenium y evidencias de ejecución).
- P1: El modo vacaciones solo detiene las reservas de pacientes, permitiendo que la psicóloga continúe creando citas a mano si lo requiere.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones se mantienen inalteradas en la base de datos, pero se le muestra una advertencia visible a la psicóloga en el panel para que las revise o gestione.

# Preguntas abiertas y riesgos
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

### Paso 3 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#5 Scrum Master**: La compuerta se ha cumplido: 3 de 3 candidatas están en Ready (100 %), superando el umbral requerido del 90 %.

**#6 Product Owner**: _(pasó)_

### Paso 4 — Creación del sprint

_completo_

**#7 Scrum Master**: Sprint S-1 creado con éxito.

### Paso 5 — Objetivo y candidatas

_completo_

**#8 Product Owner**: Objetivo del sprint: Establecer los cimientos operativos de la agenda de la psicóloga permitiendo configurar su disponibilidad semanal, pausarla con el modo vacaciones y gestionar de manera completa sus citas.

Candidatas en orden de prioridad:
- US-1 (Prioridad 1): Permite definir la duración, descansos, turnos y huecos semanales, base fundamental para el agendamiento.
- US-3 (Prioridad 1): Permite a la psicóloga ver, crear, editar y eliminar citas con control de solapamientos y datos protegidos.
- US-2 (Prioridad 2): Permite activar el modo vacaciones y establecer periodos de pausa para detener las reservas de pacientes.

### Paso 6 — Pull

_completo_

**#9 Dev Ana**: Tomo: US-1

**#10 Dev Ana** (registro): US-1 asignada y comprometida en el sprint S-1.

**#11 Dev Bruno**: Tomo: US-3

**#12 Dev Bruno** (registro): Tomo: US-3

**#13 Quality Engineer**: _(pasó)_

**#14 Tech Architect**: Tomo: US-2

### Paso 7 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#15 Product Owner**: _(pasó)_

**#16 Dev Ana**: _(pasó)_

**#17 Dev Bruno**: Registré el riesgo técnico de sobrecarga en MySQL por la validación de solapamiento con descanso en US-3.

**#18 Quality Engineer**: Registré un riesgo de prueba (R-12) en US-3 sobre posibles falsos positivos en la validación de solapamiento con descanso debido a datos previos de la base.

**#19 Tech Architect**: Riesgo técnico registrado (R-13) sobre la consistencia en la aplicación de la regla de solapamiento con descanso sobre citas previas en US-3.

**#20 Scrum Master**: _(pasó)_

### Paso 8 — Registro del sprint goal

_completo_

**#21 Scrum Master**: Sprint goal registrado con éxito en el sprint S-1.

### Paso 9 — Cierre

_completo_

**#22 Scrum Master**: **Decisiones**
- **Compuerta:** Se cumplió con un 100% (3 de 3 candidatas en Ready), superando el umbral del 90%.
- **Sprint creado:** Se creó el Sprint 1 (S-1) con un total de 16 story points comprometidos sobre una capacidad de 24 (8 disponibles).
- **Stories comprometidas:** US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP).
- **Sprint Goal:** "Configurar la disponibilidad semanal, gestionar las citas con control de solapamiento y manejar los periodos de vacaciones de la psicóloga."
- **Riesgos y registros:** Se registraron riesgos técnicos y de prueba vinculados a la validación de solapamientos con descanso y la compatibilidad con datos previos en MySQL.

**Pendiente**
- Ninguno. Todas las historias candidatas fueron comprometidas y el sprint quedó configurado correctamente.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está escrita con el formato correcto de user story (rol, acción y valor de negocio). | Dev Ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende claramente. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y cabe perfectamente dentro de la capacidad del sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren los casos de cálculo de huecos con duración y descanso. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos de desarrollo han sido identificados y registrados correctamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel basado en vistas y formularios robustos de Django para la validación de turnos, duraciones, descansos y cálculo de la rejilla semanal. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración y E2E con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la configuración y rejilla semanal en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-1 durante el próximo sprint. | Scrum Master |

### US-2 — Gestionar vacaciones y periodos de pausa

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está redactada correctamente como user story especificando rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida como 2 (High) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo entiende la importancia de pausar la agenda. | Dev Ana |
| 4 | sí | La story está estimada en 3 story points y cabe perfectamente en la capacidad del sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables y cubren validación de fechas y pausa de huecos. | Quality Engineer |
| 6 | sí | Las dependencias, riesgos (R-8) y action items (R-7, R-9) están identificados y registrados correctamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel basado en la persistencia de rangos de fechas de pausa en el modelo de datos para invalidar dinámicamente la generación de huecos. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear US-2 mediante pruebas funcionales de rangos y validación de huecos bloqueados. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la pausa de vacaciones y la validación de fechas en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-2 durante el próximo sprint. | Scrum Master |

### US-3 — Gestionar citas y agenda con datos de pacientes

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente redactada como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida como 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende claramente. | Dev Ana |
| 4 | sí | La story está estimada en 8 story points y cabe perfectamente dentro de la capacidad del sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros y verificables, cubriendo CRUD, solapamiento con descanso activo y privacidad. | Quality Engineer |
| 6 | sí | Las dependencias técnicas con US-1 y los registros de riesgos y action items han sido identificados correctamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico claro y de alto nivel respaldado por la arquitectura de Django, garantizando acceso privado bajo autenticación HTTPS y protección de datos personales. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear US-3 mediante pruebas unitarias, de integración y E2E (Selenium). | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la gestión segura de citas y solapamientos en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles del equipo para trabajar en US-3 durante el próximo sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-09T18:59:37-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-09; fin: — → 2026-12-22; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-09T18:59:50-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-09T18:59:50-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → Committed | aceptado |
| 2026-12-09T18:59:55-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-09T18:59:56-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → Committed | aceptado |
| 2026-12-09T19:00:00-03:00 | Tech Architect | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-09T19:00:02-03:00 | Tech Architect | cambiar_estado | US-2 | estado: Ready → Committed | aceptado |
| 2026-12-09T19:00:06-03:00 | Dev Ana | crear_registro | US-3 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo de sobrecarga en consultas MySQL por cálculo dinámico de solapamientos con descanso.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T19:00:10-03:00 | Dev Bruno | crear_registro | US-3 | registro R-11: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: sobrecarga de consultas en MySQL al validar solapamiento con descanso si no se indexan correctamente los campos de fecha, hora y modalidad.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T19:00:15-03:00 | Quality Engineer | crear_registro | US-3 | registro R-12: — → {"tipo": "riesgo", "descripcion": "Riesgo de prueba: la validación del solapamiento con descanso activo puede generar falsos positivos si los datos previos de la base no incluyen el campo de descanso.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-09T19:00:50-03:00 | Tech Architect | crear_registro | US-3 | registro R-13: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: la regla de solapamiento que incluye el descanso activo debe aplicarse de forma consistente sobre las citas previas heredadas de la base de datos MySQL, evitando inconsistencias horarias.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T19:00:54-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Configurar la disponibilidad semanal, gestionar las citas con control de solapamiento y manejar los periodos de vacaciones de la psicóloga. | aceptado |
