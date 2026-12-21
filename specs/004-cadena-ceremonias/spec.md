# Feature Specification: Cadena de preparación del sprint

**Feature Branch**: `004-cadena-ceremonias`

**Created**: 2026-12-05

**Status**: Draft

**Input**: User description: contenido de `docs/entradas-specs/004-cadena.md` ("La cadena completa
de preparación del sprint: el equipo de agentes va solo desde una Feature hasta el Sprint Planning,
ceremonia por ceremonia, dejando un acta de cada una y un acta de toda la cadena").

## Contexto

Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect,
Quality Engineer, Dev Ana y Dev Bruno). Ya existen:

- el **tablero** (spec 001), que hace cumplir las reglas del proceso: estados, permisos por rol,
  prioridad, DoR, excepción DoR, sprints con capacity y sprint goal;
- el **programa de agente** (spec 002): cada agente es un proceso propio que piensa con un modelo y
  usa el tablero y las consultas a otros agentes como herramientas;
- el **motor de ceremonias** (spec 003): el SM facilita una ceremonia siguiendo una agenda fija en
  `ceremonias/<ceremonia>.yaml`, con turnos, timebox y acta. Hoy existe la agenda del Backlog Refinement
  .

Esta spec agrega **las demás ceremonias de preparación del sprint** y la **cadena** que las
encadena, para que el equipo prepare un sprint solo, desde una Feature, sin que el usuario
intervenga entre una ceremonia y la otra. Es el objetivo con el que empezó el proyecto y lo que usa
el experimento: correr la cadena con la entrada de PsicoCMS y comparar el resultado.

La cadena, según el calendario de referencia y el reparto de responsabilidades por evento
(`docs/diseno.md` §4):

```
Feature(s) + requerimientos técnicos dados
  → 0. Fundamentos técnicos (TA; aporta el QE; el PO valida)  → documento de fundamentos
  → 1. Story Writing #1 (PO; con TA y QE)                     → stories en Draft
  → 2. Prioritization #1 (PO)                                 → Draft → Prioritized o Dropped; prioridad
  → 3. Backlog Refinement #1 (agenda de la spec 003)          → Ready o Refining
  → 4. Story Writing #2                                       → corrige lo que quedó Refining
  → 5. Prioritization #2
  → 6. Backlog Refinement #2
  → compuerta del SM: más del 90 % de las candidatas en Ready
  → 7. Sprint Planning (pull)                                 → Ready → Committed
```

**Nota sobre SAFe.** En SAFe, las stories llegan a la iteración desde el
**PI Planning** (las Features ya partidas en stories, estimadas a grandes rasgos y repartidas en
iteraciones). Los eventos del ART quedan fuera de alcance: las Features entran como input, sin
stories. Por eso **Story Writing #1 cumple dos papeles**: parte la Feature en stories iniciales (lo
que habría dejado el PI Planning) y después las detalla. En el calendario de SAFe el Planning es el día
1 del sprint y las demás ceremonias preparan el sprint siguiente; acá, como se parte de cero, la
preparación va primero y el Planning al final.

La agenda como dato fijo, el timebox en turnos, el acta por ceremonia, la sala limpia y los límites
por costo son restricciones de la constitución (principios III, IV, V y VIII), no decisiones de esta
spec.

**Usuarios**:

- El **usuario humano**, que carga la Feature, dispara la cadena, la sigue en la terminal y lee las
  actas.
- Los **agentes**, que participan en cada ceremonia según su rol.

**Términos**:

- **Cadena**: la secuencia ordenada de ceremonias de preparación del sprint, descrita en
  `ceremonias/cadena.yaml`.
- **Corrida de cadena**: una ejecución concreta de la cadena, con su identificador
  `AAAA-MM-DD_HH-MM-SS_cadena`. Puede tener varios tramos.
- **Eslabón**: una ceremonia de la cadena en su posición (p. ej. "Refinement #2").
- **Tramo**: un período continuo de ejecución de la corrida de cadena, desde que se dispara o
  continúa hasta que termina o se corta.
- **Compuerta**: la verificación que hace el SM antes del Planning: porcentaje de candidatas en
  Ready.
- **Candidata (para la compuerta y el Planning)**: story de la Feature que no está en Dropped.
- **Documento de fundamentos técnicos**: el que escribe el TA en el paso 0 y que se usa como
  contexto en las ceremonias siguientes.
- **Requerimientos técnicos dados**: archivo de texto que forma parte de la entrada de la corrida
  (p. ej. lenguaje, framework, base de datos, herramientas de test).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Disparar la cadena (Priority: P1)

Como usuario, quiero arrancar toda la cadena con un solo comando, para que el equipo prepare el
sprint solo.

**Why this priority**: es el punto de entrada de la spec y lo que usa el experimento.

**Independent Test**: con el equipo levantado, el proveedor de modelo falso, una Feature cargada y un
archivo de requerimientos técnicos, disparar la cadena y verificar que corren las ocho ceremonias en
orden, cada una con su acta, que la terminal muestra el avance y que al final se muestra la carpeta
del acta de la cadena. Repetir con el equipo apagado, sin Feature y sin archivo de requerimientos.

**Acceptance Scenarios**:

1. **Given** `ceremonias/cadena.yaml` con la lista ordenada de eslabones, la compuerta y los
   parámetros, **When** se valida, **Then** es válida y cada eslabón nombra una ceremonia con agenda
   en `ceremonias/`.
2. **Given** el equipo levantado, una Feature en el tablero y el archivo de requerimientos técnicos,
   **When** el usuario ejecuta el comando de la cadena, **Then** el SM corre cada eslabón con el
   motor de la spec 003, uno después del otro, sin intervención del usuario.
3. **Given** una cadena en curso, **When** termina cada eslabón, **Then** su acta queda en su propia
   carpeta (como en la spec 003) y lleva el identificador de la corrida de cadena.
4. **Given** una cadena en curso, **When** el usuario mira la terminal, **Then** ve qué eslabón está
   corriendo y cómo terminó cada uno de los anteriores; al final ve la carpeta del acta de la cadena.
5. **Given** el SM o algún participante no levantado, o ninguna Feature en el tablero, o el archivo
   de requerimientos técnicos inexistente o vacío, **When** el usuario ejecuta el comando, **Then**
   se informa qué falta y no se hace nada más (ni mensajes, ni cambios en el tablero, ni actas).
6. **Given** una `cadena.yaml` inválida (eslabón sin agenda, parámetro no positivo, compuerta fuera
   de 0–100 %), **When** se dispara, **Then** no arranca y el mensaje indica qué corregir.
7. **Given** una cadena o una ceremonia en curso, **When** se intenta iniciar otra cadena o
   ceremonia, **Then** se rechaza con un mensaje claro.
8. **Given** un eslabón que termina por timebox o sin candidatas, **When** termina, **Then** la
   cadena sigue con el eslabón siguiente (esos finales no la cortan).

---

### User Story 2 - Continuar la cadena otro día (Priority: P1)

Como usuario, quiero poder cortar la cadena y retomarla después, porque la cuota gratuita del modelo
es diaria y la cadena completa puede no entrar en un día.

**Why this priority**: sin esto, la cadena completa no se puede correr con el plan gratuito
(principio VIII).

**Independent Test**: con el proveedor falso, cortar la cadena durante el tercer eslabón, continuarla
y verificar que los dos primeros no se repiten, que el tercero se corre completo y que el acta de la
cadena muestra los dos tramos.

**Acceptance Scenarios**:

1. **Given** una cadena cortada (por límite de uso del proveedor, por una falla, por el SM caído o
   porque el usuario la detuvo), **When** el usuario la continúa, **Then** arranca desde el eslabón
   siguiente al último terminado, sin repetir los anteriores.
2. **Given** un eslabón que quedó a medias, **When** se continúa la cadena, **Then** ese eslabón se
   corre completo de nuevo, en una corrida nueva con su propia acta, partiendo del estado actual del
   tablero; el acta interrumpida se conserva.
3. **Given** una cadena continuada, **When** se lee su acta, **Then** muestra cada tramo: cuándo
   empezó, cuándo terminó o se cortó y por qué.
4. **Given** el comando de continuar sin una cadena pendiente, **When** se ejecuta, **Then** se
   informa que no hay nada que continuar y no se hace nada.
5. **Given** una cadena pendiente, **When** el usuario dispara una cadena nueva, **Then** se le avisa
   que hay una pendiente y no arranca, salvo que la descarte explícitamente.
6. **Given** una cadena ya terminada, **When** se intenta continuarla, **Then** se informa que está
   terminada.

---

### User Story 3 - Fundamentos técnicos (paso 0) (Priority: P1)

Como equipo, queremos acordar los fundamentos técnicos del producto antes de escribir stories, para
que las stories, el diseño y las estimaciones partan de la misma base.

**Why this priority**: es el primer eslabón y la base de contexto de todos los siguientes.

**Independent Test**: con el proveedor falso, correr Fundamentos técnicos sobre una Feature y un
archivo de requerimientos técnicos de prueba y verificar que queda el documento de fundamentos junto
a las actas, que se incluye en los turnos del eslabón siguiente y que el tablero no cambia.

**Acceptance Scenarios**:

1. **Given** `ceremonias/fundamentos.yaml`, **When** se valida, **Then** el responsable es el TA,
   aporta el QE (estándares de testing) y el PO valida que los requisitos no funcionales tengan
   sentido para el negocio.
2. **Given** la Feature y el archivo de requerimientos técnicos, **When** corre la ceremonia,
   **Then** los participantes los reciben como entrada.
3. **Given** el final de la ceremonia, **When** se cierra, **Then** queda un documento de
   fundamentos técnicos escrito por el TA, con principios técnicos del producto, decisiones y
   preguntas abiertas o riesgos, guardado junto a las actas de la cadena.
4. **Given** el documento de fundamentos, **When** corren los eslabones siguientes, **Then** cada
   turno lo recibe como contexto.
5. **Given** información que el TA no tiene (p. ej. cómo es un sistema existente), **When** escribe
   el documento, **Then** la registra como pregunta abierta o riesgo, sin suponerla.
6. **Given** que el TA no logra producir el documento, **When** termina la ceremonia, **Then** el
   acta lo indica, la cadena sigue y los eslabones siguientes reciben solo los requerimientos
   técnicos dados.

---

### User Story 4 - Story Writing (Priority: P1)

Como equipo, queremos que el PO escriba las stories de la Feature con ayuda del TA y el QE, para
tener un backlog inicial.

**Why this priority**: sin stories no hay nada que priorizar, refinar ni planificar.

**Independent Test**: con el proveedor falso, correr la vuelta #1 sobre una Feature sin stories y
verificar que quedan stories en Draft con el formato del equipo, hasta el máximo; correr la vuelta #2
con una story en Refining y verificar que el equipo recibe los criterios del DoR que fallaron y
su motivo.

**Acceptance Scenarios**:

1. **Given** `ceremonias/story-writing.yaml`, **When** se valida, **Then** el responsable es el PO y
   participan el TA (diseño de bajo nivel a partir de la Feature y los fundamentos) y el QE
   (testabilidad de los criterios).
2. **Given** la vuelta #1 y una Feature sin stories, **When** el PO escribe, **Then** crea stories en
   Draft, hijas de la Feature, con descripción "Como… quiero… para…" y criterios "Dado / Cuando /
   Entonces".
3. **Given** las stories propuestas, **When** el TA y el QE señalan lo que falta o no se puede
   probar, **Then** el PO puede ajustarlas en la misma ceremonia.
4. **Given** el máximo de stories configurado, **When** el PO intenta crear más, **Then** no se
   crean y el acta lo registra.
5. **Given** la vuelta #2, **When** arranca, **Then** trabaja solo sobre las stories que quedaron en
   Refining, y el motor le muestra al equipo, para cada una, los criterios del DoR no cumplidos
   y su motivo (del tablero y del acta del Refinement anterior).
6. **Given** la vuelta #2, **When** el PO trabaja una story, **Then** puede corregirla, dividirla o
   crear stories nuevas, dentro del máximo configurado.
7. **Given** la vuelta #2 sin stories en Refining, **When** se dispara, **Then** termina "sin
   candidatas" y la cadena sigue.

---

### User Story 5 - Prioritization (Priority: P1)

Como PO, quiero priorizar el backlog, para que el equipo refine primero lo más valioso.

**Why this priority**: el Refinement y el Planning toman las stories en orden de prioridad.

**Independent Test**: con el proveedor falso, correr la priorización sobre tres stories en Draft y
verificar que cada una termina en Prioritized con prioridad o en Dropped con motivo.

**Acceptance Scenarios**:

1. **Given** `ceremonias/prioritization.yaml`, **When** se valida, **Then** el responsable es el PO
   y el TA y el QE pueden opinar (p. ej. dependencias técnicas que obligan a un orden).
2. **Given** stories en Draft, **When** el PO prioriza, **Then** asigna la prioridad de cada una,
   derivada de la prioridad de la Feature, y las pasa a Prioritized o a Dropped con el motivo.
3. **Given** el final de la ceremonia, **When** se arma el resultado, **Then** el acta lista cada
   story con su estado y prioridad tomados del tablero.
4. **Given** una story que el PO no llegó a tratar (timebox), **When** termina la ceremonia,
   **Then** queda en Draft y el acta la lista como pendiente.
5. **Given** la vuelta #2 sin stories en Draft, **When** se dispara, **Then** termina "sin candidatas"
   y la cadena sigue.

---

### User Story 6 - Sprint Planning (Priority: P1)

Como equipo, queremos planificar el sprint tomando trabajo listo, para comprometernos con un sprint
goal realista.

**Why this priority**: es el resultado final de la cadena; lo que compara el experimento.

**Independent Test**: con el proveedor falso, correr el Planning con candidatas por encima y por
debajo de la compuerta y verificar el aviso al PO, la capacity del sprint, que lo comprometido no la
supera y que el sprint goal queda registrado.

**Acceptance Scenarios**:

1. **Given** el final del Refinement #2, **When** el SM evalúa la compuerta, **Then** calcula el
   porcentaje de candidatas en Ready y lo registra en el acta.
2. **Given** más del 90 % de las candidatas en Ready, **When** arranca el Planning, **Then** corre
   normal.
3. **Given** el 90 % o menos, **When** arranca el Planning, **Then** corre igual con lo que está en
   Ready, el SM le informa al PO qué falta (stories y criterios del DoR) y queda en el acta; no se
   repite el Refinement.
4. **Given** el Planning, **When** el SM crea el sprint, **Then** su capacity es la de la
   configuración de la cadena: integrantes de ejecución × story points por integrante, menos la
   reserva.
5. **Given** las candidatas en Ready, **When** el PO presenta el objetivo y las candidatas en orden
   de prioridad, **Then** el Dev Team toma stories (pull), las asigna al sprint y las pasa a Committed
   , hasta la capacity.
6. **Given** una story que haría superar la capacity, **When** el Dev Team intenta tomarla, **Then**
   no entra y el acta lo registra.
7. **Given** una story sin DoR, **When** el equipo decide incluirla con un motivo, **Then** entra por
   la excepción DoR del tablero y el motivo queda en el acta; sin motivo, no entra.
8. **Given** el final del Planning, **When** el PO y el equipo acuerdan el sprint goal, **Then**
   queda registrado en el sprint, junto con los riesgos y dependencias.
9. **Given** ninguna candidata en Ready y ninguna excepción, **When** termina el Planning, **Then**
   el sprint queda creado sin stories, el acta lo explica y la cadena termina igual.

---

### User Story 7 - El acta de la cadena (Priority: P1)

Como usuario, quiero un acta de toda la cadena, para entender en pocos minutos qué hizo el equipo
sin leer cada ceremonia.

**Why this priority**: principio V; es la entrada de la spec 005 y del experimento.

**Independent Test**: correr la cadena completa con el proveedor falso, en dos tramos, y verificar
cada sección del resumen en sus dos formatos y que no contiene secretos.

**Acceptance Scenarios**:

1. **Given** una corrida de cadena, **When** el usuario abre `actas/<id_cadena>/`, **Then** encuentra
   las actas de cada eslabón (como en la spec 003), el documento de fundamentos técnicos y un
   resumen de la cadena.
2. **Given** el resumen de la cadena, **When** se lee, **Then** contiene: cada eslabón con cómo
   terminó; la evolución del backlog (cuántas stories en cada estado después de cada eslabón); el
   resultado de la compuerta; el sprint (goal, capacity, story points comprometidos) y las stories
   que entraron; lo pendiente; los tramos de ejecución; el proveedor y modelo usados.
3. **Given** el resumen, **When** se lee en un editor de texto, **Then** es Markdown legible en
   español, en UTF-8; **When** se procesa con un programa, **Then** hay una versión estructurada con
   la misma información.
4. **Given** una cadena cortada y no continuada, **When** se abre su acta, **Then** el resumen existe
   con lo hecho hasta el corte y está marcado como pendiente.
5. **Given** una cadena en la que se usaron API keys, **When** se escribe el acta, **Then** no
   contiene secretos.
6. **Given** el resumen de la cadena, **When** se compara con el tablero, **Then** los estados,
   prioridades, story points y el sprint coinciden: salen del tablero, no de lo que dijeron los
   agentes.

---

### User Story 8 - Conocimiento de proceso de las nuevas ceremonias (Priority: P2)

Como equipo, queremos que cada agente sepa qué le toca en cada ceremonia nueva.

**Why this priority**: mejora la calidad de la participación, pero las ceremonias funcionan sin esto
(lo esencial llega en cada turno con lo que se espera del paso).

**Independent Test**: verificar que cada rol tiene en `roles/<rol>/conocimiento/` lo que le toca en
las ceremonias nuevas, sin términos del dominio y dentro del límite de tamaño.

**Acceptance Scenarios**:

1. **Given** la carpeta de conocimiento de cada rol, **When** se revisa, **Then** incluye lo que hace
   ese rol en Fundamentos técnicos, Story Writing, Prioritization y Sprint Planning.
2. **Given** esos documentos, **When** se revisan, **Then** describen solo el proceso, sin pistas del
   dominio (sala limpia).
3. **Given** el conocimiento total de un rol, **When** se mide, **Then** no supera el límite de
   tamaño por rol de la spec 003.

---

### Edge Cases

- La Feature ya tiene stories al disparar la cadena: Story Writing #1 trabaja sobre ellas y puede
  agregar hasta el máximo; no las duplica.
- Varias Features cargadas: la cadena trabaja sobre todas; el máximo de stories de Story Writing
  aplica a la corrida, no a cada Feature.
- Prioritization #1 pasa todas las stories a Dropped: los Refinements terminan "sin candidatas", la
  compuerta no tiene candidatas (se informa como 0 de 0, no cumplida) y el Planning crea el sprint
  vacío.
- El proveedor llega al límite diario a mitad de un eslabón: los turnos quedan "sin respuesta" según
  la spec 003; si el SM no puede seguir, la cadena se corta y queda pendiente para continuar.
- El usuario detiene la cadena entre dos eslabones: se corta sin acta interrumpida de eslabón; al
  continuar, sigue con el siguiente.
- El tablero se modifica por fuera entre dos tramos: al continuar, los agentes parten del estado
  actual del tablero y el resumen lo refleja.
- El SM se cierra de golpe: al volver a levantarse, la cadena queda marcada como cortada (con su
  tramo cerrado) y se puede continuar.
- El archivo de requerimientos técnicos cambia entre tramos: no afecta a la corrida; al continuar
  se usa la copia guardada al iniciar, así toda la corrida tiene una sola entrada. Lo mismo con
  `cadena.yaml`: se usa la configuración con la que arrancó la corrida.
- La capacity configurada da un valor no entero o no positivo: la cadena no arranca y lo informa.

## Requirements *(mandatory)*

### Functional Requirements

**Cadena**

- **FR-001**: MUST existir `ceremonias/cadena.yaml` con la lista ordenada de eslabones (ceremonia y
  número de vuelta), la compuerta (umbral en porcentaje) y los parámetros: máximo de stories en
  Story Writing, máximo de stories por Refinement (por eslabón), integrantes de ejecución, story points por
  integrante y reserva.
- **FR-002**: La cadena MUST validarse antes de arrancar; si es inválida, MUST NOT arrancar y MUST
  indicar qué corregir.
- **FR-003**: Un comando MUST pedirle al SM que facilite la cadena, recibiendo como parámetro el
  archivo de requerimientos técnicos dados, y MUST mostrar el avance por eslabón y, al final, la
  carpeta del acta de la cadena.
- **FR-004**: Si falta el SM o algún participante, no hay Feature en el tablero o el archivo de
  requerimientos no existe o está vacío, el comando MUST informarlo y no hacer nada más.
- **FR-005**: El SM MUST correr los eslabones en el orden de `cadena.yaml`, cada uno con el motor de
  la spec 003, sin intervención del usuario, y MUST NOT saltear ni reordenar eslabones.
- **FR-006**: Cada eslabón MUST dejar su propia acta (spec 003), asociada al identificador de la
  corrida de cadena.
- **FR-007**: Un eslabón que termina completo, por timebox o sin candidatas MUST NOT cortar la
  cadena; uno interrumpido sí.
- **FR-008**: MUST haber una sola cadena o ceremonia en curso a la vez.
- **FR-009**: Las agendas de las ceremonias nuevas MUST usar solo los tipos de paso de la spec 003;
  si hace falta algo distinto, MUST justificarse en el plan.

**Continuación**

- **FR-010**: La cadena MUST guardar su progreso (último eslabón terminado y tramos) de forma que
  sobreviva al cierre del equipo.
- **FR-011**: Un comando MUST permitir continuar la cadena pendiente desde el eslabón siguiente al
  último terminado, sin repetir los anteriores.
- **FR-012**: Un eslabón interrumpido MUST correrse completo de nuevo al continuar, en una corrida
  nueva, conservando el acta interrumpida.
- **FR-013**: Disparar una cadena nueva con otra pendiente MUST rechazarse, salvo que el usuario
  descarte la pendiente explícitamente.
- **FR-014**: Cada tramo MUST registrar inicio, fin y motivo del corte (completa, límite del
  proveedor, falla, detenida por el usuario, SM caído).

**Fundamentos técnicos**

- **FR-015**: MUST existir `ceremonias/fundamentos.yaml`: responsable el TA, aporta el QE, valida el
  PO; entrada: la Feature y los requerimientos técnicos dados.
- **FR-016**: La ceremonia MUST producir un documento de fundamentos técnicos escrito por el TA
  (principios técnicos, decisiones, preguntas abiertas y riesgos), guardado en la carpeta del acta
  de la cadena.
- **FR-017**: El motor MUST incluir el documento de fundamentos y los requerimientos técnicos dados
  como contexto en los turnos de los eslabones siguientes.
- **FR-018**: Fundamentos técnicos MUST NOT cambiar el estado de las stories en el tablero.

**Story Writing**

- **FR-019**: MUST existir la agenda de Story Writing: responsable el PO, participan el TA y el QE.
- **FR-020**: En la vuelta #1, el PO MUST crear stories en Draft, hijas de la Feature, con el formato
  del equipo ("Como… quiero… para…" y criterios "Dado / Cuando / Entonces").
- **FR-021**: La cantidad de stories creadas en una corrida de Story Writing MUST NOT superar el
  máximo configurado; los intentos por encima MUST rechazarse y registrarse en el acta.
- **FR-022**: En la vuelta #2, las candidatas MUST ser las stories en Refining, y el motor MUST
  incluir en el contexto de cada una los criterios del DoR no cumplidos y su motivo, tomados del
  tablero y del acta del Refinement anterior.
- **FR-023**: En la vuelta #2, el PO MUST poder corregir, dividir o crear stories, dentro del máximo.

**Prioritization**

- **FR-024**: MUST existir la agenda de Prioritization: responsable el PO; el TA y el QE
  pueden opinar.
- **FR-025**: El PO MUST asignar prioridad a cada story tratada, derivada de la prioridad de la
  Feature, y pasarla a Prioritized o a Dropped con motivo.

**Refinement en la cadena**

- **FR-026**: Los Refinements de la cadena MUST usar la agenda de la spec 003 con el máximo de
  stories por Refinement de `cadena.yaml`.

**Compuerta y Sprint Planning**

- **FR-027**: Antes del Planning, el SM MUST calcular el porcentaje de candidatas (stories no
  Dropped) en Ready y compararlo con el umbral; con 0 candidatas, la compuerta MUST
  considerarse no cumplida.
- **FR-028**: Si la compuerta no se cumple, el Planning MUST arrancar igual con lo que está en Ready,
  y el SM MUST informarle al PO las stories que faltan y sus criterios del DoR, registrado en el
  acta.
- **FR-029**: MUST existir `ceremonias/planning.yaml`: el SM crea el sprint con la capacity de
  `cadena.yaml`; el PO presenta el objetivo y las candidatas en orden de prioridad; el Dev Team toma
  stories (pull), las asigna al sprint y las pasa a Committed; el PO y el equipo acuerdan el
  sprint goal.
- **FR-030**: Los story points comprometidos del sprint MUST NOT superar su capacity.
- **FR-031**: Una story sin DoR MUST entrar al sprint solo por la excepción DoR del tablero, con
  motivo.
- **FR-032**: Al terminar el Planning, el sprint MUST tener sprint goal, y los riesgos y
  dependencias identificados MUST quedar registrados en el tablero.

**Acta de la cadena**

- **FR-033**: Cada corrida de cadena MUST dejar `actas/<id_cadena>/` con las actas de cada eslabón,
  el documento de fundamentos técnicos y un resumen de la cadena.
- **FR-034**: El resumen MUST contener: cada eslabón con cómo terminó; la cantidad de stories en
  cada estado después de cada eslabón; el resultado de la compuerta; el sprint (goal, capacity,
  comprometido) y sus stories; lo pendiente; los tramos; el proveedor y modelo de cada tramo; el
  archivo de requerimientos técnicos usado.
- **FR-035**: El resumen MUST guardarse en Markdown legible y en un formato estructurado procesable,
  en UTF-8 y en español, y MUST actualizarse al terminar cada eslabón y al cortarse un tramo.
- **FR-036**: Los datos del resumen sobre stories y sprint MUST tomarse del tablero.
- **FR-037**: El acta de la cadena MUST NOT contener secretos.

**Conocimiento y sala limpia**

- **FR-038**: `roles/<rol>/conocimiento/` MUST incluir lo que hace cada rol en Fundamentos técnicos,
  Story Writing, Prioritization y Sprint Planning, respetando el límite de tamaño por rol.
- **FR-039**: Los textos de las agendas nuevas, de `cadena.yaml` y del conocimiento MUST describir
  solo el proceso, sin dominio de la Feature.

### Key Entities

- **Configuración de la cadena**: eslabones ordenados (ceremonia y vuelta), compuerta (umbral) y
  parámetros (máximos de stories, integrantes de ejecución, story points por integrante, reserva).
- **Corrida de cadena**: identificador, estado (en curso, cortada, terminada, descartada), último
  eslabón terminado, tramos, archivo de requerimientos técnicos, carpeta del acta.
- **Tramo**: inicio, fin, motivo de fin, proveedor y modelo, eslabones corridos.
- **Eslabón corrido**: ceremonia, vuelta, identificador de su corrida (spec 003), cómo terminó,
  conteo de stories por estado al terminar.
- **Documento de fundamentos técnicos**: principios técnicos, decisiones, preguntas abiertas y
  riesgos; autor el TA.
- **Resultado de la compuerta**: candidatas, cuántas en Ready, porcentaje, umbral, cumplida o no,
  lo que falta.
- **Resumen de la cadena**: la corrida, sus eslabones, la evolución del backlog, la compuerta, el
  sprint y lo pendiente.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Con la Feature cargada y el equipo levantado, el usuario obtiene un sprint planificado
  ejecutando solo el comando de la cadena (y, si se corta, el de continuar), sin otra intervención.
- **SC-002**: Con el proveedor falso, una cadena cortada en cualquier eslabón y continuada produce el
  mismo resultado final en el tablero que una cadena sin cortes con las mismas respuestas.
- **SC-003**: Al continuar una cadena, el 0 % de los eslabones terminados se vuelve a correr.
- **SC-004**: En el 100 % de las corridas, los story points comprometidos del sprint no superan la
  capacity.
- **SC-005**: Los estados, prioridades y el sprint del resumen coinciden en el 100 % de los casos
  con el tablero al terminar.
- **SC-006**: Una persona que no vio la terminal puede decir, leyendo solo el resumen de la cadena en
  menos de 5 minutos, cuántas stories se escribieron, cuántas quedaron en Ready, si se cumplió la
  compuerta y qué entró al sprint.
- **SC-007**: Con los valores por defecto, la cadena completa sobre una Feature entra en la cuota
  gratuita del proveedor compatible configurado en, como mucho, dos días (dos tramos).
- **SC-008**: Agregar, quitar o reordenar un eslabón de la cadena con ceremonias que ya tienen
  agenda no requiere cambios de código.

## Assumptions

- **Varias Features**: la cadena trabaja sobre todas las Features cargadas en el tablero; el
  experimento carga una sola (se adopta la propuesta).
- **Máximos por cuota**: hasta 6 stories en Story Writing #1 y hasta 4 stories por Refinement, en
  `cadena.yaml` (se adopta la propuesta). Story Writing #2 usa el mismo máximo de stories nuevas.
- **Capacity por defecto**: 4 integrantes de ejecución (Dev Ana, Dev Bruno, QE y TA) × 8 story
  points = 32, con 25 % de reserva: 24 story points comprometibles (se adopta la propuesta). La
  reserva admite valores entre 20 y 25 %.
- **Compuerta que falla**: el Planning arranca con lo que está en Ready y el aviso al PO queda en el
  acta; no se repite el Refinement (se adopta la propuesta). Umbral por defecto: más del 90 %.
- **Requerimientos técnicos dados**: un archivo de texto junto a la Feature (p. ej.
  `experimento/requerimientos-tecnicos.md`) que el comando recibe como parámetro; para las pruebas,
  uno propio (se adopta la propuesta). Es parte de la entrada del experimento (sala limpia).
- **Fechas del sprint**: el SM usa como inicio la fecha del Planning y una duración por defecto de 2
  semanas, configurable en `cadena.yaml`.
- **Prioridad derivada**: las stories heredan como base la prioridad de la Feature; el PO ordena
  dentro de ella. El detalle del cálculo lo decide el plan, dentro de lo que permite el tablero.
- **Detención**: el usuario detiene la cadena con el mismo mecanismo de la spec 003 (comando de
  detener o Ctrl+C en la terminal del equipo); Ctrl+C en la terminal del disparo solo deja de
  mostrar el avance.
- **Límites de la spec 003**: cada eslabón conserva sus límites de turnos por paso, story y
  ceremonia; cada agenda nueva define los suyos.
- El comando de la cadena y el de continuar extienden el cliente de línea de comandos de las specs
  002 y 003.
- Fuera de alcance: Daily, Demo, Review y Retrospective; la ejecución del sprint (Building
  , Testing, Verified, Done); tareas de menos de un día dentro de cada story; los
  eventos del ART (PI Planning); la comparación del experimento y la validación de los agentes
  (spec 005); corregir las debilidades de `docs/debilidades-agentes.md` (spec 005).
