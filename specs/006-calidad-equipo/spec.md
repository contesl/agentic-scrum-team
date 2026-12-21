# Feature Specification: Calidad del trabajo del equipo

**Feature Branch**: `006-calidad-equipo`

**Created**: 2026-12-08

**Status**: Draft

**Input**: `docs/entradas-specs/006-calidad-equipo.md` (descripción completa): "Calidad del trabajo del equipo: que el DoR pueda salir «no cumplido» cuando corresponde, que las preguntas abiertas se decidan, y medir con métricas que distingan lo que importa."

## Contexto y objetivo

La spec 005 endureció el *cómo* trabajan los agentes y lo comprobó con tres corridas del mismo modelo (`gemini-3.5-flash-lite`, plan gratuito). Resultado: 11 debilidades corregidas, 3 mejoradas, 4 sin cambio y ninguna peor (`docs/informe-validacion.md`, `docs/debilidades-agentes.md`). Quedaron tres huecos que esta spec trata:

1. **El DoR nunca sale "no cumplido" (D5, D10).** En las tres corridas, los 30 criterios salieron cumplidos. Dev Ana registra sus seis criterios de una vez, sin verificarlos en el tablero, y el criterio 9 ("el equipo sabe cómo mostrarla en la Review") no se habla en ningún turno.
2. **Las preguntas abiertas se parquean (D20, hallazgo nuevo).** En la corrida 1 el PO decidió en la Aclaración las tres preguntas que dejaba la entrada. En las dos corridas nuevas esas preguntas quedaron en los fundamentos con dueño PO y nadie las decidió, ni en el Backlog Refinement. Hipótesis: la regla de D7 ("decisión o dueño") permite asignar un dueño sin resolver.
3. **Dos métricas no distinguen (M3 y M4).** M3 (variedad de motivos del DoR) quedó en 0,97 a 1,00 aunque ningún criterio salió "no cumplido". M4 (registros duplicados) dio 0 aunque en la corrida 1 se vieron duplicados a mano (R-5 a R-8 repetían R-1 a R-4). Con ellas no se puede afirmar mejora ni empeoramiento en D5, D10 y D19.

**Regla central, igual que en la 005: se endurece el *cómo*, no el *qué*.** Las instrucciones y las agendas dicen cómo se trabaja (verificar antes de registrar, hablar cada criterio de equipo, responder lo que el documento te asigna); nunca contienen pistas del dominio de la Feature (principio IV, sala limpia). Se cumple el principio VI(b) (constitución 1.2.1): primero se corrige la especificación (instrucciones, agendas, conocimiento); el código solo cuando la causa demostrada es del sistema, con su test, y con la debilidad y la métrica registradas en `docs/cambios-validacion.md`.

**"No cumplido" no es una meta a forzar.** No se busca que salgan criterios rechazados para que la métrica mejore. Se busca que el equipo *verifique y converse* antes de registrar, de modo que un "no cumplido" sea posible y, cuando corresponda, aparezca. La medida es el proceso (se verificó, se habló), no el resultado.

**Usuarios**:

- El **usuario humano**, que corre la medición, lee el informe y decide si una corrección vale.
- El **equipo de agentes**, que recibe las instrucciones y las agendas corregidas.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Métricas nuevas que distinguen (Priority: P1)

Como usuario, quiero métricas que midan lo que importa en el DoR y en los duplicados, para saber con números si una corrección sirvió.

**Why this priority**: sin métricas que distingan no se puede comprobar ninguna de las otras correcciones.

**Independent Test**: correr `equipo medir` sobre actas de ejemplo y sobre las tres corridas ya hechas, sin modelo ni red, y comparar los valores con lo que se ve leyendo las actas.

**Acceptance Scenarios**:

1. **Given** una story cuyos criterios de equipo se registraron sin consulta previa de `ver_story` y sin turnos de otros, **When** se mide M3b, **Then** esos criterios cuentan como no verificados y no hablados.
2. **Given** un criterio 9 registrado sin que antes se mencionara demostrar, mostrar o Review, **When** se mide M3b, **Then** la story cuenta como criterio 9 no hablado.
3. **Given** el extracto de la corrida 1 con los registros R-1 a R-8, **When** se mide M4b, **Then** R-5, R-6 y R-7 figuran como pares candidatos (R-8 se escapa: limitación declarada).
4. **Given** actas inventadas sin duplicados, **When** se mide M4b, **Then** no informa ningún par; en una corrida real, los pares se informan como candidatos para leer a mano.
5. **Given** un documento de fundamentos final con preguntas de dueño PO sin decisión en el tablero ni en el documento, **When** se mide M8, **Then** las cuenta.
6. **Given** las tres corridas ya hechas, **When** se corre la medición, **Then** salen las métricas viejas (sin cambios) y las nuevas, sin volver a correr ninguna cadena.

---

### User Story 2 - El DoR se verifica y se habla (Priority: P1)

Como equipo, queremos que cada criterio del DoR se verifique en el tablero y se converse antes de registrarlo, para que "cumplido" y "no cumplido" signifiquen algo.

**Why this priority**: es el hueco principal (D5, D10): hoy el DoR se aprueba en bloque.

**Independent Test**: revisar la agenda y las instrucciones; recorrer el Backlog Refinement con el proveedor falso y comprobar que los turnos de revisión, del criterio 9 y de registro ocurren en ese orden.

**Acceptance Scenarios**:

1. **Given** una story en Refining en el paso del DoR, **When** el equipo llega a ese paso, **Then** primero hay una revisión hablada de los criterios de equipo con la story en curso y recién después el registro.
2. **Given** un Dev que va a registrar un criterio sobre prioridad, formato, estimación o dependencias, **When** le toca registrar, **Then** sus instrucciones y la agenda le piden consultar antes la story con `ver_story`.
3. **Given** el criterio 9, **When** se revisa la story, **Then** tiene su propio turno, en el que el PO y un Dev dicen cómo se mostraría en la Review.
4. **Given** un criterio que no se cumple, **When** un Dev lo registra, **Then** lo registra como "no cumplido" con un motivo que dice qué falta.
5. **Given** que tras corregir agenda e instrucciones un agente sigue registrando en bloque, **When** se planifica la corrección, **Then** solo se cambia código si se demuestra que la causa es del sistema, con su test y su registro en `docs/cambios-validacion.md`.

---

### User Story 3 - Las preguntas abiertas se deciden (Priority: P1)

Como equipo, queremos que una pregunta asignada a un rol se responda en la ceremonia siguiente donde ese rol participa, para que no queden parqueadas.

**Why this priority**: es el hallazgo nuevo de la 005 (D20); las decisiones sin tomar llegan sin resolver a las stories.

**Independent Test**: preparar un documento de fundamentos con una pregunta de dueño PO y comprobar que el inicio del Backlog Refinement y de la Sprint Planning la traen y piden respuesta.

**Acceptance Scenarios**:

1. **Given** preguntas con dueño en el documento de fundamentos, **When** empieza un Backlog Refinement o una Sprint Planning, **Then** el SM las vuelve a leer y las trae al equipo.
2. **Given** una pregunta traída, **When** responde su dueño, **Then** registra una decisión (tablero o documento) o da una razón explícita y un plazo ("se decide en la ceremonia X porque falta Y").
3. **Given** una respuesta del tipo "queda con dueño PO" sin más, **When** se mide, **Then** la pregunta sigue abierta.
4. **Given** las instrucciones y agendas corregidas, **When** se revisan, **Then** dicen que hay que decidir o justificar y no dicen qué decidir.

---

### User Story 4 - Registrar D20 y reordenar el seguimiento (Priority: P1)

Como usuario, quiero que el hallazgo de la 005 quede como debilidad numerada y con su meta.

**Why this priority**: sin el registro no hay valor antes ni meta contra la cual cerrar.

**Independent Test**: leer `docs/debilidades-agentes.md` y correr sus tests.

**Acceptance Scenarios**:

1. **Given** el registro de debilidades, **When** se actualiza, **Then** tiene D20 con clasificación, cambio previsto, métrica (M8), valor antes, meta y estado.
2. **Given** D5, D10 y D19, **When** se actualizan, **Then** se miden con M3b (D5, D10) y M4b (D19), con el valor antes recalculado sobre las corridas existentes y la meta.
3. **Given** el registro actualizado, **When** corre `tests/test_debilidades_doc.py`, **Then** acepta D1 a D20 y los estados permitidos.

---

### User Story 5 - Corridas y comparación (Priority: P1)

Como usuario, quiero comparar contra las corridas existentes sin gastar cuota de más.

**Why this priority**: es la comprobación de que las correcciones sirvieron.

**Independent Test**: hacer al menos una corrida nueva, medirla junto con las existentes y leer las actas.

**Acceptance Scenarios**:

1. **Given** la misma entrada, los mismos requerimientos y el mismo modelo, **When** el usuario hace la validación, **Then** hay al menos una corrida nueva, dos si la cuota lo permite, sin activar facturación.
2. **Given** las corridas nuevas, **When** se comparan, **Then** la base es la corrida 1 (`2026-12-06_11-51-51_cadena`) y la referencia de lo ya mejorado son 2a y 2b (`2026-12-07_13-39-09_cadena` y `2026-12-08_11-21-34_cadena`).
3. **Given** los números, **When** se cierra el informe, **Then** una persona leyó además las actas y D5, D10, D19 y D20 tienen estado final: corregida, mejorada, sin cambio (límite del modelo) o empeoró.

---

### User Story 6 - Repetir la corrida base (Priority: P3, opcional)

Como usuario, quiero medir cuánto varía el modelo entre corridas iguales.

**Why this priority**: es informativa y se hace solo si sobra cuota.

**Independent Test**: correr la versión base y comparar sus métricas con las de la corrida 1.

**Acceptance Scenarios**:

1. **Given** cuota sobrante, **When** se repite la base, **Then** se corre desde una copia del script fuera del repositorio (el tag base no incluye `scripts/correr_experimento.py` ni `validacion/`) y se informa la variación.
2. **Given** que no sobra cuota, **When** se cierra la spec, **Then** el informe dice que no se hizo.

---

### Edge Cases

- Una consulta de `ver_story` de otra story no cuenta como verificación del criterio.
- Un criterio registrado más de una vez se mide por su primer registro: corregirlo después no lo convierte en verificado o hablado.
- Un turno "Paso" de otro agente no cuenta como haber hablado un criterio.
- Si faltan los datos para saber si hubo consulta previa, la medida se informa "sin medir", nunca 0.
- Una pregunta que figuró en alguna versión del documento y desaparece sin decisión registrada sigue contando como sin decidir.
- Si la ceremonia de Fundamentos tuvo turnos fallidos por el servicio del modelo (como en la corrida 2b, cuyo documento perdió las tres preguntas), M8 se informa "no aplica", nunca 0.
- Una pregunta pospuesta con razón y plazo no está decidida: M8 la cuenta, y el informe la distingue de la parqueada sin razón.
- Dos registros casi iguales de stories distintas dentro de la misma ceremonia no cuentan como duplicado en M4b.
- Los turnos nuevos del DoR pueden agotar el timebox por story o por ceremonia, o la cuota diaria: el paso se cierra registrando lo pendiente, como hoy.
- Una corrida nueva cortada por cuota o por fallas del servicio se informa como incompleta y no se usa para fijar estados finales.

## Requirements *(mandatory)*

### Functional Requirements

**Métricas**

- **FR-001**: `equipo medir` MUST informar **M3b (DoR verificado y hablado)** por story: (a) criterios que el mismo agente registró después de consultar `ver_story` en el mismo turno o el anterior; (b) criterios de equipo (1, 2, 3, 4, 6, 9) que, antes de registrarse, otro agente habló en un paso de DoR de esa story nombrando el criterio (por su número o por su palabra de proceso); (c) criterio 9 mencionado (palabras de proceso: demostrar, mostrar, Review) en un paso de DoR de esa story antes de su registro; (d) cantidad de "no cumplido", informativa y sin meta.
- **FR-002**: M3 MUST quedar como estaba, para comparar con las corridas viejas.
- **FR-003**: `equipo medir` MUST informar **M4b (pares candidatos a duplicado)**: pares de registros (riesgo, dependencia, action item) de la misma story o de ceremonias distintas con descripción casi igual. En corridas reales es una cota superior que se lee a mano, no una cantidad de duplicados.
- **FR-004**: El umbral de M4b MUST calibrarse con el extracto de la corrida 1 (detecta 3 de los 4 duplicados conocidos; R-8 se escapa) y dar cero falsos positivos en actas inventadas. No se exige cero falsos positivos en corridas reales. La métrica, su documentación y el informe MUST llamarla "pares candidatos" y declarar: "detecta paráfrasis cercanas, no todas".
- **FR-005**: `equipo medir` MUST informar **M8 (preguntas abiertas sin decidir)**: preguntas del documento de fundamentos con dueño PO que, al final de la cadena, siguen sin decisión registrada en el tablero o en el documento.
- **FR-006**: Las métricas nuevas MUST sumarse a las existentes (que se mantienen), ser determinísticas, sin ningún modelo que juzgue, y calcularse sobre las tres corridas ya hechas sin volver a correr nada.
- **FR-007**: Las métricas nuevas MUST probarse con datos de test. De la corrida 1 se versiona en `tests/datos/` solo un extracto mínimo con los registros R-1 a R-8, en el que cualquier sustantivo específico del dominio de la Feature se reemplaza por uno genérico, conservando la estructura y la redacción casi igual, de modo que el detector de duplicados los siga reconociendo. El resto del acta de la corrida 1 MUST NOT versionarse. M3b y M8 se prueban con actas inventadas.

**Backlog Refinement y DoR**

- **FR-008**: La agenda del Backlog Refinement MUST dividir el paso del DoR en (i) revisión por criterio de equipo, hablada, con la story en curso, y (ii) registro.
- **FR-009**: Cada Dev MUST recibir la indicación de verificar con `ver_story` lo que va a afirmar (prioridad, formato, estimación, dependencias) antes de registrar.
- **FR-010**: El criterio 9 MUST tener su propio turno, en el que el PO y un Dev dicen cómo se mostraría la story en la Review.
- **FR-011**: Las instrucciones de los Devs MUST decir de forma explícita que "no cumplido" es un resultado válido y que el motivo dice qué falta.
- **FR-012**: Se MUST corregir primero agendas e instrucciones. Si después un agente sigue registrando en bloque, el plan decide si la causa es del sistema (por ejemplo, un registro sin verificación previa que el tablero podría rechazar); solo entonces se corrige el código, con su test y con la debilidad y la métrica anotadas en `docs/cambios-validacion.md`.

**Preguntas abiertas**

- **FR-013**: Al inicio de cada Backlog Refinement y de la Sprint Planning, el SM MUST traer del documento de fundamentos las preguntas con dueño, con el PO y el TA presentes, y a continuación el TA MUST registrar las respuestas en el documento.
- **FR-014**: El dueño MUST responder con una decisión registrada (tablero o documento) o con una razón explícita y un plazo ("se decide en la ceremonia X porque falta Y"). Asignar un dueño sin más no cierra la pregunta.
- **FR-015**: Ni instrucciones, ni agendas, ni conocimiento MUST decir qué decidir ni contener nada del dominio de la Feature.

**Seguimiento y validación**

- **FR-016**: `docs/debilidades-agentes.md` MUST sumar D20 con clasificación, cambio previsto, métrica (M8), valor antes, meta y estado.
- **FR-017**: D5, D10 y D19 MUST pasar a medirse con M3b y M4b, con el valor antes recalculado sobre las corridas existentes y la meta anotada.
- **FR-018**: `tests/test_debilidades_doc.py` MUST aceptar D1 a D20 y los estados permitidos.
- **FR-019**: La validación MUST usar la misma entrada, requerimientos y modelo, con al menos una corrida nueva (dos si la cuota lo permite) y la comparación contra la corrida 1, con 2a y 2b como referencia.
- **FR-020**: El informe MUST incluir la lectura cualitativa de las actas por una persona y el estado final de D5, D10, D19 y D20.
- **FR-021**: Las corridas con modelo real MUST ser del usuario, no del agente de código, y no se activa facturación.
- **FR-022** (opcional): Si sobra cuota, se repite la corrida base desde una copia del script fuera del repositorio.

**Reglas generales**

- **FR-023**: Todo en español; nombres de código en español sin acentos ni ñ.
- **FR-024**: No regresión: M1, M2, M5 y M6 mantienen las metas de la 005 (M1 mayor o igual a 1, M5 igual a 0, M2 y M6 no bajan).
- **FR-025**: Los tests de sala limpia, de cambios (`docs/cambios-validacion.md`) y de limpieza pública MUST seguir en verde.
- **FR-026**: Los datos de test MUST NOT contener secretos ni datos reales.
- **FR-027**: Los turnos nuevos MUST compensarse solo en las agendas y sin sacar de ningún paso a los Devs ni al PO: sale el SM de la Aclaración, de Dependencias y riesgos y del Ajuste de candidatas, y los aportes de Fundamentos quedan en una vuelta. El plan MUST declarar el peor caso de turnos y de pedidos; no se recorta más para bajarlo.

### Fuera de alcance

- Cambiar de modelo o de proveedor.
- Un modelo que juzga a otro.
- Daily, ejecución del sprint, Review, Retrospective, Jira e interfaz en vivo (spec 007 y siguientes).
- Cualquier cambio que agregue conocimiento del dominio de la Feature a los agentes.

### Key Entities

- **Registro de DoR**: story, criterio (1 a 10), quién lo registró, cumplido o no, motivo, y si hubo consulta y conversación previas.
- **Registro del tablero**: riesgo, dependencia o action item, con story, descripción, responsable y ceremonia en que se creó.
- **Pregunta abierta**: pregunta del documento de fundamentos con su dueño y su situación: decidida, pospuesta con razón y plazo, o sin decidir.
- **Debilidad**: número, qué se vio, dónde se corrige, cambio, métrica, meta, valor antes y estado.
- **Corrida**: una cadena completa con sus actas, base o referencia de comparación.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Las tres corridas ya hechas tienen valores de M3b, M4b y M8 sin ninguna llamada a un modelo, y repetir la medición da los mismos valores.
- **SC-002**: M4b detecta 3 de los 4 duplicados conocidos de la corrida 1 (R-8 se escapa) y no da falsos positivos en las actas inventadas. En las corridas reales se informa como "pares candidatos" (cota superior, que se lee a mano).
- **SC-003**: En las corridas nuevas, la consulta previa al registro (M3b.a) no baja de 21 de 30, el menor valor de 2a y 2b; la revisión cruzada (M3b.b) y el criterio 9 hablado (M3b.c) mejoran respecto de 2a y 2b, que hoy están en cero. La cantidad de "no cumplido" se informa sin meta.
- **SC-004**: En las corridas nuevas, los pares candidatos de M4b se leen a mano y el informe dice cuántos son duplicados reales. No es una meta numérica.
- **SC-005**: En las corridas nuevas, M8 es menor que en 2a (2b figura "no aplica") y ninguna pregunta de dueño PO queda sin decisión y sin razón con plazo.
- **SC-006**: M1, M2, M5 y M6 cumplen las metas de la 005.
- **SC-007**: D5, D10, D19 y D20 cierran con un estado final respaldado por la métrica y por la lectura de las actas.

## Assumptions

- Las actas guardan los cambios del tablero pero no las consultas. Las consultas `ver_story` figuran en los logs de los agentes, que hoy cubren las tres corridas; M3b se recalcula sobre las tres corridas con esos logs (`logs/`), y `logs/` no se borra hasta entonces. El plan MUST dejarlo anotado.
- "En el mismo turno o el anterior" se refiere a los turnos del mismo agente que registra.
- La entrada fija qué se mide pero no las metas de M3b y M8: las de SC-003 y SC-005 las aprobó el usuario con los valores antes a la vista. M4b no tiene meta numérica.
- El extracto versionado sirve para los tests; el umbral de M4b se comprueba además, en la PC del usuario, contra el texto original de la corrida 1.
- Los pares candidatos de las corridas reales pueden incluir falsos positivos (en 2b los hay); por eso D19 se cierra por lectura.
- Los estados finales usan los nombres ya permitidos en el registro de debilidades.
- Con 3 stories, cada cadena usa entre unos 210 y 300 pedidos de 500 por día (medido en cuatro cadenas: 212 a 255, sin contar reintentos). Si el cupo se agota, se continúa al día siguiente con `--continuar` y solo se repite el eslabón cortado.
- Estados y ceremonias llevan los nombres actuales del repositorio (Prioritized, Refining, Ready, Committed; Story Writing, Prioritization, Backlog Refinement, Sprint Planning).
