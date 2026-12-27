> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: refinement — 2026-12-27_11-30-30_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-27T11:30:30-03:00
- **Fin**: 2026-12-27T11:43:14-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 118 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-27_11-28-53_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas | Ready | 2 | 8 | ninguno |
| US-2 | Vacaciones | Ready | 3 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se completó el Definition of Ready (DoR) y se pasaron a **Ready** las tres user stories analizadas en la ceremonia:
  - **US-1** (Configurar la disponibilidad semanal) con 5 story points.
  - **US-3** (Gestionar las citas) con 8 story points.
  - **US-2** (Vacaciones) con 3 story points.
- Se acordó que el modo vacaciones detiene las reservas públicas pero permite citas manuales de la psicóloga (quedando como "confirmada"), y que las citas afectadas por cambios de disponibilidad o vacaciones generan advertencias para su gestión manual.

**Pendiente**
- Ninguna user story pendiente en esta ceremonia; todas alcanzaron el estado Ready para el próximo Sprint Planning.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: _(pasó)_

**#2 Product Owner**: P1: decido: el modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga puede seguir creando citas a mano en el panel si lo necesita.
P2: decido: una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que fue acordada y registrada por ella misma.
P3: decido: las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni cancelan automáticamente, pero la psicóloga recibe una advertencia para que las revise y gestione manualmente si corresponde.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga puede seguir creando citas a mano en el panel si lo necesita.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que fue acordada y registrada por ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni cancelan automáticamente, pero la psicóloga recibe una advertencia para que las revise y gestione manualmente si corresponde.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas para el refinamiento:

- **US-1 (Prioridad 1)**: Configurar la disponibilidad semanal. Permite a la psicóloga definir duración de sesiones, descansos, turnos y huecos semanales.
- **US-3 (Prioridad 2)**: Gestionar las citas. Permite listar, crear, editar y eliminar citas respetando reglas de huecos y solapamientos.
- **US-2 (Prioridad 3)**: Vacaciones. Permite activar modo vacaciones y agregar periodos de descanso para pausar la agenda.

Todas han sido pasadas a Refining.

### Paso 4 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

**#8 Quality Engineer**: _(pasó)_

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

### Paso 5.1 — Aclaración — US-1

_terminó por su límite de vueltas_

**#11 Product Owner**: _(pasó)_

**#12 Dev Ana**: Todo claro por mi parte. La descripción y los criterios cubren perfectamente el cálculo de huecos y la interfaz de configuración.

**#13 Dev Bruno**: _(pasó)_

**#14 Quality Engineer**: Para la US-1 (Configurar la disponibilidad semanal), propongo los siguientes casos límite y de error para los criterios de aceptación:
1. **Duración fuera de rango**: probar ingresando 14 minutos y 241 minutos (debe mostrar error al no cumplir el rango de 15 a 240).
2. **Turnos superpuestos o inválidos**: probar configurando la tarde con apertura anterior al cierre de la mañana, o cierre anterior a la apertura.
3. **Cambio de configuración sin remarcar**: verificar que si se modifica la duración o el descanso, se muestre el aviso correspondiente indicando que se deben revisar y remarcar los huecos.

**#15 Tech Architect**: Para la US-1, como caso límite técnico sugiero verificar el comportamiento del cálculo de huecos cuando el turno de atención no es divisible exactamente por la suma de "duración + descanso", asegurando que el último hueco que supera el cierre del turno se descarte correctamente.

**#16 Product Owner**: Actualicé los criterios de aceptación de la US-1 para incorporar los casos límite y de error propuestos por el QE y el TA (validación de rangos de duración, coherencia de turnos, aviso de reconfiguración y descarte de huecos fuera del horario).

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 3
Justificación: Implica implementar el formulario de configuración, la lógica de cálculo de huecos semanales con descansos, el almacenamiento y las validaciones de rangos y turnos, con sus respectivas pruebas unitarias y de integración. Entra cómodamente en un sprint.

**#22 Dev Bruno**: Estimación: 8
Justificación: Implica implementar la lógica compleja de cálculo de rejilla semanal con turnos, duraciones y descansos diferenciados, gestión de huecos y las validaciones de casos límite. Es una story robusta pero entra en el sprint.

**#23 Quality Engineer**: Estimación: 5
Justificación: Requiere implementar la lógica de cálculo de huecos con duraciones y descansos variables, validaciones de turnos, rejilla semanal interactiva y la cobertura completa de pruebas unitarias, de integración y E2E.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos con descanso activo, la interfaz de configuración en Django, validaciones de rangos y turnos, y sus respectivas pruebas unitarias y E2E.

**#25 Dev Ana**: Estimé 3 porque la lógica matemática para calcular los huecos a partir de la apertura, duración y descanso es sencilla en Python, y la interfaz en Django es directa. Pero pensándolo bien, contemplar todos los casos límite de solapamiento de turnos, el aviso cuando se cambia la configuración y asegurar una buena cobertura de pruebas unitarias e integración (pytest) requiere algo más de esfuerzo. Subo mi estimación a 5 para cubrirlo con tranquilidad.

**#26 Dev Bruno**: Estimé 8 porque debemos implementar la lógica de cálculo de huecos considerando turnos separados, descansos opcionales, validaciones de rangos y el sistema de advertencias cuando se modifica la configuración, además de asegurar las pruebas unitarias e integración en pytest y las pruebas E2E con Selenium. Aun así, si el equipo acuerda 5, me alineo.

**#27 Quality Engineer**: Mantuve mi estimación en 5 porque la complejidad algorítmica para generar los huecos y descartar los sobrantes es moderada, y abarca un esfuerzo razonable contemplando la implementación y las pruebas automatizadas (unitarias, integración y Selenium).

**#28 Tech Architect**: Me mantengo en 5: la lógica de generación de huecos y las validaciones son claras, pero el esfuerzo de asegurar la cobertura completa con pytest y Selenium justifica los 5 puntos.

**#29 Dev Ana**: Estimación: 5
Justificación: El equipo confluyó en 5 puntos, lo cual cubre perfectamente tanto la implementación de la lógica de huecos en Python/Django como las pruebas automatizadas necesarias.

**#30 Dev Bruno**: Estimación: 5
Justificación: Me alineo con el consenso del equipo en 5 puntos, considerando que la complejidad algorítmica y la cobertura de pruebas requerida (pytest y Selenium) están bien cubiertas con este puntaje.

**#31 Quality Engineer**: Estimación: 5
Justificación: Acordado por todo el equipo en 5 puntos, contemplando el desarrollo, las validaciones de límites y la cobertura de pruebas requerida.

**#32 Tech Architect**: Estimación: 5
Justificación: Acordado en 5 puntos tras considerar el esfuerzo de desarrollo y pruebas con pytest y Selenium.

**#33 Dev Ana** (registro): He registrado 5 story points para la US-1 en el tablero.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 3 | 5 |
| Dev Bruno | 8 | 5 |
| Quality Engineer | 5 | 5 |
| Tech Architect | 5 | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#34 Tech Architect**: _(pasó)_

**#35 Dev Ana**: _(pasó)_

**#36 Dev Bruno**: _(pasó)_

**#37 Quality Engineer**: Registré el riesgo de calidad R-2 para asegurar la validación del cálculo de huecos y descarte de excedentes mediante pruebas automatizadas.

**#38 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#39 Dev Ana**: Criterio 4: cumplido (la story tiene asignados 5 story points y es adecuada para un sprint). Criterio 6: cumplido (las dependencias y riesgos técnicos ya fueron identificados y registrados).

**#40 Dev Bruno**: _(pasó)_

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#41 Product Owner**: Para la US-1 (Configurar la disponibilidad semanal):
- Criterio 1: Está escrita claramente como user story con el rol de psicóloga, la acción de configurar parámetros y huecos, y su valor.
- Criterio 2: Su prioridad está definida en 1 (Critical) en el backlog.
- Criterio 3: El valor de negocio es asegurar que la psicóloga controle con precisión sus horarios de atención, evitando solapes y huecos inválidos antes de abrir el sistema a las reservas de los pacientes.
- Criterio 9 (Review): En la Review quiero ver funcionando en vivo el panel de configuración, definiendo duración y descansos (tanto online como presencial), configurando los turnos de mañana y tarde, visualizando la rejilla semanal generada y comprobando el mensaje de aviso al modificar los parámetros.

**#42 Dev Ana**: - Criterio 1: Cumplido. La historia tiene definido correctamente el rol, la acción y el valor de negocio.
- Criterio 2: Cumplido. La prioridad está correctamente establecida en 1 en el tablero.
- Criterio 3: Cumplido. Entendemos perfectamente que el valor es garantizar que los huecos de atención sean exactos para evitar cruces con las reservas de pacientes.
- Criterio 9: Cumplido. En la Review le mostraremos en vivo la interfaz del panel de configuración con el cálculo automático de los huecos semanales, las validaciones de error y la prueba de los avisos al cambiar la duración o el descanso.

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#43 Quality Engineer**: Registré los criterios 5 y 8 del DoR de la US-1 como cumplidos.

**#44 Tech Architect**: _(pasó)_

**#45 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para la US-1 como cumplidos.

**#46 Dev Bruno**: Registré los criterios 4 y 6 de la US-1 como cumplidos.

**#47 Scrum Master**: He registrado el criterio 10 del DoR de la US-1 como cumplido: "Hay personas disponibles y capacidad asignada para trabajar en US-1 durante el próximo sprint."

### Paso 5.7 — Ready — US-1

_completo_

**#48 Scrum Master**: La US-1 cumple los 10 criterios del DoR y tiene sus story points asignados. La he movido a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó por su límite de vueltas_

**#49 Product Owner**: _(pasó)_

**#50 Dev Ana**: _(pasó)_

**#51 Dev Bruno**: _(pasó)_

**#52 Quality Engineer**: Para la US-3 (Gestionar las citas), propongo los siguientes casos límite y de error:
1. **Solapamiento y hueco inválido**: intentar crear una cita en un horario fuera de los huecos definidos (US-1) o que se superponga con otra cita existente, verificando que el sistema rechace la operación con un error claro.
2. **Datos de contacto inválidos**: probar creando una cita con campos obligatorios vacíos (nombre, teléfono o modalidad) o formato de teléfono inválido.
3. **Edición sobre horario ocupado**: verificar que al editar una cita existente para moverla a otro horario ya ocupado, el sistema impida el guardado y muestre un mensaje de error.

**#53 Tech Architect**: Como caso límite técnico para la US-3, propongo validar que el cálculo de solapamiento considere correctamente el tiempo de descanso activo configurado para la modalidad al verificar si una nueva cita (o la edición de una existente) se cruza con otra cita ya registrada.

**#54 Product Owner**: Actualicé los criterios de aceptación de la US-3 para incluir el rechazo por solapamiento (considerando el descanso activo), la validación de campos obligatorios y la confirmación automática de citas creadas a mano.

**#55 Dev Ana**: _(pasó)_

**#56 Dev Bruno**: _(pasó)_

**#57 Quality Engineer**: _(pasó)_

**#58 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#59 Dev Ana**: Estimación: 5
Justificación: Implica implementar la lógica CRUD de citas, la validación de solapamientos con descansos activos, formularios y sus respectivas pruebas unitarias y de integración. Entra perfectamente en un sprint.

**#60 Dev Bruno**: Estimación: 8
Justificación: Gestionar citas implica listados con filtros, creación manual validada contra huecos y reglas estrictas de solapamiento con descanso activo, edición y cancelación, además de pruebas unitarias, de integración y E2E exhaustivas.

**#61 Quality Engineer**: Estimación: 5
Justificación: Implica implementar la gestión completa de citas (CRUD) con validaciones de solapamiento y descansos, además de la cobertura de pruebas unitarias, de integración y E2E.

**#62 Tech Architect**: Estimación: 8
Justificación: Requiere implementar el listado paginado, creación, edición, cancelación y eliminación de citas, incluyendo validaciones complejas de huecos, estados, solapamiento con descanso activo y su correspondiente batería de pruebas unitarias, integración y E2E con Selenium.

**#63 Dev Ana**: Estimé 5 porque la gestión de citas y las validaciones de solapamiento y descansos se apoyan en los modelos de Django y la lógica de la US-1. Sin embargo, entiendo que asegurar la robustez ante múltiples casos límite de solapamiento, edición y la cobertura completa de pruebas E2E puede requerir un poco más de tiempo. Me alargo a 8 para asegurar que no nos falte margen.

**#64 Dev Bruno**: Me mantengo en 8 puntos. La complejidad de las reglas de solapamiento que incluyen el descanso activo, la validación de huecos al crear o editar, y la cantidad de flujos CRUD y pruebas en pytest y Selenium justifican plenamente este esfuerzo.

**#65 Quality Engineer**: Mantuve mi estimación en 5 considerando que la reutilización de la estructura de disponibilidad de la US-1 simplifica el desarrollo, aunque comprendo que los casos de solapamiento con descanso activo suman complejidad a las pruebas. Si el equipo prefiere 8 por la robustez de las pruebas y flujos CRUD, me alargo a 8 para asegurar la calidad.

**#66 Tech Architect**: Me mantengo en 8 puntos: la implementación del CRUD completo junto con la aplicación estricta de las reglas de solapamiento y descanso activo sobre la base de datos existente requiere un esfuerzo considerable de desarrollo y validación automatizada (pytest y Selenium).

**#67 Dev Ana**: Estimación: 8
Justificación: El equipo confluyó en 8 puntos por la complejidad de la lógica de solapamiento con descansos activos, los flujos CRUD completos y la cobertura de pruebas requerida.

**#68 Dev Bruno**: Estimación: 8
Justificación: Nos alineamos en 8 puntos por consenso, valorando la complejidad del CRUD, el control de solapamiento con descanso activo y la cobertura integral de pruebas unitarias y E2E.

**#69 Quality Engineer**: Estimación: 8
Justificación: Nos alineamos en 8 puntos para asegurar la robustez del CRUD completo, las validaciones estrictas de solapamiento con descanso activo y la cobertura integral de pruebas automatizadas.

**#70 Tech Architect**: Estimación: 8
Justificación: Consensuado en 8 puntos para cubrir el CRUD completo, las reglas estrictas de solapamiento con descanso activo y la cobertura de pruebas.

**#71 Dev Ana** (registro): He registrado 8 story points para la US-3 en el tablero.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 5 | 8 |
| Dev Bruno | 8 | 8 |
| Quality Engineer | 5 | 8 |
| Tech Architect | 8 | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#72 Tech Architect**: _(pasó)_

**#73 Dev Ana**: He registrado la dependencia técnica con la US-1 para la US-3.

**#74 Dev Bruno**: He registrado la dependencia técnica con la US-1 para la US-3.

**#75 Quality Engineer**: Registré el riesgo de calidad R-6 vinculado a la complejidad en las pruebas E2E de flujos concurrentes de citas y solapamientos.

**#76 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#77 Dev Ana**: Criterio 4: cumplido. La story está estimada en 8 puntos y cabe perfectamente en un sprint.
Criterio 6: cumplido. Las dependencias externas y técnicas (con la US-1) están debidamente identificadas y registradas en el tablero.

**#78 Dev Bruno**: Coincido con Dev Ana: el Criterio 4 está cumplido ya que la story cuenta con 8 story points asignados y es apta para el sprint, y el Criterio 6 también está cumplido porque las dependencias técnicas y funcionales con la US-1 han sido identificadas y registradas correctamente.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#79 Product Owner**: Para la US-3 (Gestionar las citas):
- Criterio 1: Está escrita como user story con el rol de psicóloga, la acción de ver, crear, editar y eliminar citas, y su valor de llevar la agenda en un solo lugar.
- Criterio 2: Su prioridad está definida en 2 en el backlog.
- Criterio 3: El valor de negocio es centralizar toda la gestión operativa de la agenda de la psicóloga de forma segura y sin solapamientos.
- Criterio 9 (Review): En la Review quiero ver funcionando el listado paginado de citas con sus filtros, la creación manual de una cita confirmada validando los huecos y el solapamiento con descanso, la edición de estados y la eliminación/cancelación de una cita.

**#80 Dev Ana**: - Criterio 1: Cumplido. La historia está redactada correctamente con el rol, la acción y el valor de negocio.
- Criterio 2: Cumplido. La prioridad está definida en 2 en el tablero.
- Criterio 3: Cumplido. Comprendemos perfectamente el valor de centralizar la agenda operativa sin solapamientos.
- Criterio 9: Cumplido. En la Review le mostraremos el CRUD completo de citas en funcionamiento, incluyendo las validaciones de solapamiento con descanso activo y el manejo de estados.

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#81 Quality Engineer**: Registré los criterios 5 y 8 del DoR de la US-3 como cumplidos.

**#82 Tech Architect**: _(pasó)_

**#83 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para la US-3 como cumplidos.

**#84 Dev Bruno**: Registré los criterios 4 y 6 de la US-3 como cumplidos.

**#85 Scrum Master**: He registrado el criterio 10 del DoR de la US-3 como cumplido: "Hay personas disponibles y capacidad asignada para trabajar en US-3 durante el próximo sprint."

### Paso 5.7 — Ready — US-3

_completo_

**#86 Scrum Master**: La US-3 cumple los 10 criterios del DoR y tiene sus story points asignados. La he movido a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó por su límite de vueltas_

**#87 Product Owner**: _(pasó)_

**#88 Dev Ana**: _(pasó)_

**#89 Dev Bruno**: _(pasó)_

**#90 Quality Engineer**: Para la US-2 (Vacaciones), propongo los siguientes casos límite y de error:
1. **Fechas inválidas o invertidas**: intentar configurar un periodo de vacaciones donde la fecha de fin sea anterior a la fecha de inicio, verificando que el sistema muestre un error.
2. **Citas existentes en el periodo de vacaciones**: verificar qué sucede si se intenta agendar o si ya existen citas confirmadas dentro del rango de fechas seleccionado para las vacaciones, para asegurar que se maneje o notifique correctamente.

**#91 Tech Architect**: Como caso límite técnico para la US-2, propongo validar que al registrar un periodo de vacaciones, el sistema compruebe eficientemente la base de datos para detectar citas existentes en ese rango y emita la advertencia técnica correspondiente según las decisiones tomadas.

**#92 Product Owner**: Actualicé los criterios de aceptación de la US-2 para contemplar la validación de fechas invertidas y la emisión de advertencias si hay citas confirmadas dentro del periodo vacacional.

**#93 Dev Ana**: _(pasó)_

**#94 Dev Bruno**: _(pasó)_

**#95 Quality Engineer**: _(pasó)_

**#96 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#97 Dev Ana**: Estimación: 3
Justificación: La funcionalidad de vacaciones es sencilla, implica un modelo simple de rangos de fechas y la validación cruzada con citas existentes. Cabe perfectamente en un sprint.

**#98 Dev Bruno**: Estimación: 3
Justificación: La gestión de vacaciones implica registrar rangos de fechas, validar inversión de fechas y comprobar cruces con citas existentes, lo cual es acotado y se apoya en los modelos de disponibilidad y citas.

**#99 Quality Engineer**: Estimación: 3
Justificación: Implementar el módulo de vacaciones con validación de fechas y control de citas existentes es acotado y requiere un esfuerzo moderado de desarrollo y pruebas.

**#100 Tech Architect**: Estimación: 3
Justificación: Implica registrar periodos de vacaciones, bloquear las reservas públicas y generar la advertencia sobre citas existentes, con menor complejidad que la gestión de citas o la disponibilidad base.

**#101 Dev Ana** (registro): He registrado 3 story points para la US-2 en el tablero.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 3 |
| Quality Engineer | 3 |
| Tech Architect | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#102 Tech Architect**: _(pasó)_

**#103 Dev Ana**: He registrado la dependencia con la US-2 en el tablero.

**#104 Dev Bruno**: He registrado la dependencia con US-3 para verificar citas existentes en el periodo de vacaciones.

**#105 Quality Engineer**: Registré el riesgo de calidad R-10 vinculado a la falta de cobertura en pruebas de integración para el impacto de las vacaciones sobre citas ya agendadas.

**#106 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#107 Dev Ana**: Criterio 4: cumplido. La story está estimada en 3 puntos y cabe perfectamente en el sprint.
Criterio 6: cumplido. Las dependencias funcionales y técnicas con la US-1 y la US-3 están correctamente identificadas y registradas.

**#108 Dev Bruno**: Coincido con Dev Ana: el Criterio 4 está cumplido con 3 story points asignados y es ideal para el sprint, y el Criterio 6 también está cumplido ya que las dependencias con US-1 y US-3 están correctamente identificadas y registradas.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#109 Product Owner**: Para la US-2 (Vacaciones):
- Criterio 1: Está escrita como user story con el rol de psicóloga, la acción de parar la agenda y definir periodos de vacaciones, y su valor de pausar la oferta cuando no atiende.
- Criterio 2: Su prioridad está definida en 3 en el backlog.
- Criterio 3: El valor de negocio es permitir que la psicóloga gestione sus descansos y periodos inactivos sin recibir reservas automáticas indeseadas.
- Criterio 9 (Review): En la Review quiero ver funcionando la activación del modo vacaciones con un mensaje opcional, el registro de los periodos de inicio y fin, la validación de fechas incorrectas y la advertencia si existen citas en ese rango.

**#110 Dev Ana**: - Criterio 1: Cumplido. La historia está redactada correctamente con el rol, la acción y el valor de negocio.
- Criterio 2: Cumplido. La prioridad está definida en 3 en el tablero.
- Criterio 3: Cumplido. Entendemos perfectamente el valor de pausar la agenda y gestionar los descansos.
- Criterio 9: Cumplido. En la Review le mostraremos funcionando el panel de vacaciones, la validación de fechas y la advertencia por citas en conflicto.

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#111 Quality Engineer**: Registré los criterios 5 y 8 del DoR de la US-2 como cumplidos.

**#112 Tech Architect**: _(pasó)_

**#113 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR de la US-2 como cumplidos.

**#114 Dev Bruno**: Registré los criterios 4 y 6 de la US-2 como cumplidos.

**#115 Scrum Master**: He registrado el criterio 10 del DoR de la US-2 como cumplido: "Hay personas disponibles y capacidad asignada para trabajar en US-2 durante el próximo sprint."

### Paso 5.7 — Ready — US-2

_completo_

**#116 Scrum Master**: La US-2 cumple los 10 criterios del DoR y tiene sus story points asignados. La he movido a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#117 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga puede seguir creando citas a mano en el panel si lo necesita.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que fue acordada y registrada por ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni cancelan automáticamente, pero la psicóloga recibe una advertencia para que las revise y gestione manualmente si corresponde.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)

### Paso 7 — Cierre

_completo_

**#118 Scrum Master**: **Decisiones**
- Se completó el Definition of Ready (DoR) y se pasaron a **Ready** las tres user stories analizadas en la ceremonia:
  - **US-1** (Configurar la disponibilidad semanal) con 5 story points.
  - **US-3** (Gestionar las citas) con 8 story points.
  - **US-2** (Vacaciones) con 3 story points.
- Se acordó que el modo vacaciones detiene las reservas públicas pero permite citas manuales de la psicóloga (quedando como "confirmada"), y que las citas afectadas por cambios de disponibilidad o vacaciones generan advertencias para su gestión manual.

**Pendiente**
- Ninguna user story pendiente en esta ceremonia; todas alcanzaron el estado Ready para el próximo Sprint Planning.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está correctamente redactada con el rol de psicóloga, la acción de configurar y el valor de negocio. | Dev Ana |
| 2 | sí | La prioridad está definida en 1 (Critical) en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está claramente explicado y entendido por el equipo. | Dev Ana |
| 4 | sí | La story tiene asignados 5 story points y es adecuada para completarse en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables e incluyen casos límite y de error validados por el equipo. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos ya fueron identificados y registrados correctamente. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido con principios, decisiones y estructura de datos compatible con la versión anterior. | Tech Architect |
| 8 | sí | El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración (pytest) y E2E (Selenium). | Quality Engineer |
| 9 | sí | El equipo sabe perfectamente cómo mostrarla en funcionamiento durante la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-1 durante el próximo sprint. | Scrum Master |

### US-3 — Gestionar las citas

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está correctamente escrita con rol, acción y valor. | Dev Ana |
| 2 | sí | La prioridad está definida en 2 en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está claro y entendido por todo el equipo. | Dev Ana |
| 4 | sí | La story tiene asignados 8 story points y es adecuada para completarse en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación y casos límite de solapamiento y validación están claros y son verificables. | Quality Engineer |
| 6 | sí | Las dependencias funcionales y técnicas con la US-1 están debidamente identificadas y registradas. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de citas y validación de solapamientos con descanso activo. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear la gestión de citas y las validaciones mediante pytest y Selenium. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrarla funcionando en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-3 durante el próximo sprint. | Scrum Master |

### US-2 — Vacaciones

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La user story está redactada con el rol, la acción y el valor de negocio correctos. | Dev Ana |
| 2 | sí | La prioridad está definida en 3 en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio de pausar la agenda y gestionar los descansos está claro para todo el equipo. | Dev Ana |
| 4 | sí | La story tiene 3 story points asignados y entra holgadamente en el sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de vacaciones y las validaciones de fechas y citas superpuestas son claros y testeables. | Quality Engineer |
| 6 | sí | Las dependencias con la US-1 y la US-3 están debidamente identificadas y registradas en el tablero. | Dev Bruno |
| 7 | sí | Existe un enfoque técnico de alto nivel definido para la gestión de vacaciones y su impacto en las reservas y citas existentes. | Tech Architect |
| 8 | sí | El equipo comprende cómo probar el módulo de vacaciones y su impacto en las citas existentes mediante pruebas unitarias y de integración. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones funcionando en la Review. | Dev Ana |
| 10 | sí | Hay personas disponibles y capacidad asignada para trabajar en US-2 durante el próximo sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-27T11:30:48-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-27T11:30:53-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-27T11:30:57-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-27T11:31:37-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga está en el panel de configuración, Cuando define la duración de la sesión (15 a 240 min), el descanso (0 a 120 min, activable), los turnos de mañana y tarde, y la cantidad de días hacia adelante (7 a 365), Entonces se genera y muestra la rejilla semanal con los huecos correspondientes y se guardan al hacer clic en guardar. → Dado que la psicóloga está en el panel de configuración, Cuando define la duración de la sesión (15 a 240 min), el descanso (0 a 120 min, activable), los turnos de mañana y tarde, y la cantidad de días hacia adelante (7 a 365), Entonces se genera y muestra la rejilla semanal con los huecos correspondientes y se guardan al hacer clic en guardar. Criterios de validación y límites: - Duración fuera de rango (menor a 15 o mayor a 240 min) muestra mensaje de error. - Turnos con cierre anterior a apertura o apertura de tarde anterior al cierre de mañana muestran error. - Si se modifica la duración o el descanso, se muestra un aviso para revisar y remarcar los huecos de esa modalidad. - Los huecos que superen el cierre del turno se descartan correctamente. | aceptado |
| 2026-12-27T11:32:29-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-27T11:32:41-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Asegurar compatibilidad con la estructura de la base de datos MySQL existente de la versión anterior para la configuración de disponibilidad.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:32:56-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: validar correctamente el cálculo de huecos y descarte de excedentes con descansos activos y inactivos mediante pytest.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-27T11:33:23-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, verificables e incluyen casos límite y de error validados por el equipo.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:33:25-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración (pytest) y E2E (Selenium).", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:33:35-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido con principios, decisiones y estructura de datos compatible con la versión anterior.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-27T11:33:43-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La user story está correctamente redactada con el rol de psicóloga, la acción de configurar y el valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:18-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en 1 (Critical) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:19-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está claramente explicado y entendido por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:20-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe perfectamente cómo mostrarla en funcionamiento durante la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:27-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story tiene asignados 5 story points y es adecuada para completarse en un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:29-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos ya fueron identificados y registrados correctamente.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:34:40-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada para trabajar en US-1 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-27T11:34:49-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-27T11:35:09-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga accede al listado de citas, Cuando crea una cita manual con nombre, teléfono, modalidad, fecha y hora válida según huecos y solapamiento, la edita o la elimina, Entonces la cita se registra, actualiza o cancela correctamente en el sistema. → Dado que la psicóloga accede al listado de citas, Cuando crea una cita manual con nombre, teléfono, modalidad, fecha y hora válida según huecos y solapamiento, la edita o la elimina, Entonces la cita se registra, actualiza o cancela correctamente en el sistema. Casos límite y validaciones: - Intento de crear o editar una cita fuera de los huecos disponibles o en un horario que se solape con otra cita (incluyendo el tiempo de descanso activo de la modalidad) es rechazado con error. - Campos obligatorios (nombre, teléfono, modalidad) vacíos o inválidos muestran mensaje de error. - Las citas creadas a mano quedan en estado "confirmada". | aceptado |
| 2026-12-27T11:36:12-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-27T11:36:18-03:00 | Tech Architect | crear_registro | US-3 | registro R-3: — → {"tipo": "dependencia", "descripcion": "La US-3 depende de la lógica de disponibilidad y cálculo de huecos implementada en la US-1.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:36:21-03:00 | Dev Ana | crear_registro | US-3 | registro R-4: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica con US-1: la gestión de citas requiere que la disponibilidad semanal y el cálculo de huecos estén implementados.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:36:25-03:00 | Dev Bruno | crear_registro | US-3 | registro R-5: — → {"tipo": "dependencia", "descripcion": "Dependencia funcional y de datos con US-1 (Configurar la disponibilidad semanal) para el cálculo de huecos y solapamientos.", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-27T11:37:03-03:00 | Quality Engineer | crear_registro | US-3 | registro R-6: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: complejidad en la prueba E2E de flujos concurrentes de gestión de citas y solapamientos con Selenium.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-27T11:37:30-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación y casos límite de solapamiento y validación están claros y son verificables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:37:32-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo testear la gestión de citas y las validaciones mediante pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:37:36-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido para la gestión de citas y validación de solapamientos con descanso activo.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-27T11:37:59-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La user story está correctamente escrita con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:01-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en 2 en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:04-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está claro y entendido por todo el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:06-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrarla funcionando en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:11-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story tiene asignados 8 story points y es adecuada para completarse en un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:15-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias funcionales y técnicas con la US-1 están debidamente identificadas y registradas.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:38:25-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada para trabajar en US-3 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-27T11:39:04-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-27T11:39:22-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga está en el panel de vacaciones, Cuando activa el modo vacaciones con mensaje opcional y agrega periodos de inicio y fin, Entonces se detiene la oferta de huecos para reservas y se respetan los periodos seleccionados. → Dado que la psicóloga está en el panel de vacaciones, Cuando activa el modo vacaciones con mensaje opcional y agrega periodos de inicio y fin, Entonces se detiene la oferta de huecos para reservas y se respetan los periodos seleccionados. Casos límite y validaciones: - Fechas de inicio posteriores a la fecha de fin muestran un mensaje de error. - Si existen citas confirmadas dentro del rango de fechas de vacaciones, el sistema emite una advertencia para que la psicóloga pueda gestionarlas. | aceptado |
| 2026-12-27T11:40:17-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-27T11:40:25-03:00 | Tech Architect | crear_registro | US-2 | registro R-7: — → {"tipo": "dependencia", "descripcion": "La US-2 depende de la estructura de fechas y citas implementada en US-1 y US-3 para la validación de solapamiento con periodos vacacionales.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:40:29-03:00 | Dev Ana | crear_registro | US-2 | registro R-8: — → {"tipo": "dependencia", "descripcion": "Dependencia con US-3 (Gestionar las citas): la validación de citas en el periodo de vacaciones requiere acceso al módulo de citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-27T11:40:34-03:00 | Dev Bruno | crear_registro | US-2 | registro R-9: — → {"tipo": "dependencia", "descripcion": "Dependencia con US-3 (Gestionar las citas) para verificar citas existentes al registrar el periodo de vacaciones.", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-27T11:40:37-03:00 | Quality Engineer | crear_registro | US-2 | registro R-10: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: falta de cobertura en pruebas de integración para el impacto de las vacaciones sobre citas ya agendadas (US-3).", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-27T11:41:16-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de vacaciones y las validaciones de fechas y citas superpuestas son claros y testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:41:18-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo probar el módulo de vacaciones y su impacto en las citas existentes mediante pruebas unitarias y de integración.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-27T11:41:22-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido para la gestión de vacaciones y su impacto en las reservas y citas existentes.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-27T11:42:06-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La user story está redactada con el rol, la acción y el valor de negocio correctos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:09-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida en 3 en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:11-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio de pausar la agenda y gestionar los descansos está claro para todo el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:14-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la funcionalidad de vacaciones funcionando en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:17-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story tiene 3 story points asignados y entra holgadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:20-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias con la US-1 y la US-3 están debidamente identificadas y registradas en el tablero.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-27T11:42:28-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles y capacidad asignada para trabajar en US-2 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-27T11:42:35-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
