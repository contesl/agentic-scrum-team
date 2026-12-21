# Feature Specification: Tablero del equipo (servidor MCP con almacenamiento local)

**Feature Branch**: `001-tablero-mcp`

**Created**: 2026-11-13

**Status**: Draft

**Input**: User description: contenido de `docs/entradas-specs/001-tablero.md` ("Tablero del
equipo: servidor MCP con almacenamiento local").

## Contexto

Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect,
Quality Engineer y dos Developers) que preparan el backlog de un producto. El **tablero** es
donde viven las Features y las User Stories que el equipo crea, refina y planifica. Es la primera
pieza del sistema: todas las ceremonias leen y escriben ahí.

Por constitución (principios I y II), los agentes acceden al tablero **solo por MCP** y el
tablero **hace cumplir las reglas del proceso**: quién puede mover cada estado y quién puede
cambiar cada campo. Las reglas de estados y el formato de las stories están en
`docs/user-stories-y-estados.md`.

En esta etapa el tablero guarda los datos en un almacenamiento local (archivo). Más adelante se
reemplaza por Jira manteniendo las mismas herramientas, así que las herramientas no dependen de
cómo se guardan los datos.

**Usuarios del tablero**:

- Los **agentes**, cada uno con un rol: **PO**, **SM**, **TA**, **QE**, **Dev**. Los roles TA,
  QE y Dev forman el **Dev Team**.
- El **usuario humano**, que prepara el tablero (carga la Feature, reinicia, guarda copias) y lo
  inspecciona.

## Clarifications

### Session 2026-11-13

- Q: ¿Una story que no cumple el DoR puede entrar al sprint si el equipo confía en llegar al DoD?
  ¿Cómo se registra? → A: Sí. El Dev Team puede mover Refining → Committed con un motivo
  obligatorio de "excepción DoR" (además de story points y sprint); la excepción queda marcada en
  la story y en el historial.
- Q: ¿El PO puede cambiar descripción o AC de una story en Ready o más adelante?
  → A: En Ready sí, y la story vuelve sola a Refining con el DoR borrado.
  Desde Committed en adelante, no.
- Q: ¿Qué exige Refining → Ready además del DoR? → A: Los 10 criterios del
  DoR registrados como cumplidos **y** que la story tenga story points.
- Q: ¿La consulta del backlog oculta stories según su estado (p. ej. las Dropped)? → A: No. La
  consulta devuelve las stories con su estado, sin ocultar ninguna: las stories de una Feature
  son todas sus hijas, en cualquier estado (incluidas las Dropped). Con qué stories trabaja cada
  ceremonia lo define el estado, no la consulta.
- Q: ¿Se puede sacar una story de Dropped? → A: Para los agentes, Dropped es un estado final:
  ninguna herramienta permite sacarla. Recuperarla es una intervención humana: un comando de
  administración permite al usuario mover una story Dropped al estado que indique, y el cambio
  queda en el historial marcado como "intervención humana".
- Q: ¿Cualquier agente del SM o del Dev Team puede registrar cualquiera de los 10 criterios del
  DoR, o el tablero exige el dueño de cada criterio? → A: El tablero exige el dueño en los
  criterios con dueño único: #5 y #8 solo el QE, #7 solo el TA, #10 solo el SM. Los demás (#1–#4,
  #6, #9) los registra cualquier agente del SM o del Dev Team.
- Q: Después de reiniciar el tablero, ¿la numeración vuelve a US-1 o sigue? → A: Vuelve a US-1
  (y F-1 para Features). Dentro de una corrida ningún número se reutiliza, ni el de una story
  Dropped.
- Q: Desde Committed en adelante, ¿se pueden cambiar story points y sprint? → A: Los story
  points quedan fijos. El sprint se puede cambiar a otro sprint existente (carry-over al
  siguiente), pero no vaciar. Riesgo, bloqueada y asignada a siguen editables. El historial
  registra cada cambio.
- Q: Si se carga una Feature cuyo título ya existe en el tablero, ¿qué pasa? → A: Se rechaza con
  un mensaje que dice que ya existe y sugiere reiniciar el tablero; no cambia nada.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cargar la Feature de entrada (Priority: P1)

Como usuario, quiero cargar en el tablero la Feature con la que va a trabajar el equipo, para que
el PO pueda escribir stories a partir de ella.

**Why this priority**: sin una Feature cargada no hay de dónde sacar stories; es el punto de
partida de toda la cadena de ceremonias.

**Independent Test**: cargar `experimento/spec-001-entrada.md` con el comando de línea de
comandos y verificar que la Feature aparece con su título (primera línea del archivo), su
descripción completa y su prioridad.

**Acceptance Scenarios**:

1. **Given** un tablero vacío y un archivo Markdown válido, **When** el usuario lo carga con el
   comando, **Then** el tablero tiene una Feature con título = primera línea del archivo,
   descripción = texto completo del archivo y una prioridad, y el comando muestra su
   identificador.
2. **Given** una Feature cargada, **When** un agente de cualquier rol consulta las Features,
   **Then** la ve con todos sus campos.
3. **Given** una Feature cargada, **When** un agente intenta crearla, editarla o borrarla,
   **Then** el tablero lo rechaza con un error claro y no cambia nada.
4. **Given** un archivo inexistente o vacío, **When** el usuario intenta cargarlo, **Then** el
   comando falla con un mensaje que explica el problema y el tablero no cambia.
5. **Given** una Feature cargada, **When** el usuario carga un archivo con el mismo título,
   **Then** el comando falla con un mensaje que dice que ya existe una Feature con ese título y
   sugiere reiniciar el tablero; el tablero no cambia.

---

### User Story 2 - Crear user stories (Priority: P1)

Como Product Owner, quiero crear user stories vinculadas a una Feature, para empezar el backlog
del equipo.

**Why this priority**: es la primera acción de la primera ceremonia (Story Writing); sin stories
no hay backlog.

**Independent Test**: como PO, crear una story con título, descripción y criterios de aceptación
para la Feature cargada y verificar que queda en **Draft** con un identificador `US-n`.

**Acceptance Scenarios**:

1. **Given** una Feature cargada, **When** el PO crea una story con título, descripción y
   criterios de aceptación, **Then** la story queda en **Draft**, vinculada a la Feature, con
   prioridad 3 por defecto y un identificador legible y único (`US-1`, `US-2`, …).
2. **Given** una Feature cargada, **When** el PO crea una story indicando además tipo
   (Business/Enabler) e información sensible (sí/no), **Then** esos valores quedan guardados.
3. **Given** un pedido de creación sin título, sin descripción o sin criterios de aceptación,
   **When** el PO lo envía, **Then** no se crea nada y el error dice qué campo falta.
4. **Given** un agente con rol distinto de PO, **When** intenta crear una story, **Then** se
   rechaza con un error que dice que solo el PO puede crear stories.
5. **Given** un identificador de Feature inexistente, **When** el PO crea una story para esa
   Feature, **Then** se rechaza con un error que lo dice.

---

### User Story 3 - Consultar el tablero (Priority: P1)

Como agente de cualquier rol, quiero ver las stories y su detalle, para trabajar con información
actualizada.

**Why this priority**: todas las ceremonias necesitan leer el estado del backlog antes de
decidir.

**Independent Test**: con varias stories en distintos estados, Features y sprints, listar con
filtros combinados, ver el detalle de una y ver el resumen por estado.

**Acceptance Scenarios**:

1. **Given** stories en distintos estados, **When** un agente lista con filtro por estado,
   Feature y/o sprint, **Then** recibe solo las que cumplen todos los filtros, ordenadas por
   prioridad (1 primero).
2. **Given** una Feature con stories en distintos estados, incluidas algunas Dropped, **When** un
   agente lista las stories de esa Feature sin filtro de estado, **Then** recibe todas sus
   stories, cada una con su estado, sin ocultar ninguna.
3. **Given** una story existente, **When** un agente pide su detalle, **Then** recibe todos sus
   campos, su estado, el resultado del DoR por criterio y su historial de cambios.
4. **Given** un tablero con stories, **When** un agente pide el resumen, **Then** recibe la
   cantidad de stories por estado.
5. **Given** un identificador de story inexistente, **When** un agente pide su detalle,
   **Then** recibe un error que lo dice.

---

### User Story 4 - Mover stories de estado según el rol (Priority: P1)

Como equipo, queremos que el tablero solo permita los cambios de estado que nuestro proceso le
permite a cada rol, para que las reglas se cumplan aunque un agente se equivoque.

**Why this priority**: es el núcleo del principio II (NO NEGOCIABLE) de la constitución.

**Independent Test**: recorrer la matriz completa de estados × roles y verificar que solo las
transiciones de la tabla se aplican y todas las demás se rechazan sin cambios.

Transiciones permitidas:

| Desde | Hacia | Quién | Condición |
|---|---|---|---|
| Draft | Prioritized | PO | — |
| Prioritized | Refining | PO | — |
| Refining | Ready | SM o Dev Team | Los 10 criterios del DoR registrados como cumplidos y tiene story points |
| Ready | Committed | Dev Team | Tiene story points y está asignada a un sprint |
| Refining | Committed | Dev Team | **Excepción DoR**: motivo obligatorio (el equipo confía en llegar al DoD); además, story points y sprint |
| Committed | Building | Dev | — |
| Building | To Test | Dev | — |
| To Test | Testing | QE | — |
| Testing | Verified | QE | — |
| Testing | Building | QE | Falló el testing |
| Verified | Done | PO | — |
| Cualquiera salvo Done | Dropped | PO | — |

Para los agentes, **Dropped** y **Done** son estados finales: ninguna herramienta permite
sacar una story de ellos. Recuperar una story Dropped es una intervención humana (ver User
Story 9).

**Acceptance Scenarios**:

1. **Given** una story en un estado, **When** un rol autorizado pide una transición de la tabla
   y se cumplen sus condiciones, **Then** la story cambia de estado y el cambio queda en el
   historial.
2. **Given** una story, **When** se pide una transición que no está en la tabla, **Then** se
   rechaza sin cambiar nada, con un error que dice qué se intentó, desde qué estado y por qué no
   se permite.
3. **Given** una transición de la tabla, **When** la pide un rol no autorizado, **Then** se
   rechaza con un error que dice qué rol puede hacerla.
4. **Given** una story Refining con algún criterio del DoR no registrado o no cumplido,
   **When** el SM o el Dev Team piden Ready, **Then** se rechaza y el error lista
   los criterios que faltan.
5. **Given** una story Refining con los 10 criterios del DoR cumplidos pero sin story
   points, **When** el SM o el Dev Team piden Ready, **Then** se rechaza y el
   error dice que falta estimarla.
6. **Given** una story Ready sin story points o sin sprint, **When** el Dev Team
   pide Committed, **Then** se rechaza y el error dice qué condición falta.
7. **Given** una story Done, **When** el PO pide Dropped, **Then** se rechaza.
8. **Given** una story Dropped, **When** cualquier agente (incluido el PO) pide moverla a
   cualquier estado, **Then** se rechaza con un error que dice que Dropped es un estado final y
   que recuperarla requiere una intervención humana.
9. **Given** una story Refining con story points y sprint, **When** el Dev Team pide Committed
   con un motivo de excepción DoR, **Then** la story pasa a Committed, queda marcada
   con "excepción DoR" y el motivo, y el cambio queda en el historial.
10. **Given** una story Refining, **When** el Dev Team pide Committed sin motivo de
   excepción, o sin story points o sin sprint, **Then** se rechaza y el error dice qué falta;
   **When** lo pide otro rol, **Then** se rechaza.

---

### User Story 5 - Completar campos según el rol (Priority: P1)

Como equipo, queremos que cada rol pueda completar los campos que le corresponden, para que el
tablero refleje lo que se decide en cada ceremonia.

**Why this priority**: la Refinement y la Planning dependen de poder registrar estimaciones,
riesgos, DoR y sprint; también es parte del principio II.

**Independent Test**: para cada campo, intentar cambiarlo con cada rol y con valores válidos e
inválidos; solo el rol autorizado con un valor válido produce un cambio.

| Campo | Valores permitidos | Quién puede cambiarlo |
|---|---|---|
| Título, descripción, criterios de aceptación | Texto no vacío | PO |
| Tipo | Business, Enabler | PO |
| Información sensible | Sí / No | PO |
| Prioridad | 1-Critical, 2-High, 3-Medium, 4-Low, 5-Very Low (por defecto 3) | PO |
| Story points | 1, 2, 3, 5, 8, 13, 21 | Dev Team |
| Riesgo | 1-High, 2-Medium, 3-Low | Dev Team |
| Resultado del DoR | Por cada criterio 1–10: cumplido / no cumplido + motivo | #5 y #8: QE · #7: TA · #10: SM · resto (#1–#4, #6, #9): SM o Dev Team |
| Sprint | Un sprint existente | SM o Dev Team |
| Asignada a | El propio agente que lo pide | Dev Team (cada uno se asigna a sí mismo) |
| Bloqueada | Sí (con motivo) / No | Dev Team o SM |

**Acceptance Scenarios**:

1. **Given** una story, **When** el rol autorizado cambia un campo con un valor permitido,
   **Then** el campo se actualiza y el cambio (antes → después) queda en el historial.
2. **Given** una story, **When** un rol no autorizado intenta cambiar un campo, **Then** se
   rechaza con un error que dice qué rol puede cambiarlo.
3. **Given** una story, **When** se envía un valor fuera de los permitidos (p. ej. 4 story
   points, prioridad 7, criterio de DoR 11), **Then** se rechaza con un error que lista los
   valores válidos.
4. **Given** un Dev, **When** intenta asignar la story a otro agente, **Then** se rechaza.
5. **Given** una story, **When** se marca bloqueada sin motivo, **Then** se rechaza.
6. **Given** una story en Ready, **When** el PO cambia su descripción o sus
   criterios de aceptación, **Then** el cambio se aplica, la story vuelve sola a Refining,
   se borra su resultado del DoR y el historial registra el cambio de campo y el de estado.
7. **Given** una story en Committed o un estado posterior, **When** el PO intenta cambiar su
   descripción o sus criterios de aceptación, **Then** se rechaza con un error que dice que la
   story ya está comprometida en un sprint.
8. **Given** una story Refining, **When** un Dev registra el criterio #7 del DoR (dueño:
   TA), **Then** se rechaza con un error que dice que ese criterio lo registra el TA; **When** lo
   registra el TA, **Then** se aplica.
9. **Given** una story en Committed o un estado posterior, **When** el Dev Team intenta cambiar
   sus story points, **Then** se rechaza con un error que dice que la estimación quedó fijada al
   comprometerla; **When** el SM o el Dev Team la pasan a otro sprint existente, **Then** se
   aplica y queda en el historial; **When** intentan dejarla sin sprint, **Then** se rechaza.

---

### User Story 6 - Historial y trazabilidad (Priority: P1)

Como usuario, quiero que cada cambio quede registrado, para entender después qué hizo cada
agente y armar las actas.

**Why this priority**: el principio V (Trazabilidad) exige que las actas incluyan los cambios en
el tablero; sin historial no se pueden armar.

**Independent Test**: hacer una secuencia de cambios aceptados y rechazados, con y sin ceremonia
indicada, y verificar que todos aparecen en el historial con sus datos.

**Acceptance Scenarios**:

1. **Given** cualquier cambio aceptado (creación, estado, campo, DoR, registro de riesgo /
   dependencia / action item), **When** se aplica, **Then** el historial guarda: qué story, qué
   cambió (antes → después), qué agente y rol, cuándo y, si se indicó, en qué ceremonia.
2. **Given** un pedido rechazado, **When** el tablero lo rechaza, **Then** queda registrado con
   el pedido, el agente, el rol, el momento y el motivo del rechazo.
3. **Given** cambios hechos en una ceremonia, **When** se consulta el historial filtrando por
   esa ceremonia, **Then** se obtienen solo esos cambios.

---

### User Story 7 - Registrar riesgos, dependencias y action items (Priority: P2)

Como equipo, queremos registrar los riesgos, dependencias y action items que surgen en la
Refinement y la Planning, vinculados a una story.

**Why this priority**: forma parte de la salida de la Refinement y la Planning, pero el flujo de
estados funciona sin ellos.

**Independent Test**: crear un registro de cada tipo en una story, verlo en el detalle de la
story y cerrarlo.

**Acceptance Scenarios**:

1. **Given** una story, **When** cualquier rol crea un registro con tipo (riesgo, dependencia,
   action item), descripción y responsable (un rol o un agente), **Then** queda vinculado a la
   story en estado abierto.
2. **Given** un registro abierto, **When** cualquier rol lo cierra, **Then** queda cerrado y el
   cambio está en el historial.
3. **Given** un pedido sin tipo, sin descripción o con un tipo inválido, **When** se envía,
   **Then** se rechaza diciendo qué falta o qué es inválido.

---

### User Story 8 - Sprints (Priority: P2)

Como Scrum Master, quiero crear el sprint y ver cuánto se comprometió, para facilitar la Sprint
Planning.

**Why this priority**: se usa recién en la Sprint Planning, al final de la cadena.

**Independent Test**: como SM, crear un sprint con capacity, asignarle stories con story points
y verificar que la vista del sprint muestra la suma contra la capacity.

**Acceptance Scenarios**:

1. **Given** un tablero, **When** el SM crea un sprint con nombre, fecha de inicio, fecha de fin
   y capacity (y opcionalmente un Sprint Goal), **Then** el sprint queda creado.
2. **Given** un sprint, **When** el SM cambia su capacity o su Sprint Goal, **Then** se
   actualizan; **When** lo intenta otro rol, **Then** se rechaza.
3. **Given** un sprint con stories asignadas, **When** cualquier rol lo consulta, **Then** ve
   sus stories y la suma de sus story points comparada con la capacity.
4. **Given** un sprint cuya suma de story points ya supera la capacity, **When** se le asigna
   otra story, **Then** el tablero lo permite (lo controla el SM en la ceremonia).
5. **Given** una fecha de fin anterior a la de inicio o una capacity no positiva, **When** el SM
   crea el sprint, **Then** se rechaza.

---

### User Story 9 - Preparar y guardar el tablero (Priority: P2)

Como usuario, quiero reiniciar el tablero, guardar una copia y, si hace falta, recuperar una
story Dropped, para correr el experimento varias veces desde cero y corregir errores sin
reiniciar todo.

**Why this priority**: necesario para repetir el experimento, pero no para una primera corrida.

**Independent Test**: con datos cargados, guardar una copia, reiniciar, verificar que el tablero
quedó vacío y que la copia conserva los datos.

**Acceptance Scenarios**:

1. **Given** un tablero con datos, **When** el usuario ejecuta el comando de copia, **Then** se
   guarda una copia completa cuyo nombre incluye fecha y hora, y el comando muestra dónde quedó.
2. **Given** un tablero con datos, **When** el usuario ejecuta el comando de reinicio y lo
   confirma, **Then** el tablero queda vacío (sin Features, stories, sprints, registros ni
   historial) y la próxima story creada es `US-1`.
3. **Given** un tablero, **When** el usuario ejecuta el comando de resumen, **Then** ve la
   cantidad de stories por estado.
4. **Given** una story Dropped, **When** el usuario ejecuta el comando de recuperación indicando
   el estado destino, **Then** la story pasa a ese estado y el historial registra el cambio
   (Dropped → destino) marcado como "intervención humana".
5. **Given** una story que no está en Dropped, o un estado destino inválido, **When** el usuario
   ejecuta el comando de recuperación, **Then** el comando falla con un mensaje que explica el
   problema y no cambia nada.

---

### Edge Cases

- Un pedido sin identidad de agente/rol, o con un rol desconocido: se rechaza.
- Un agente intenta indicar en el pedido un rol distinto del suyo: el tablero usa siempre la
  identidad configurada del agente; el modelo no puede elegirla.
- Una story en **Dropped** o **Done**: los agentes no pueden cambiarle el estado ni los campos.
  Solo el usuario humano puede sacar una story de Dropped, con el comando de recuperación.
- Un criterio del DoR registrado como "no cumplido" sin motivo: se rechaza; el motivo es
  obligatorio en ambos casos.
- Se cambia el resultado del DoR de una story que ya está en Ready: el registro
  se actualiza, pero el estado no cambia solo.
- Se asigna una story a un sprint inexistente: se rechaza.
- Dos agentes cambian la misma story casi al mismo tiempo: ambos cambios se aplican en orden y
  ninguno se pierde ni deja la story en un estado inconsistente.
- Se carga una segunda Feature: se permite si tiene otro título (no es necesario, pero no se
  impide); con el mismo título, se rechaza.
- Se carga un archivo con la primera línea en formato de título Markdown (`# Título`): el título
  se guarda sin los símbolos de encabezado.

## Requirements *(mandatory)*

### Functional Requirements

**Identidad y reglas generales**

- **FR-001**: El tablero MUST conocer el agente y el rol de cada pedido a partir de la
  configuración del agente, y MUST NOT aceptar que el pedido mismo elija o cambie esa identidad.
- **FR-002**: Los agentes MUST usar el tablero solo a través de sus herramientas (servidor MCP);
  los comandos de línea de comandos son solo para el usuario humano.
- **FR-003**: Todos los mensajes de confirmación y de error MUST estar en español y ser
  entendibles por un agente (qué se pidió, qué pasó y, si falló, por qué).
- **FR-004**: Los nombres de los estados MUST ser exactamente: Draft, Prioritized, Refining,
  Ready, Committed, Building, To Test, Testing,
  Verified, Done, Dropped.
- **FR-005**: Las herramientas que ven los agentes MUST definirse sin referencia a cómo se
  guardan los datos, de modo que el almacenamiento se pueda reemplazar (Jira) sin cambiarlas.
- **FR-006**: Un pedido rechazado MUST NOT cambiar ningún dato del tablero.

**Features**

- **FR-007**: El usuario MUST poder cargar una Feature desde un archivo Markdown con un comando;
  título = primera línea (sin marcas de encabezado), descripción = texto completo, prioridad
  según la escala 1–5. Si ya existe una Feature con el mismo título, la carga MUST rechazarse sin
  cambios, con un mensaje que sugiera reiniciar el tablero.
- **FR-008**: Los agentes MUST poder leer las Features y MUST NOT poder crearlas, editarlas ni
  borrarlas.

**Stories**

- **FR-009**: Solo el rol PO MUST poder crear stories; una story nueva queda en **Draft**, con
  prioridad 3 si no se indica otra.
- **FR-010**: Crear una story MUST requerir título, descripción y criterios de aceptación no
  vacíos y una Feature existente; si falta algo, el error MUST decir qué.
- **FR-011**: Al crear, MUST aceptarse opcionalmente tipo (Business/Enabler) e información
  sensible (sí/no).
- **FR-012**: Cada story MUST recibir un identificador legible y único (`US-1`, `US-2`, …) que no
  se reutiliza dentro de una corrida, aunque la story pase a Dropped. El reinicio del tablero
  MUST volver la numeración a `US-1` (y la de Features a `F-1`).

**Consulta**

- **FR-013**: Todos los roles MUST poder listar stories con filtros combinables por estado,
  Feature y sprint, ordenadas por prioridad.
- **FR-013a**: La consulta MUST devolver cada story con su estado y MUST NOT ocultar stories por
  su estado: sin filtro de estado, las stories de una Feature son todas sus hijas, en cualquier
  estado (incluidas las Dropped).
- **FR-014**: Todos los roles MUST poder ver el detalle de una story: todos sus campos, estado,
  resultado del DoR por criterio, registros vinculados e historial.
- **FR-015**: Todos los roles MUST poder ver el resumen del tablero (cantidad de stories por
  estado).

**Estados**

- **FR-016**: El tablero MUST aplicar solo las transiciones de la tabla de la User Story 4, por
  los roles indicados y con sus condiciones.
- **FR-017**: Una transición no permitida, o pedida por un rol no autorizado, MUST rechazarse
  con un error que diga qué se intentó, desde qué estado y por qué no se permite.
- **FR-018**: Si falta una condición (DoR incompleto, sin story points, sin sprint, sin motivo
  de excepción), el error MUST decir cuál; para el DoR, qué criterios faltan. Pasar a Ready
  MUST exigir los 10 criterios del DoR cumplidos y story points.
- **FR-018b**: Para los agentes, Dropped y Done MUST ser estados finales: ninguna herramienta
  MUST permitir sacar una story de ellos.
- **FR-018a**: Una story que entra al sprint por excepción DoR (Refining → Committed)
  MUST quedar marcada como "excepción DoR" con su motivo, visible en el detalle, en los listados
  y en el historial.

**Campos**

- **FR-019**: El tablero MUST permitir cambiar cada campo solo al rol indicado en la tabla de la
  User Story 5 y MUST rechazar los demás con un error claro.
- **FR-020**: El tablero MUST rechazar valores fuera de los permitidos, indicando los válidos.
- **FR-021**: El resultado del DoR MUST registrarse por criterio (1 a 10), con cumplido / no
  cumplido y un motivo obligatorio.
- **FR-021a**: Los criterios del DoR con dueño único MUST poder registrarlos solo ese rol: #5 y
  #8 el QE, #7 el TA, #10 el SM. Los criterios #1–#4, #6 y #9 MUST poder registrarlos el SM o
  cualquier rol del Dev Team. Un intento de otro rol MUST rechazarse con un error que diga qué
  rol es dueño del criterio.
- **FR-022**: "Asignada a" MUST poder fijarla solo un agente del Dev Team, y solo a sí mismo.
- **FR-023**: Marcar una story como bloqueada MUST requerir un motivo.
- **FR-023a**: Si el PO cambia la descripción o los criterios de aceptación de una story en
  Ready, la story MUST volver a Refining y su resultado del DoR MUST
  borrarse; ambos cambios quedan en el historial.
- **FR-023b**: Desde Committed en adelante, la descripción y los criterios de aceptación MUST
  NOT poder cambiarse.
- **FR-023c**: Desde Committed en adelante, los story points MUST NOT poder cambiarse. El
  sprint MUST poder cambiarse a otro sprint existente (carry-over) y MUST NOT poder vaciarse.
  Riesgo, bloqueada y asignada a siguen editables. Cada cambio queda en el historial.

**Riesgos, dependencias y action items**

- **FR-024**: Cualquier rol MUST poder crear registros vinculados a una story con tipo (riesgo,
  dependencia, action item), descripción, responsable (rol o agente) y estado abierto, y
  cerrarlos.

**Sprints**

- **FR-025**: Solo el SM MUST poder crear sprints (nombre, fecha de inicio, fecha de fin,
  capacity en story points, Sprint Goal opcional) y cambiar su capacity y su Sprint Goal.
- **FR-026**: Ver un sprint MUST mostrar sus stories y la suma de sus story points comparada con
  la capacity; el tablero MUST NOT impedir superar la capacity.

**Historial**

- **FR-027**: Cada cambio aceptado MUST quedar en el historial con: story (o elemento afectado),
  qué cambió (antes → después), agente, rol, fecha y hora, y ceremonia si el pedido la indica.
- **FR-028**: Cada pedido rechazado MUST quedar registrado con agente, rol, fecha y hora, el
  pedido y el motivo del rechazo.
- **FR-029**: El historial MUST poder consultarse por story y por ceremonia.

**Administración (usuario humano)**

- **FR-030**: Un comando MUST reiniciar el tablero dejándolo vacío, pidiendo confirmación.
- **FR-031**: Un comando MUST guardar una copia completa del tablero con fecha y hora en el
  nombre.
- **FR-032**: Un comando MUST mostrar el resumen del tablero (stories por estado).
- **FR-033**: Los datos del tablero MUST persistir entre reinicios del servidor.
- **FR-034**: Un comando de administración MUST permitir al usuario mover una story Dropped al
  estado que indique (cualquiera de los estados válidos salvo Dropped); el cambio MUST quedar en
  el historial marcado como "intervención humana". El comando MUST rechazar stories que no estén
  en Dropped y estados destino inválidos.

### Key Entities

- **Feature**: entrada de producto que el equipo trabaja. Identificador, título, descripción
  (Markdown), prioridad. Tiene muchas stories.
- **User Story**: identificador `US-n`, Feature a la que pertenece, título, descripción, criterios
  de aceptación, estado, tipo, información sensible, prioridad, story points, riesgo, sprint,
  asignada a, bloqueada (+ motivo), excepción DoR (+ motivo).
- **Resultado del DoR**: por story y por criterio (1–10): cumplido / no cumplido, motivo, quién
  y cuándo.
- **Registro** (riesgo / dependencia / action item): story, tipo, descripción, responsable,
  estado (abierto / cerrado).
- **Sprint**: nombre, fecha de inicio, fecha de fin, capacity (SP), Sprint Goal opcional. Tiene
  muchas stories.
- **Entrada de historial**: elemento afectado, tipo de cambio, antes → después, agente, rol,
  fecha y hora, ceremonia (opcional), aceptado / rechazado y motivo, marca de "intervención
  humana" cuando lo hace el usuario con un comando de administración.
- **Identidad del que llama**: agente (p. ej. "Dev Ana") y rol (PO, SM, TA, QE, Dev), fijados por
  configuración.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: En la matriz completa de 11 estados × 11 destinos × 5 roles, el 100 % de los pedidos
  no permitidos se rechaza sin cambios y el 100 % de los permitidos (con condiciones cumplidas)
  se aplica.
- **SC-002**: El 100 % de los intentos de cambiar un campo con un rol no autorizado o con un
  valor inválido se rechaza.
- **SC-003**: El 100 % de los cambios aceptados y de los pedidos rechazados aparece en el
  historial con agente, rol, momento y (si se indicó) ceremonia.
- **SC-004**: Cada mensaje de error identifica la causa concreta (regla, rol, campo, condición o
  criterio del DoR que falta) sin necesidad de consultar otra fuente.
- **SC-005**: El usuario puede dejar el tablero listo para una corrida nueva (copia + reinicio +
  carga de la Feature) en menos de 1 minuto.
- **SC-006**: Ninguna herramienta disponible para los agentes permite elegir el rol con el que se
  hace el pedido.
- **SC-007**: Ninguna herramienta disponible para los agentes menciona ni expone detalles del
  almacenamiento.

## Assumptions

- La prioridad de la Feature se indica al cargarla; si no se indica, es 3-Medium.
- La Feature recibe un identificador legible (p. ej. `F-1`).
- El reinicio no guarda una copia automáticamente; el usuario corre antes el comando de copia si
  la necesita.
- La ceremonia de un cambio es un dato opcional del pedido, que lo completa el sistema que
  orquesta la ceremonia (spec posterior).
- "Asignada a" admite un solo agente.
- Los registros de riesgos, dependencias y action items no se editan, solo se crean y se cierran.
- Las stories en Dropped o Done no admiten cambios de campos por parte de los agentes.
- Al recuperar una story Dropped, sus campos y su resultado del DoR se conservan tal como
  estaban; el usuario elige el estado destino sabiendo eso.
- El servidor del tablero corre en la PC del usuario y atiende a los seis agentes a la vez.
- Fuera de alcance: Jira, los agentes, A2A, las ceremonias, el cálculo de la capacity, las
  sub-tasks, la interfaz gráfica.
