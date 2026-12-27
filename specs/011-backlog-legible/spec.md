# Feature Specification: Backlog legible y vitrina

**Feature Branch**: `011-backlog-legible`

**Created**: 2026-12-27

**Status**: Draft

**Input**: Descripción del usuario en [docs/entradas-specs/011-backlog-legible.md](../../docs/entradas-specs/011-backlog-legible.md): "Backlog legible: que cualquiera que entre al repositorio pueda ver, con un clic y sin correr nada, cómo quedó cada story que preparó el equipo, en un documento cómodo de leer." Con tres datos actualizados por el usuario el 2026-12-27: la cadena de ejemplo es `2026-12-27_11-28-53_cadena`; hay que corregir los conteos de pruebas del README y de CLAUDE.md tomándolos de la corrida; y la vitrina deja un lugar previsto para lo que sume la spec 012.

## Contexto

Hoy el resultado del equipo está repartido. `resumen.md` lista las stories con título, estado y story points, sin descripción ni criterios de aceptación. Esos datos están en la tabla "Cambios en el tablero" de cada acta, como texto apretado en una celda, y repartidos entre varias ceremonias: la story se crea en el Story Writing y se edita en el Refinement. El tablero tiene la versión final, pero solo se ve con las herramientas de los agentes o abriendo la base, que no se publica. Para ver cómo quedó una story hay que reconstruirla leyendo varias actas.

**Objetivo:** un backlog por cadena con cada story tal como quedó, y una vitrina en el README que lleve con un clic a los entregables relevantes: no todo, solo lo que vale la pena ver.

**Decisión central:** el backlog se reconstruye **desde las actas** de la cadena, repasando en orden los cambios aceptados, y no desde la base del tablero. Así funciona para cualquier cadena, incluidas las ya publicadas, es determinista y no usa el modelo, igual que la medición (`equipo medir`).

**Cadena de ejemplo:** `2026-12-27_11-28-53_cadena`, la corrida real de la spec 010, ya publicada en `actas/`. Tiene tres stories comprometidas en el Sprint 1 y una propuesta de la retrospectiva que la persona descartó con su motivo (`decisiones.json`): muestra dónde decide una persona.

**Usuarios:**

- Quien **visita el repositorio**, que quiere ver qué produjo el equipo sin instalar nada.
- El **usuario humano**, que quiere revisar el backlog de una corrida de un vistazo.
- Quien **evalúa el proyecto desde el gobierno de IA**, que quiere entender en pocos minutos qué controles hay y cómo comprobarlos.

## User Scenarios & Testing *(mandatory)*

Las historias 1 a 5 tienen prioridad P1: la spec se entrega completa. Están en orden de dependencia. La 6 corrige datos del README y de CLAUDE.md y se hace al final, con la suite terminada.

### User Story 1 - Backlog reconstruido desde las actas (Priority: P1)

Como usuario, quiero el estado final de cada story a partir de las actas de la cadena, sin tablero y sin modelo.

**Why this priority**: sin el estado final reconstruido no hay nada que mostrar.

**Independent Test**: correr una cadena con el modelo falso, reconstruir el backlog desde sus actas y compararlo con lo que tiene el tablero al cerrar.

**Acceptance Scenarios**:

1. **Given** una cadena terminada, **When** se reconstruye su backlog, **Then** cada story figura con su estado final, y se aplicaron solo los cambios aceptados registrados en las actas: creación y edición de stories, estimación, cambios de estado, criterios del DoR, riesgos, dependencias y action items, creación del sprint y asignación de las stories a él.
2. **Given** cambios rechazados en las actas, **When** se reconstruye el backlog, **Then** no alteran ninguna story, y la cantidad de rechazos por story se puede ver.
3. **Given** una cadena que se cortó y se continuó (varios tramos), **When** se reconstruye su backlog, **Then** el resultado es el mismo que si hubiera corrido sin cortes.
4. **Given** un acta que falta o no se puede leer, **When** se reconstruye el backlog, **Then** el backlog dice cuál falta y no inventa datos para cubrirla.
5. **Given** una cadena cuyas stories ya existían en el tablero cuando arrancó (no figura su creación en ninguna acta), **When** se reconstruye su backlog, **Then** el backlog dice qué stories solo se conocen por lo que las actas muestran de ellas y no inventa lo que no figura.

---

### User Story 2 - Un documento de backlog con una ficha legible por story (Priority: P1)

Como visitante, quiero leer cada story cómodamente, en un documento que GitHub muestre bien.

**Why this priority**: es lo que se ve; la reconstrucción sola no sirve a quien visita el repositorio.

**Independent Test**: generar el backlog de la cadena de ejemplo, abrirlo en GitHub y comprobar que están las tres fichas completas y que los enlaces de la tabla resumen llevan a ellas.

**Acceptance Scenarios**:

1. **Given** el backlog de una cadena, **When** se abre, **Then** arriba tiene la marca de contenido generado por IA (la misma de las actas), la Feature, el sprint con su goal y su capacity, y una tabla resumen con story, título, estado, story points, prioridad y sprint, con un enlace a cada ficha.
2. **Given** una story, **When** se lee su ficha, **Then** muestra: título; historia de usuario; criterios de aceptación, uno por línea y con Dado, Cuando y Entonces separados cuando estén; story points; prioridad; estado; DoR, con los criterios cumplidos y las excepciones; sprint; riesgos, dependencias y action items registrados; y la ceremonia en que se creó y en que quedó Ready.
3. **Given** criterios de aceptación escritos en una sola línea, **When** se arma la ficha, **Then** se separan en Dado, Cuando y Entonces si se reconocen, y si no se reconocen se muestran tal cual.
4. **Given** un texto de story con caracteres que rompen una tabla o una lista de Markdown, **When** se arma el documento, **Then** se ve bien y no corre el contenido de otra story.
5. **Given** el backlog, **When** se mira cómo está escrito, **Then** es Markdown simple, sin HTML.

---

### User Story 3 - Se genera solo y también a pedido (Priority: P1)

Como usuario, quiero el backlog al terminar cada cadena y poder generarlo para cualquier cadena existente.

**Why this priority**: sin esto el backlog no existe para las cadenas ya publicadas ni para las nuevas.

**Independent Test**: terminar una cadena con el modelo falso y comprobar que el backlog está junto al resumen y que la verificación de integridad da "íntegra"; después generar el de una cadena publicada.

**Acceptance Scenarios**:

1. **Given** una cadena que termina, **When** se cierra, **Then** se escribe el backlog junto al resumen, con saltos de línea `\n`, y entra en las huellas de integridad (spec 009).
2. **Given** una cadena existente cualquiera, incluida una publicada, **When** el usuario pide su backlog con `uv run python -m equipo backlog <id_cadena>`, **Then** se genera sin usar la base del tablero ni el modelo.
3. **Given** una cadena que ya tiene huellas y ya tiene su backlog, **When** el usuario pide el backlog, **Then** el comando no pisa el archivo de la cadena: lo escribe aparte o avisa, y `equipo verificar` sigue dando "íntegra".
4. **Given** un id de cadena que no existe, **When** el usuario pide el backlog, **Then** el comando dice cuál no existe y qué cadenas hay, y no escribe nada.
5. **Given** las cadenas publicadas en `actas/`, **When** se generan sus backlogs, **Then** cada una tiene el suyo, incluidas las anteriores a la spec 009, que no tienen huellas.

---

### User Story 4 - Una vitrina en el README (Priority: P1)

Como visitante, quiero llegar con un clic a los entregables relevantes, sin recorrer carpetas.

**Why this priority**: el backlog sin un lugar donde encontrarlo no lo ve nadie.

**Independent Test**: abrir el README, usar cada enlace de la vitrina y comprobar que lleva a un archivo que existe y que se lee bien; una prueba automática recorre todos los enlaces.

**Acceptance Scenarios**:

1. **Given** el README, **When** se lee cerca del principio, **Then** hay una sección "Vitrina" que no muestra todo: elige lo relevante y da una línea de qué es cada cosa.
2. **Given** la vitrina, **When** se buscan los entregables de la cadena de ejemplo, **Then** están: el backlog (las stories tal como quedaron), el resumen (sprint, compuerta y aprobación), un acta representativa (la del Backlog Refinement, para ver cómo conversa el equipo) y las propuestas de la retrospectiva con la decisión de la persona.
3. **Given** la vitrina, **When** se buscan los entregables del proyecto, **Then** están: la matriz de gobierno, la ficha del sistema, el informe de validación y el CI con su último resultado.
4. **Given** el pie de la vitrina, **When** se lee, **Then** dice qué abrir después de una corrida propia y el comando `equipo backlog <id>`.
5. **Given** la vitrina, **When** una persona hace clic en cualquier enlace, **Then** llega a un archivo que existe, y una prueba automática lo comprueba para todos.
6. **Given** que la spec 012 va a sumar entregables, **When** se arma la vitrina, **Then** deja un lugar previsto donde sumarlos sin rehacer la sección, sin nombrar todavía lo que traerá.
7. **Given** una copia limpia del repositorio público o del privado, **When** se abren los enlaces de la vitrina, **Then** llevan a los mismos archivos en los dos, porque las cadenas publicadas están versionadas en ambos.

---

### User Story 5 - Presentar el proyecto como gobierno por diseño (Priority: P1)

Como quien evalúa el repositorio desde el gobierno de IA, quiero entender en segundos qué controles hay y cómo comprobarlos.

**Why this priority**: es el primer contacto con el proyecto y define para quién se lee la vitrina.

**Independent Test**: leer solo el comienzo del README y el recorrido, y comprobar que cada paso nombra un entregable que existe y que se abre con un clic.

**Acceptance Scenarios**:

1. **Given** el README, **When** se lee debajo del título, **Then** hay un párrafo "Gobierno por diseño para agentes de IA": un equipo de seis agentes prepara un sprint y los controles que importan no dependen del modelo (permisos por rol impuestos por el tablero, identidad por clave, aprobación humana antes de comprometer el sprint, historial que detecta alteraciones, entrada maliciosa que no altera el sistema), mapeados a Responsible AI, NIST AI RMF y EU AI Act, con pruebas y brechas a la vista. El nombre del proyecto no cambia.
2. **Given** la vitrina, **When** se lee, **Then** se presenta como un **recorrido de cinco minutos para revisores**, con un minuto por paso: (1) qué produjo el equipo, el backlog de la cadena de ejemplo; (2) dónde decidió una persona, la aprobación en el resumen y las propuestas de la retrospectiva con la decisión de descartar una; (3) cómo se mapea a los marcos, la matriz de gobierno; (4) qué riesgos quedan abiertos, el registro de riesgos; (5) que funciona hoy, la insignia del CI.
3. **Given** el recorrido, **When** se mira lo que queda debajo, **Then** están el resto de los entregables de la vitrina: la ficha del sistema, el informe de validación y el acta representativa.
4. **Given** cada paso del recorrido, **When** se hace clic, **Then** lleva a un archivo que existe.

---

### User Story 6 - Conteos de pruebas verdaderos (Priority: P2)

Como lector del README y de CLAUDE.md, quiero que la cantidad de pruebas que dicen sea la que el proyecto tiene.

**Why this priority**: hoy dicen 2439 (suite completa) y 2246 (suite rápida), y no son los números de la última corrida. Un dato viejo en la vitrina resta credibilidad a un proyecto que se presenta por sus comprobaciones.

**Independent Test**: correr las dos suites y comparar los números que informan con los que dicen el README y CLAUDE.md.

**Acceptance Scenarios**:

1. **Given** la suite completa y la rápida corridas al cerrar la spec, **When** se compara con el README y CLAUDE.md, **Then** las cantidades escritas son las que informó la corrida, en todos los lugares donde aparecen.
2. **Given** el proceso de cierre de la spec, **When** se actualizan los números, **Then** se toman de la salida de la corrida y no se escriben a mano ni se estiman.

---

### Edge Cases

- ¿Qué pasa al pedir con `equipo backlog` una cadena que arrancó con el tablero ya usado, como `2026-12-27_11-08-42_cadena` (que no se publica)? Sus actas no tienen la creación de las stories: el backlog muestra solo lo que las actas registran y lo dice, sin inventar el resto. Es un caso del comando, no de la vitrina.
- ¿Y con una cadena descartada o rechazada antes de comprometer un sprint? Con `equipo backlog`, el backlog se genera con lo que haya y dice que no hay sprint.
- ¿Y con una cadena sin ninguna story? Backlog vacío, con una línea que lo explica.
- ¿Y con una cadena cortada y retomada? El orden del repaso sale de la secuencia de eslabones de la cadena y no de la fecha en que se escribió cada archivo.
- ¿Y con una cadena anterior a la spec 009, sin huellas? Se genera igual; no hay nada que verificar.
- ¿Y con una cadena con huellas, donde generar el backlog cambiaría la verificación? El comando no pisa los archivos protegidos.
- ¿Y con una story que llegó a Dropped? Figura con su estado, y la ficha no inventa el motivo si las actas no lo dicen.
- ¿Y con una story con rechazos de cambios? Se cuenta cuántos hubo; ninguno altera la ficha.
- ¿Y con una cadena de ejemplo que se borra de `actas/` o que git ignora? La prueba de enlaces de la vitrina lo detecta y falla, en vez de dejar un enlace roto.
- ¿Y con dos stories que citan el mismo riesgo? Cada ficha muestra los registros de su story, sin mezclarlos.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST reconstruir el estado final de cada story de una cadena a partir de las actas de esa cadena, en el orden de sus eslabones, aplicando solo los cambios aceptados.
- **FR-002**: El sistema MUST NOT usar la base del tablero ni el modelo para reconstruir el backlog.
- **FR-003**: El sistema MUST contar los cambios rechazados por story sin aplicarlos.
- **FR-004**: Si un acta falta o no se puede leer, el backlog MUST decir cuál y MUST NOT inventar datos.
- **FR-005**: Si una story figura en las actas sin su creación, el backlog MUST decir que solo se conoce lo que las actas muestran de ella.
- **FR-006**: El backlog de cada cadena MUST empezar con la marca de contenido generado por IA, la Feature, el sprint con su goal y capacity, y una tabla resumen con enlace a cada ficha.
- **FR-007**: El backlog MUST tener una ficha por story con todos los campos de la historia 2 (título, historia de usuario, criterios, story points, prioridad, estado, DoR, sprint, riesgos, dependencias y action items, y ceremonias de creación y de Ready).
- **FR-008**: Los criterios de aceptación MUST mostrarse uno por línea, con Dado, Cuando y Entonces separados cuando se reconozcan, y tal cual cuando no.
- **FR-009**: El backlog MUST ser Markdown simple, sin HTML, y su contenido MUST NOT romper la estructura del documento.
- **FR-010**: Al cerrar cada cadena el sistema MUST escribir su backlog junto al resumen, con saltos de línea `\n`, e incluirlo en las huellas de integridad.
- **FR-011**: El comando `uv run python -m equipo backlog <id_cadena>` MUST generar el backlog de cualquier cadena existente, incluida una publicada, sin usar la base ni el modelo.
- **FR-012**: Para una cadena con huellas que ya tiene su backlog, el comando MUST NOT pisarlo y MUST dejar la verificación de integridad en "íntegra".
- **FR-013**: Para un id inexistente, el comando MUST informar que no existe y qué cadenas hay, y MUST NOT escribir nada.
- **FR-014**: Los backlogs de las cadenas publicadas (ver FR-023) MUST generarse y quedar en sus carpetas.
- **FR-015**: El README MUST tener una sección "Vitrina" cerca del principio, con el recorrido de cinco minutos para revisores y, debajo, el resto de los entregables, cada uno con una línea que dice qué es.
- **FR-016**: Los entregables de la cadena de ejemplo MUST ser: el backlog, el resumen, un acta del Backlog Refinement y las propuestas de la retrospectiva con la decisión de la persona. Los del proyecto MUST ser: la matriz de gobierno, la ficha del sistema, el informe de validación, el registro de riesgos y el CI.
- **FR-017**: La cadena de ejemplo MUST ser `2026-12-27_11-28-53_cadena`.
- **FR-018**: El pie de la vitrina MUST decir qué abrir después de una corrida propia y mostrar el comando `equipo backlog <id>`.
- **FR-019**: La vitrina MUST dejar un lugar previsto para entregables que sume la spec 012, sin nombrar todavía cuáles serán.
- **FR-020**: Una prueba MUST comprobar que cada enlace de la vitrina y del recorrido apunta a un archivo que existe y que git no ignora, para que también exista en una copia limpia.
- **FR-021**: Debajo del título, el README MUST tener el párrafo "Gobierno por diseño para agentes de IA" de la historia 5, sin cambiar el nombre del proyecto.
- **FR-022**: El README y CLAUDE.md MUST decir la cantidad real de pruebas de la suite completa y de la suite rápida, en todos los lugares donde aparecen, tomada de la salida de la corrida y no escrita a mano.
- **FR-023**: Son cadenas **publicadas** las versionadas en el repositorio público: las cinco de la validación (`2026-12-06_11-51-51_cadena`, `2026-12-07_13-39-09_cadena`, `2026-12-08_11-21-34_cadena`, `2026-12-09_18-42-45_cadena` y `2026-12-10_17-56-35_cadena`) y las dos corridas con retrospectiva (`2026-12-26_13-46-29_cadena` y `2026-12-27_11-28-53_cadena`). El `.gitignore` del repositorio de trabajo MUST tener las mismas excepciones que el del público, con `2026-12-26_13-46-29_cadena` sumada en los dos, y esas carpetas MUST versionarse en el de trabajo. `2026-12-27_11-08-42_cadena` (descartada) MUST NOT publicarse, y tampoco las demás cadenas de `actas/`.
- **FR-024**: Nada de lo anterior MUST cambiar lo que hacen los agentes, sus roles o las agendas, ni agregar dependencias, ni usar un modelo o gastar cuota.

### Key Entities *(include if feature involves data)*

- **Backlog de una cadena**: documento con la Feature, el sprint y una ficha por story, tal como quedaron al cerrar. Se arma desde las actas; vive junto al resumen de su cadena.
- **Ficha de story**: lo que se sabe de una story al final: texto, criterios, estimación, prioridad, estado, DoR, sprint y registros asociados, y en qué ceremonias se creó y quedó Ready.
- **Cambio de acta**: una modificación del tablero registrada en un acta, con su resultado (aceptado o rechazado). Solo los aceptados se aplican.
- **Vitrina**: sección del README con el recorrido de cinco minutos y los entregables elegidos, cada uno con su enlace y una línea de explicación.
- **Cadena de ejemplo**: la cadena cuyos entregables muestra la vitrina.
- **Decisión de la persona**: el registro, junto a las actas, de lo que la persona aprobó o descartó de la retrospectiva, con su motivo.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El backlog de una cadena corrida con el modelo falso coincide con lo que tiene el tablero al cerrar: mismos títulos, descripciones, criterios, story points, estados, sprint y registros.
- **SC-002**: El comando de backlog genera el de cada una de las siete cadenas publicadas en una sola pasada, sin usar la base ni el modelo, y cada backlog dice qué no pudo reconstruir cuando falta algo.
- **SC-003**: El backlog escrito al cerrar una cadena entra en las huellas y `equipo verificar` da "íntegra"; pedirlo después para una cadena con huellas lo deja igual.
- **SC-004**: Desde la vitrina del README, en el repositorio público y en el de trabajo, un clic lleva a cada entregable elegido, GitHub los muestra legibles, y una prueba verifica que todos los enlaces existen y no están ignorados por git.
- **SC-005**: El README abre con el párrafo de gobierno por diseño y el recorrido de cinco minutos, y cada paso del recorrido enlaza a un archivo que existe.
- **SC-006**: Una persona que no conoce el proyecto recorre los cinco pasos en cinco minutos o menos, y al terminar sabe qué produjo el equipo, dónde decidió una persona y qué controles hay.
- **SC-007**: Las cantidades de pruebas del README y de CLAUDE.md son iguales a las que informan la suite completa y la rápida al cerrar la spec.
- **SC-008**: Sin dependencias nuevas, sin uso de modelo y sin gastar cuota; las pruebas, el lint, la demo y la integración continua terminan en verde.

## Assumptions

- "Publicadas" quiere decir versionadas en el repositorio público, que hoy tiene como excepciones del `.gitignore` las cinco cadenas de la validación y `2026-12-27_11-28-53_cadena`. Esta spec suma `2026-12-26_13-46-29_cadena` a las dos y hace que el repositorio de trabajo tenga las mismas excepciones y versione esas carpetas, para que la vitrina y su prueba de enlaces funcionen igual en los dos.
- Fuera de las siete publicadas quedan en `actas/` solo copias locales: `2026-12-06_11-32-30_cadena` (una corrida de prueba anterior a la validación) y `2026-12-27_11-08-42_cadena` (descartada, arrancó con el tablero usado). `equipo backlog` funciona con ellas, pero la vitrina no las enlaza.
- El acta de cada ceremonia ya registra, además de su texto, los cambios del tablero con su resultado; si en alguna cadena anterior no lo registra, el backlog lo dice (FR-004).
- La vitrina enlaza entregables del repositorio, no sitios externos, salvo el CI.
- Las decisiones de aprobación y descarte de la retrospectiva ya existen junto a las actas de la cadena de ejemplo.
- Quedan para el plan, sin bloquear la spec: cómo se ordena el repaso cuando una cadena se cortó y se continuó, qué hace exactamente el comando con una cadena con huellas (escribir aparte o avisar), cómo se reconocen Dado, Cuando y Entonces en criterios de una sola línea, y si las cadenas anteriores a la spec 009 necesitan algún ajuste.

## Out of Scope

- Editar el backlog o devolverlo al tablero.
- Una página web aparte o exportar a otras herramientas (Jira, CSV).
- Cambiar lo que hacen los agentes o las agendas.
- El README en inglés y la traducción de documentos: van después de la spec 012, en otra spec.
