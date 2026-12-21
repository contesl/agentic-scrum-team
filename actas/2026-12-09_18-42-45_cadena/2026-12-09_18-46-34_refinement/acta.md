# Acta: refinement — 2026-12-09_18-46-34_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-09T18:46:34-03:00
- **Fin**: 2026-12-09T18:59:20-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 102 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-09_18-42-45_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar citas y agenda con datos de pacientes | Ready | 1 | 8 | ninguno |
| US-2 | Gestionar vacaciones y periodos de pausa | Ready | 2 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se procesaron y completaron exitosamente las 3 user stories del Backlog Refinement (US-1, US-3 y US-2), cumpliendo los 10 criterios del DoR y estableciendo sus story points.
- Todas las stories (US-1, US-3 y US-2) quedaron en estado Ready para su selección en el próximo Sprint Planning.

**Pendiente**
- Ninguna user story quedó pendiente; todas alcanzaron el estado Ready en esta sesión.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?

**#2 Product Owner**: P1: decido: el modo vacaciones solo detiene las reservas de pacientes, la psicóloga puede seguir creando citas a mano si lo necesita explícitamente.
P2: decido: una cita creada a mano por la psicóloga queda directamente en estado "confirmada".
P3: decido: las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones se mantienen inalteradas en la base de datos, pero se le muestra una advertencia visible a la psicóloga en el panel para que las revise o gestione.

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
- P1: El modo vacaciones solo detiene las reservas de pacientes, la psicóloga puede seguir creando citas a mano si lo necesita explícitamente.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones se mantienen inalteradas en la base de datos, pero se le muestra una advertencia visible a la psicóloga en el panel para que las revise o gestione.

# Preguntas abiertas y riesgos
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas en orden de prioridad:
- US-1 (Prioridad 1): Configurar la disponibilidad semanal. Permite definir duraciones, descansos, turnos y generar la rejilla de huecos.
- US-3 (Prioridad 1): Gestionar citas y agenda con datos de pacientes. Permite ver, crear, editar y eliminar citas aplicando la regla de solapamiento con descanso activo.
- US-2 (Prioridad 2): Gestionar vacaciones y periodos de pausa. Permite activar el modo vacaciones y agregar periodos para detener la oferta de huecos.

Todas las stories han sido movidas al estado Refining.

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

**#14 Quality Engineer**: Para los criterios de aceptación de US-1, propongo los siguientes casos límite o de error:
1. Duración o descanso fuera de rango (ej. duración de 10 min o 250 min, o descanso de 150 min): verificar que el sistema rechaza la configuración con un mensaje claro.
2. Turnos inválidos (ej. apertura posterior al cierre, o apertura de la tarde anterior al cierre de la mañana): verificar que se impide guardar y se muestra error.
3. Cambio en la duración o descanso: verificar que se muestra la advertencia para volver a marcar los huecos de esa modalidad.

**#15 Tech Architect**: _(pasó)_

**#16 Product Owner**: _(pasó)_

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 5
La lógica para calcular la rejilla semanal según la duración, los descansos activos y los turnos, junto con la persistencia y los avisos de revisión, requiere un desarrollo cuidadoso y pruebas unitarias exhaustivas con pytest. Cabe bien en un sprint.

**#22 Dev Bruno**: Estimación: 5
Justificación: Implica calcular y renderizar dinámicamente la rejilla semanal considerando duraciones variables, descansos activos, validación estricta de turnos, y la gestión de la persistencia de los huecos marcados con pruebas unitarias, de integración y Selenium.

**#23 Quality Engineer**: Estimación: 5
Justificación: Incluye la lógica de cálculo de huecos por modalidad con duración y descanso, rejilla semanal, validación de turnos y pruebas unitarias y de integración con pytest.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos considerando turnos, duraciones y descansos para ambas modalidades, la persistencia en base de datos, la interfaz web y las validaciones de límites, incluyendo las pruebas unitarias e integración correspondientes.

**#25 Dev Ana** (registro): Listo, estimación de 5 story points registrada para US-1.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#26 Tech Architect**: Se ha registrado el riesgo técnico R-1 sobre US-1 respecto a la optimización de consultas en MySQL para la generación de la rejilla semanal.

**#27 Dev Ana**: _(pasó)_

**#28 Dev Bruno**: Se registró el action item R-2 para verificar la correcta validación de superposiciones y el cálculo con descanso activo en US-1.

**#29 Quality Engineer**: He registrado el action item R-3 para asegurar la cobertura de pruebas E2E (Selenium) sobre el aviso de revisión de huecos al modificar la configuración.

**#30 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#31 Dev Ana**: Criterio 4: cumplido (tiene 5 story points asignados y cabe perfectamente en un sprint).
Criterio 6: cumplido (las dependencias y riesgos técnicos están identificados y registrados).

**#32 Dev Bruno**: Coincido plenamente con Dev Ana: el criterio 4 está cumplido ya que la story cuenta con 5 story points asignados y un alcance adecuado para completarse en el sprint, y el criterio 6 también está cumplido al haberse identificado y registrado las dependencias y riesgos técnicos correspondientes.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#33 Product Owner**: Para US-1 "Configurar la disponibilidad semanal", les explico los puntos clave:
- Criterio 1: La story está redactada claramente en el tablero con el rol ("Como psicóloga"), la acción ("quiero definir la duración de mis sesiones, mi descanso...") y el valor de negocio.
- Criterio 2: Su prioridad asignada es 1 (Critical), asegurando que sea el pilar fundamental del panel.
- Criterio 3: El valor de negocio radica en que la psicóloga pueda automatizar y delimitar exactamente cuándo atiende, evitando huecos inválidos o solapes indeseados antes de abrir las reservas a los pacientes.
- Criterio 9 (Review): En la Review quiero ver funcionando en vivo el panel privado donde se guardan los parámetros (duración, descansos, turnos), cómo se genera y se muestra correctamente la rejilla semanal con los huecos calculados, y la aparición del aviso para volver a marcar huecos si se modifica la configuración de una modalidad.

**#34 Dev Ana**: Criterio 1: cumplido, está escrita correctamente como user story en el tablero.
Criterio 2: cumplido, tiene prioridad 1 en el backlog.
Criterio 3: cumplido, el valor de negocio está claro y lo entendemos perfectamente.
Criterio 9: cumplido, en la Review podremos mostrar la configuración de turnos y descansos, la rejilla semanal generada y el aviso al cambiar parámetros.

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#35 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-1 como cumplidos.

**#36 Tech Architect**: He registrado el criterio 7 del DoR para US-1 como cumplido.

**#37 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-1 como cumplidos.

**#38 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-1 como cumplidos.

**#39 Scrum Master**: He registrado el criterio 10 del DoR de US-1 como cumplido: hay personas disponibles del equipo para trabajar en la story durante el próximo sprint.

### Paso 5.7 — Ready — US-1

_completo_

**#40 Scrum Master**: US-1 cumple los 10 criterios del DoR y tiene story points (5). La he movido a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó porque en una vuelta nadie agregó nada_

**#41 Product Owner**: _(pasó)_

**#42 Dev Ana**: _(pasó)_

**#43 Dev Bruno**: _(pasó)_

**#44 Quality Engineer**: Para US-3, propongo los siguientes casos límite o de error:
1. Solapamiento con descanso activo: intentar crear una cita dentro del intervalo de descanso de una cita anterior (ej. sesión de 50 min + 10 min de descanso; intentar agendar a los 5 min de terminar la sesión) y verificar que el sistema la rechaza.
2. Datos obligatorios faltantes al crear cita a mano: intentar guardar sin nombre o teléfono y verificar que se muestra error.
3. Edición de estado en citas pasadas: cambiar el estado de una cita pasada a "realizada" o "no asistió" sin modificar el horario y verificar que se actualiza correctamente sin revalidar solapamiento.

**#45 Tech Architect**: _(pasó)_

**#46 Product Owner**: _(pasó)_

**#47 Dev Ana**: _(pasó)_

**#48 Dev Bruno**: _(pasó)_

**#49 Quality Engineer**: _(pasó)_

**#50 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#51 Dev Ana**: Estimación: 8
La gestión de citas, la validación de solapamientos con descansos activos, la vinculación con datos de pacientes y las vistas de agenda implican una complejidad moderada-alta con bastantes casos de prueba. Cabe en un sprint.

**#52 Dev Bruno**: Estimación: 8
Justificación: Involucra la gestión completa de CRUD de citas (ver, crear, editar, eliminar), validación estricta de solapamientos con descansos activos y manejo seguro de datos sensibles de pacientes con requerimientos de privacidad y pruebas exhaustivas.

**#53 Quality Engineer**: Estimación: 8
Justificación: Involucra CRUD completo de citas, validación compleja de solapamiento con descanso activo, filtros, listado paginado y pruebas exhaustivas (unitarias, integración y Selenium).

**#54 Tech Architect**: Estimación: 8
Justificación: Involucra el listado paginado con filtros, la lógica compleja de validación de huecos disponibles y solapamiento incluyendo el descanso activo, la creación con estado confirmado, la edición condicional según los campos modificados, la eliminación lógica y sus correspondientes pruebas unitarias, de integración y E2E.

**#55 Dev Ana** (registro): Listo, estimación de 8 story points registrada para US-3.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 8 |
| Dev Bruno | 8 |
| Quality Engineer | 8 |
| Tech Architect | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#56 Tech Architect**: He registrado la dependencia técnica R-4 en US-3 respecto a la disponibilidad semanal de US-1.

**#57 Dev Ana**: He registrado el action item R-5 para verificar la validación de solapamientos con descanso activo en US-3.

**#58 Dev Bruno**: _(pasó)_

**#59 Quality Engineer**: He registrado el action item R-6 para verificar la seguridad y privacidad de los datos personales de pacientes en US-3.

**#60 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#61 Dev Ana**: Criterio 4: cumplido (tiene 8 story points asignados y cabe en un sprint).
Criterio 6: cumplido (las dependencias con US-1 y los registros técnicos están identificados).

**#62 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que tiene 8 story points asignados y es adecuado para el sprint, y el criterio 6 también está cumplido al haberse identificado la dependencia técnica con US-1 y registrado correctamente.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#63 Product Owner**: Para US-3 "Gestionar citas y agenda con datos de pacientes", les explico los puntos clave:
- Criterio 1: La story está redactada como user story con el rol ("Como psicóloga"), la acción ("quiero ver, crear, editar y eliminar mis citas de forma segura...") y el valor ("para llevar mi agenda en un solo lugar").
- Criterio 2: Su prioridad asignada es 1 (Critical), ya que la gestión de citas es central para la operación de la agenda.
- Criterio 3: El valor de negocio es que la psicóloga pueda centralizar la administración de sus pacientes y citas con total seguridad, evitando solapamientos y protegiendo los datos personales.
- Criterio 9 (Review): En la Review quiero ver funcionando la creación y edición de citas con datos de pacientes bajo HTTPS, demostrando cómo el sistema rechaza automáticamente un turno que cruza el intervalo de descanso activo y cómo respeta la privacidad de los datos personales.

**#64 Dev Ana**: Criterio 1: cumplido, está correctamente redactada como user story en el tablero.
Criterio 2: cumplido, tiene prioridad 1 en el backlog.
Criterio 3: cumplido, el valor de negocio es claro y el equipo lo entiende.
Criterio 9: cumplido, en la Review podremos demostrar la gestión segura de citas y el rechazo de solapamientos con descanso activo.

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#65 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-3 como cumplidos.

**#66 Tech Architect**: He registrado el criterio 7 del DoR para US-3 como cumplido.

**#67 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-3 como cumplidos.

**#68 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-3 como cumplidos.

**#69 Scrum Master**: He registrado el criterio 10 del DoR de US-3 como cumplido: hay personas disponibles del equipo para trabajar en la story durante el próximo sprint.

### Paso 5.7 — Ready — US-3

_completo_

**#70 Scrum Master**: US-3 cumple los 10 criterios del DoR y tiene story points (8). La he movido a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó porque en una vuelta nadie agregó nada_

**#71 Product Owner**: _(pasó)_

**#72 Dev Ana**: _(pasó)_

**#73 Dev Bruno**: _(pasó)_

**#74 Quality Engineer**: Para US-2, propongo los siguientes casos límite o de error:
1. Rango de fechas inválido: configurar una fecha de inicio posterior a la fecha de fin (ej. inicio 15/12/2026, fin 10/12/2026) y verificar que el sistema rechaza la operación y muestra un error claro.
2. Superposición de periodos de vacaciones: ingresar dos periodos vacacionales que se cruzan o solapan y verificar que se maneja correctamente o se muestra advertencia.
3. Citas ya agendadas durante el periodo vacacional: activar vacaciones en un rango donde ya existen citas confirmadas y verificar el comportamiento del sistema (aviso o restricción).

**#75 Tech Architect**: _(pasó)_

**#76 Product Owner**: _(pasó)_

**#77 Dev Ana**: _(pasó)_

**#78 Dev Bruno**: _(pasó)_

**#79 Quality Engineer**: _(pasó)_

**#80 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#81 Dev Ana**: Estimación: 3
La gestión de vacaciones y periodos de pausa implica CRUD de rangos de fechas y validación de cruces con la agenda existente, lo cual es de complejidad baja-media. Cabe holgadamente en un sprint.

**#82 Dev Bruno**: Estimación: 3
Justificación: Involucra la lógica de bloqueo de huecos y validación de rangos de fechas (inicio y fin) para el modo vacaciones, con complejidad moderada pero menor que la gestión completa de citas y disponibilidad semanal.

**#83 Quality Engineer**: Estimación: 3
Justificación: Implica la lógica para pausar la agenda, validación de rangos de fechas y su impacto en la oferta de huecos, con un esfuerzo moderado de desarrollo y pruebas.

**#84 Tech Architect**: Error: No tool calls were made. Please make a tool call or provide a text response.

**#85 Dev Ana** (registro): Listo, estimación de 3 story points registrada para US-2.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 3 |
| Quality Engineer | 3 |
| Tech Architect | — |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#86 Tech Architect**: _(pasó)_

**#87 Dev Ana**: He registrado el action item R-7 para verificar el bloqueo de huecos y citas durante los periodos de vacaciones en US-2.

**#88 Dev Bruno**: He registrado el riesgo técnico R-8 sobre posibles solapamientos con citas confirmadas al activar vacaciones en US-2.

**#89 Quality Engineer**: He registrado el action item R-9 para validar con pruebas de integración la correcta suspensión de huecos y el manejo de citas previas durante los periodos de vacaciones en US-2.

**#90 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#91 Dev Ana**: Criterio 4: cumplido (tiene 3 story points asignados y cabe perfectamente en un sprint).
Criterio 6: cumplido (las dependencias y registros técnicos con la gestión de citas están identificados).

**#92 Dev Bruno**: Coincido con Dev Ana: el criterio 4 está cumplido ya que tiene 3 story points asignados y es adecuada para completarse en un sprint, y el criterio 6 está cumplido dado que se han identificado las dependencias y registrado los riesgos y action items correspondientes (R-7, R-8 y R-9).

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#93 Product Owner**: Para US-2 "Gestionar vacaciones y periodos de pausa", les explico los puntos clave:
- Criterio 1: La story está redactada como user story con el rol ("Como psicóloga"), la acción ("quiero poder parar la agenda cuando no atiendo mediante el modo vacaciones y la gestión de periodos de vacaciones") y el valor de negocio.
- Criterio 2: Su prioridad asignada es 2 (High), permitiendo una gestión adecuada del descanso y la suspensión de la oferta de huecos.
- Criterio 3: El valor de negocio es que la psicóloga pueda pausar su disponibilidad de forma sencilla y segura, evitando que los pacientes reserven turnos en momentos en que no estará atendiendo.
- Criterio 9 (Review): En la Review quiero ver funcionando la activación del modo vacaciones, la carga de periodos de pausa con validación de fechas (rechazando rangos inválidos) y cómo la agenda bloquea automáticamente la oferta de huecos durante esos periodos.

**#94 Dev Ana**: Criterio 1: cumplido, la redacción como user story es correcta en el tablero.
Criterio 2: cumplido, tiene prioridad 2 en el backlog.
Criterio 3: cumplido, el valor de negocio está claro y entendido.
Criterio 9: cumplido, en la Review podremos demostrar la activación de vacaciones, la validación de rangos y el bloqueo de huecos.

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#95 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-2 como cumplidos.

**#96 Tech Architect**: He registrado el criterio 7 del DoR para US-2 como cumplido.

**#97 Dev Ana**: He registrado los criterios 1, 2, 3 y 9 del DoR para US-2 como cumplidos.

**#98 Dev Bruno**: He registrado los criterios 4 y 6 del DoR para US-2 como cumplidos.

**#99 Scrum Master**: He registrado el criterio 10 del DoR de US-2 como cumplido: hay personas disponibles del equipo para trabajar en la story durante el próximo sprint.

### Paso 5.7 — Ready — US-2

_completo_

**#100 Scrum Master**: US-2 cumple los 10 criterios del DoR y tiene story points (3). La he movido a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#101 Tech Architect**: # Principios técnicos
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
- P1: El modo vacaciones solo detiene las reservas de pacientes, la psicóloga puede seguir creando citas a mano si lo necesita explícitamente.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones se mantienen inalteradas en la base de datos, pero se le muestra una advertencia visible a la psicóloga en el panel para que las revise o gestione.

# Preguntas abiertas y riesgos
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

### Paso 7 — Cierre

_completo_

**#102 Scrum Master**: **Decisiones**
- Se procesaron y completaron exitosamente las 3 user stories del Backlog Refinement (US-1, US-3 y US-2), cumpliendo los 10 criterios del DoR y estableciendo sus story points.
- Todas las stories (US-1, US-3 y US-2) quedaron en estado Ready para su selección en el próximo Sprint Planning.

**Pendiente**
- Ninguna user story quedó pendiente; todas alcanzaron el estado Ready en esta sesión.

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

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-09T18:46:45-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-09T18:46:47-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-09T18:46:48-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-09T18:47:57-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-09T18:48:01-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: la generación dinámica de la rejilla semanal con múltiples combinaciones de duración y descanso puede requerir optimización de consultas en MySQL para evitar latencia en el panel.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T18:48:07-03:00 | Dev Bruno | crear_registro | US-1 | registro R-2: — → {"tipo": "action item", "descripcion": "Verificar la correcta validación de superposiciones de turnos y el cálculo con descanso activo para evitar huecos inválidos al configurar la disponibilidad semanal.", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-09T18:48:12-03:00 | Quality Engineer | crear_registro | US-1 | registro R-3: — → {"tipo": "action item", "descripcion": "Verificar con pruebas E2E (Selenium) que el aviso de revisión de huecos aparezca correctamente al modificar la duración o el descanso.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-09T18:49:02-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, verificables y cubren los casos de cálculo de huecos con duración y descanso.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:49:05-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear la funcionalidad mediante pruebas unitarias, de integración y E2E con pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:49:11-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico claro y de alto nivel basado en vistas y formularios robustos de Django para la validación de turnos, duraciones, descansos y cálculo de la rejilla semanal.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-09T18:49:15-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está escrita con el formato correcto de user story (rol, acción y valor de negocio).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:49:48-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida como 1 (Critical) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:49:53-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende claramente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:49:55-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la configuración y rejilla semanal en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:50:00-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points y cabe perfectamente dentro de la capacidad del sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:50:02-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos de desarrollo han sido identificados y registrados correctamente.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:50:07-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles del equipo para trabajar en US-1 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-09T18:50:13-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-09T18:51:59-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-09T18:52:02-03:00 | Tech Architect | crear_registro | US-3 | registro R-4: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-3 depende del correcto funcionamiento del cálculo de huecos y de la configuración de disponibilidad semanal establecida en US-1.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T18:52:05-03:00 | Dev Ana | crear_registro | US-3 | registro R-5: — → {"tipo": "action item", "descripcion": "Verificar la validación estricta de solapamientos con descanso activo al crear o editar citas en la agenda.", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-09T18:52:12-03:00 | Quality Engineer | crear_registro | US-3 | registro R-6: — → {"tipo": "action item", "descripcion": "Verificar mediante pruebas de seguridad e integración que los datos personales de pacientes en US-3 se almacenen y transmitan cifrados y bajo estricto control de acceso.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-09T18:53:09-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 son claros y verificables, cubriendo CRUD, solapamiento con descanso activo y privacidad.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:53:11-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo entiende cómo testear US-3 mediante pruebas unitarias, de integración y E2E (Selenium).", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:53:31-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico claro y de alto nivel respaldado por la arquitectura de Django, garantizando acceso privado bajo autenticación HTTPS y protección de datos personales.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-09T18:53:37-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está correctamente redactada como user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:53:40-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida como 1 (Critical) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:53:43-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende claramente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:53:52-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la gestión segura de citas y solapamientos en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:53:57-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 8 story points y cabe perfectamente dentro de la capacidad del sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:53:59-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias técnicas con US-1 y los registros de riesgos y action items han sido identificados correctamente.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:54:03-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles del equipo para trabajar en US-3 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-09T18:54:18-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-09T18:56:14-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-09T18:56:29-03:00 | Dev Ana | crear_registro | US-2 | registro R-7: — → {"tipo": "action item", "descripcion": "Verificar que la activación de vacaciones bloquee correctamente la generación de huecos y la toma de citas en US-3.", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-09T18:56:40-03:00 | Dev Bruno | crear_registro | US-2 | registro R-8: — → {"tipo": "riesgo", "descripcion": "Riesgo técnico: posibles solapamientos o conflictos con citas ya confirmadas al activar periodos de vacaciones en US-2.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-09T18:56:52-03:00 | Quality Engineer | crear_registro | US-2 | registro R-9: — → {"tipo": "action item", "descripcion": "Validar mediante pruebas de integración que la activación de vacaciones impida correctamente la reserva de nuevos huecos y maneje avisos si existen citas previas.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-09T18:57:39-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 son claros, verificables y cubren validación de fechas y pausa de huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:57:40-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo testear US-2 mediante pruebas funcionales de rangos y validación de huecos bloqueados.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-09T18:57:53-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un enfoque técnico claro y de alto nivel basado en la persistencia de rangos de fechas de pausa en el modelo de datos para invalidar dinámicamente la generación de huecos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-09T18:58:05-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está redactada correctamente como user story especificando rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:12-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida como 2 (High) en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:17-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo entiende la importancia de pausar la agenda.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:23-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar el funcionamiento de la pausa de vacaciones y la validación de fechas en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:33-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 3 story points y cabe perfectamente en la capacidad del sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:35-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias, riesgos (R-8) y action items (R-7, R-9) están identificados y registrados correctamente.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-09T18:58:55-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay personas disponibles del equipo para trabajar en US-2 durante el próximo sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-09T18:59:09-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
