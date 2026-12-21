# Acta: planning — 2026-12-08_11-55-21_planning

## Datos de la corrida

- **Ceremonia**: planning
- **Objetivo**: Crear el sprint con su capacity, que el Dev Team tome stories listas hasta lo que entra en esa capacity, acordar el sprint goal y registrar los riesgos y dependencias del sprint.
- **Inicio**: 2026-12-08T11:55:21-03:00
- **Fin**: 2026-12-08T11:58:40-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 50 turnos por ceremonia; vueltas por discusión (Compuerta y faltantes: 1, Sprint goal, riesgos y dependencias: 1)
- **Turnos usados**: 18 de 50
- **Cómo terminó**: completa
- **Cadena**: 2026-12-08_11-21-34_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | In Progress | 1 | 5 | ninguno |
| US-2 | Vacaciones | In Progress | 3 | 5 | ninguno |
| US-3 | Gestionar las citas | In Progress | 2 | 8 | ninguno |

## Compuerta

3 de 3 candidatas en Ready (100 %): se cumplió (umbral: más del 90 %).

## Sprint

- **A crear**: Sprint 1, del 2026-12-08 al 2026-12-21, capacity 24
- **Sprint**: S-1
- **Capacity**: 24
- **Comprometido**: 18
- **Sprint goal**: Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones.

| Story | Título | Story points | Excepción DoR |
|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 | no |
| US-3 | Gestionar las citas | 8 | no |
| US-2 | Vacaciones | 5 | no |

Tomas del pull:

| Agente | Story | Resultado | Motivo |
|---|---|---|---|
| Dev Ana | US-1 | aceptada | — |
| Dev Bruno | US-3 | aceptada | — |
| Quality Engineer | US-2 | aceptada | — |

## Decisiones y pendiente

### Decisiones
- **Compuerta:** Se cumplió el 100 % (3 de 3 candidatas en Ready), superando el umbral del 90 %.
- **Sprint creado:** Se creó el Sprint 1 (S-1) del 2026-12-08 al 2026-12-21, con una capacidad de 24 story points.
- **Compromiso:** El equipo tomó US-1 (5 SP), US-3 (8 SP) y US-2 (5 SP), sumando un total de 18 story points comprometidos (quedando 6 SP disponibles). Todas se encuentran en estado *In Progress*.
- **Sprint Goal:** "Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones."
- **Riesgos y Dependencias:** Se registraron riesgos técnicos relacionados con la latencia por cifrado de datos personales (AES-256) y validaciones concurrentes.

### Pendiente
- Ninguna pregunta abierta ni tarea pendiente para iniciar la ejecución del desarrollo de las user stories en el Sprint 1.

## Conversación

### Paso 1 — Compuerta y faltantes

_terminó por su límite de vueltas_

**#1 Scrum Master**: El 100 % de las candidatas (3 de 3) está en Ready, por lo que se cumple ampliamente el umbral exigido de más del 90 %. Podemos avanzar con la creación del sprint.

**#2 Product Owner**: _(pasó)_

### Paso 2 — Creación del sprint

_completo_

**#3 Scrum Master**: Se ha creado correctamente el sprint S-1 (Sprint 1) con fecha de inicio 2026-12-08, fin 2026-12-21 y una capacity de 24 story points.

### Paso 3 — Objetivo y candidatas

_completo_

**#4 Product Owner**: El objetivo de este primer sprint es poner en marcha el núcleo operativo de la psicóloga: su disponibilidad y la gestión completa de sus citas.

Candidatas en orden de prioridad:
- US-1 (Configurar la disponibilidad semanal, 5 SP): Es el cimiento; define cuándo atiende y habilita los huecos de reserva.
- US-3 (Gestionar las citas, 8 SP): Permite llevar la agenda diaria y crear o modificar citas respetando los huecos.
- US-2 (Vacaciones, 5 SP): Permite pausar la agenda y bloquear periodos de descanso.

### Paso 4 — Pull

_completo_

**#5 Dev Ana**: Tomo: US-1

**#6 Dev Ana** (registro): US-1 asignada y movida a In Progress.

**#7 Dev Bruno**: Tomo: US-3

**#8 Dev Bruno** (registro): US-3 asignada al sprint S-1 y movida a In Progress.

**#9 Quality Engineer**: Tomo: US-2

**#10 Quality Engineer** (registro): _(pasó)_

### Paso 5 — Sprint goal, riesgos y dependencias

_terminó por su límite de vueltas_

**#11 Product Owner**: Sprint goal propuesto: "Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones."

Como riesgo de negocio, agrego que es fundamental asegurar que los avisos de reconfiguración de huecos en US-1 sean sumamente claros para evitar errores en la agenda.

**#12 Dev Ana**: Registré el riesgo técnico (R-14) asociado a US-1 sobre la latencia por cifrado. ¡Vamos con todo con este sprint goal!

**#13 Dev Bruno**: El sprint goal es sólido y cubre los pilares de la agenda. Registré el riesgo R-15 en US-3 respecto a la latencia por el cifrado AES-256 en las consultas concurrentes y validaciones de solapamiento.

**#14 Quality Engineer**: _(pasó)_

**#15 Tech Architect**: El sprint goal propuesto es sólido y abarca correctamente las tres stories priorizadas. Respecto a la arquitectura, he registrado el riesgo técnico R-17 en US-3 vinculado al impacto del cifrado de datos personales en las validaciones concurrentes de citas para mitigarlo preventivamente durante el desarrollo.

**#16 Scrum Master**: _(pasó)_

### Paso 6 — Registro del sprint goal

_completo_

**#17 Scrum Master**: Se ha registrado exitosamente el Sprint Goal en el sprint S-1.

### Paso 7 — Cierre

_completo_

**#18 Scrum Master**: ### Decisiones
- **Compuerta:** Se cumplió el 100 % (3 de 3 candidatas en Ready), superando el umbral del 90 %.
- **Sprint creado:** Se creó el Sprint 1 (S-1) del 2026-12-08 al 2026-12-21, con una capacidad de 24 story points.
- **Compromiso:** El equipo tomó US-1 (5 SP), US-3 (8 SP) y US-2 (5 SP), sumando un total de 18 story points comprometidos (quedando 6 SP disponibles). Todas se encuentran en estado *In Progress*.
- **Sprint Goal:** "Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones."
- **Riesgos y Dependencias:** Se registraron riesgos técnicos relacionados con la latencia por cifrado de datos personales (AES-256) y validaciones concurrentes.

### Pendiente
- Ninguna pregunta abierta ni tarea pendiente para iniciar la ejecución del desarrollo de las user stories en el Sprint 1.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story tiene formato estándar de user story con rol, objetivo y valor de negocio bien definidos. | Dev Ana |
| 2 | sí | La prioridad está definida claramente como 1-Critical en el backlog de la feature F-1. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre disponibilidad y gestión de huecos fueron explicados por el PO y entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación son claros, estructurados en formato Dado/Cuando/Entonces e incluyen validaciones y casos límite testeables. | Quality Engineer |
| 6 | sí | Se identificaron las dependencias técnicas internas con la base de datos MySQL y encriptación de datos sensibles. | Dev Ana |
| 7 | sí | Se cuenta con una solución técnica clara de alto nivel basada en arquitectura modular Django/Python y almacenamiento seguro en MySQL. | Tech Architect |
| 8 | sí | El equipo comprende la estrategia de pruebas, abarcando pytest para la lógica y Selenium para la interfaz del panel. | Quality Engineer |
| 9 | sí | El equipo comprende cómo demostrar la funcionalidad en la Review mostrando la configuración de turnos y la rejilla interactiva. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado de desarrollo, arquitectura, testing y producto para abordar la US-1. | Scrum Master |

### US-2 — Vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-2 tiene formato estándar de user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida claramente como 3 en el backlog de la feature F-1. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre el paro de agenda y vacaciones fueron explicados por el PO y entendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación de US-2 son claros, testeables y cubren los casos principales, de error y de conflicto con citas. | Quality Engineer |
| 6 | sí | Se identificó la dependencia técnica de US-2 con US-1 (disponibilidad semanal) para aplicar los bloqueos correctamente. | Dev Ana |
| 7 | sí | Se cuenta con una solución técnica de alto nivel para la gestión de vacaciones y su impacto en la disponibilidad. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear la gestión de vacaciones, los solapamientos y el recálculo de disponibilidad mediante pruebas automatizadas. | Quality Engineer |
| 9 | sí | El equipo comprende cómo demostrar la gestión de vacaciones y su impacto en la agenda durante la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado para desarrollar y verificar la historia de vacaciones US-2. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-3 cumple con el formato estándar de user story (rol, acción y valor de negocio). | Dev Ana |
| 2 | sí | La prioridad está definida claramente como 2 en el backlog de la feature F-1. | Dev Ana |
| 3 | sí | Los atributos de negocio sobre el flujo de citas y protección de datos fueron explicados por el PO y comprendidos por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 8 story points, tamaño adecuado para completarse en un sprint. | Dev Ana |
| 5 | sí | Los criterios de aceptación de US-3 están redactados en formato Dado/Cuando/Entonces, cubriendo CRUD, solapamientos, descansos y protección de datos sensibles. | Quality Engineer |
| 6 | sí | Se identificó la dependencia técnica con la disponibilidad semanal (US-1) y la infraestructura de base de datos MySQL con cifrado AES-256. | Dev Ana |
| 7 | sí | Se cuenta con una solución técnica de alto nivel para la gestión de citas y validación de solapamientos con descansos. | Tech Architect |
| 8 | sí | El equipo comprende la estrategia de pruebas, abarcando validaciones de concurrencia, enmascaramiento y pruebas con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo comprende cómo demostrar la gestión de citas, validación de solapamientos y protección de datos en la Review. | Dev Ana |
| 10 | sí | El equipo cuenta con el staffing adecuado para desarrollar y probar la gestión de citas de US-3. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-08T11:55:49-03:00 | Scrum Master | crear_sprint | S-1 | nombre: — → Sprint 1; inicio: — → 2026-12-08; fin: — → 2026-12-21; capacity: — → 24; sprint_goal: — → — | aceptado |
| 2026-12-08T11:56:31-03:00 | Dev Ana | asignar_sprint | US-1 | sprint: — → S-1 | aceptado |
| 2026-12-08T11:56:41-03:00 | Dev Ana | cambiar_estado | US-1 | estado: Ready → In Progress | aceptado |
| 2026-12-08T11:57:00-03:00 | Dev Bruno | asignar_sprint | US-3 | sprint: — → S-1 | aceptado |
| 2026-12-08T11:57:06-03:00 | Dev Bruno | cambiar_estado | US-3 | estado: Ready → In Progress | aceptado |
| 2026-12-08T11:57:15-03:00 | Quality Engineer | asignar_sprint | US-2 | sprint: — → S-1 | aceptado |
| 2026-12-08T11:57:16-03:00 | Quality Engineer | cambiar_estado | US-2 | estado: Ready → In Progress | aceptado |
| 2026-12-08T11:57:20-03:00 | Product Owner | crear_registro | US-1 | registro R-13: — → {"tipo": "riesgo", "descripcion": "Riesgo de negocio: Posible confusión de la psicóloga si cambia la duración de la sesión y debe reconfigurar los huecos manuales sin previo aviso visual claro.", "responsable": "po", "estado": "abierto"} | aceptado |
| 2026-12-08T11:57:32-03:00 | Dev Ana | crear_registro | US-1 | registro R-14: — → {"tipo": "riesgo", "descripcion": "Riesgo de latencia adicional por el cifrado AES-256 en consultas frecuentes de configuración y citas", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:57:49-03:00 | Dev Bruno | crear_registro | US-3 | registro R-15: — → {"tipo": "riesgo", "descripcion": "Posible latencia adicional en consultas concurrentes de gestión de citas y validación de solapamientos debido al cifrado AES-256 en base de datos.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:57:54-03:00 | Quality Engineer | crear_registro | US-2 | registro R-16: — → {"tipo": "riesgo", "descripcion": "Riesgo de prueba: validar que el recálculo automático de disponibilidad al registrar o eliminar periodos de vacaciones en US-2 no deje huecos inconsistentes o corrompidos en la agenda semanal.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-08T11:58:07-03:00 | Tech Architect | crear_registro | US-3 | registro R-17: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: Posible impacto en el rendimiento de consultas y validaciones concurrentes de citas (US-3) debido al cifrado AES-256 en columnas de datos personales.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:58:32-03:00 | Scrum Master | editar_sprint | S-1 | sprint_goal: — → Implementar el núcleo de la agenda de la psicóloga permitiendo configurar la disponibilidad, gestionar citas sin solapamientos y activar el modo vacaciones. | aceptado |
