> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: refinement — 2026-12-31_11-04-40_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-31T11:04:40-03:00
- **Fin**: 2026-12-31T11:18:02-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 118 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas de la agenda | Ready | 2 | 8 | ninguno |
| US-2 | Gestionar el modo vacaciones y periodos de vacaciones | Ready | 3 | 5 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se refinaron y pasaron a estado Ready tres user stories de la Feature F-1: US-1 (Configurar la disponibilidad semanal, 5 story points), US-3 (Gestionar las citas de la agenda, 8 story points) y US-2 (Gestionar el modo vacaciones y periodos de vacaciones, 5 story points), cumpliendo los 10 criterios del DoR.
- Se acordó utilizar Django ORM para la persistencia, aplicar la validación de solapamientos con descansos, definir que el modo vacaciones detiene solo las reservas públicas, confirmar directamente las citas creadas a mano y mantener sin cancelación automática las citas previas afectadas por cambios de disponibilidad o vacaciones.

**Pendiente:**
- Mitigar el riesgo técnico 1 sobre posibles incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.
- Continuar con el refinement o planificación de las siguientes stories del backlog en futuras ceremonias.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

**#2 Product Owner**: P1: decido: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
P2: decido: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
P3: decido: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

# Preguntas abiertas y riesgos
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas en orden de prioridad:
1. **US-1**: Configurar la disponibilidad semanal. Busca permitir a la psicóloga definir duración de sesiones, descansos, turnos y huecos semanales.
2. **US-3**: Gestionar las citas de la agenda. Busca permitir ver, crear, editar y eliminar citas respetando reglas de solapamiento y descansos.
3. **US-2**: Gestionar el modo vacaciones y periodos de vacaciones. Busca permitir a la psicóloga pausar la agenda mediante modo vacaciones o periodos específicos.

### Paso 4 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

**#8 Quality Engineer**: _(pasó)_

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

### Paso 5.1 — Aclaración — US-1

_terminó porque en una vuelta nadie agregó nada_

**#11 Product Owner**: _(pasó)_

**#12 Dev Ana**: _(pasó)_

**#13 Dev Bruno**: _(pasó)_

**#14 Quality Engineer**: Para los criterios de la US-1, propongo los siguientes casos límite y de error a cubrir en las pruebas:
1. Duración de sesión: verificar el comportamiento con los límites exactos (15 y 240 minutos) y valores inválidos (14 y 241 minutos).
2. Descanso: probar con descanso de 0 minutos y de 120 minutos, así como con descansos activos e inactivos.
3. Turnos de atención: verificar el caso en que el cierre de la mañana coincide exactamente con la apertura de la tarde, y casos de error donde la apertura sea posterior al cierre.
4. Días de reserva hacia adelante: verificar los límites de 7 y 365 días, y valores fuera de rango (ej. 6 o 366 días).

**#15 Tech Architect**: Para la US-1, a nivel técnico propongo validar que el cálculo de rejillas maneje correctamente el límite de los huecos cuando la duración y el descanso superan el tiempo disponible del turno, asegurando que no se genere un hueco parcial que rebase el cierre.

**#16 Product Owner**: _(pasó)_

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimasión: 5
Estimación: 5. La lógica para generar la rejilla semanal con duraciones, descansos activos y turnos requiere cálculos precisos y pruebas unitarias exhaustivas, pero entra cómodamente en el sprint.

**#22 Dev Bruno**: Estimación: 5
Justificación: La lógica de generación de rejillas semanales por modalidad con duración y descanso requiere cuidado en los cálculos de tiempo y manejo de turnos de mañana y tarde, además de las pruebas unitarias y de integración necesarias.

**#23 Quality Engineer**: Estimación: 5
Justificación: Incluye la lógica de cálculo de rejillas, reglas de turnos y descansos, validaciones de configuración y las pruebas unitarias e integración correspondientes.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de rejillas horarias con soporte para descansos, persistencia en la base de datos y la interfaz correspondiente con sus validaciones de rangos y límites.

**#25 Dev Ana** (registro): Estimación registrada correctamente en US-1 (5 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#26 Tech Architect**: _(pasó)_

**#27 Dev Ana**: Riesgo R-2 registrado con éxito. Paso.

**#28 Dev Bruno**: _(pasó)_

**#29 Quality Engineer**: Registré el riesgo de calidad R-3 para asegurar la correcta actualización de las rejillas ante cambios de configuración.

**#30 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#31 Dev Ana**: - Criterio 4: cumplido, la story tiene asignados 5 story points y cabe perfectamente en un sprint.
- Criterio 6: cumplido, se identificaron y registraron los riesgos y dependencias técnicas en la base de datos MySQL (registros R-1 y R-2).

**#32 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido porque la story tiene 5 story points asignados y cabe perfectamente en el sprint, y el criterio 6 está cumplido ya que se identificaron y registraron los riesgos técnicos y de compatibilidad con MySQL en los registros R-1 y R-2.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#33 Product Owner**: Para US-1:
- Criterio 1: Está escrita como user story clara (Como psicóloga, quiero definir la duración de mis sesiones...).
- Criterio 2: Tiene prioridad 1 (Critical), acordada y alineada a la Feature.
- Criterio 3: El valor de negocio es asegurar que solo se puedan agendar citas cuando realmente atiende, evitando solapamientos y huecos incorrectos.
- Criterio 9: En la Review quiero ver funcionando el panel de configuración donde la psicóloga ingresa duración, descansos, turnos y días hacia adelante, y cómo se genera y guarda correctamente la rejilla semanal de huecos disponibles.

**#34 Dev Ana**: - Criterio 1: cumplido, está escrita correctamente como user story (rol, acción y valor de negocio).
- Criterio 2: cumplido, tiene prioridad 1 (Critical) definida en el backlog.
- Criterio 3: cumplido, el valor de negocio está claro y entendido por el equipo.
- Criterio 9: cumplido, sabemos perfectamente cómo mostrarlo en la Review demostrando la configuración de duraciones, turnos y la generación de la rejilla de huecos disponibles.

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#35 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-1 como cumplidos.

**#36 Tech Architect**: He registrado el criterio 7 del DoR para US-1 como cumplido.

**#37 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-1 como cumplidos.

**#38 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-1 como cumplidos.

**#39 Scrum Master**: He registrado el criterio 10 del DoR para US-1 como cumplido: hay personas disponibles y capacidad asignada en el equipo para trabajar en la story.

### Paso 5.7 — Ready — US-1

_completo_

**#40 Scrum Master**: US-1 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó porque en una vuelta nadie agregó nada_

**#41 Product Owner**: _(pasó)_

**#42 Dev Ana**: _(pasó)_

**#43 Dev Bruno**: _(pasó)_

**#44 Quality Engineer**: Para los criterios de la US-3, propongo validar los siguientes casos límite y de error:
1. Filtrado y listado: verificar el comportamiento con un rango de fechas inválido (fecha de inicio posterior a la de fin) y cuando la paginación recibe números de página fuera de rango.
2. Creación manual: probar dejando campos obligatorios vacíos (nombre o teléfono) e intentando agendar en un hueco pasado o ya ocupado.
3. Solapamiento con descanso: verificar que una cita nueva que caiga dentro del periodo de descanso de la cita anterior sea correctamente rechazada.

**#45 Tech Architect**: Para la US-3, propongo a nivel técnico verificar que la validación del solapamiento sume correctamente el descanso configurado incluso si la cita existente en la base de datos no tiene guardado explícitamente el intervalo de descanso.

**#46 Product Owner**: _(pasó)_

**#47 Dev Ana**: _(pasó)_

**#48 Dev Bruno**: _(pasó)_

**#49 Quality Engineer**: _(pasó)_

**#50 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#51 Dev Ana**: Estimación: 8. La gestión de citas incluye listado, filtrado, creación manual y validación de solapamientos con descansos, lo que requiere bastante lógica de backend y validaciones rigurosas.

**#52 Dev Bruno**: Estimación: 5
Justificación: Implica manejar CRUD completo de citas, validaciones de solapamiento y descansos, filtrado y paginación con manejo de datos sensibles (teléfono y datos de pacientes), lo cual requiere pruebas exhaustivas.

**#53 Quality Engineer**: Estimación: 8
Justificación: Abarca el CRUD completo de citas, validación compleja de solapamientos con descansos, listados paginados y cobertura exhaustiva de pruebas unitarias y E2E.

**#54 Tech Architect**: Estimación: 8
Justificación: Involucra el listado paginado con filtros, la lógica de validación estricta de huecos y solapamientos con descansos tanto en la creación como en la edición, y las operaciones completas de gestión de citas.

**#55 Dev Ana**: Estiamé 8 porque la lógica de solapamientos con múltiples tipos de descanso, filtrado y creación manual implica bastantes casos de prueba y cuidado en backend, pero 5 también es razonable si reutilizamos servicios existentes.

**#56 Dev Bruno**: Estimé 5 porque entiendo que parte de la lógica base de franjas y descansos se apoya en lo resuelto en US-1, aunque reconozco que las validaciones de solapamiento y el CRUD completo añaden complejidad. Estoy abierto a alinearme con 8 si el equipo considera que el manejo de casos borde y la paginación requieren más esfuerzo de pruebas.

**#57 Quality Engineer**: Me inclino por 8 story points dado que el manejo de solapamientos con descansos y la validación de filtros en diferentes modalidades añaden un riesgo técnico y de pruebas significativo que requiere una cobertura robusta.

**#58 Tech Architect**: Mantengo mi estimación en 8 debido a la complejidad de aplicar la regla de solapamiento con descansos activos tanto en creaciones como en ediciones, además de asegurar que los filtros y la paginación funcionen de manera robusta.

**#59 Dev Ana**: Estimación: 8. Me sumo al consenso del equipo de 8 por la complejidad de la lógica de solapamientos y la cobertura de pruebas requerida.

**#60 Dev Bruno**: Estimación: 8
Justificación: Tras escuchar al equipo, concuerdo en que la validación estricta de solapamientos con descansos y la robustez necesaria en los filtros y la paginación justifican los 8 story points para asegurar una cobertura de pruebas completa.

**#61 Quality Engineer**: Estimación: 8
Justificación: Tras escuchar al equipo y considerando la complejidad de validar los solapamientos de turnos y descansos en el CRUD de citas, confirmo 8 story points para asegurar una cobertura de pruebas completa.

**#62 Tech Architect**: Estimación: 8
Justificación: Tras escuchar al equipo, se confirma que la complejidad de las reglas de solapamiento con descansos, sumada a la gestión y filtrado de citas, justifica los 8 puntos para asegurar una solución robusta y bien testeada.

**#63 Dev Ana** (registro): Estimación registrada correctamente en US-3 (8 story points).

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 8 | 8 |
| Dev Bruno | 5 | 8 |
| Quality Engineer | 8 | 8 |
| Tech Architect | 8 | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#64 Tech Architect**: _(pasó)_

**#65 Dev Ana**: Dependencia R-5 registrada con éxito. Paso.

**#66 Dev Bruno**: _(pasó)_

**#67 Quality Engineer**: Registré la dependencia R-6 respecto a la US-1 para la correcta validación de citas y descansos.

**#68 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#69 Dev Ana**: - Criterio 4: cumplido, la story tiene 8 story points asignados y se ajusta a la capacidad del equipo.
- Criterio 6: cumplido, se identificaron y registraron las dependencias técnicas con US-1 (registros R-4, R-5 y R-6).

**#70 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que la story tiene 8 story points asignados y se ajusta a la capacidad del equipo, y el criterio 6 está cumplido porque las dependencias técnicas y funcionales con US-1 están correctamente identificadas y registradas (R-4, R-5 y R-6).

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#71 Product Owner**: Para US-3:
- Criterio 1: Escrita correctamente como user story (Como psicóloga, quiero ver, crear, editar y eliminar mis citas...).
- Criterio 2: Tiene prioridad 2 (High), definida en el backlog.
- Criterio 3: El valor de negocio es llevar toda la agenda en un solo lugar de manera centralizada y segura.
- Criterio 9: En la Review quiero ver funcionando el listado de citas con filtros y cómo al crear una cita manual se respetan los huecos y se bloquea el solapamiento o descanso.

**#72 Dev Ana**: - Criterio 1: cumplido, está escrita correctamente como user story con rol, acción y valor de negocio.
- Criterio 2: cumplido, tiene prioridad 2 (High) definida en el backlog.
- Criterio 3: cumplido, el valor de negocio de centralizar la agenda en un solo lugar está claro y entendido.
- Criterio 9: cumplido, sabemos perfectamente cómo mostrarlo en la Review demostrando el listado filtrado, la creación manual y la validación de solapamientos con descansos.

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#73 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-3 como cumplidos.

**#74 Tech Architect**: He registrado el criterio 7 del DoR para US-3 como cumplido.

**#75 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-3 como cumplidos.

**#76 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-3 como cumplidos.

**#77 Scrum Master**: He registrado el criterio 10 del DoR para US-3 como cumplido: hay personas disponibles y capacidad asignada en el equipo para trabajar en la story.

### Paso 5.7 — Ready — US-3

_completo_

**#78 Scrum Master**: US-3 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó porque en una vuelta nadie agregó nada_

**#79 Product Owner**: _(pasó)_

**#80 Dev Ana**: _(pasó)_

**#81 Dev Bruno**: _(pasó)_

**#82 Quality Engineer**: Para la US-2, propongo validar los siguientes casos límite y de error:
1. Para el modo vacaciones, probar ingresando un mensaje opcional que supere los 500 caracteres (por ejemplo, 501 caracteres) para verificar que el sistema rechace o trunque correctamente.
2. Para el periodo de vacaciones, probar ingresando un periodo con la fecha de inicio igual a la fecha de fin (mismo día), y verificar si el sistema lo permite o exige una duración mínima.

**#83 Tech Architect**: Para la US-2, propongo a nivel técnico validar que la activación del modo vacaciones bloquee de manera transaccional la generación de nuevos huecos en la rejilla, y que las citas preexistentes dentro del periodo vacacional disparen la notificación correspondiente sin corromper el estado de la agenda.

**#84 Product Owner**: _(pasó)_

**#85 Dev Ana**: _(pasó)_

**#86 Dev Bruno**: _(pasó)_

**#87 Quality Engineer**: _(pasó)_

**#88 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#89 Dev Ana**: Estimación: 5. La gestión de vacaciones y modo vacaciones requiere bloquear la generación de huecos y manejar notificaciones o alertas en citas existentes, lo cual es moderadamente complejo.

**#90 Dev Bruno**: Estimación: 3
Justificación: Implementar la activación de vacaciones y la validación de rangos de fechas es una tarea acotada y sencilla que reutiliza la lógica de disponibilidad.

**#91 Quality Engineer**: Estimación: 3
Justificación: Es una funcionalidad acotada de gestión de vacaciones y validación de rangos de fechas, con baja complejidad y pruebas sencillas de integración.

**#92 Tech Architect**: Estimación: 5
Justificación: Implica la implementación del modelo de periodos vacacionales, la lógica para bloquear la generación de huecos y la gestión de avisos para citas existentes, con una complejidad moderada.

**#93 Dev Ana**: Estimé 5 porque el bloqueo transaccional de huecos y la gestión de notificaciones sobre citas existentes durante las vacaciones requieren un cuidado especial y pruebas exhaustivas, pero 3 es defendible si la lógica de notificaciones es simple.

**#94 Dev Bruno**: Estimé 3 porque considero que el alcance principal es la activación del estado y la validación de las fechas; sin embargo, comprendo el punto de Dev Ana sobre la complejidad del bloqueo transaccional de huecos y las notificaciones, por lo que estoy abierto a evaluar un 5 si el impacto en los flujos existentes es mayor al previsto.

**#95 Quality Engineer**: Mantengo mi estimación en 3 story points, ya que los flujos de activación y validación de rangos son directos, aunque coincido en que debemos asegurar una buena cobertura de pruebas para el impacto en la agenda.

**#96 Tech Architect**: Mantengo mi estimación en 5 debido a la complejidad de asegurar que el bloqueo de los periodos de vacaciones interactúe correctamente con el generador de rejillas de US-1 y la gestión de citas de US-3 sin introducir efectos colaterales.

**#97 Dev Ana**: Estimación: 5. Me mantengo en 5 por la interacción con las rejillas y citas ya existentes, asegurando que la integración sea robusta.

**#98 Dev Bruno**: Estimación: 5
Justificación: Para asegurar una integración limpia y robusta con las dependencias de US-1 y US-3 al bloquear los huecos y manejar las excepciones, considero adecuado subir a 5 story points.

**#99 Quality Engineer**: Estimación: 5
Justificación: Para alinearnos con la complejidad técnica del bloqueo transaccional y la interacción con los huecos de la agenda, subo a 5 story points asegurando la cobertura de pruebas requerida.

**#100 Tech Architect**: Estimación: 5
Justificación: Para mantener la consistencia con la integración entre la disponibilidad (US-1) y las citas (US-3), un esfuerzo de 5 puntos asegura el cuidado necesario en la validación e impacto de los periodos vacacionales.

**#101 Dev Ana** (registro): Estimación registrada correctamente en US-2 (5 story points).

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 5 | 5 |
| Dev Bruno | 3 | 5 |
| Quality Engineer | 3 | 5 |
| Tech Architect | 5 | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#102 Tech Architect**: _(pasó)_

**#103 Dev Ana**: Dependencia R-8 registrada con éxito. Paso.

**#104 Dev Bruno**: _(pasó)_

**#105 Quality Engineer**: Registré el riesgo de calidad R-9 asociado a US-2 para mitigar posibles conflictos con citas agendadas durante los periodos vacacionales.

**#106 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#107 Dev Ana**: - Criterio 4: cumplido, la story tiene 5 story points asignados y se ajusta a la capacidad del equipo.
- Criterio 6: cumplido, las dependencias externas y técnicas con US-1 y US-3 están debidamente identificadas y registradas (R-7 y R-8).

**#108 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que la story tiene 5 story points asignados y se ajusta a la capacidad del sprint, y el criterio 6 está cumplido porque las dependencias técnicas con US-1 y US-3 se encuentran identificadas y registradas (R-7 y R-8).

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#109 Product Owner**: Para US-2:
- Criterio 1: Escrita correctamente como user story (Como psicóloga, quiero poder parar la agenda cuando no atiendo...).
- Criterio 2: Tiene prioridad 3 (Medium), definida en el backlog.
- Criterio 3: El valor de negocio es pausar la disponibilidad o programar vacaciones para evitar reservas en momentos en que no se brinda atención.
- Criterio 9: En la Review quiero ver funcionando la activación del modo vacaciones y el registro de periodos vacacionales bloqueando los huecos de la agenda.

**#110 Dev Ana**: - Criterio 1: cumplido, está redactada como user story con rol, acción y valor.
- Criterio 2: cumplido, tiene prioridad 3 (Medium) en el tablero.
- Criterio 3: cumplido, el valor de negocio de pausar la agenda y evitar reservas en vacaciones está claro.
- Criterio 9: cumplido, sabemos perfectamente cómo mostrar en la Review la activación del modo vacaciones y el bloqueo de huecos vacacionales.

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#111 Quality Engineer**: He registrado los criterios 5 y 8 del DoR para US-2 como cumplidos.

**#112 Tech Architect**: He registrado el criterio 7 del DoR para US-2 como cumplido.

**#113 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-2 como cumplidos.

**#114 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-2 como cumplidos.

**#115 Scrum Master**: He registrado el criterio 10 del DoR para US-2 como cumplido: hay personas disponibles y capacidad asignada en el equipo para trabajar en la story.

### Paso 5.7 — Ready — US-2

_completo_

**#116 Scrum Master**: US-2 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#117 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

# Preguntas abiertas y riesgos
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 7 — Cierre

_completo_

**#118 Scrum Master**: **Decisiones:**
- Se refinaron y pasaron a estado Ready tres user stories de la Feature F-1: US-1 (Configurar la disponibilidad semanal, 5 story points), US-3 (Gestionar las citas de la agenda, 8 story points) y US-2 (Gestionar el modo vacaciones y periodos de vacaciones, 5 story points), cumpliendo los 10 criterios del DoR.
- Se acordó utilizar Django ORM para la persistencia, aplicar la validación de solapamientos con descansos, definir que el modo vacaciones detiene solo las reservas públicas, confirmar directamente las citas creadas a mano y mantener sin cancelación automática las citas previas afectadas por cambios de disponibilidad o vacaciones.

**Pendiente:**
- Mitigar el riesgo técnico 1 sobre posibles incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.
- Continuar con el refinement o planificación de las siguientes stories del backlog en futuras ceremonias.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-1 está redactada correctamente con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-1 tiene prioridad 1 (Critical) definida y alineada en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-1 está explicado y entendido para asegurar que solo se agenden citas en horarios de atención válidos. | Dev Ana |
| 4 | sí | La story US-1 tiene 5 story points asignados y cabe adecuadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-1 son claros, testeables e incluyen escenarios de éxito y validación de rangos límite. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos externos e internos de US-1 están identificados y registrados en el tablero (riesgos R-1 y R-2). | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido mediante servicios dedicados en Django para el cálculo de rejillas, descansos y persistencia con MySQL. | Tech Architect |
| 8 | sí | El equipo de calidad y desarrollo tiene claros los casos de prueba para validar rejillas, duraciones y descansos con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo y el PO saben exactamente cómo mostrar US-1 en la Review demostrando la configuración de disponibilidad y rejillas. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-1 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas de la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-3 está correctamente redactada como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-3 tiene prioridad 2 (High) definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-3 está explicado y entendido para centralizar la gestión de citas de la psicóloga. | Dev Ana |
| 4 | sí | La story US-3 cuenta con 8 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 cubren filtros, creación manual y validación de solapamientos con descansos de forma clara y testeable. | Quality Engineer |
| 6 | sí | Las dependencias técnicas y funcionales de US-3 con US-1 están debidamente identificadas y registradas en el tablero mediante los registros R-4, R-5 y R-6. | Dev Bruno |
| 7 | sí | Se cuenta con un enfoque técnico claro basado en validación de solapamientos con descansos mediante el ORM de Django y servicios dedicados para la gestión de citas. | Tech Architect |
| 8 | sí | El equipo cuenta con estrategia de pruebas para el CRUD de citas y validación de solapamientos con pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo y el PO saben cómo demostrar US-3 en la Review mediante el listado filtrado y la creación de citas respetando descansos. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-3 durante el sprint. | Scrum Master |

### US-2 — Gestionar el modo vacaciones y periodos de vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story US-2 está redactada correctamente como user story especificando rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | La story US-2 tiene asignada la prioridad 3 (Medium) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de US-2 está claro y entendido para pausar la agenda y evitar reservas durante ausencias. | Dev Ana |
| 4 | sí | La story US-2 cuenta con 5 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 especifican claramente el comportamiento del modo vacaciones y la validación de rangos de fechas, permitiendo pruebas deterministas. | Quality Engineer |
| 6 | sí | Las dependencias técnicas de US-2 con US-1 y US-3 están debidamente identificadas y registradas en el tablero mediante los registros R-7 y R-8. | Dev Bruno |
| 7 | sí | Se ha definido el enfoque técnico para integrar los periodos de vacaciones con el motor de disponibilidad de US-1 y las validaciones transaccionales. | Tech Architect |
| 8 | sí | El equipo tiene definida la estrategia de pruebas de integración y validación de estados vacacionales con pytest. | Quality Engineer |
| 9 | sí | El equipo sabe cómo demostrar US-2 en la Review mostrando la activación del modo vacaciones y el bloqueo de huecos. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-2 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-31T11:04:57-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-31T11:04:59-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-31T11:05:07-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-31T11:06:23-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-31T11:06:27-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Verificar compatibilidad del esquema de base de datos MySQL existente para la persistencia de la configuración de disponibilidad y descansos.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:06:31-03:00 | Dev Ana | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Validar compatibilidad del modelo de disponibilidad con la estructura de la base de datos MySQL existente.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:06:35-03:00 | Quality Engineer | crear_registro | US-1 | registro R-3: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: validar que los cambios en la configuración de duración y descanso actualicen correctamente las rejillas sin dejar huecos inconsistentes o solapados.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-31T11:07:58-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-1 son claros, testeables e incluyen escenarios de éxito y validación de rangos límite.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:07:59-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo de calidad y desarrollo tiene claros los casos de prueba para validar rejillas, duraciones y descansos con pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:08:04-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido mediante servicios dedicados en Django para el cálculo de rejillas, descansos y persistencia con MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-31T11:08:08-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story US-1 está redactada correctamente con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:10-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La story US-1 tiene prioridad 1 (Critical) definida y alineada en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:11-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio de US-1 está explicado y entendido para asegurar que solo se agenden citas en horarios de atención válidos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:13-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben exactamente cómo mostrar US-1 en la Review demostrando la configuración de disponibilidad y rejillas.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:19-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-1 tiene 5 story points asignados y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:20-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos externos e internos de US-1 están identificados y registrados en el tablero (riesgos R-1 y R-2).", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:08:25-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-1 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-31T11:08:28-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-31T11:10:16-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-31T11:10:22-03:00 | Tech Architect | crear_registro | US-3 | registro R-4: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica de US-1: la gestión de citas en US-3 requiere que el modelo de disponibilidad y cálculo de huecos esté implementado.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:10:26-03:00 | Dev Ana | crear_registro | US-3 | registro R-5: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: requiere que US-1 (configuración de disponibilidad y rejillas) esté implementada y disponible para validar los huecos y descansos al gestionar citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:10:30-03:00 | Quality Engineer | crear_registro | US-3 | registro R-6: — → {"tipo": "dependencia", "descripcion": "Dependencia funcional con US-1: la gestión y validación de citas requiere que la configuración de disponibilidad y descansos esté implementada y disponible.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-31T11:11:49-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 cubren filtros, creación manual y validación de solapamientos con descansos de forma clara y testeable.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:11:50-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo cuenta con estrategia de pruebas para el CRUD de citas y validación de solapamientos con pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:11:54-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Se cuenta con un enfoque técnico claro basado en validación de solapamientos con descansos mediante el ORM de Django y servicios dedicados para la gestión de citas.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-31T11:11:58-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story US-3 está correctamente redactada como user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:00-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La story US-3 tiene prioridad 2 (High) definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:01-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio de US-3 está explicado y entendido para centralizar la gestión de citas de la psicóloga.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:03-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo y el PO saben cómo demostrar US-3 en la Review mediante el listado filtrado y la creación de citas respetando descansos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:23-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-3 cuenta con 8 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:24-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas y funcionales de US-3 con US-1 están debidamente identificadas y registradas en el tablero mediante los registros R-4, R-5 y R-6.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:12:28-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-3 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-31T11:12:32-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-31T11:14:28-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 5 | aceptado |
| 2026-12-31T11:14:32-03:00 | Tech Architect | crear_registro | US-2 | registro R-7: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica de US-1 y US-3: la gestión de vacaciones requiere que el modelo de disponibilidad y el sistema de citas estén operativos para bloquear huecos y notificar adecuadamente.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:14:35-03:00 | Dev Ana | crear_registro | US-2 | registro R-8: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica con US-1 y US-3: la gestión de vacaciones necesita integrarse con el cálculo de disponibilidad y el bloqueo de citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-31T11:15:48-03:00 | Quality Engineer | crear_registro | US-2 | registro R-9: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: posibles solapamientos imprevistos entre los periodos de vacaciones y citas ya agendadas si no se limpian o notifican correctamente.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-31T11:16:01-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 especifican claramente el comportamiento del modo vacaciones y la validación de rangos de fechas, permitiendo pruebas deterministas.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:16:03-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene definida la estrategia de pruebas de integración y validación de estados vacacionales con pytest.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-31T11:16:23-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Se ha definido el enfoque técnico para integrar los periodos de vacaciones con el motor de disponibilidad de US-1 y las validaciones transaccionales.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-31T11:16:28-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story US-2 está redactada correctamente como user story especificando rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:16:30-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La story US-2 tiene asignada la prioridad 3 (Medium) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:16:32-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio de US-2 está claro y entendido para pausar la agenda y evitar reservas durante ausencias.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:16:34-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo demostrar US-2 en la Review mostrando la activación del modo vacaciones y el bloqueo de huecos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-31T11:16:39-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-2 cuenta con 5 story points asignados y se ajusta correctamente a la capacidad del equipo para este sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:16:41-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas de US-2 con US-1 y US-3 están debidamente identificadas y registradas en el tablero mediante los registros R-7 y R-8.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-31T11:17:51-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada en el equipo para trabajar en US-2 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-31T11:17:56-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
