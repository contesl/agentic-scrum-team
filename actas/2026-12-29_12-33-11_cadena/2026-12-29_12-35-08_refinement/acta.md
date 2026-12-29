> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: refinement — 2026-12-29_12-35-08_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-29T12:35:08-03:00
- **Fin**: 2026-12-29T12:48:34-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 170 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Preguntas con dueño: 1, Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Revisión del DoR: 1, Criterio 9 y criterios del PO (DoR): 1, Registro del DoR: 1)
- **Turnos usados**: 110 de 170
- **Cómo terminó**: completa
- **Cadena**: 2026-12-29_12-33-11_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas y la agenda | Ready | 1 | 5 | ninguno |
| US-2 | Gestionar vacaciones y paradas de agenda | Ready | 2 | 3 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se completó con éxito el Backlog Refinement de las tres user stories planificadas: US-1 (Configurar la disponibilidad semanal), US-3 (Gestionar las citas y la agenda) y US-2 (Gestionar vacaciones y paradas de agenda).
- Las tres stories cumplieron los 10 criterios del DoR, se estimaron sus story points y fueron pasadas exitosamente al estado Ready.

**Pendiente:**
- Ninguna. Todas las stories candidatas quedaron listas (Ready) para ser tratadas en la próxima Sprint Planning.

## Conversación

### Paso 1 — Preguntas con dueño

_terminó por su límite de vueltas_

**#1 Scrum Master**: - P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"?
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?

**#2 Product Owner**: P2: decido: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que al ser acordada de forma directa (por ejemplo, por teléfono), no requiere un paso posterior de aprobación.

P3: decido: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones conservan su estado y horario actual en la base de datos, pero se le muestra un aviso destacado a la psicóloga en su panel para que pueda revisarlas, reubicarlas o cancelarlas manualmente si corresponde.

**#3 Tech Architect**: _(pasó)_

### Paso 2 — Registrar respuestas

_completo_

**#4 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que al ser acordada de forma directa (por ejemplo, por teléfono), no requiere un paso posterior de aprobación.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones conservan su estado y horario actual en la base de datos, pero se le muestra un aviso destacado a la psicóloga en su panel para que pueda revisarlas, reubicarlas o cancelarlas manualmente si corresponde.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes en este momento)*

### Paso 3 — Presentación de candidatas

_completo_

**#5 Product Owner**: Presento las stories candidatas para este refinamiento:
- **US-1 (Prioridad 1)**: Configurar la disponibilidad semanal. Busca definir la duración de sesiones, descansos, turnos y franjas horarias para habilitar los huecos de reserva.
- **US-3 (Prioridad 1)**: Gestionar las citas y la agenda. Busca permitir a la psicóloga ver, crear, editar y eliminar citas aplicando reglas estrictas de solapamiento y protección de datos personales.
- **US-2 (Prioridad 2)**: Gestionar vacaciones y paradas de agenda. Busca permitir pausar la agenda mediante modo vacaciones o periodos específicos.

Todas han sido pasadas al estado Refining.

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

**#14 Quality Engineer**: Para los criterios de aceptación de la US-1, propongo verificar los siguientes casos límite:
- **Configuración de duración y descanso:** Probar con valores extremos (ej. exactamente 15 minutos y 240 minutos) y valores fuera de rango (ej. 14 o 241 minutos) para asegurar que el sistema rechaza entradas inválidas.
- **Generación de huecos con descanso activo:** Validar que si el último hueco calculado termina después del cierre del turno, este no se genere (caso límite de solapamiento con el cierre exacto).
- **Cambio de configuración:** Verificar que al modificar la duración o el descanso de una modalidad, se emita correctamente el aviso exigiendo la revisión de los huecos.

**#15 Tech Architect**: _(pasó)_

**#16 Product Owner**: He incorporado los casos límite y de error propuestos por el QE a los criterios de aceptación de la US-1.

**#17 Dev Ana**: _(pasó)_

**#18 Dev Bruno**: _(pasó)_

**#19 Quality Engineer**: _(pasó)_

**#20 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-1

_completo_

**#21 Dev Ana**: Estimación: 5
Justificación: Implica diseñar la lógica de turnos, la rejilla semanal, la validación de duración/descanso y la persistencia en MySQL, contemplando los tests unitarios y E2E necesarios.

**#22 Dev Bruno**: Estimación: 5
La story requiere implementar lógica compleja de cálculo de huecos semanales por modalidad considerando descansos y rangos horarios, además de validaciones de límites y avisos de revisión, por lo que 5 puntos reflejan adecuadamente el esfuerzo de desarrollo y pruebas automatizadas.

**#23 Quality Engineer**: Estimación: 3
Justificación: La story incluye la lógica de cálculo de huecos con duraciones y descansos separados por modalidad, validaciones de rangos y generación de la rejilla semanal, además de las pruebas unitarias y de integración necesarias. Es una complejidad moderada y cabe cómodamente en un sprint.

**#24 Tech Architect**: Estimación: 5
Justificación: Implica la lógica compleja de cálculo de huecos según turnos, duración y descanso para ambas modalidades (online/presencial), la persistencia de la configuración en MySQL y las pruebas unitarias, de integración y E2E correspondientes.

**#25 Dev Ana**: Estimé 5 porque construir la lógica de generación de huecos según la modalidad, el descanso activo, los turnos y el aviso de reconfiguración requiere desarrollo backend y frontend robusto, además de cubrir con tests exhaustivos (pytest y Selenium).

**#26 Dev Bruno**: Coincido con Dev Ana: la complejidad de calcular correctamente la rejilla de huecos cruzando las reglas de duración, descansos, restricciones horarias y el manejo de cambios de configuración con advertencias requiere un desarrollo cuidadoso y pruebas unitarias, de integración y E2E exhaustivas. Por eso mantengo que 5 puntos es una estimación adecuada y realista.

**#27 Quality Engineer**: Estimé 3 considerando la lógica algorítmica principal, pero escuchando al equipo sobre la complejidad de las validaciones de turnos, el cálculo preciso de la rejilla con descansos y el esfuerzo completo de pruebas E2E con Selenium, veo totalmente razonable subir la estimación a 5 puntos.

**#28 Tech Architect**: Mantengo 5 puntos porque, además de la lógica de cálculo y solapamientos, asegurar la cobertura completa de pruebas E2E con Selenium y la persistencia robusta en Django/MySQL requiere ese nivel de esfuerzo.

**#29 Dev Ana**: Estimación: 5
Justificación: El equipo coincide en la complejidad del cálculo de la rejilla con descansos, las validaciones y el esfuerzo de testing E2E con Selenium.

**#30 Dev Bruno**: Estimación: 5
Matenemos los 5 puntos tras alinear criterios con el equipo sobre el esfuerzo completo de desarrollo, validación y pruebas E2E con Selenium en Django y MySQL.

**#31 Quality Engineer**: Estimación: 5
Justificación: Ajusto a 5 puntos alineándome con el consenso del equipo, contemplando la complejidad de las reglas de negocio de los huecos, la validación de turnos y la cobertura estricta de pruebas con pytest y Selenium.

**#32 Tech Architect**: Estimación: 5
Justificación: Tras escuchar al equipo y al QE, el consenso técnico se alinea en 5 puntos por la complejidad de la lógica de generación de huecos, las validaciones de turnos y la cobertura de pruebas requerida.

**#33 Dev Ana** (registro): Story US-1 estimada con éxito a 5 story points.

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 5 | 5 |
| Dev Bruno | 5 | 5 |
| Quality Engineer | 3 | 5 |
| Tech Architect | 5 | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-1

_terminó porque en una vuelta nadie agregó nada_

**#34 Tech Architect**: _(pasó)_

**#35 Dev Ana**: _(pasó)_

**#36 Dev Bruno**: _(pasó)_

**#37 Quality Engineer**: _(pasó)_

**#38 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-1

_terminó por su límite de vueltas_

**#39 Dev Ana**: Criterio 4: cumplido, ya que la story está estimada en 5 story points y es adecuada para un sprint. Criterio 6: cumplido, las dependencias y riesgos técnicos están identificados y registrados.

**#40 Dev Bruno**: _(pasó)_

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-1

_terminó por su límite de vueltas_

**#41 Product Owner**: Para la US-1 (Configurar la disponibilidad semanal):
- Criterio 1: Está escrita como user story clara con rol ("Como psicóloga"), acción ("quiero definir la duración de mis sesiones, mi descanso...") y valor ("para que solo se puedan agendar citas...").
- Criterio 2: Su prioridad es 1 (Critical), asegurando que se atienda primero por ser la base de la agenda.
- Criterio 3: El valor de negocio es garantizar que la psicóloga controle con precisión milimétrica cuándo atiende, evitando huecos no deseados y sobrecargas.
- Criterio 9: En la Review quiero ver funcionando el panel de configuración con los selectores de duración, descanso, turnos y días hacia adelante, y cómo se genera y guarda correctamente la rejilla semanal de huecos.

**#42 Dev Ana**: Criterio 1: cumplido, la story está correctamente redactada con rol, acción y valor.
Criterio 2: cumplido, la prioridad está definida en 1-Critical.
Criterio 3: cumplido, el valor de negocio está claro y asegura el control de la agenda.
Criterio 9: cumplido, en la Review podremos mostrar el panel de configuración con sus selectores y la generación de la rejilla semanal.

### Paso 5.6 — Registro del DoR — US-1

_terminó por su límite de vueltas_

**#43 Quality Engineer**: _(pasó)_

**#44 Tech Architect**: Criterio 7 del DoR registrado con éxito para la US-1.

**#45 Dev Ana**: Criterios 1, 2, 3 y 9 registrados correctamente para la US-1.

**#46 Dev Bruno**: Criterios 4 y 6 registrados como cumplidos para la US-1.

**#47 Scrum Master**: Criterio 10 del DoR registrado con éxito para la US-1.

### Paso 5.7 — Ready — US-1

_completo_

**#48 Scrum Master**: La US-1 cumple los 10 criterios del DoR y tiene story points, por lo que ha sido movida exitosamente a Ready.

### Paso 5.1 — Aclaración — US-3

_terminó por su límite de vueltas_

**#49 Product Owner**: _(pasó)_

**#50 Dev Ana**: _(pasó)_

**#51 Dev Bruno**: _(pasó)_

**#52 Quality Engineer**: Para la US-3, propongo verificar los siguientes casos límite y de error:
- **Solapamiento estricto:** Intentar agendar una cita que comience exactamente en el minuto final de otra o dentro del período de descanso activo obligatorio, verificando que el sistema rechace la operación.
- **Campos obligatorios:** Intentar crear o editar una cita omitiendo datos obligatorios (como el nombre del paciente o la modalidad) para asegurar que se muestren mensajes de error claros.
- **Datos protegidos / Seguridad:** Verificar que la visualización y eliminación de citas estén restringidas y protegidas adecuadamente contra accesos no autorizados.

**#53 Tech Architect**: _(pasó)_

**#54 Product Owner**: He actualizado los criterios de aceptación de la US-3 para incorporar de forma explícita los casos límite de solapamiento estricto, validación de campos obligatorios y protección de datos personales.

**#55 Dev Ana**: _(pasó)_

**#56 Dev Bruno**: _(pasó)_

**#57 Quality Engineer**: _(pasó)_

**#58 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-3

_completo_

**#59 Dev Ana**: Estimación: 5
Justificación: Implica implementar la lógica de agendamiento, control de solapamientos, validación de descansos y gestión de citas con backend Django y frontend, incluyendo tests unitarios y E2E.

**#60 Dev Bruno**: Estimación: 5
La gestión completa de citas (CRUD), combinada con validaciones estrictas de solapamiento, descansos activos y protección de datos sensibles, requiere un esfuerzo moderado de backend, frontend y pruebas exhaustivas, por lo que 5 puntos es adecuado.

**#61 Quality Engineer**: Estimación: 5
Justificación: Estimé 5 puntos considerando la complejidad de implementar la gestión completa de citas (CRUD), la validación rigurosa de solapamientos y descansos activos, y la cobertura integral con pruebas unitarias y de integración.

**#62 Tech Architect**: Estimación: 5
Justificación: Involucra la lógica de backend para altas, bajas, modificaciones y creaciones manuales de citas con validaciones estrictas de solapamiento, manejo de estados y cobertura con pytest y Selenium.

**#63 Dev Ana** (registro): Story US-3 estimada con éxito a 5 story points.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-3

_terminó porque en una vuelta nadie agregó nada_

**#64 Tech Architect**: _(pasó)_

**#65 Dev Ana**: _(pasó)_

**#66 Dev Bruno**: _(pasó)_

**#67 Quality Engineer**: _(pasó)_

**#68 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-3

_terminó por su límite de vueltas_

**#69 Dev Ana**: Criterio 4: cumplido, la story está estimada en 5 story points y es adecuada para un sprint. Criterio 6: cumplido, las dependencias y riesgos están identificados y registrados.

**#70 Dev Bruno**: Coincido con Dev Ana: el Criterio 4 está cumplido porque la story está estimada en 5 story points y es adecuada para un sprint, y el Criterio 6 está cumplido ya que las dependencias y riesgos técnicos están identificados y registrados en el tablero.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-3

_terminó por su límite de vueltas_

**#71 Product Owner**: Para la US-3 (Gestionar las citas y la agenda):
- Criterio 1: Está escrita como user story con el rol ("Como psicóloga"), acción ("quiero ver, crear, editar y eliminar mis citas") y valor ("para llevar mi agenda en un solo lugar").
- Criterio 2: Su prioridad es 1 (Critical), ya que es indispensable para operar las consultas diarias.
- Criterio 3: El valor de negocio es centralizar la gestión de pacientes y citas evitando duplicidades, cruces de horarios y asegurando la protección de datos personales.
- Criterio 9: En la Review quiero ver funcionando el panel de citas donde se crean, editan y eliminan registros, validando en vivo que el sistema bloquea solapamientos y protege la información confidencial.

**#72 Dev Ana**: Criterio 1: cumplido, la user story define claramente el rol, la acción y el valor de negocio.
Criterio 2: cumplido, la prioridad está establecida en 1-Critical.
Criterio 3: cumplido, el valor de negocio es claro respecto a la centralización y protección de la agenda.
Criterio 9: cumplido, en la Review podremos demostrar el panel de citas en funcionamiento, mostrando las validaciones de solapamiento y la protección de datos confidenciales.

### Paso 5.6 — Registro del DoR — US-3

_terminó por su límite de vueltas_

**#73 Quality Engineer**: _(pasó)_

**#74 Tech Architect**: Criterio 7 del DoR registrado con éxito para la US-3.

**#75 Dev Ana**: Criterios 1, 2, 3 y 9 registrados correctamente para la US-3.

**#76 Dev Bruno**: Criterios 4 y 6 registrados como cumplidos para la US-3.

**#77 Scrum Master**: Criterio 10 del DoR registrado con éxito para la US-3.

### Paso 5.7 — Ready — US-3

_completo_

**#78 Scrum Master**: La US-3 cumple con los 10 criterios del DoR y tiene story points, por lo que ha sido movida exitosamente a Ready.

### Paso 5.1 — Aclaración — US-2

_terminó por su límite de vueltas_

**#79 Product Owner**: _(pasó)_

**#80 Dev Ana**: _(pasó)_

**#81 Dev Bruno**: _(pasó)_

**#82 Quality Engineer**: Para la US-2, propongo validar los siguientes casos límite y de error:
- **Límite de caracteres:** Intentar ingresar un mensaje de vacaciones exactamente de 500 caracteres (válido) y de 501 caracteres (error).
- **Rango de fechas:** Intentar configurar un periodo de vacaciones con la fecha de inicio igual a la fecha de fin (válido, una jornada) y con la fecha de inicio posterior a la fecha de fin (error).

**#83 Tech Architect**: _(pasó)_

**#84 Product Owner**: He actualizado los criterios de aceptación de la US-2 para incorporar explícitamente los casos límite de 500/501 caracteres y de fecha de inicio igual a la de fin.

**#85 Dev Ana**: _(pasó)_

**#86 Dev Bruno**: _(pasó)_

**#87 Quality Engineer**: _(pasó)_

**#88 Tech Architect**: _(pasó)_

### Paso 5.2 — Estimación (planning poker) — US-2

_completo_

**#89 Dev Ana**: Estimación: 3
Justificación: Implementar la gestión de vacaciones y paradas de agenda requiere lógica de backend para rangos de fechas, validación de mensajes y su impacto en las citas, con complejidad moderada y menor que US-3.

**#90 Dev Bruno**: Estimación: 3
La gestión de vacaciones y paradas de agenda implica validaciones sencillas de rangos de fechas y longitud de textos, por lo que 3 story points cubren adecuadamente el desarrollo y las pruebas necesarias.

**#91 Quality Engineer**: Estimación: 3
Justificación: Estimé 3 puntos porque la funcionalidad de gestión de vacaciones y paradas de agenda tiene un alcance acotado, con validaciones sencillas de rangos de fechas y longitud de mensajes, incluyendo su cobertura de pruebas.

**#92 Tech Architect**: Estimación: 3
Justificación: Implica registrar periodos de vacaciones y paradas, validación de fechas y mensajes de error, con menor complejidad algorítmica que la generación de huecos.

**#93 Dev Ana** (registro): Story US-2 estimada con éxito a 3 story points.

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 3 |
| Dev Bruno | 3 |
| Quality Engineer | 3 |
| Tech Architect | 3 |

Valor final: 3 story points (registrado por Dev Ana).

### Paso 5.3 — Dependencias, riesgos y action items — US-2

_terminó porque en una vuelta nadie agregó nada_

**#94 Tech Architect**: _(pasó)_

**#95 Dev Ana**: _(pasó)_

**#96 Dev Bruno**: _(pasó)_

**#97 Quality Engineer**: _(pasó)_

**#98 Product Owner**: _(pasó)_

### Paso 5.4 — Revisión del DoR — US-2

_terminó por su límite de vueltas_

**#99 Dev Ana**: Criterio 4: cumplido, la story está estimada en 3 story points y cabe perfectamente en un sprint. Criterio 6: cumplido, no se identifican dependencias externas complejas para esta story.

**#100 Dev Bruno**: Coincido con Dev Ana: el Criterio 4 está cumplido ya que la story cuenta con 3 story points asignados y es adecuada para un sprint, y el Criterio 6 está cumplido porque no se registran dependencias externas complejas para esta funcionalidad.

### Paso 5.5 — Criterio 9 y criterios del PO (DoR) — US-2

_terminó por su límite de vueltas_

**#101 Product Owner**: Para la US-2 (Gestionar vacaciones y paradas de agenda):
- Criterio 1: Está escrita como user story con rol ("Como psicóloga"), acción ("quiero poder parar la agenda cuando no atiendo") y valor (implícito en la pausa de la agenda para evitar citas en vacaciones).
- Criterio 2: Su prioridad es 2 (High), permitiendo pausar la atención cuando sea necesario.
- Criterio 3: El valor de negocio es asegurar que la psicóloga pueda tomarse descanso sin recibir reservas accidentales.
- Criterio 9: En la Review quiero ver funcionando la activación del modo vacaciones con su mensaje descriptivo y cómo el sistema bloquea automáticamente la agenda en las fechas seleccionadas.

**#102 Dev Ana**: Criterio 1: cumplido, la user story define el rol, la acción de parar la agenda y el valor de negocio.
Criterio 2: cumplido, la prioridad en el backlog es 2-High.
Criterio 3: cumplido, el valor de negocio de evitar reservas durante las vacaciones es claro.
Criterio 9: cumplido, en la Review demostraremos la activación del modo vacaciones con su mensaje y el bloqueo automático de la agenda.

### Paso 5.6 — Registro del DoR — US-2

_terminó por su límite de vueltas_

**#103 Quality Engineer**: _(pasó)_

**#104 Tech Architect**: Criterio 7 del DoR registrado con éxito para la US-2.

**#105 Dev Ana**: Criterios 1, 2, 3 y 9 registrados con éxito para la US-2.

**#106 Dev Bruno**: Criterios 4 y 6 registrados como cumplidos para la US-2.

**#107 Scrum Master**: Criterio 10 del DoR registrado con éxito para la US-2.

### Paso 5.7 — Ready — US-2

_completo_

**#108 Scrum Master**: La US-2 cumple con los 10 criterios del DoR y tiene sus story points, por lo que fue movida exitosamente a Ready.

### Paso 6 — Actualizar fundamentos

_completo_

**#109 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que al ser acordada de forma directa (por ejemplo, por teléfono), no requiere un paso posterior de aprobación.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones conservan su estado y horario actual en la base de datos, pero se le muestra un aviso destacado a la psicóloga en su panel para que pueda revisarlas, reubicarlas o cancelarlas manualmente si corresponde.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes en este momento)*

### Paso 7 — Cierre

_completo_

**#110 Scrum Master**: **Decisiones:**
- Se completó con éxito el Backlog Refinement de las tres user stories planificadas: US-1 (Configurar la disponibilidad semanal), US-3 (Gestionar las citas y la agenda) y US-2 (Gestionar vacaciones y paradas de agenda).
- Las tres stories cumplieron los 10 criterios del DoR, se estimaron sus story points y fueron pasadas exitosamente al estado Ready.

**Pendiente:**
- Ninguna. Todas las stories candidatas quedaron listas (Ready) para ser tratadas en la próxima Sprint Planning.

## DoR por story

### US-1 — Configurar la disponibilidad semanal

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está escrita correctamente como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo comprende perfectamente. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación son claros, verificables y cubren casos límite y de error. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos están identificados y registrados en el tablero. | Dev Bruno |
| 7 | sí | Existe una solución técnica clara basada en Django, MySQL y la lógica de negocio para la generación de huecos y control de descansos. | Tech Architect |
| 8 | sí | El equipo cuenta con el enfoque de pruebas automatizadas con pytest y Selenium para validar la rejilla y los huecos. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la configuración de disponibilidad y la rejilla semanal en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad completa del equipo para trabajar en la US-1 durante el sprint. | Scrum Master |

### US-3 — Gestionar las citas y la agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | Está redactada correctamente como user story con rol, acción y valor de negocio. | Dev Ana |
| 2 | sí | Tiene prioridad 1 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y el equipo lo entiende. | Dev Ana |
| 4 | sí | La story está estimada en 5 story points y es adecuada para un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-3 son claros, verificables e incluyen validaciones de solapamiento y protección de datos. | Quality Engineer |
| 6 | sí | Las dependencias y riesgos técnicos de la US-3 están identificados y registrados en el tablero. | Dev Bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia, validación de solapamientos y protección de datos personales en la gestión de citas mediante Django y MySQL. | Tech Architect |
| 8 | sí | El equipo tiene claro el enfoque para testear la gestión de citas, solapamientos y seguridad de datos sensibles. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar el funcionamiento de la gestión de citas y validaciones en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-3 durante el sprint. | Scrum Master |

### US-2 — Gestionar vacaciones y paradas de agenda

| Criterio | Cumplido | Motivo | Registrado por |
|---|---|---|---|
| 1 | sí | La story está correctamente estructurada como user story con rol, acción y valor. | Dev Ana |
| 2 | sí | Tiene prioridad 2 definida en el backlog. | Dev Ana |
| 3 | sí | El valor de negocio está explicado y entendido por el equipo. | Dev Ana |
| 4 | sí | La story está estimada en 3 story points y cabe perfectamente en un sprint. | Dev Bruno |
| 5 | sí | Los criterios de aceptación de US-2 son claros, verificables e incluyen casos límite para el mensaje de vacaciones y las fechas. | Quality Engineer |
| 6 | sí | No se identifican dependencias externas complejas para la US-2. | Dev Bruno |
| 7 | sí | Existe un diseño técnico claro para la persistencia y control de vacaciones y bloqueos de agenda en Django y MySQL. | Tech Architect |
| 8 | sí | El equipo comprende cómo testear la funcionalidad de vacaciones, paradas de agenda y sus validaciones de errores. | Quality Engineer |
| 9 | sí | El equipo sabe cómo mostrar la funcionalidad de vacaciones y bloqueos en la Review. | Dev Ana |
| 10 | sí | Hay disponibilidad de personal del equipo para trabajar en la US-2 durante el sprint. | Scrum Master |

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-29T12:35:27-03:00 | Product Owner | cambiar_estado | US-1 | estado: Prioritized → Refining | aceptado |
| 2026-12-29T12:35:30-03:00 | Product Owner | cambiar_estado | US-3 | estado: Prioritized → Refining | aceptado |
| 2026-12-29T12:35:31-03:00 | Product Owner | cambiar_estado | US-2 | estado: Prioritized → Refining | aceptado |
| 2026-12-29T12:36:19-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Dado que la psicóloga configura la disponibilidad semanal, Cuando ingresa una duración entre 15 y 240 min, un descanso entre 0 y 120 min, turnos válidos y días hacia adelante entre 7 y 365, Entonces se guardan correctamente los huecos disponibles. Y si ingresa valores fuera de rango o turnos inválidos, Entonces el sistema muestra un mensaje de error claro. → Dado que la psicóloga configura la disponibilidad semanal, Cuando ingresa una duración entre 15 y 240 min, un descanso entre 0 y 120 min, turnos válidos y días hacia adelante entre 7 y 365, Entonces se guardan correctamente los huecos disponibles. Y si ingresa valores fuera de rango (como duración menor a 15 o mayor a 240, o descanso mayor a 120) o turnos inválidos donde el cierre no es posterior a la apertura, Entonces el sistema muestra un mensaje de error claro. Dado que la psicóloga genera la rejilla semanal, Cuando un hueco calculado termina después del cierre exacto del turno, Entonces el sistema excluye dicho hueco de la oferta. Dado que la psicóloga modifica la duración o el descanso de una modalidad, Cuando guarda los cambios, Entonces el sistema emite un aviso claro exigiendo la revisión y revalidación de los huecos de esa modalidad. | aceptado |
| 2026-12-29T12:37:21-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-29T12:37:38-03:00 | Dev Bruno | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Verificar compatibilidad de zonas horarias y formato de almacenamiento de horas en MySQL para los huecos de disponibilidad.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-29T12:37:41-03:00 | Quality Engineer | crear_registro | US-1 | registro R-2: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: posibles discrepancias en el cálculo de huecos con descansos activos si los husos horarios o formatos de hora no están estandarizados en el backend.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-29T12:38:18-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, verificables y cubren casos límite y de error.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:38:20-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo cuenta con el enfoque de pruebas automatizadas con pytest y Selenium para validar la rejilla y los huecos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:38:39-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe una solución técnica clara basada en Django, MySQL y la lógica de negocio para la generación de huecos y control de descansos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-29T12:38:50-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "Está escrita correctamente como user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:38:52-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 1 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:38:54-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo comprende perfectamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:38:56-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar el funcionamiento de la configuración de disponibilidad y la rejilla semanal en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:39:03-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points y es adecuada para un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:39:08-03:00 | Dev Bruno | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos están identificados y registrados en el tablero.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:39:47-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad completa del equipo para trabajar en la US-1 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-29T12:40:22-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-29T12:40:55-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Dado que la psicóloga gestiona las citas en su panel y US-3 contiene datos personales protegidos, Cuando crea, edita o elimina una cita validando campos obligatorios, solapamientos estrictos (incluyendo el descanso activo) y disponibilidad, Entonces la agenda se actualiza correctamente y los datos se almacenan protegidos. → Dado que la psicóloga gestiona las citas en su panel y US-3 contiene datos personales protegidos, Cuando crea, edita o elimina una cita validando campos obligatorios, solapamientos estrictos (incluyendo el descanso activo) y disponibilidad, Entonces la agenda se actualiza correctamente y los datos se almacenan protegidos. Y si intenta agendar una cita que se solapa exactamente con otra o cae dentro del descanso activo, o si omite campos obligatorios (como paciente o modalidad), Entonces el sistema muestra un error claro y rechaza la operación. Dado que la información de las citas es confidencial, Cuando se listan, visualizan o eliminan, Entonces el sistema valida que estén protegidas contra accesos no autorizados. | aceptado |
| 2026-12-29T12:41:46-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 5 | aceptado |
| 2026-12-29T12:41:52-03:00 | Dev Bruno | crear_registro | US-3 | registro R-3: — → {"tipo": "riesgo", "descripcion": "Asegurar la encriptación y control de acceso robusto para los datos personales sensibles de los pacientes en las citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-29T12:41:55-03:00 | Quality Engineer | crear_registro | US-3 | registro R-4: — → {"tipo": "riesgo", "descripcion": "Riesgo de calidad: posibles fallas en la validación de solapamientos complejos y tiempos de descanso al concurrir múltiples reservas simultáneas sobre la misma agenda.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-29T12:42:26-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 son claros, verificables e incluyen validaciones de solapamiento y protección de datos.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:42:28-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo tiene claro el enfoque para testear la gestión de citas, solapamientos y seguridad de datos sensibles.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:42:34-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un diseño técnico claro para la persistencia, validación de solapamientos y protección de datos personales en la gestión de citas mediante Django y MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-29T12:42:38-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "Está redactada correctamente como user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:43:47-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 1 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:43:49-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y el equipo lo entiende.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:43:53-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar el funcionamiento de la gestión de citas y validaciones en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:43:57-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points y es adecuada para un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:44:01-03:00 | Dev Bruno | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Las dependencias y riesgos técnicos de la US-3 están identificados y registrados en el tablero.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:44:10-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad de personal del equipo para trabajar en la US-3 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-29T12:44:19-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-29T12:44:52-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones con un mensaje de hasta 500 caracteres o agrega un periodo con fecha de inicio anterior o igual a la fin, Entonces se guarda correctamente y se bloquea la agenda. Y si la fecha de inicio es posterior al fin o el mensaje supera los 500 caracteres, Entonces el sistema muestra un error. → Dado que la psicóloga accede al panel de vacaciones, Cuando activa el modo vacaciones con un mensaje de hasta 500 caracteres o agrega un periodo con fecha de inicio anterior o igual a la fin, Entonces se guarda correctamente y se bloquea la agenda. Y si la fecha de inicio es posterior al fin o el mensaje supera los 500 caracteres, Entonces el sistema muestra un error. Dado que se definen límites de texto y fechas, Cuando se ingresa un mensaje exactamente de 500 caracteres o un periodo con fecha de inicio igual a la de fin, Entonces el sistema lo acepta y procesa correctamente. Y si el mensaje tiene 501 caracteres o la fecha de inicio es posterior al fin, Entonces el sistema rechaza la entrada con un mensaje claro. | aceptado |
| 2026-12-29T12:45:29-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 3 | aceptado |
| 2026-12-29T12:47:04-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 son claros, verificables e incluyen casos límite para el mensaje de vacaciones y las fechas.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:47:05-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo testear la funcionalidad de vacaciones, paradas de agenda y sus validaciones de errores.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-29T12:47:12-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Existe un diseño técnico claro para la persistencia y control de vacaciones y bloqueos de agenda en Django y MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-29T12:47:16-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story está correctamente estructurada como user story con rol, acción y valor.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:17-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "Tiene prioridad 2 definida en el backlog.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:19-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "El valor de negocio está explicado y entendido por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:20-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo sabe cómo mostrar la funcionalidad de vacaciones y bloqueos en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:31-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 3 story points y cabe perfectamente en un sprint.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:36-03:00 | Dev Bruno | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "No se identifican dependencias externas complejas para la US-2.", "agente": "dev-bruno", "rol": "Dev"} | aceptado |
| 2026-12-29T12:47:47-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "Hay disponibilidad de personal del equipo para trabajar en la US-2 durante el sprint.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-29T12:48:28-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
