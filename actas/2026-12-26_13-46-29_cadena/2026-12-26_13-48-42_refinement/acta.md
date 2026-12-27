> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: refinement — 2026-12-26_13-48-42_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-26T13:48:42-03:00
- **Fin**: 2026-12-26T14:00:49-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 110 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-26_13-46-29_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas | Ready | 2 | 8 | ninguno |
| US-2 | Vacaciones y parada de agenda | Ready | 3 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se completó el Backlog Refinement con éxito y el equipo revisó todas las user stories candidatas (US-1, US-3 y US-2).
- Se validaron y cumplieron los 10 criterios del DoR y la estimación en story points para las 3 stories.
- US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP) alcanzaron el estado **Ready**.

**Pendiente:**
- Ninguna story pendiente para la siguiente refinación; todas las candidatas quedaron listas (Ready) para la próxima Sprint Planning.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?

**#2 Product Owner**: P1: decido: el modo vacaciones detiene las reservas de pacientes pero no impide que la psicóloga cree citas a mano en el panel, ya que ella puede tener excepciones o acuerdos directos.
P2: decido: una cita creada a mano queda directamente en estado "confirmada", dado que la psicóloga la está registrando tras acordarla directamente.
P3: decido: las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia para que pueda revisarlas y gestionarlas manualmente.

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

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas para el refinamiento:
- **US-1**: Configurar la disponibilidad semanal. Busca permitir a la psicóloga definir duración de sesiones, descansos, turnos y rejilla semanal de huecos.
- **US-3**: Gestionar las citas. Busca permitir listar, crear, editar y eliminar citas con control de solapamientos y descansos.
- **US-2**: Vacaciones y parada de agenda. Busca permitir detener la agenda mediante el modo vacaciones y periodos definidos.

Todas las stories han sido pasadas a Refining.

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

**#12 Dev Ana**: _(pasó)_

**#13 Dev Bruno**: _(pasó)_

**#14 Quality Engineer**: Para los criterios de la US-1, propongo los siguientes casos límite y de error:
- Duración de sesión: probar con valores extremos (15 y 240 minutos) y fuera de rango (14 y 241 minutos).
- Descanso entre sesiones: probar con 0 minutos, con el máximo de 120 minutos, y con un valor negativo o superior a 120.
- Turnos: verificar que se rechacen solapamientos donde el cierre sea anterior a la apertura o la apertura de la tarde sea anterior al cierre de la mañana.
- Días hacia adelante: probar con el límite inferior (7), el superior (365) y fuera de rango (6 y 366).

**#15 Tech Architect**: Como arquitecto técnico, propongo validar a nivel de diseño técnico que el cálculo de los huecos (sesión + descanso) maneje correctamente los límites exactos de los turnos de mañana y tarde sin desbordar los horarios de cierre, y que el almacenamiento en MySQL persista correctamente la configuración de ambas modalidades (online y presencial) de forma independiente. Paso.

**#16 Product Owner**: Incorporo los casos límite y de error propuestos por el QE y el TA en los criterios de aceptación de US-1.

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 5
Justificación: Implica calcular la rejilla semanal combinando turnos, duración y descansos diferenciados por modalidad, además de las validaciones de rangos y los avisos al cambiar la configuración. Entra bien en un sprint.

**#22 Dev Bruno**: Estimación: 5
Justificación: La US-1 implica calcular dinámicamente la rejilla semanal combinando turnos, duración y descansos diferenciados para online y presencial, además de las validaciones de límites y persistencia en MySQL. Como Dev cauteloso, considero que 5 puntos cubren el desarrollo, los casos límite y la cobertura completa de pruebas unitarias y de integración.

**#23 Quality Engineer**: Estimación: 5
Justificación: Requiere implementar la lógica de cálculo de huecos con sesiones y descansos, validaciones de turnos y rangos, interfaz de rejilla interactiva y sus respectivas pruebas unitarias, de integración y E2E.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de configuración por modalidad, el cálculo de los huecos semanales con turnos de mañana/tarde y descanso, la interfaz responsive y las pruebas unitarias y E2E correspondientes.

**#25 Dev Ana** (registro): Story US-1 estimada con éxito a 5 story points.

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

**#27 Dev Ana**: _(pasó)_

**#28 Dev Bruno**: _(pasó)_

**#29 Quality Engineer**: Registré el riesgo R-2 para asegurar la validación de persistencia en MySQL mediante pruebas de integración.

**#30 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#31 Dev Ana**: Criterio 4: cumplido (la story ya está estimada con 5 story points y cabe perfectamente en el sprint).
Criterio 6: cumplido (las dependencias y riesgos técnicos están identificados y registrados).

**#32 Dev Bruno**: Coincido plenamente con Dev Ana: el criterio 4 está cumplido ya que US-1 tiene asignados 5 story points y encaja perfectamente en la capacidad del sprint, y el criterio 6 también está cumplido al haberse identificado y registrado los riesgos y dependencias técnicas correspondientes.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#33 Product Owner**: Para la US-1, explico los criterios solicitados:
- Criterio 1: Está escrita como user story con rol, acción y valor ("Como psicóloga, quiero definir la duración...").
- Criterio 2: Tiene prioridad 1 (Critical) en el backlog.
- Criterio 3: Su valor de negocio es asegurar que la psicóloga controle con precisión sus huecos de atención y descansos para evitar solapamientos y respetar sus tiempos.
- Criterio 9: En la Review quiero ver funcionando la pantalla de configuración donde la psicóloga define la duración, descansos, turnos y días, y cómo al guardar se genera y actualiza correctamente la rejilla de huecos semanales con los mensajes de aviso correspondientes.

**#34 Dev Ana**: Criterio 1: cumplido (está redactada correctamente como user story con rol, acción y valor).
Criterio 2: cumplido (tiene prioridad 1 en el backlog).
Criterio 3: cumplido (el valor de negocio de controlar los huecos y evitar solapamientos está claro y se entiende).
Criterio 9: cumplido (en la Review mostraremos la pantalla de configuración, la generación de la rejilla de huecos y los avisos correspondientes al cambiar los parámetros).

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#35 Quality Engineer**: Registré los criterios 5 y 8 del DoR de US-1 como cumplidos.

**#36 Tech Architect**: _(pasó)_

**#37 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-1 como cumplidos.

**#38 Dev Bruno**: He registrado los criterios 4 y 6 de US-1 como cumplidos tras verificar la story.

**#39 Scrum Master**: He registrado el criterio 10 del DoR de US-1 como cumplido.

### Paso 5.7 — Ready — US-1

_completo_

**#40 Scrum Master**: US-1 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó por su límite de vueltas_

**#41 Product Owner**: _(pasó)_

**#42 Dev Ana**: _(pasó)_

**#43 Dev Bruno**: _(pasó)_

**#44 Quality Engineer**: Para los criterios de US-3, propongo los siguientes casos límite y de error:
- Solapamiento con descanso: intentar crear una cita dentro del intervalo de descanso activo de otra cita y verificar que se rechace, y una justo al finalizar el descanso para confirmar que se acepta.
- Creación de citas: verificar que falle si se intenta crear una cita fuera de los huecos disponibles o con datos obligatorios faltantes (nombre o teléfono).
- Edición: verificar que al cambiar solo el estado o las notas no se recalcule ni invalide el horario, pero que al modificar el día, hora o modalidad se apliquen todas las validaciones de huecos y solapamientos.

**#45 Tech Architect**: Como arquitecto técnico, propongo validar a nivel de diseño técnico que el cálculo del solape incluya obligatoriamente el descanso configurado (incluso para datos heredados de la versión anterior) y que la validación de la hora de inicio verifique tanto la disponibilidad semanal como la ausencia de conflictos con periodos de vacaciones y otras citas. Paso.

**#46 Product Owner**: Actualizo los criterios de aceptación de US-3 para incorporar los casos límite y de error propuestos por el QE y el TA (validación de descanso, campos obligatorios, estado inicial confirmada y reglas de edición).

**#47 Dev Ana**: _(pasó)_

**#48 Dev Bruno**: _(pasó)_

**#49 Quality Engineer**: _(pasó)_

**#50 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#51 Dev Ana**: Estimación: 8
Justificación: Abarca CRUD completo de citas, validaciones de solapamientos, descansos y múltiples modalidades, además de cambios de estado y notas. Es más compleja que la US-1.

**#52 Dev Bruno**: Estimación: 8
Justificación: US-3 abarca el listado paginado, la creación con validación estricta de huecos y turnos, la aplicación de la regla de solapamiento incluyendo el descanso, la edición condicional y la eliminación lógica. Como Dev cauteloso, considero que 8 puntos reflejan la complejidad de la lógica de negocio y las pruebas exhaustivas necesarias.

**#53 Quality Engineer**: Estimación: 8
Justificación: Implica desarrollar listado paginado con múltiples filtros, CRUD completo de citas, validación compleja de solapes con descansos y turnos, y la cobertura de pruebas exhaustiva para todos los casos límite.

**#54 Tech Architect**: Estimación: 8
Justificación: Involucra listado paginado con filtros, lógica compleja de validación de horarios y solapamientos (incluyendo descansos y vacaciones), creación con estado confirmado, edición diferenciada (según afecte o no al horario) y pruebas unitarias y E2E exhaustivas.

**#55 Dev Ana** (registro): Story US-3 estimada con éxito a 8 story points.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 8 |
| Dev Bruno | 8 |
| Quality Engineer | 8 |
| Tech Architect | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#56 Tech Architect**: _(pasó)_

**#57 Dev Ana**: _(pasó)_

**#58 Dev Bruno**: He registrado el riesgo técnico R-4 sobre la validación del solapamiento con descansos activos en citas migradas.

**#59 Quality Engineer**: Registré el riesgo R-5 para asegurar la validación E2E del flujo de agendamiento y rechazo por solape con descanso.

**#60 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#61 Dev Ana**: Criterio 4: cumplido (la story ya está estimada con 8 story points y cabe en un sprint).
Criterio 6: cumplido (las dependencias y riesgos externos están identificados y registrados).

**#62 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que US-3 cuenta con 8 story points y encaja en la capacidad del sprint, y el criterio 6 está cumplido al estar identificadas y registradas las dependencias técnicas y riesgos.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#63 Product Owner**: Para la US-3, explico los criterios solicitados:
- Criterio 1: Está escrita como user story con rol, acción y valor ("Como psicóloga, quiero ver, crear, editar y eliminar mis citas...").
- Criterio 2: Tiene prioridad 2 en el backlog.
- Criterio 3: Su valor de negocio es centralizar toda la agenda de la psicóloga en un solo lugar, permitiéndole gestionar citas de forma ágil y evitando solapamientos o conflictos con descansos.
- Criterio 9: En la Review quiero ver funcionando el listado filtrado de citas, la creación manual de una cita respetando huecos y descansos, y cómo la edición o cancelación libera el hueco correspondiente en la agenda.

**#64 Dev Ana**: Criterio 1: cumplido (está redactada correctamente como user story con rol, acción y valor).
Criterio 2: cumplido (tiene prioridad 2 en el backlog).
Criterio 3: cumplido (el valor de negocio de centralizar la agenda y evitar solapamientos está claro y se entiende).
Criterio 9: cumplido (en la Review mostraremos el listado filtrado, la creación de citas respetando huecos y descansos, y la edición o cancelación con liberación de huecos).

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#65 Quality Engineer**: Registré los criterios 5 y 8 del DoR de US-3 como cumplidos.

**#66 Tech Architect**: _(pasó)_

**#67 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-3 como cumplidos.

**#68 Dev Bruno**: He registrado los criterios 4 y 6 de US-3 como cumplidos tras verificar la story en el tablero.

**#69 Scrum Master**: He registrado el criterio 10 del DoR de US-3 como cumplido.

### Paso 5.7 — Ready — US-3

_completo_

**#70 Scrum Master**: US-3 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó por su límite de vueltas_

**#71 Product Owner**: _(pasó)_

**#72 Dev Ana**: _(pasó)_

**#73 Dev Bruno**: _(pasó)_

**#74 Quality Engineer**: Para US-2, propongo los siguientes casos límite y de error:
- Modo vacaciones: verificar con mensaje vacío (opcional), mensaje exacto de 500 caracteres, y un mensaje de 501 caracteres (error).
- Periodos de vacaciones: verificar periodo de un solo día (inicio igual a fin), periodos solapados con citas existentes (validar el comportamiento de las citas agendadas), e inicio posterior al fin (error).

**#75 Tech Architect**: Como arquitecto técnico, propongo asegurar que el filtrado de huecos y la validación de citas consulten eficientemente los periodos de vacaciones y el estado del interruptor de vacaciones en MySQL mediante índices adecuados en las fechas. Paso.

**#76 Product Owner**: Actualizo los criterios de aceptación de US-2 para incluir los casos límite y de error propuestos por el QE y el TA (longitud exacta de 500 caracteres, periodos de un solo día y validación de bloqueo de huecos).

**#77 Dev Ana**: _(pasó)_

**#78 Dev Bruno**: _(pasó)_

**#79 Quality Engineer**: _(pasó)_

**#80 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#81 Dev Ana**: Estimación: 3
Justificación: Implica la gestión del interruptor de vacaciones, el mensaje de ausencia y la persistencia de periodos con validaciones de fechas y solapamientos. Es un desarrollo acotado y directo.

**#82 Dev Bruno**: Estimación: 5
Justificación: US-2 implica gestionar el interruptor general de vacaciones, el alta y listado de periodos con validación de fechas (incluyendo casos de un solo día y errores de formato) y el bloqueo automático de huecos. 5 puntos cubren adecuadamente el desarrollo y las pruebas asociadas.

**#83 Quality Engineer**: Estimación: 3
Justificación: Implica la lógica para activar el modo vacaciones con validación de caracteres, la gestión de rangos de fechas de vacaciones y la integración con el motor de disponibilidad para bloquear huecos, con cobertura de pruebas estándar.

**#84 Tech Architect**: Estimación: 3
Justificación: Implica implementar el interruptor de modo vacaciones con validación de caracteres, la gestión de múltiples periodos de vacaciones (con selectores de fecha y validaciones de rango), la integración con el filtrado de huecos y pruebas unitarias y E2E.

**#85 Dev Ana**: Estimo 3 puntos porque la lógica de vacaciones y parada de agenda es bastante directa y reutiliza patrones de fecha y validaciones ya contemplados en la US-1. Con 3 puntos alcanza bien.

**#86 Dev Bruno**: Estimo 5 puntos porque, además de la lógica de fechas y el interruptor, hay que validar correctamente el impacto y bloqueo de los huecos cuando se solapan periodos de vacaciones y asegurar la persistencia en base de datos. Sin embargo, si el equipo coincide en que la reutilización de componentes de US-1 simplifica la implementación, puedo ajustar mi postura al consenso.

**#87 Quality Engineer**: Considero que con 3 puntos es adecuado porque el esfuerzo técnico y de pruebas es acotado al apoyarse en la infraestructura de fechas de US-1, contemplando las validaciones de límites y el bloqueo de huecos.

**#88 Tech Architect**: Mantengo mi estimación de 3 puntos porque la gestión de periodos y el modo vacaciones comparten la lógica de rangos temporales y validaciones ya analizada para la US-1, lo que simplifica tanto el desarrollo como la cobertura de pruebas. Paso.

**#89 Dev Ana**: Estimación: 3
Justificación: Tras escuchar al equipo y las similitudes con US-1, mantengo en 3 puntos reconociendo que la reutilización de componentes y validaciones de rangos facilita bastante el desarrollo y las pruebas.

**#90 Dev Bruno**: Estimación: 3
Justificación: Acepto el consenso del equipo de 3 story points, ya que la reutilización de la infraestructura de rangos horarios y validaciones de la US-1 simplifica el desarrollo y las pruebas de los periodos de vacaciones.

**#91 Quality Engineer**: Estimación: 3
Justificación: Mismo esfuerzo estimado, alineado con el consenso del equipo de aprovechar la base técnica de US-1 para implementar y testear el módulo de vacaciones.

**#92 Tech Architect**: Estimación: 3
Justificación: Acordamos en base a la reutilización de componentes y la similitud con la lógica de fechas de US-1.

**#93 Dev Ana** (registro): Story US-2 estimada con éxito a 3 story points.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 3 | 3 |
| Dev Bruno | 5 | 3 |
| Quality Engineer | 3 | 3 |
| Tech Architect | 3 | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#94 Tech Architect**: _(pasó)_

**#95 Dev Ana**: _(pasó)_

**#96 Dev Bruno**: _(pasó)_

**#97 Quality Engineer**: Registré el riesgo R-7 para asegurar la cobertura de pruebas de integración sobre el bloqueo de huecos por vacaciones.

**#98 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#99 Dev Ana**: Criterio 4: cumplido (la story ya está estimada con 3 story points y cabe en un sprint).
Criterio 6: cumplido (las dependencias con US-1 y US-3 y los riesgos técnicos están identificados y registrados).

**#100 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que US-2 está estimada con 3 story points y cabe en el sprint, y el criterio 6 está cumplido porque las dependencias técnicas y riesgos están identificados y registrados.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#101 Product Owner**: Para la US-2, explico los criterios solicitados:
- Criterio 1: Está escrita como user story con rol, acción y valor ("Como psicóloga, quiero poder parar la agenda...").
- Criterio 2: Tiene prioridad 3 en el backlog.
- Criterio 3: Su valor de negocio es permitirle a la psicóloga gestionar sus periodos de descanso y vacaciones de forma flexible, asegurando que no se reciban reservas en momentos en que no atiende.
- Criterio 9: En la Review quiero ver funcionando la activación del modo vacaciones con mensaje personalizado y la carga/eliminación de periodos de vacaciones, demostrando que se bloquea correctamente la oferta de huecos en la agenda.

**#102 Dev Ana**: Criterio 1: cumplido (está redactada correctamente como user story con rol, acción y valor).
Criterio 2: cumplido (tiene prioridad 3 en el tablero).
Criterio 3: cumplido (el valor de negocio de pausar la agenda y evitar reservas en vacaciones está claro y se entiende).
Criterio 9: cumplido (en la Review mostraremos la activación del modo vacaciones con mensaje y la gestión de periodos bloqueando la disponibilidad).

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#103 Quality Engineer**: Registré los criterios 5 y 8 del DoR de US-2 como cumplidos.

**#104 Tech Architect**: _(pasó)_

**#105 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-2 como cumplidos.

**#106 Dev Bruno**: He registrado los criterios 4 y 6 de US-2 como cumplidos.

**#107 Scrum Master**: He registrado el criterio 10 del DoR de US-2 como cumplido.

### Paso 5.7 — Ready — US-2

_completo_

**#108 Scrum Master**: US-2 cumple los 10 criterios del DoR y tiene story points asignados; la he movido a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#109 Tech Architect**: # Principios técnicos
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

### Paso 7 — Cierre

_completo_

**#110 Scrum Master**: **Decisiones:**
- Se completó el Backlog Refinement con éxito y el equipo revisó todas las user stories candidatas (US-1, US-3 y US-2).
- Se validaron y cumplieron los 10 criterios del DoR y la estimación en story points para las 3 stories.
- US-1 (5 SP), US-3 (8 SP) y US-2 (3 SP) alcanzaron el estado **Ready**.

**Pendiente:**
- Ninguna story pendiente para la siguiente refinación; todas las candidatas quedaron listas (Ready) para la próxima Sprint Planning.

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

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-26T13:48:58-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-26T13:49:00-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-26T13:49:02-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-26T13:49:36-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de sesión (15 a 240 min), el descanso (0 a 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (7 a 365), Entonces se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos. Dado que la rejilla semanal está generada, Cuando la psicóloga marca o desmarca los huecos y guarda, Entonces solo los huecos marcados quedan disponibles para reservas. Dado que la psicóloga cambia la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad. Dado que la psicóloga ingresa valores inválidos (ej. duración menor a 15 o mayor a 240, descanso mayor a 120, o turnos cruzados), Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la configuración. → Dado que la psicóloga accede a la configuración de disponibilidad en el panel, Cuando define la duración de sesión (entre 15 y 240 min), el descanso (entre 0 y 120 min, activo/inactivo), los turnos de mañana y tarde y los días de reserva (entre 7 y 365), Entonces se genera la rejilla semanal con los huecos válidos que cumplen las reglas de los turnos. Dado que la rejilla semanal está generada, Cuando la psicóloga marca o desmarca los huecos y guarda, Entonces solo los huecos marcados quedan disponibles para reservas. Dado que la psicóloga cambia la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces se le muestra un aviso claro para revisar y volver a marcar sus huecos de esa modalidad. Dado que la psicóloga ingresa valores límite (ej. duración exacta de 15 o 240 minutos, descanso exacto de 0 o 120 minutos, o días de reserva de 7 o 365), Cuando guarda, Entonces el sistema acepta y procesa correctamente la configuración. Dado que la psicóloga ingresa valores fuera de rango (ej. duración de 14 o 241 minutos, descanso mayor a 120 minutos, días de reserva menores a 7 o mayores a 365, o turnos cruzados donde la tarde abre antes de cerrar la mañana), Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la configuración. | aceptado |
| 2026-12-26T13:49:52-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-26T13:49:58-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Asegurar que el esquema de base de datos MySQL existente soporte los nuevos campos de configuración por modalidad sin alterar datos previos.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T13:50:15-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Validar mediante pruebas de integración que los datos de configuración se persistan correctamente en MySQL respetando el esquema anterior.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-26T13:51:10-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación están completos, son claros y cubren casos límite y de error.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:51:15-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene claros los escenarios de prueba unitaria, de integración y E2E necesarios para validar la configuración de disponibilidad.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:51:20-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido y documentado en los fundamentos técnicos para la configuración de la disponibilidad.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-26T13:51:24-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "Está redactada claramente como user story con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:33-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 1 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:35-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende perfectamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:37-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la configuración de disponibilidad y rejilla en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:41-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada con 5 story points y cabe adecuadamente en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:43-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos están identificados y registrados en la story.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T13:51:54-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo y los recursos están disponibles para trabajar en US-1 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-26T13:52:05-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-26T13:52:45-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados. Dado que la psicóloga crea una cita a mano, Cuando completa nombre, teléfono, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento, Entonces la cita queda registrada con la hora de fin calculada y los datos ingresados. Dado que la psicóloga edita o elimina una cita, Cuando modifica sus datos, horario o la cancela, Entonces el sistema valida el solape si cambia el horario y actualiza la agenda liberando el hueco correspondiente. Dado que existe una cita existente con descanso activo, Cuando se intenta agendar otra cita dentro del intervalo de descanso o solapada, Entonces el sistema rechaza la cita y muestra un error, permitiendo agendar justo al finalizar el descanso. → Dado que la psicóloga ingresa al listado de citas, Cuando filtra por rango de fechas, estado o modalidad, Entonces visualiza un listado paginado con la información de cada cita y un empty state si no hay resultados. Dado que la psicóloga crea una cita a mano, Cuando completa nombre y teléfono obligatorios, modalidad, día y hora válidos entre los huecos disponibles y sin solapamiento, Entonces la cita queda registrada como "confirmada", con la hora de fin calculada y los datos ingresados. Dado que existe una cita existente con descanso activo, Cuando se intenta agendar otra cita dentro del intervalo de descanso o solapada, Entonces el sistema rechaza la cita y muestra un error, permitiendo agendar justo al finalizar el descanso. Dado que la psicóloga intenta crear una cita fuera de los huecos disponibles o faltando datos obligatorios (nombre o teléfono), Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la cita. Dado que la psicóloga edita una cita modificando datos que no son el horario (como notas o estado), Cuando guarda, Entonces se actualiza sin revalidar el horario; pero si modifica el día, hora o modalidad, el sistema aplica las mismas reglas de validación de huecos y solapamiento. Dado que la psicóloga elimina una cita, Cuando confirma la acción en la ventana de confirmación, Entonces la cita pasa a "cancelada", deja de aparecer en el listado y su horario queda libre. | aceptado |
| 2026-12-26T13:53:04-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-26T13:53:41-03:00 | Tech Architect | crear_registro | US-3 | registro R-3: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica con US-1: la gestión de citas requiere que la configuración de disponibilidad semanal y descansos esté implementada y accesible en la base de datos.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T13:53:45-03:00 | Dev Bruno | crear_registro | US-3 | registro R-4: — → {"tipo": "riesgo", "descripcion": "Verificar que el motor de solapamientos con descansos activos funcione correctamente con las citas migradas de la versión anterior que no guardan el descanso explícitamente.", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-26T13:53:50-03:00 | Quality Engineer | crear_registro | US-3 | registro R-5: — → {"tipo": "riesgo", "descripcion": "Validar con pruebas E2E que el flujo de agendamiento y rechazo por solape con descanso funcione correctamente en la interfaz.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-26T13:54:45-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 son claros, verificables y cubren casos límite, solapamientos, validaciones y borrado.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:54:50-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene definidos los escenarios de prueba unitaria, integración y E2E para validar gestión de citas, solapes y descansos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:54:59-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido y documentado para la gestión de citas, validación de solapamientos con descansos y persistencia en MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-26T13:55:08-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "Está redactada claramente como user story con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:12-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 2 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:18-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:22-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la gestión de citas y su agenda en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:37-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-3 está estimada con 8 story points y cabe en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:38-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos de US-3 están correctamente identificados y registrados.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T13:55:50-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo y los recursos están disponibles para trabajar en US-3 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-26T13:56:03-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-26T13:56:40-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede a la sección de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional de hasta 500 caracteres, Entonces se detiene la oferta de huecos para reservas de pacientes. Dado que la psicóloga gestiona los periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin (sin que el inicio sea posterior al fin) o borra uno existente, Entonces los días dentro de dicho periodo no ofrecen huecos para reserva. Dado que la psicóloga intenta ingresar un periodo de vacaciones con fecha de inicio posterior al fin o un mensaje de modo vacaciones mayor a 500 caracteres, Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la operación. → Dado que la psicóloga accede a la sección de vacaciones, Cuando activa el modo vacaciones con un mensaje opcional (desde vacío hasta exactamente 500 caracteres), Entonces se detiene la oferta de huecos para reservas de pacientes. Dado que la psicóloga gestiona los periodos de vacaciones, Cuando agrega un periodo con fecha de inicio y fin válidas (incluyendo periodos de un solo día donde inicio es igual a fin, y sin que el inicio sea posterior al fin) o borra uno existente, Entonces los días dentro de dicho periodo no ofrecen huecos para reserva. Dado que la psicóloga intenta ingresar un periodo de vacaciones con fecha de inicio posterior al fin o un mensaje de modo vacaciones mayor a 500 caracteres (ej. 501 caracteres), Cuando intenta guardar, Entonces el sistema muestra un mensaje de error claro y rechaza la operación. Dado que existen periodos de vacaciones o el modo vacaciones está activo, Cuando un paciente intenta agendar o el sistema valida huecos, Entonces los días afectados quedan bloqueados sin ofrecer disponibilidad. | aceptado |
| 2026-12-26T13:57:40-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-26T13:57:46-03:00 | Tech Architect | crear_registro | US-2 | registro R-6: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica con US-1 y US-3: el bloqueo de agenda por vacaciones requiere que los cálculos de huecos y validación de citas consideren los periodos de parada configurados.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-26T13:57:52-03:00 | Quality Engineer | crear_registro | US-2 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Verificar mediante pruebas de integración que la activación del modo vacaciones y los periodos bloqueen correctamente la generación de huecos para reservas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-26T13:58:53-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 son claros, verificables y cubren casos límite, validaciones de caracteres y bloqueo de huecos por vacaciones.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:58:54-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene definidos los escenarios de prueba unitaria y de integración para validar el bloqueo de agenda por vacaciones y mensajes de error.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-26T13:58:58-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico de alto nivel definido y documentado para la gestión de vacaciones y parada de agenda, incluyendo índices en MySQL y validación de rangos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-26T13:59:05-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "Está redactada claramente como user story con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:59:08-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 3 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:59:43-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:59:45-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar el modo vacaciones y la parada de agenda en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-26T13:59:48-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story US-2 está estimada con 3 story points y cabe en el sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T13:59:51-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos de US-2 con US-1 y US-3 están correctamente identificados y registrados.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-26T14:00:01-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo y los recursos están disponibles para trabajar en US-2 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-26T14:00:11-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
