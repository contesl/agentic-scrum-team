# Feature Specification: Retrospectiva de la preparación

**Feature Branch**: `010-retrospectiva-preparacion`

**Created**: 2026-12-25

**Status**: Draft

**Input**: Descripción del usuario en [docs/entradas-specs/010-retrospectiva.md](../../docs/entradas-specs/010-retrospectiva.md): "Retrospectiva de la preparación: una novena ceremonia en la que el equipo revisa cómo trabajó en la cadena y propone mejoras a sus propias instrucciones y agendas, que la persona aprueba o descarta. Con ella el proyecto cierra el ciclo PDCA (planificar, hacer, verificar, actuar) y el README tiene que hacerlo notar."

## Contexto

Hoy el ciclo de mejora lo cierra la persona: corre la cadena, mide, lee las actas, registra debilidades y corrige instrucciones y agendas (principio VI(b) de la constitución). El equipo no mira su propio trabajo.

Con esta spec el equipo revisa su trabajo al final de la cadena y propone pocas mejoras concretas. La persona decide cuáles se aplican (*human in the lead*): nada se cambia solo.

| Etapa (PDCA) | Qué es en este proyecto |
|---|---|
| Plan (planificar) | Specs con Spec Kit, agendas de las ceremonias, Feature de entrada y Sprint Planning |
| Do (hacer) | La cadena de ceremonias que corre el equipo |
| Check (verificar) | La medición, la verificación de integridad, las observaciones de falla silenciosa y la lectura de las actas |
| Act (actuar) | **La retrospectiva**: el equipo propone mejoras y la persona aprueba cuáles se aplican |

Es una retrospectiva **de la preparación**, no la del sprint: el equipo todavía no construye ni hace Review.

## User Scenarios & Testing *(mandatory)*

Las cinco historias tienen prioridad P1: la spec se entrega completa. Están en orden de dependencia.

### User Story 1 - La ceremonia de retrospectiva (Priority: P1)

Como equipo, queremos revisar al final de la cadena cómo trabajamos: qué salió bien, qué no, qué cambiaríamos y qué acciones proponemos, facilitados por el SM y cada uno desde su rol.

**Why this priority**: sin la ceremonia no hay propuestas ni etapa Act.

**Independent Test**: correr la cadena con el modelo falso y comprobar que hay un noveno eslabón con su acta, y que no cambió ninguna story ni sprint.

**Acceptance Scenarios**:

1. **Given** la retrospectiva activada, **When** la cadena termina el Sprint Planning, **Then** corre la retrospectiva como noveno eslabón, facilitada por el SM, y deja su acta dentro de la carpeta de la cadena.
2. **Given** la retrospectiva en curso, **When** el equipo recibe su contexto, **Then** ese contexto incluye el resumen de la cadena, las métricas que se pueden calcular desde las actas y las observaciones sobre el resultado.
3. **Given** la retrospectiva en curso, **When** un agente intenta cambiar una story o un sprint, **Then** el cambio se rechaza y el agente sigue.
4. **Given** que la cuota se agota durante la retrospectiva, **When** el usuario continúa la cadena, **Then** la retrospectiva se retoma como las demás ceremonias y no se repiten los eslabones terminados.
5. **Given** la retrospectiva desactivada en la configuración de la cadena, **When** la cadena corre, **Then** tiene ocho eslabones y termina igual que antes de esta spec.

---

### User Story 2 - Propuestas concretas, pendientes de aprobación (Priority: P1)

Como usuario, quiero propuestas que pueda aplicar o descartar, no reflexiones generales.

**Why this priority**: es el resultado útil de la ceremonia y lo que mantiene a la persona a cargo.

**Independent Test**: con una cadena terminada que tenga propuestas, listarlas, aprobar una, descartar otra con motivo y comprobar lo registrado y que ningún archivo de instrucciones ni agendas cambió.

**Acceptance Scenarios**:

1. **Given** una retrospectiva terminada, **When** el usuario abre su acta, **Then** hay una sección de propuestas y cada una indica problema observado, evidencia (acta, métrica u observación), cambio propuesto, archivo y sección que tocaría, rol dueño y estado "pendiente".
2. **Given** que el equipo plantea más propuestas que el máximo, **When** se registran, **Then** solo quedan hasta el máximo (3 por defecto) y el acta dice que las demás no entraron.
3. **Given** una propuesta sin evidencia verificable, **When** se registra, **Then** queda marcada "sin evidencia".
4. **Given** una propuesta pendiente, **When** el usuario la aprueba con un comando, **Then** queda "aprobada", a nombre del usuario y con fecha, y no se modifica ningún archivo de instrucciones, conocimiento ni agendas.
5. **Given** una propuesta pendiente, **When** el usuario la descarta sin motivo, **Then** el comando lo rechaza y la propuesta sigue pendiente; **When** la descarta con motivo, **Then** quedan la decisión y el motivo.
6. **Given** una propuesta ya decidida o que no existe, **When** el usuario intenta decidirla, **Then** el comando explica el problema y no cambia nada.

---

### User Story 3 - ¿El equipo encuentra lo que ya sabemos? (Priority: P1)

Como usuario, quiero saber si la retrospectiva detecta debilidades reales.

**Why this priority**: sin esta comprobación no se sabe si las propuestas tienen relación con los problemas conocidos.

**Independent Test**: medir una cadena con propuestas preparadas (unas coinciden con debilidades registradas, otras no) y comprobar el conteo y el detalle.

**Acceptance Scenarios**:

1. **Given** una cadena con retrospectiva, **When** el usuario la mide, **Then** la medición informa por separado las debilidades conocidas que coinciden con propuestas sostenidas con evidencia de actas y las sostenidas solo con métricas u observaciones, explica la diferencia y lista cada coincidencia para leerla a mano.
2. **Given** una propuesta sin evidencia que se parece a una debilidad conocida, **When** se mide, **Then** no cuenta como coincidencia.
3. **Given** una debilidad que coincide con una propuesta que cita un acta y con otra que cita solo una métrica, **When** se mide, **Then** cuenta una sola vez, entre las sostenidas con actas.
4. **Given** una cadena sin retrospectiva o una cadena anterior a esta spec, **When** se mide, **Then** la métrica nueva figura como "sin datos" y las demás no cambian.

---

### User Story 4 - Todo lo que hoy funciona sigue funcionando (Priority: P1)

Como usuario, quiero que el eslabón nuevo no rompa nada.

**Why this priority**: principio VII, las specs cerradas se mantienen en verde.

**Independent Test**: correr la suite, la demo sin clave y el recorrido del experimento con el modelo falso.

**Acceptance Scenarios**:

1. **Given** el modelo falso, **When** corren la cadena, la demo sin clave y el recorrido del experimento, **Then** terminan bien, con respuestas previstas para la retrospectiva.
2. **Given** una cadena terminada con retrospectiva, **When** se verifica su integridad, **Then** el acta de la retrospectiva está incluida, y decidir una propuesta después no hace fallar la verificación.
3. **Given** la agenda y las instrucciones nuevas, **When** se revisan, **Then** no contienen nada del dominio de la Feature.

---

### User Story 5 - Documentación y gobierno (Priority: P1)

Como lector del proyecto, quiero entender en lenguaje simple que con la retrospectiva se cierra el ciclo PDCA y que la persona decide en la etapa Act.

**Why this priority**: es un requisito explícito de la spec.

**Independent Test**: leer los documentos y comprobar que cada punto de FR-015 a FR-018 y FR-022 está.

**Acceptance Scenarios**:

1. **Given** el README, **When** se lee "Qué es" o "Cómo fluye", **Then** aparece la tabla Plan, Do, Check, Act, se dice que en Act el equipo propone y la persona decide, y el diagrama de la cadena incluye la retrospectiva.
2. **Given** la ficha del sistema, **When** se busca la retrospectiva, **Then** explica qué hace, cómo aprobar o descartar propuestas y cómo desactivarla.

### Edge Cases

- La compuerta no se cumple o el Sprint Planning termina sin candidatas: la retrospectiva corre igual, porque es cuando más hay para revisar.
- La cadena espera la aprobación del Sprint Planning o fue rechazada: la retrospectiva no corre hasta que el Sprint Planning se apruebe y termine.
- El equipo no propone nada: el acta lo dice y la cadena termina normalmente.
- Una propuesta señala un archivo que no existe, fuera de instrucciones, conocimiento o agendas, o un dueño que no es un rol del equipo: se marca como no válida y no se puede aprobar.
- La respuesta del modelo con las propuestas no cumple el formato: se trata como las demás salidas estructuradas inválidas; la cadena no se rompe.
- Las métricas o las observaciones no se pueden calcular (por ejemplo, el tablero no responde): la retrospectiva corre con lo disponible y el acta dice qué faltó.
- La retrospectiva queda cortada: al continuar corre de nuevo, como las demás ceremonias; el acta interrumpida se conserva, pero solo valen las propuestas de la última corrida.
- La persona quiere decidir propuestas de una cadena cuyas actas fueron alteradas: la verificación de integridad lo sigue detectando.

## Requirements *(mandatory)*

### Functional Requirements

**Ceremonia**

- **FR-001**: La cadena MUST incluir la retrospectiva como último eslabón, después del Sprint Planning, activada por defecto y desactivable en la configuración de la cadena, con un comentario que explique la opción y su costo en pedidos.
- **FR-002**: La agenda MUST ser un dato fijo, facilitada por el SM, con pasos para qué salió bien, qué no salió bien, qué cambiaríamos y acciones, y un máximo de turnos por paso y por ceremonia. Participan los seis agentes.
- **FR-003**: El contexto MUST incluir el resumen de la cadena, las métricas calculables desde las actas hasta ese momento y las observaciones sobre el resultado, calculadas antes de empezar la ceremonia.
- **FR-004**: La retrospectiva MUST ser de solo lectura sobre stories y sprints, y el sistema MUST imponerlo (principio II).
- **FR-005**: La retrospectiva MUST cortarse y continuarse como las demás ceremonias.

**Propuestas**

- **FR-006**: Cada propuesta MUST salir del modelo como salida estructurada validada y tener problema observado, evidencia, cambio propuesto, archivo, sección y rol dueño.
- **FR-007**: El sistema MUST limitar las propuestas por retrospectiva a un máximo configurable (3 por defecto).
- **FR-008**: El sistema MUST marcar "sin evidencia" toda propuesta que no cite un acta, una métrica o una observación existente de la cadena, sin usar el modelo.
- **FR-009**: El sistema MUST marcar como no válida la propuesta cuyo archivo no sea instrucciones, conocimiento o una agenda existente, o cuyo dueño no sea un rol del equipo.
- **FR-010**: Las propuestas MUST quedar en el acta como "pendientes"; el usuario MUST poder listarlas y aprobar o descartar cada una con un comando, con motivo obligatorio al descartar.
- **FR-011**: La decisión MUST registrarse a nombre del usuario, con fecha, y no puede tomarla un agente.
- **FR-012**: Aprobar o descartar MUST NOT modificar instrucciones, conocimiento ni agendas. Las propuestas pendientes MUST NOT impedir que la cadena termine.

**Medición**

- **FR-013**: La medición MUST incluir una métrica nueva, informativa y sin modelo, sobre las debilidades conocidas del registro que coinciden con propuestas con evidencia. MUST informar por separado las sostenidas con evidencia de actas (la propuesta cita al menos un acta que existe) y las sostenidas solo con métricas u observaciones, explicar la diferencia en el informe y listar cada coincidencia.
- **FR-014**: El equipo MUST NOT recibir el registro de debilidades conocidas en su contexto ni en su conocimiento, para que la coincidencia mida algo.
- **FR-023**: La métrica de contexto recortado (M5) MUST seguir contando solo las ceremonias de la preparación, para que sea comparable con las corridas anteriores. Las respuestas cortadas y el contexto recortado de la retrospectiva MUST informarse aparte en el informe de métricas.

**Documentación y gobierno**

- **FR-015**: El README MUST explicar en lenguaje simple el cierre del ciclo PDCA con la tabla de cuatro etapas, decir que en Act la persona decide, y sumar la ceremonia al diagrama de la cadena.
- **FR-016**: `docs/gobierno-ia.md` MUST citar la retrospectiva como evidencia de mejora continua (MEASURE 3 y MANAGE 4 de NIST; principio de confiabilidad), sin cambiar estados que no correspondan.
- **FR-017**: `docs/ficha-del-sistema.md` MUST describir la ceremonia, cómo aprobar o descartar propuestas y cómo desactivarla.
- **FR-018**: `docs/diseno.md` y la hoja de ruta MUST marcar hecha la retrospectiva de la preparación y dejar la del sprint en el segundo kit.
- **FR-022**: `docs/registro-de-riesgos.md` MUST sumar al riesgo residual de R-06 que el archivo de decisiones sobre propuestas, guardado junto a las actas, no tiene huella: la verificación no detecta si se lo altera, y la copia a prueba de alteraciones es la del historial mientras no se vacíe el tablero.

**Compatibilidad**

- **FR-019**: La cadena, la demo sin clave, el recorrido del experimento, la verificación de integridad y las observaciones MUST seguir funcionando; el modelo falso MUST tener respuestas para la retrospectiva.
- **FR-020**: La agenda, las instrucciones y el conocimiento nuevos MUST respetar la sala limpia (principio IV).
- **FR-021**: La spec MUST NOT agregar dependencias.

### Key Entities

- **Retrospectiva**: noveno eslabón de la cadena; tiene su acta, con la conversación y las propuestas.
- **Propuesta**: identificador dentro de la cadena, problema, evidencia, cambio, archivo, sección, rol dueño, marcas (sin evidencia, no válida) y estado (pendiente, aprobada, descartada).
- **Decisión sobre una propuesta**: resultado, quién, cuándo y motivo (obligatorio al descartar).
- **Coincidencia**: par de una propuesta con evidencia y una debilidad conocida; es "con actas" si la propuesta cita al menos un acta y "sin actas" si cita solo métricas u observaciones.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: La cadena corre nueve eslabones con la retrospectiva activada y ocho con ella desactivada; las demás ceremonias terminan igual que antes.
- **SC-002**: El 100 % de las propuestas del acta tiene problema, evidencia (o la marca "sin evidencia"), cambio, archivo y sección, y dueño; nunca hay más que el máximo.
- **SC-003**: El 100 % de las aprobaciones y descartes queda registrado a nombre del usuario y deja sin cambios los archivos de instrucciones, conocimiento y agendas.
- **SC-004**: En una corrida real, el equipo propone al menos una acción sostenida con evidencia de actas que coincide con una debilidad conocida, confirmada a mano. Las coincidencias sostenidas solo con métricas u observaciones se informan aparte y no lo cumplen. El informe de la corrida explica la diferencia.
- **SC-005**: El README explica el ciclo PDCA con la tabla de cuatro etapas y dice que la persona decide en la etapa Act.
- **SC-006**: Sin dependencias nuevas; la suite de tests, el lint, la demo y la integración continua terminan en verde.
- **SC-007**: Una cadena de 3 stories con retrospectiva entra en la cuota diaria gratuita de 500 pedidos.

## Assumptions

- "Novena ceremonia" es el noveno eslabón de la cadena: hoy son ocho, contando las dos vueltas.
- Las observaciones que recibe el equipo son las mismas comprobaciones que hoy se hacen al cierre, adelantadas; el cierre las sigue haciendo y no cambia su resultado.
- Las métricas del contexto son las disponibles al empezar; las que dependen de la cadena terminada figuran como "sin datos". La métrica de coincidencias no se le muestra al equipo.
- Desactivar la retrospectiva no afecta las actas ya guardadas. Correrla suelta, fuera de una cadena, queda fuera de alcance.
- La persona identificada en las decisiones es el usuario humano que ya figura al aprobar o rechazar la cadena.
- La diferencia de SC-004: las métricas que ve el equipo se diseñaron a partir de las debilidades conocidas, así que repetir lo que marca una métrica no muestra que las haya encontrado. Citar un acta acerca más a eso, aunque no lo prueba: se comprueba que el acta existe, no que diga lo que la propuesta afirma, y eso se lee a mano.
- El SC-004 depende del modelo: una sola corrida real no prueba que se cumpla siempre, y si no se cumple se informa tal cual.
- Número de spec: 010. La 007 (desarrollo del sprint) sigue en pausa.

## Out of Scope

- Que los agentes editen sus instrucciones o agendas por su cuenta.
- La retrospectiva del sprint completo (segundo kit, después de construcción y Review).
- Juzgar con el modelo si una propuesta es buena.

## Preguntas para el plan

- Dónde se guardan las propuestas y su estado (acta y resumen de la cadena, o tablero) y qué comando las decide, sin romper la verificación de integridad.
- Qué agentes hablan en cada paso y con qué presupuesto de turnos, para que entre en la cuota diaria.
- Cómo se calcula la coincidencia con las debilidades conocidas sin usar el modelo.
- Cómo queda la hoja de ruta.
