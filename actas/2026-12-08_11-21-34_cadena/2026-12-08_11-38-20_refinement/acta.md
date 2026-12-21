# Acta: refinement — 2026-12-08_11-38-20_refinement

## Datos de la corrida

- **Ceremonia**: refinement
- **Objetivo**: Llevar las stories candidatas al Definition of Ready: aclarar la story y sus criterios de aceptación, estimarlas en story points, registrar dependencias, riesgos y action items, y pasar a Ready las que cumplen los 10 criterios del DoR.
- **Inicio**: 2026-12-08T11:38:20-03:00
- **Fin**: 2026-12-08T11:55:17-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 160 turnos por ceremonia; máximo de stories: 4; 40 turnos por story; vueltas por discusión (Ajuste de candidatas: 2, Aclaración: 2, Dependencias, riesgos y action items: 1, Definition of Ready: 1)
- **Turnos usados**: 112 de 160
- **Cómo terminó**: completa
- **Cadena**: 2026-12-08_11-21-34_cadena (vuelta 1)

## Resultado por story

| Story | Título | Estado final | Prioridad | Story points | DoR: criterios faltantes |
|---|---|---|---|---|---|
| US-1 | Configurar la disponibilidad semanal | Ready | 1 | 5 | ninguno |
| US-3 | Gestionar las citas | Ready | 2 | 8 | ninguno |
| US-2 | Vacaciones | Ready | 3 | 5 | ninguno |

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones:**
- Se refinaron y pasaron a *Ready* tres user stories de la Feature F-1: US-1 (Configurar la disponibilidad semanal, 5 SP), US-3 (Gestionar las citas, 8 SP) y US-2 (Vacaciones, 5 SP), cumpliendo los 10 criterios del DoR en cada una.
- Se acordaron aspectos técnicos fundamentales como el uso de cifrado AES-256 para datos sensibles, el manejo de concurrencia y solapamientos en citas, y el recálculo automático de la disponibilidad ante periodos vacacionales.

**Pendiente:**
- Resolver la política exacta de retención y purga de datos personales (responsable: PO).
- Mitigar el riesgo de latencia adicional por el cifrado/descifrado en consultas frecuentes (responsable: TA).

## Conversación

### Paso 1 — Presentación de candidatas

_completo_

**#1 Product Owner**: Presento las candidatas en orden de prioridad: US-1 (Configurar la disponibilidad semanal, P1), para definir horarios y huecos de atención; US-3 (Gestionar las citas, P1), para el CRUD completo de citas y control de solapamiento; y US-2 (Vacaciones, P2), para pausar la agenda. Todas han pasado a Refining.

### Paso 2 — Ajuste de candidatas

_terminó porque en una vuelta nadie agregó nada_

**#2 Product Owner**: _(pasó)_

**#3 Tech Architect**: _(pasó)_

**#4 Quality Engineer**: _(pasó)_

**#5 Dev Ana**: _(pasó)_

**#6 Dev Bruno**: _(pasó)_

**#7 Scrum Master**: _(pasó)_

### Paso 3.1 — Aclaración — US-1

_terminó por su límite de vueltas_

**#8 Product Owner**: He actualizado US-1 incorporando los criterios de aceptación sugeridos por el QE: validación de rangos inválidos de duración y descanso, validación de cruce de turnos y manejo del guardado sin huecos seleccionados.

**#9 Dev Ana**: _(pasó)_

**#10 Dev Bruno**: _(pasó)_

**#11 Quality Engineer**: Los criterios de aceptación actualizados son claros y testeables. Como caso límite o de error adicional, sugiero verificar el comportamiento cuando un hueco calculado cae exactamente en el horario de cierre de turno (por ejemplo, sesión de 50 minutos con inicio a las 13:10 en un turno que cierra a las 14:00): debe incluirse correctamente sin desbordar el turno.

**#12 Tech Architect**: _(pasó)_

**#13 Scrum Master**: _(pasó)_

**#14 Product Owner**: He incorporado el criterio propuesto por el QE sobre el hueco que finaliza exactamente en el cierre del turno.

**#15 Dev Ana**: _(pasó)_

**#16 Dev Bruno**: _(pasó)_

**#17 Quality Engineer**: _(pasó)_

**#18 Tech Architect**: Como caso límite técnico, propongo validar la consistencia de los datos en la base ante concurrencia al guardar la configuración de disponibilidad semanal, asegurando que la rejilla calculada en el backend replique exactamente las reglas de negocio de duración y descanso sin perder selecciones de huecos.

**#19 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-1

_completo_

**#20 Dev Ana**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos, la interfaz de configuración semanal en Django y las validaciones de turnos. Es manejable para un sprint.

**#21 Dev Bruno**: Estimación: 5
Justificación: Involucra lógica compleja de cálculo de huecos semanales por turnos y modalidades con descansos variables, validaciones estrictas, persistencia y pruebas exhaustivas.

**#22 Quality Engineer**: Estimación: 5
Justificación: Implica lógica de cálculo de rejilla semanal con manejo de duraciones y descansos para dos modalidades, validaciones robustas de rangos y turnos, y cobertura completa de pruebas unitarias, de integración y E2E (Selenium).

**#23 Tech Architect**: Estimación: 5
Justificación: Implica implementar la lógica de cálculo de huecos según duración y descanso, la gestión de turnos de mañana y tarde, la interfaz de rejilla semanal, las validaciones de rangos y la persistencia segura en la base de datos MySQL con sus respectivas pruebas unitarias, de integración y E2E.

**#24 Dev Ana** (registro): Story US-1 estimada con éxito (5 story points).

| Agente | Ronda 1 |
|---|---|
| Dev Ana | 5 |
| Dev Bruno | 5 |
| Quality Engineer | 5 |
| Tech Architect | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-1

_terminó por su límite de vueltas_

**#25 Tech Architect**: Riesgo técnico registrado en US-1 (R-1): Validar el rendimiento del cálculo y guardado de la rejilla semanal con la encriptación AES-256 en MySQL.

**#26 Dev Ana**: Action item creado (R-2) para validar el diseño responsive y usabilidad de US-1.

**#27 Dev Bruno**: He registrado el riesgo R-3 para verificar casos de solape de turnos y límites horarios en los cálculos de la rejilla semanal.

**#28 Quality Engineer**: Action item creado (R-4) para asegurar la cobertura completa de pruebas automatizadas con pytest y Selenium en los casos límite de la rejilla.

**#29 Product Owner**: _(pasó)_

**#30 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-1

_terminó por su límite de vueltas_

**#31 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-1 como cumplidos, validando la claridad de los criterios de aceptación y la comprensión de la estrategia de testing.

**#32 Tech Architect**: He registrado el criterio 7 del DoR para US-1 como cumplido (solución técnica de alto nivel definida y validada).

**#33 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-1 como cumplidos.

**#34 Dev Bruno**: _(pasó)_

**#35 Scrum Master**: He registrado el criterio 10 del DoR de US-1 como cumplido (el equipo cuenta con el staffing adecuado).

### Paso 3.5 — Ready — US-1

_completo_

**#36 Scrum Master**: US-1 cumple con todos los criterios del DoR y tiene sus story points asignados; la he movido a Ready.

### Paso 3.1 — Aclaración — US-3

_terminó por su límite de vueltas_

**#37 Product Owner**: He actualizado US-3 incorporando los escenarios de error por solapamiento de citas (considerando el descanso) y de validación de datos obligatorios al editar.

**#38 Dev Ana**: _(pasó)_

**#39 Dev Bruno**: _(pasó)_

**#40 Quality Engineer**: Los criterios de aceptación de US-3 son claros y cubren adecuadamente la gestión de citas y el manejo de datos sensibles. Como caso límite o de error, sugiero validar el comportamiento cuando se intenta crear una cita exactamente al finalizar el tiempo de descanso de una cita anterior: el sistema debe permitirla sin generar conflictos.

**#41 Tech Architect**: Como caso límite técnico, propongo validar el comportamiento del sistema cuando se producen peticiones concurrentes para crear citas en el mismo hueco disponible, asegurando que la restricción de solapamiento (incluyendo el descanso) evite duplicados a nivel de base de datos.

**#42 Scrum Master**: _(pasó)_

**#43 Product Owner**: He incorporado los escenarios sugeridos por el QE (cita justo al finalizar el descanso) y por el TA (concurrencia en creación de citas).

**#44 Dev Ana**: _(pasó)_

**#45 Dev Bruno**: _(pasó)_

**#46 Quality Engineer**: _(pasó)_

**#47 Tech Architect**: _(pasó)_

**#48 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-3

_completo_

**#49 Dev Ana**: Estimación: 5
Justificación: Involucra la lógica de gestión de citas, validaciones de solapamiento con descanso y control de concurrencia en backend y frontend. Adecuada para un sprint.

**#50 Dev Bruno**: Estimación: 8
Justificación: Requiere CRUD completo, listado con filtros, validación estricta de solapamientos incluyendo descansos y manejo de seguridad de datos personales con AES-256.

**#51 Quality Engineer**: Estimación: 8
Justificación: Involucra CRUD completo de citas, validación compleja de solapamientos con descansos, manejo y verificación de cifrado AES-256 para datos sensibles, y pruebas exhaustivas (unitarias, de integración y Selenium).

**#52 Tech Architect**: Estimación: 8
Justificación: Involucra la gestión completa (CRUD) de citas con lógica compleja de solapamiento de horarios incluyendo descansos dinámicos, validación contra disponibilidad semanal y periodos de vacaciones, paginación, filtros y pruebas exhaustivas (unitarias, integración y E2E).

**#53 Dev Ana**: Elegí 5 porque la lógica CRUD y las validaciones de solapamiento son conocidas, pero entiendo que la concurrencia y los datos sensibles agregan complejidad de pruebas y transaccionalidad, así que me parece razonable subir a 8.

**#54 Dev Bruno**: Estimé 8 puntos considerando la complejidad de asegurar transaccionalidad robusta frente a peticiones concurrentes y el cumplimiento estricto del cifrado AES-256 en reposo para los datos de los pacientes.

**#55 Quality Engineer**: Coincido con Bruno en que el impacto de garantizar pruebas rigurosas para la concurrencia, el cifrado AES-256 de datos sensibles y las reglas de solapamiento con descansos justifica plenamente los 8 puntos.

**#56 Tech Architect**: Coincido con el equipo en los 8 puntos debido a la complejidad técnica adicional que implican las validaciones de solapamiento con descansos variables, el manejo seguro de datos personales y las pruebas de concurrencia.

**#57 Dev Ana**: Estimación: 8
Justificación: Acordamos en 8 puntos por la complejidad de la concurrencia, el manejo de datos sensibles con cifrado y las validaciones de solapamiento con descansos.

**#58 Dev Bruno**: Estimación: 8
Justificación: Acordamos en 8 puntos por la complejidad técnica del manejo concurrente, las validaciones de solapamiento con descanso y la seguridad en datos sensibles.

**#59 Quality Engineer**: Estimación: 8
Justificación: Consensuado en 8 puntos por la complejidad añadida de asegurar transacciones concurrentes, pruebas robustas de cifrado AES-256 y reglas estrictas de solapamiento con descansos.

**#60 Tech Architect**: Estimación: 8
Justificación: Consensuado en 8 puntos por la complejidad en la lógica de solapamiento con descansos, transaccionalidad concurrente y encriptación de datos sensibles.

**#61 Dev Ana** (registro): Story US-3 estimada con éxito (8 story points).

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 5 | 8 |
| Dev Bruno | 8 | 8 |
| Quality Engineer | 8 | 8 |
| Tech Architect | 8 | 8 |

Valor final: 8 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-3

_terminó por su límite de vueltas_

**#62 Tech Architect**: Dependencia técnica registrada en US-3 (R-5): Depende de la correcta persistencia y cálculo de la disponibilidad semanal definida en US-1 para validar los huecos de las citas.

**#63 Dev Ana**: Action item creado (R-6) para cubrir pruebas de concurrencia y cifrado en US-3.

**#64 Dev Bruno**: He registrado el riesgo R-7 para validar la correcta aplicación y enmascaramiento del cifrado AES-256 en logs y respuestas de error para US-3.

**#65 Quality Engineer**: Action item creado (R-8) para diseñar los casos de prueba automatizados en pytest que validen los solapamientos con descansos y la privacidad de los datos en logs.

**#66 Product Owner**: _(pasó)_

**#67 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-3

_terminó por su límite de vueltas_

**#68 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-3 como cumplidos, validando la claridad de los escenarios de prueba y el entendimiento de la estrategia de testing.

**#69 Tech Architect**: He registrado el criterio 7 del DoR para US-3 como cumplido (solución técnica de alto nivel definida y validada).

**#70 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-3 como cumplidos.

**#71 Dev Bruno**: _(pasó)_

**#72 Scrum Master**: He registrado el criterio 10 del DoR de US-3 como cumplido.

### Paso 3.5 — Ready — US-3

_completo_

**#73 Scrum Master**: US-3 cumple con los 10 criterios del DoR y tiene sus story points; la he movido a Ready.

### Paso 3.1 — Aclaración — US-2

_terminó por su límite de vueltas_

**#74 Product Owner**: He actualizado US-2 incorporando los escenarios de error por fechas invertidas y de conflicto con citas existentes.

**#75 Dev Ana**: _(pasó)_

**#76 Dev Bruno**: _(pasó)_

**#77 Quality Engineer**: Los criterios de aceptación de US-2 son claros y cubren los casos principales y de error. Como caso límite adicional, sugiero validar qué ocurre si el rango de vacaciones comienza exactamente en el día y hora de una cita ya finalizada o justo antes de una cita futura, asegurando que no se solape de manera incorrecta.

**#78 Tech Architect**: Como caso límite técnico, propongo validar que la desactivación del modo vacaciones o la eliminación de periodos vacacionales recalcule correctamente la disponibilidad de huecos sin dejar estados inconsistentes en la base de datos.

**#79 Scrum Master**: _(pasó)_

**#80 Product Owner**: He incorporado los escenarios de vacaciones colindantes con citas y de eliminación del periodo vacacional con recálculo de disponibilidad.

**#81 Dev Ana**: _(pasó)_

**#82 Dev Bruno**: _(pasó)_

**#83 Quality Engineer**: _(pasó)_

**#84 Tech Architect**: _(pasó)_

**#85 Scrum Master**: _(pasó)_

### Paso 3.2 — Estimación (planning poker) — US-2

_completo_

**#86 Dev Ana**: Estimación: 3
Justificación: Implementar la gestión de periodos de vacaciones y su impacto en la disponibilidad y citas es directo y reutiliza lógica existente.

**#87 Dev Bruno**: Estimación: 5
Justificación: Implica validar rangos de fechas, verificar solapamientos con citas existentes y recalcular la disponibilidad, lo cual es moderadamente complejo pero bien delimitado.

**#88 Quality Engineer**: Estimación: 5
Justificación: Implica la validación de rangos de fechas, cruce con citas existentes, recálculo de disponibilidad y pruebas exhaustivas de escenarios límite de solapamiento.

**#89 Tech Architect**: Estimación: 3
Justificación: Implica la implementación del interruptor de modo vacaciones, el CRUD de periodos de fechas con validaciones y la integración con la lógica de bloqueo de huecos, incluyendo sus pruebas.

**#90 Dev Ana**: Estimé 3 porque las validaciones de fechas y el impacto en la disponibilidad son sencillos, pero entiendo que el recálculo al eliminar periodos y el cruce con citas existentes justifican subir a 5 para asegurar bien las pruebas y la consistencia.

**#91 Dev Bruno**: Estimé 5 puntos debido a la necesidad de validar cruces complejos y asegurar la consistencia y el recálculo correcto de la agenda al eliminar periodos vacacionales.

**#92 Quality Engineer**: Mantengo mi estimación de 5 puntos porque asegurar que el recálculo de disponibilidad al eliminar o modificar periodos vacacionales no afecte las citas confirmadas requiere pruebas de integración robustas.

**#93 Tech Architect**: Me sumo a los 5 puntos para asegurar una cobertura de pruebas sólida en los recálculos de disponibilidad y los solapamientos con periodos de vacaciones.

**#94 Dev Ana**: Estimación: 5
Justificación: Acordamos en 5 puntos para cubrir con solidez el recálculo de disponibilidad y las pruebas de integración con las citas.

**#95 Dev Bruno**: Estimación: 5
Justificación: Acordamos en 5 puntos para cubrir adecuadamente la complejidad de las validaciones de solapamiento y los recálculos de disponibilidad.

**#96 Quality Engineer**: Estimación: 5
Justificación: Consensuado en 5 puntos para garantizar una cobertura exhaustiva de pruebas en los solapamientos y el recálculo seguro de la agenda.

**#97 Tech Architect**: Estimación: 5
Justificación: Consensuado en 5 puntos por la complejidad en el recálculo de disponibilidad al gestionar solapamientos con citas y periodos vacacionales.

**#98 Dev Ana** (registro): Story US-2 estimada con éxito (5 story points).

| Agente | Ronda 1 | Ronda 2 |
|---|---|---|
| Dev Ana | 3 | 5 |
| Dev Bruno | 5 | 5 |
| Quality Engineer | 5 | 5 |
| Tech Architect | 3 | 5 |

Valor final: 5 story points (registrado por Dev Ana).

### Paso 3.3 — Dependencias, riesgos y action items — US-2

_terminó por su límite de vueltas_

**#99 Tech Architect**: Dependencia técnica registrada en US-2 (R-9): Depende de US-1 (disponibilidad semanal) para aplicar correctamente los bloqueos de vacaciones sobre los huecos existentes.

**#100 Dev Ana**: Action item creado (R-10) para asegurar las pruebas unitarias del recálculo de disponibilidad en US-2.

**#101 Dev Bruno**: He registrado el riesgo R-11 para verificar que la eliminación de un periodo vacacional no genere estados inconsistentes en la agenda concurrente.

**#102 Quality Engineer**: Action item creado (R-12) para diseñar las pruebas automatizadas que validen los conflictos de vacaciones y el recálculo de huecos.

**#103 Product Owner**: _(pasó)_

**#104 Scrum Master**: _(pasó)_

### Paso 3.4 — Definition of Ready — US-2

_terminó por su límite de vueltas_

**#105 Quality Engineer**: He registrado los criterios 5 y 8 del DoR de US-2 como cumplidos, validando la claridad de los criterios y la estrategia de pruebas.

**#106 Tech Architect**: He registrado el criterio 7 del DoR para US-2 como cumplido (solución técnica de alto nivel definida y validada).

**#107 Dev Ana**: He registrado los criterios 1, 2, 3, 4, 6 y 9 del DoR para US-2 como cumplidos.

**#108 Dev Bruno**: _(pasó)_

**#109 Scrum Master**: He registrado el criterio 10 del DoR de US-2 como cumplido.

### Paso 3.5 — Ready — US-2

_completo_

**#110 Scrum Master**: US-2 cumple con los 10 criterios del DoR y tiene sus story points; la he movido a Ready.

### Paso 4 — Actualizar fundamentos

_completo_

**#111 Tech Architect**: # Principios técnicos
- Arquitectura modular y desacoplada para garantizar escalabilidad y fácil mantenimiento.
- Cifrado de datos personales en tránsito y en reposo (AES-256 para almacenamiento y TLS 1.3 para transporte) para cumplir con normativas de privacidad.
- Trazabilidad y logging centralizado de eventos y accesos para auditoría de seguridad.

# Decisiones
- Se utilizará almacenamiento en base de datos relacional con encriptación a nivel de columna para los campos de datos personales (identificados por el PO para ser marcados como sensibles), aplicándose a US-1, US-2 y US-3.
- Autenticación y autorización basada en tokens JWT con control de acceso basado en roles (RBAC).
- Se validó la consistencia en el backend para el cálculo de rejillas semanales (US-1), la gestión transaccional concurrente y prevención de solapamientos con descansos para citas (US-3), así como el recálculo automático de disponibilidad ante periodos vacacionales (US-2).

# Preguntas abiertas y riesgos
- **Riesgo 1**: Latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes. (Dueño: TA)
- **Pregunta 1**: ¿Cuál será la política exacta de retención y purga de los datos personales almacenados? (Dueño: PO)

### Paso 5 — Cierre

_completo_

**#112 Scrum Master**: **Decisiones:**
- Se refinaron y pasaron a *Ready* tres user stories de la Feature F-1: US-1 (Configurar la disponibilidad semanal, 5 SP), US-3 (Gestionar las citas, 8 SP) y US-2 (Vacaciones, 5 SP), cumpliendo los 10 criterios del DoR en cada una.
- Se acordaron aspectos técnicos fundamentales como el uso de cifrado AES-256 para datos sensibles, el manejo de concurrencia y solapamientos en citas, y el recálculo automático de la disponibilidad ante periodos vacacionales.

**Pendiente:**
- Resolver la política exacta de retención y purga de datos personales (responsable: PO).
- Mitigar el riesgo de latencia adicional por el cifrado/descifrado en consultas frecuentes (responsable: TA).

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

## Cambios en el tablero

| Momento | Agente | Acción | Story | Detalle | Resultado |
|---|---|---|---|---|---|
| 2026-12-08T11:38:45-03:00 | Product Owner | cambiar_estado | US-1 | estado: Approved → Refining | aceptado |
| 2026-12-08T11:38:54-03:00 | Product Owner | cambiar_estado | US-3 | estado: Approved → Refining | aceptado |
| 2026-12-08T11:38:56-03:00 | Product Owner | cambiar_estado | US-2 | estado: Approved → Refining | aceptado |
| 2026-12-08T11:39:33-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Escenario: Configurar duración y descansos Dado que la psicóloga está en el panel de disponibilidad semanal Cuando ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde Entonces se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar → Escenario: Configurar duración y descansos Dado que la psicóloga está en el panel de disponibilidad semanal Cuando ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde Entonces se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar Escenario: Validación de rangos inválidos Dado que la psicóloga configura la disponibilidad semanal Cuando ingresa una duración fuera de rango (menor a 15 o mayor a 240 minutos) o un descanso negativo o superior a 120 minutos Entonces el sistema muestra un mensaje de error y no permite guardar Escenario: Validación de turnos cruzados Dado que la psicóloga configura los turnos de atención Cuando el cierre de la mañana es posterior al inicio de la tarde o la apertura de la tarde es anterior al cierre de la mañana Entonces el sistema rechaza la configuración con un error claro Escenario: Guardar sin huecos seleccionados Dado que la rejilla semanal muestra los huecos calculados Cuando la psicóloga intenta guardar sin haber marcado ningún hueco disponible Entonces el sistema advierte que no hay huecos activos y solicita marcar al menos uno o confirma la desactivación de la agenda para esa modalidad | aceptado |
| 2026-12-08T11:40:39-03:00 | Product Owner | editar_story | US-1 | criterios_aceptacion: Escenario: Configurar duración y descansos Dado que la psicóloga está en el panel de disponibilidad semanal Cuando ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde Entonces se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar Escenario: Validación de rangos inválidos Dado que la psicóloga configura la disponibilidad semanal Cuando ingresa una duración fuera de rango (menor a 15 o mayor a 240 minutos) o un descanso negativo o superior a 120 minutos Entonces el sistema muestra un mensaje de error y no permite guardar Escenario: Validación de turnos cruzados Dado que la psicóloga configura los turnos de atención Cuando el cierre de la mañana es posterior al inicio de la tarde o la apertura de la tarde es anterior al cierre de la mañana Entonces el sistema rechaza la configuración con un error claro Escenario: Guardar sin huecos seleccionados Dado que la rejilla semanal muestra los huecos calculados Cuando la psicóloga intenta guardar sin haber marcado ningún hueco disponible Entonces el sistema advierte que no hay huecos activos y solicita marcar al menos uno o confirma la desactivación de la agenda para esa modalidad → Escenario: Configurar duración y descansos Dado que la psicóloga está en el panel de disponibilidad semanal Cuando ingresa la duración de las sesiones y el descanso para online y presencial y los turnos de mañana y tarde Entonces se calcula y muestra la rejilla semanal con los huecos correctos y se pueden marcar o desmarcar para guardar Escenario: Validación de rangos inválidos Dado que la psicóloga configura la disponibilidad semanal Cuando ingresa una duración fuera de rango (menor a 15 o mayor a 240 minutos) o un descanso negativo o superior a 120 minutos Entonces el sistema muestra un mensaje de error y no permite guardar Escenario: Validación de turnos cruzados Dado que la psicóloga configura los turnos de atención Cuando el cierre de la mañana es posterior al inicio de la tarde o la apertura de la tarde es anterior al cierre de la mañana Entonces el sistema rechaza la configuración con un error claro Escenario: Guardar sin huecos seleccionados Dado que la rejilla semanal muestra los huecos calculados Quando la psicóloga intenta guardar sin haber marcado ningún hueco disponible Entonces el sistema advierte que no hay huecos activos y solicita marcar al menos uno o confirma la desactivación de la agenda para esa modalidad Escenario: Hueco que coincide con el cierre del turno Dado que se configuran los turnos de atención Quando un hueco calculado finaliza exactamente a la hora de cierre del turno Entonces el hueco se muestra y se incluye válidamente en la rejilla sin desbordar el horario de cierre | aceptado |
| 2026-12-08T11:41:57-03:00 | Dev Ana | estimar_story | US-1 | story_points: — → 5 | aceptado |
| 2026-12-08T11:42:35-03:00 | Tech Architect | crear_registro | US-1 | registro R-1: — → {"tipo": "riesgo", "descripcion": "Validar el rendimiento de la consulta y renderizado de la rejilla semanal con la encriptación de datos sensibles habilitada.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:43:02-03:00 | Dev Ana | crear_registro | US-1 | registro R-2: — → {"tipo": "action item", "descripcion": "Validar que la interfaz web sea responsive y fácil de usar para la psicóloga en dispositivos móviles y de escritorio", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-08T11:43:13-03:00 | Dev Bruno | crear_registro | US-1 | registro R-3: — → {"tipo": "riesgo", "descripcion": "Verificar casos de solape de turnos y límites horarios en los cálculos de la rejilla semanal", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-08T11:43:18-03:00 | Quality Engineer | crear_registro | US-1 | registro R-4: — → {"tipo": "action item", "descripcion": "Asegurar cobertura de pruebas automatizadas con pytest y Selenium para todos los casos límite de cálculo de rejilla y validación de turnos.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-08T11:43:32-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación son claros, estructurados en formato Dado/Cuando/Entonces e incluyen validaciones y casos límite testeables.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:43:33-03:00 | Quality Engineer | registrar_dor | US-1 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende la estrategia de pruebas, abarcando pytest para la lógica y Selenium para la interfaz del panel.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:43:53-03:00 | Tech Architect | registrar_dor | US-1 | dor criterio 7: — → {"cumplido": true, "motivo": "Se cuenta con una solución técnica clara de alto nivel basada en arquitectura modular Django/Python y almacenamiento seguro en MySQL.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-08T11:43:59-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 1: — → {"cumplido": true, "motivo": "La story tiene formato estándar de user story con rol, objetivo y valor de negocio bien definidos.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:01-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida claramente como 1-Critical en el backlog de la feature F-1.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:02-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre disponibilidad y gestión de huecos fueron explicados por el PO y entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:04-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:05-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 6: — → {"cumplido": true, "motivo": "Se identificaron las dependencias técnicas internas con la base de datos MySQL y encriptación de datos sensibles.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:07-03:00 | Dev Ana | registrar_dor | US-1 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo comprende cómo demostrar la funcionalidad en la Review mostrando la configuración de turnos y la rejilla interactiva.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:44:23-03:00 | Scrum Master | registrar_dor | US-1 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado de desarrollo, arquitectura, testing y producto para abordar la US-1.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-08T11:44:38-03:00 | Scrum Master | cambiar_estado | US-1 | estado: Refining → Ready | aceptado |
| 2026-12-08T11:45:08-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado Escenario: Protección de datos sensibles Dado que se registran datos personales del paciente (nombre, teléfono, email) en las citas Cuando se almacenan en la base de datos o se generan logs y respuestas de error Entonces los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error → Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado Escenario: Protección de datos sensibles Dado que se registran datos personales del paciente (nombre, teléfono, email) en las citas Cuando se almacenan en la base de datos o se generan logs y respuestas de error Entonces los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error Escenario: Error por solapamiento de citas Dado que existe una cita confirmada en un horario determinado (incluyendo el descanso configurado) Quando la psicóloga intenta crear o editar otra cita que se solapa total o parcialmente con ese intervalo Entonces el sistema rechaza la operación con un mensaje claro de conflicto de agenda Escenario: Validación de datos obligatorios al editar Dado que la psicóloga edita una cita existente Cuando deja vacíos los campos obligatorios (nombre o teléfono) o introduce un formato inválido Entonces el sistema muestra un error y no guarda los cambios | aceptado |
| 2026-12-08T11:45:38-03:00 | Product Owner | editar_story | US-3 | criterios_aceptacion: Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado Escenario: Protección de datos sensibles Dado que se registran datos personales del paciente (nombre, teléfono, email) en las citas Cuando se almacenan en la base de datos o se generan logs y respuestas de error Entonces los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error Escenario: Error por solapamiento de citas Dado que existe una cita confirmada en un horario determinado (incluyendo el descanso configurado) Quando la psicóloga intenta crear o editar otra cita que se solapa total o parcialmente con ese intervalo Entonces el sistema rechaza la operación con un mensaje claro de conflicto de agenda Escenario: Validación de datos obligatorios al editar Dado que la psicóloga edita una cita existente Cuando deja vacíos los campos obligatorios (nombre o teléfono) o introduce un formato inválido Entonces el sistema muestra un error y no guarda los cambios → Escenario: Listar y crear citas Dado que la psicóloga accede a la gestión de citas Cuando consulta el listado con filtros o crea una cita a mano con nombre, teléfono, modalidad y hora válida Entonces la cita queda registrada sin solaparse con otras y se muestra correctamente en el listado Escenario: Protección de datos sensibles Dado que se registran datos personales del paciente (nombre, teléfono, email) en las citas Cuando se almacenan en la base de datos o se generan logs y respuestas de error Entonces los datos se cifran en reposo con AES-256 y nunca se exponen en texto plano en logs ni en mensajes de error Escenario: Error por solapamiento de citas Dado que existe una cita confirmada en un horario determinado (incluyendo el descanso configurado) Quando la psicóloga intenta crear o editar otra cita que se solapa total o parcialmente con ese intervalo Entonces el sistema rechaza la operación con un mensaje claro de conflicto de agenda Escenario: Validación de datos obligatorios al editar Dado que la psicóloga edita una cita existente Cuando deja vacíos los campos obligatorios (nombre o teléfono) o introduce un formato inválido Entonces el sistema muestra un error y no guarda los cambios Escenario: Cita justo al finalizar el descanso Dado que existe una cita previa con su periodo de descanso activo Cuando se intenta crear una nueva cita cuyo inicio coincide exactamente con el fin del descanso de la anterior Entonces el sistema permite la creación de la nueva cita sin generar conflictos de solapamiento Escenario: Concurrencia en creación de citas Dado que múltiples solicitudes intentan agendar una cita en el mismo hueco disponible simultáneamente Cuando el sistema procesa las peticiones concurrentes Entonces aplica la restricción de solapamiento garantizando que solo una cita sea creada con éxito y las demás sean rechazadas por conflicto | aceptado |
| 2026-12-08T11:46:59-03:00 | Dev Ana | estimar_story | US-3 | story_points: — → 8 | aceptado |
| 2026-12-08T11:47:07-03:00 | Tech Architect | crear_registro | US-3 | registro R-5: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-3 depende de la correcta persistencia y cálculo de la disponibilidad semanal definida en US-1 para validar los huecos de las citas.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:47:17-03:00 | Dev Ana | crear_registro | US-3 | registro R-6: — → {"tipo": "action item", "descripcion": "Desarrollar pruebas de concurrencia y validación del cifrado AES-256 para la gestión de citas", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-08T11:47:25-03:00 | Dev Bruno | crear_registro | US-3 | registro R-7: — → {"tipo": "riesgo", "descripcion": "Validar la correcta aplicación y enmascaramiento del cifrado AES-256 en logs y respuestas de error para US-3", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-08T11:47:36-03:00 | Quality Engineer | crear_registro | US-3 | registro R-8: — → {"tipo": "action item", "descripcion": "Diseñar casos de prueba automatizados en pytest para verificar el rechazo de solapamientos con descansos y la ausencia de exposición de datos sensibles en logs.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-08T11:47:53-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-3 están redactados en formato Dado/Cuando/Entonces, cubriendo CRUD, solapamientos, descansos y protección de datos sensibles.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:48:01-03:00 | Quality Engineer | registrar_dor | US-3 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende la estrategia de pruebas, abarcando validaciones de concurrencia, enmascaramiento y pruebas con pytest y Selenium.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:48:05-03:00 | Tech Architect | registrar_dor | US-3 | dor criterio 7: — → {"cumplido": true, "motivo": "Se cuenta con una solución técnica de alto nivel para la gestión de citas y validación de solapamientos con descansos.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-08T11:48:11-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 1: — → {"cumplido": true, "motivo": "La story US-3 cumple con el formato estándar de user story (rol, acción y valor de negocio).", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:48:14-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida claramente como 2 en el backlog de la feature F-1.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:48:16-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre el flujo de citas y protección de datos fueron explicados por el PO y comprendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:48:17-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 8 story points, tamaño adecuado para completarse en un sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:48:21-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 6: — → {"cumplido": true, "motivo": "Se identificó la dependencia técnica con la disponibilidad semanal (US-1) y la infraestructura de base de datos MySQL con cifrado AES-256.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:48:23-03:00 | Dev Ana | registrar_dor | US-3 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo comprende cómo demostrar la gestión de citas, validación de solapamientos y protección de datos en la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:49:45-03:00 | Scrum Master | registrar_dor | US-3 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado para desarrollar y probar la gestión de citas de US-3.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-08T11:49:50-03:00 | Scrum Master | cambiar_estado | US-3 | estado: Refining → Ready | aceptado |
| 2026-12-08T11:50:06-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Escenario: Activar modo vacaciones Dado que la psicóloga está en el panel de vacaciones Cuando activa el modo vacaciones con un mensaje opcional y guarda Entonces la agenda se detiene y no se ofrecen huecos para reservar Escenario: Gestionar periodos de vacaciones Dado que la psicóloga está en la sección de periodos Quando agrega o borra un periodo con fecha de inicio y fin válidas Entonces los días dentro del periodo quedan bloqueados sin huecos de reserva → Escenario: Registrar periodo de vacaciones Dado que la psicóloga accede a la gestión de vacaciones Cuando selecciona un rango de fechas válido (desde y hasta) sin solaparse con citas existentes Entonces el periodo de vacaciones queda registrado y se bloquea la agenda para esos días Escenario: Error por fechas de vacaciones invertidas Dado que la psicóloga configura un periodo de vacaciones Cuando ingresa una fecha de inicio posterior a la fecha de fin Entonces el sistema muestra un error y rechaza el registro Escenario: Conflicto con citas existentes Dado que la psicóloga intenta registrar vacaciones en un rango donde ya existen citas confirmadas Cuando intenta guardar el periodo vacacional Entonces el sistema advierte el conflicto con las citas existentes y solicita reprogramarlas o cancelarlas antes de confirmar las vacaciones | aceptado |
| 2026-12-08T11:50:46-03:00 | Product Owner | editar_story | US-2 | criterios_aceptacion: Escenario: Registrar periodo de vacaciones Dado que la psicóloga accede a la gestión de vacaciones Cuando selecciona un rango de fechas válido (desde y hasta) sin solaparse con citas existentes Entonces el periodo de vacaciones queda registrado y se bloquea la agenda para esos días Escenario: Error por fechas de vacaciones invertidas Dado que la psicóloga configura un periodo de vacaciones Cuando ingresa una fecha de inicio posterior a la fecha de fin Entonces el sistema muestra un error y rechaza el registro Escenario: Conflicto con citas existentes Dado que la psicóloga intenta registrar vacaciones en un rango donde ya existen citas confirmadas Cuando intenta guardar el periodo vacacional Entonces el sistema advierte el conflicto con las citas existentes y solicita reprogramarlas o cancelarlas antes de confirmar las vacaciones → Escenario: Registrar periodo de vacaciones Dado que la psicóloga accede a la gestión de vacaciones Cuando selecciona un rango de fechas válido (desde y hasta) sin solaparse con citas existentes Entonces el periodo de vacaciones queda registrado y se bloquea la agenda para esos días Escenario: Error por fechas de vacaciones invertidas Dado que la psicóloga configura un periodo de vacaciones Cuando ingresa una fecha de inicio posterior a la fecha de fin Entonces el sistema muestra un error y rechaza el registro Escenario: Conflicto con citas existentes Dado que la psicóloga intenta registrar vacaciones en un rango donde ya existen citas confirmadas Когда intenta guardar el periodo vacacional Entonces el sistema advierte el conflicto con las citas existentes y solicita reprogramarlas o cancelarlas antes de confirmar las vacaciones Escenario: Vacaciones colindantes con citas Dado que existen citas previas o posteriores al periodo vacacional Cuando se configuran las vacaciones cuyo inicio coincide exactamente con el fin de una cita o fin coincide con el inicio de otra Entonces el sistema permite el registro de vacaciones sin alterar ni solapar las citas colindantes Escenario: Eliminación de periodo vacacional y recálculo Dado que existe un periodo de vacaciones registrado Cuando la psicóloga elimina el periodo vacacional Entonces el sistema recalcula y restablece la disponibilidad de huecos según la configuración semanal sin dejar estados inconsistentes | aceptado |
| 2026-12-08T11:52:26-03:00 | Dev Ana | estimar_story | US-2 | story_points: — → 5 | aceptado |
| 2026-12-08T11:52:31-03:00 | Tech Architect | crear_registro | US-2 | registro R-9: — → {"tipo": "dependencia", "descripcion": "Dependencia técnica: US-2 depende de US-1 (disponibilidad semanal) para aplicar correctamente los bloqueos de vacaciones sobre los huecos existentes.", "responsable": "ta", "estado": "abierto"} | aceptado |
| 2026-12-08T11:52:35-03:00 | Dev Ana | crear_registro | US-2 | registro R-10: — → {"tipo": "action item", "descripcion": "Implementar pruebas unitarias para validar el recálculo de disponibilidad al eliminar periodos de vacaciones en US-2", "responsable": "dev-ana", "estado": "abierto"} | aceptado |
| 2026-12-08T11:52:40-03:00 | Dev Bruno | crear_registro | US-2 | registro R-11: — → {"tipo": "riesgo", "descripcion": "Verificar que la eliminación de un periodo vacacional no genere estados inconsistentes en la agenda concurrente", "responsable": "dev-bruno", "estado": "abierto"} | aceptado |
| 2026-12-08T11:52:52-03:00 | Quality Engineer | crear_registro | US-2 | registro R-12: — → {"tipo": "action item", "descripcion": "Diseñar casos de prueba automatizados para verificar los conflictos de vacaciones con citas confirmadas y el recálculo correcto de huecos.", "responsable": "qe", "estado": "abierto"} | aceptado |
| 2026-12-08T11:53:09-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 5: — → {"cumplido": true, "motivo": "Los criterios de aceptación de US-2 son claros, testeables y cubren los casos principales, de error y de conflicto con citas.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:53:16-03:00 | Quality Engineer | registrar_dor | US-2 | dor criterio 8: — → {"cumplido": true, "motivo": "El equipo comprende cómo testear la gestión de vacaciones, los solapamientos y el recálculo de disponibilidad mediante pruebas automatizadas.", "agente": "qe", "rol": "QE"} | aceptado |
| 2026-12-08T11:53:27-03:00 | Tech Architect | registrar_dor | US-2 | dor criterio 7: — → {"cumplido": true, "motivo": "Se cuenta con una solución técnica de alto nivel para la gestión de vacaciones y su impacto en la disponibilidad.", "agente": "ta", "rol": "TA"} | aceptado |
| 2026-12-08T11:53:47-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 1: — → {"cumplido": true, "motivo": "La story US-2 tiene formato estándar de user story con rol, acción y valor de negocio.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:53:50-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 2: — → {"cumplido": true, "motivo": "La prioridad está definida claramente como 3 en el backlog de la feature F-1.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:53:55-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 3: — → {"cumplido": true, "motivo": "Los atributos de negocio sobre el paro de agenda y vacaciones fueron explicados por el PO y entendidos por el equipo.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:53:57-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 4: — → {"cumplido": true, "motivo": "La story está estimada en 5 story points, tamaño adecuado para completarse en un sprint.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:54:00-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 6: — → {"cumplido": true, "motivo": "Se identificó la dependencia técnica de US-2 con US-1 (disponibilidad semanal) para aplicar los bloqueos correctamente.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:54:02-03:00 | Dev Ana | registrar_dor | US-2 | dor criterio 9: — → {"cumplido": true, "motivo": "El equipo comprende cómo demostrar la gestión de vacaciones y su impacto en la agenda durante la Review.", "agente": "dev-ana", "rol": "Dev"} | aceptado |
| 2026-12-08T11:54:24-03:00 | Scrum Master | registrar_dor | US-2 | dor criterio 10: — → {"cumplido": true, "motivo": "El equipo cuenta con el staffing adecuado para desarrollar y verificar la historia de vacaciones US-2.", "agente": "sm", "rol": "SM"} | aceptado |
| 2026-12-08T11:54:32-03:00 | Scrum Master | cambiar_estado | US-2 | estado: Refining → Ready | aceptado |
