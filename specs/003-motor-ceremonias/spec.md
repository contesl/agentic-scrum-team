# Feature Specification: Motor de ceremonias y Backlog Refinement

**Feature Branch**: `003-motor-ceremonias`

**Created**: 2026-12-05

**Status**: Draft

**Input**: User description: contenido de `docs/entradas-specs/003-ceremonia.md` ("Motor de
ceremonias: el Scrum Master facilita una ceremonia siguiendo una agenda fija, los agentes
participan por turnos y queda un acta. Primera ceremonia: Backlog Refinement").

## Contexto

Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect,
Quality Engineer, Dev Ana y Dev Bruno). La spec 001 construyó el **tablero**, que hace cumplir las
reglas del proceso y guarda un historial filtrable por ceremonia. La spec 002 construyó el
**programa de agente**: cada agente es un proceso propio que atiende mensajes, piensa con un modelo
y usa el tablero y las consultas a otros agentes como herramientas; el identificador de ceremonia
viaja con cada mensaje y queda en el historial del tablero.

Hoy los agentes responden mensajes sueltos. Esta spec agrega **ceremonias**: el Scrum Master
convoca al equipo, sigue una agenda, da la palabra por turnos, corta cuando se termina el tiempo y
deja constancia de lo que pasó. Es el paso que convierte a seis agentes en un equipo que trabaja
solo.

La agenda como dato fijo en `ceremonias/<ceremonia>.yaml`, el timebox expresado en turnos, el acta
en `actas/<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` y la libertad de cada agente dentro de un paso son
restricciones de la constitución (principios III, IV y V), no decisiones de esta spec.

La primera ceremonia es el **Backlog Refinement**, porque es donde el equipo colabora de
verdad: aclarar criterios, estimar, registrar el DoR y mover stories a Ready. Las
demás ceremonias de la cadena (Fundamentos técnicos, Story Writing, Prioritization y Sprint
Planning) y la cadena completa son la spec 004.

**Usuarios**:

- El **usuario humano**, que dispara la ceremonia, mira la terminal y lee el acta.
- Los **agentes**, que participan.

**Términos**:

- **Ceremonia**: una reunión del equipo con una agenda fija (p. ej. `refinement`).
- **Corrida**: una ejecución concreta de una ceremonia, con su identificador
  `AAAA-MM-DD_HH-MM-SS_<ceremonia>`.
- **Paso**: una parte de la agenda, con responsable, participantes, lo que se espera, tipo y
  límite de turnos.
- **Turno**: una intervención de un agente dentro de un paso (hablar, pasar, no responder o fallar).
- **Vuelta**: en una discusión, un turno de cada participante, en el orden de la agenda.
- **Pasar**: responder que no se agrega nada en ese turno.
- **Story candidata**: story que entra a la ceremonia según su criterio de entrada.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Disparar una ceremonia (Priority: P1)

Como usuario, quiero arrancar una ceremonia con un solo comando, para que el equipo trabaje solo.

**Why this priority**: es el punto de entrada de todo lo demás; sin disparador no hay ceremonia.

**Independent Test**: con el equipo levantado y el proveedor de modelo falso, disparar `refinement`
y verificar que se muestra el avance, que termina indicando la carpeta del acta y que todos los
cambios del tablero quedan asociados al identificador de la corrida. Repetir con una ceremonia
inexistente y con el equipo apagado.

**Acceptance Scenarios**:

1. **Given** el equipo levantado, **When** el usuario ejecuta el comando con `refinement`, **Then**
   el SM facilita la ceremonia, la terminal muestra el avance (paso actual, quién habla) y al
   terminar muestra la carpeta del acta.
2. **Given** una corrida en curso, **When** el SM o cualquier agente usa el tablero o consulta a
   otro, **Then** todos esos pedidos llevan el identificador de la corrida y el historial del
   tablero filtrado por ese identificador los muestra.
3. **Given** un nombre de ceremonia sin agenda en `ceremonias/`, **When** el usuario ejecuta el
   comando, **Then** se informa que la ceremonia no existe, se listan las disponibles y no se hace
   nada más (ni mensajes, ni cambios en el tablero, ni acta).
4. **Given** el SM o algún participante de la ceremonia no levantado, **When** el usuario ejecuta
   el comando, **Then** se informa qué agentes faltan y no se hace nada más.
5. **Given** un pedido de facilitar una ceremonia dirigido a un agente que no es el SM, **When**
   llega, **Then** el agente lo rechaza con un mensaje claro y no se inicia la ceremonia.
6. **Given** una corrida en curso, **When** se intenta iniciar otra ceremonia, **Then** se rechaza
   con un mensaje claro (una ceremonia a la vez).

---

### User Story 2 - La agenda como dato fijo (Priority: P1)

Como usuario, quiero que la agenda de cada ceremonia esté en un archivo, para ajustarla sin tocar
código.

**Why this priority**: es el principio III de la constitución; el motor solo sabe ejecutar la
agenda que el archivo describe.

**Independent Test**: cargar `ceremonias/refinement.yaml` y verificar que es válida; después
romperla de a un problema por vez y verificar que la ceremonia no arranca y dice qué corregir.
Agregar una agenda de prueba con los cinco tipos de paso y verificar que se ejecuta sin cambiar
código.

La agenda de una ceremonia describe: objetivo, participantes (según la RACI), criterios de entrada
y de salida, pasos en orden y timebox. Cada paso tiene nombre, responsable, participantes, qué se
espera (texto para los agentes), tipo y límite de turnos.

| Tipo de paso | Cómo se ejecuta |
|--------------|-----------------|
| Exposición | El responsable habla una vez. |
| Discusión | Los participantes hablan por turnos, en el orden de la agenda, hasta que en una vuelta completa todos pasan o hasta el límite de turnos. |
| Ronda independiente | Todos responden sin ver las respuestas de los demás; después se muestran todas juntas. |
| Por story | Repite un grupo de pasos para cada story candidata, con su propio límite de turnos por story. |
| Cierre | El SM resume decisiones y pendientes. |

**Acceptance Scenarios**:

1. **Given** una agenda válida, **When** se dispara la ceremonia, **Then** el motor ejecuta los
   pasos en el orden del archivo, cada uno según su tipo.
2. **Given** una agenda con un tipo de paso desconocido, un responsable o participante que no
   existe en el equipo, un límite no positivo, un paso sin nombre o sin lo que se espera, o un
   paso "por story" sin pasos internos, **When** se dispara la ceremonia, **Then** no arranca y el
   mensaje indica el archivo, el paso y qué corregir.
3. **Given** un cambio en el texto de lo que se espera de un paso, **When** se dispara la
   ceremonia de nuevo, **Then** los agentes reciben el texto nuevo sin cambios en el código.
4. **Given** una agenda nueva que solo usa los cinco tipos de paso, **When** se dispara, **Then**
   el motor la ejecuta sin cambios en el código.

---

### User Story 3 - El SM facilita y los agentes participan por turnos (Priority: P1)

Como equipo, queremos que el SM dé la palabra y que cada agente vea lo que se dijo antes, para que
haya una conversación de verdad.

**Why this priority**: es el núcleo de la ceremonia; sin turnos con contexto no hay colaboración.

**Independent Test**: con el proveedor falso, correr una discusión de tres participantes donde uno
habla, otro pasa, otro falla, y verificar el orden de los turnos, el contexto que recibe cada uno,
el corte por vuelta sin aportes y el registro de cada caso en el acta.

**Acceptance Scenarios**:

1. **Given** un turno, **When** el SM le da la palabra a un agente, **Then** le manda, con el
   identificador de la corrida, el paso actual, lo que se espera, la story en curso (si la hay) y
   lo que se dijo hasta ahora en ese paso.
2. **Given** un agente con la palabra, **When** responde, **Then** puede usar sus herramientas del
   tablero y consultar a otros agentes como en la spec 002, y su respuesta se suma a lo dicho en
   el paso.
3. **Given** un agente con la palabra, **When** decide no agregar nada, **Then** su turno queda
   registrado como "pasó".
4. **Given** una discusión, **When** en una vuelta completa todos los participantes pasan, **Then**
   el paso termina.
5. **Given** un agente que intenta en el tablero algo que su rol no puede hacer, **When** el
   tablero lo rechaza, **Then** el agente recibe el error, la ceremonia sigue y el rechazo queda en
   el acta.
6. **Given** un agente que no responde dentro del tiempo de espera o falla, **When** es su turno,
   **Then** el SM lo anota, sigue con el siguiente participante y el acta registra el turno como
   "sin respuesta" o "falla".
7. **Given** la misma agenda y las mismas respuestas predefinidas, **When** se corre dos veces,
   **Then** el orden de los pasos y de los turnos es idéntico (el SM no saltea pasos, no cambia su
   orden ni elige quién habla).

---

### User Story 4 - Timebox y criterios de entrada y salida (Priority: P1)

Como equipo, queremos que la ceremonia tenga límites, para que no se extienda sin fin ni gaste la
cuota del modelo.

**Why this priority**: principios III y VIII; sin límites una corrida puede agotar la cuota
gratuita del proveedor.

**Independent Test**: con el proveedor falso y agentes que nunca pasan, verificar que cada límite
corta donde corresponde y deja lo pendiente; con un tablero sin candidatas, verificar que no hay
discusión y sí acta.

**Acceptance Scenarios**:

1. **Given** límites configurados (turnos por paso, turnos por story, stories por ceremonia,
   turnos por ceremonia), **When** se alcanza uno, **Then** el SM cierra el paso, la story o la
   ceremonia, según el caso, y registra lo pendiente en el acta.
2. **Given** más candidatas que el máximo de stories por ceremonia, **When** se arma el conjunto,
   **Then** se discuten solo las primeras hasta el máximo, en el orden de prioridad del tablero, y
   el acta lista las que no se trataron.
3. **Given** que se alcanza el límite de turnos por ceremonia, **When** quedan pasos o stories
   pendientes, **Then** la ceremonia salta directamente al cierre, que se ejecuta siempre, y el
   acta la marca como "terminada por timebox".
4. **Given** un tablero sin stories en Prioritized ni Refining, **When** se dispara el
   Refinement, **Then** el SM no inicia la discusión y deja un acta que lo explica, marcada como
   "sin candidatas".
5. **Given** el fin de la ceremonia, **When** se arma el resultado, **Then** cada story discutida
   figura en Ready o en Refining con los criterios del DoR que faltan, tomados
   del tablero y no de lo que dijeron los agentes.

---

### User Story 5 - El acta (Priority: P1)

Como usuario, quiero un acta de cada ceremonia, para entender qué pasó sin leer los logs.

**Why this priority**: principio V; además el acta es la entrada de la validación (spec 005) y de
la comparación del experimento.

**Independent Test**: correr una ceremonia completa con el proveedor falso y verificar cada
sección del acta en sus dos formatos; interrumpir otra a mitad y verificar que el acta existe y
está marcada como interrumpida.

**Acceptance Scenarios**:

1. **Given** una ceremonia terminada, **When** el usuario abre `actas/<id>/`, **Then** encuentra:
   - la conversación completa, paso por paso y turno por turno, con quién dijo qué, incluidas las
     veces que alguien pasó, no respondió, falló o fue rechazado por el tablero;
   - las decisiones y lo pendiente, resumidos por el SM al cierre;
   - el resultado del DoR por story y el estado final de cada story, tomados del tablero;
   - los cambios hechos en el tablero durante la corrida (historial filtrado por su
     identificador), aceptados y rechazados;
   - los datos de la corrida: ceremonia, inicio y fin, proveedor y modelo, límites usados y cómo
     terminó (completa, por timebox, sin candidatas o interrumpida).
2. **Given** un acta, **When** se lee en un editor de texto, **Then** es Markdown legible en
   español, en UTF-8.
3. **Given** un acta, **When** se procesa con un programa, **Then** hay también una versión
   estructurada con la misma información.
4. **Given** una ceremonia en la que se usaron API keys, **When** se escribe el acta, **Then** no
   contiene secretos.
5. **Given** una ceremonia detenida por el usuario (con el comando para detenerla o con Ctrl+C en
   la terminal del equipo) o cortada por una falla, **When** se corta, **Then** igual queda un acta
   con lo hecho hasta ese momento, marcada como "interrumpida" y con el motivo. Ctrl+C en la
   terminal donde se disparó la ceremonia solo deja de mostrar el avance: la ceremonia sigue.

---

### User Story 6 - La agenda del Backlog Refinement (Priority: P1)

Como equipo, queremos una agenda de Refinement fiel al proceso, para que los agentes trabajen como
un equipo real.

**Why this priority**: es la primera ceremonia real; demuestra que el motor sirve.

**Independent Test**: revisar `ceremonias/refinement.yaml` contra material de referencia de Scrum,
la RACI y el DoR; correrla con el proveedor falso sobre un tablero con dos candidatas (una que
llega a cumplir el DoR y otra que no) y verificar el estado final de cada una.

La agenda sale de material de referencia de Scrum, la RACI y el DoR:

1. **Presentación** (exposición, PO): presenta las stories candidatas; las que están en Prioritized
   pasan a Refining.
2. **Ajuste de candidatas** (discusión breve): el equipo ajusta el conjunto.
3. **Por cada story** (por story):
   1. **Aclaración** (discusión): el PO aclara la story y los criterios de aceptación; el equipo
      pregunta.
   2. **Estimación** (ronda independiente, Dev Team): story points en la escala Fibonacci
      (planning poker). Si hay divergencia, se discute una vuelta y se vuelve a estimar una sola
      vez.
   3. **Dependencias, riesgos y action items** (discusión): se registran en el tablero.
   4. **DoR** (discusión): cada dueño registra sus criterios (el QE el 5 y el 8, el TA el 7, el SM
      el 10; los demás, el SM o el Dev Team).
   5. **Ready** (exposición, SM): si cumple el DoR y tiene story points, el SM la pasa a Ready
      (el tablero también lo permite al Dev Team); si no, queda Refining.
4. **Cierre** (SM): decisiones, stories que quedaron en Ready y lo que falta para las demás.

Participantes según la RACI: PO, SM, TA, QE, Dev Ana y Dev Bruno.

**Acceptance Scenarios**:

1. **Given** `ceremonias/refinement.yaml`, **When** se valida, **Then** es válida y contiene los
   pasos anteriores, en ese orden, con esos tipos y participantes.
2. **Given** una ronda de estimación con valores que difieren en más de dos posiciones de la
   escala (p. ej. 2 y 8), **When** termina la ronda, **Then** hay una vuelta de discusión y una
   sola re-estimación; si siguen divergentes, el SM anota la diferencia y se registra el valor
   mayor.
3. **Given** una story que al final cumple el DoR y tiene story points, **When** termina su bloque,
   **Then** queda en Ready en el tablero.
4. **Given** una story que no cumple el DoR, **When** termina su bloque, **Then** queda en Refining
    y el acta lista los criterios que fallan.
5. **Given** los textos de la agenda, **When** se revisan, **Then** describen solo el proceso, sin
   nada del dominio de la Feature.

---

### User Story 7 - Conocimiento de proceso para los roles (Priority: P2)

Como equipo, queremos que cada agente conozca el proceso que le toca, para que participe bien.

**Why this priority**: mejora la calidad de la participación, pero la ceremonia funciona sin esto
(lo esencial llega en cada turno con lo que se espera del paso).

**Independent Test**: verificar que cada rol tiene en `roles/<rol>/conocimiento/` los documentos
de proceso que le corresponden, que no contienen términos del dominio y que su tamaño está dentro
del límite.

**Acceptance Scenarios**:

1. **Given** la carpeta de conocimiento de cada rol, **When** se revisa, **Then** incluye el DoR
   con sus 10 criterios y sus dueños, el formato de user story y lo que se espera de ese rol en el
   Refinement.
2. **Given** esos documentos, **When** se revisan, **Then** describen solo el proceso, sin pistas
   del dominio (sala limpia).
3. **Given** el conocimiento total de un rol, **When** se mide, **Then** no supera el límite de
   tamaño definido para que entre en cada pedido al modelo.

---

### Edge Cases

- Un agente responde con texto vacío: se trata como "pasó".
- Un agente cae a mitad de la ceremonia: sus turnos siguientes quedan como "sin respuesta" y la
  ceremonia sigue; si el que cae es el SM, la ceremonia termina como interrumpida y el acta lo dice.
  Si el SM se cerró de golpe sin llegar a marcarla, la marca al volver a levantarse.
- El proveedor de modelo alcanza el límite de uso: el agente espera y reintenta según la spec 002;
  si igual no responde a tiempo, el turno queda como "sin respuesta".
- Una ronda independiente donde nadie estima o solo uno estima: no hay divergencia que discutir; se
  registra lo que haya y la story sigue sin story points si nadie estimó.
- Una estimación fuera de la escala Fibonacci: se registra como inválida en el acta y no cuenta.
- Una story cambia de estado por fuera de la ceremonia mientras se discute: el resultado final se
  toma igual del tablero.
- El conjunto de candidatas queda vacío tras el ajuste: se pasa directo al cierre.
- La carpeta del acta ya existe (dos disparos en el mismo segundo): el segundo se rechaza por
  ceremonia en curso.
- El cierre falla (el modelo del SM no responde): el acta se completa igual con los datos del
  tablero y marca el resumen como no disponible.

## Requirements *(mandatory)*

### Functional Requirements

**Disparo**

- **FR-001**: Un comando MUST pedirle al SM que facilite una ceremonia por su nombre, mostrar el
  avance en la terminal y, al terminar, la carpeta del acta.
- **FR-002**: El SM MUST generar el identificador de la corrida (`AAAA-MM-DD_HH-MM-SS_<ceremonia>`)
  y usarlo en todos los mensajes y pedidos al tablero de la corrida.
- **FR-003**: Si la ceremonia no tiene agenda o falta algún participante o el SM, el comando MUST
  informarlo y no hacer nada más.
- **FR-004**: Solo el SM MUST poder facilitar ceremonias; los demás agentes MUST rechazar el pedido.
- **FR-005**: MUST haber una sola ceremonia en curso a la vez.

**Agenda**

- **FR-006**: Cada ceremonia MUST tener su agenda en `ceremonias/<ceremonia>.yaml` con objetivo,
  participantes, criterios de entrada y salida, pasos en orden y timebox.
- **FR-007**: Cada paso MUST tener nombre, responsable, participantes, lo que se espera, tipo y
  límite de turnos.
- **FR-008**: El motor MUST soportar los tipos exposición, discusión, ronda independiente, por story
  y cierre, y MUST NOT depender de qué ceremonia se ejecuta.
- **FR-009**: Antes de arrancar, el motor MUST validar la agenda; si es inválida, MUST NOT arrancar
  y MUST indicar archivo, paso y qué corregir.

**Turnos**

- **FR-010**: En cada turno, el SM MUST mandarle al agente el paso, lo que se espera, la story en
  curso (si la hay) y lo dicho hasta ahora en ese paso, con el identificador de la corrida.
- **FR-011**: Un agente MUST poder responder, usar sus herramientas y consultas (spec 002) o pasar.
- **FR-012**: El SM MUST seguir los pasos en el orden de la agenda, sin saltear ni reordenar, y
  dentro de cada paso MUST dar los turnos en el orden fijo de la agenda.
- **FR-013**: Una discusión MUST terminar cuando todos pasan en una vuelta completa o al alcanzar
  su límite de turnos.
- **FR-014**: En una ronda independiente, ningún participante MUST ver las respuestas de los demás
  antes de responder; después se muestran todas.
- **FR-015**: Si un agente no responde dentro del tiempo de espera configurado o falla, el SM MUST
  registrarlo y seguir con el siguiente.
- **FR-016**: Los rechazos del tablero MUST llegar al agente y quedar en el acta, sin detener la
  ceremonia.

**Timebox y criterios**

- **FR-017**: MUST haber límites configurables de turnos por paso, turnos por story, stories por
  ceremonia y turnos por ceremonia, con valores por defecto.
- **FR-018**: Al alcanzar un límite, el SM MUST cerrar el paso, la story o la ceremonia y registrar
  lo pendiente; el cierre de la ceremonia MUST ejecutarse siempre, salvo interrupción.
- **FR-019**: Si no se cumple el criterio de entrada (para el Refinement: stories en Prioritized o Refining
  ), el SM MUST NOT iniciar la discusión y MUST dejar un acta que lo explique.
- **FR-020**: El resultado de salida (estado final y DoR de cada story) MUST tomarse del tablero.

**Acta**

- **FR-021**: Cada corrida MUST dejar `actas/<id>/` con la conversación completa, decisiones y
  pendientes, DoR y estado final por story, cambios en el tablero (aceptados y rechazados) y datos
  de la corrida (ceremonia, inicio y fin, proveedor y modelo, límites, cómo terminó).
- **FR-022**: El acta MUST guardarse en Markdown legible y en un formato estructurado procesable,
  ambos en UTF-8 y en español.
- **FR-023**: El acta MUST NOT contener secretos.
- **FR-024**: Si la ceremonia se detiene (comando para detenerla o Ctrl+C en la terminal del
  equipo) o falla, MUST quedar un acta con lo hecho hasta el momento, marcada como interrumpida y
  con el motivo. Un acta que quedó en curso porque el SM se cerró de golpe MUST marcarse como
  interrumpida la próxima vez que el SM arranca.
- **FR-025**: El resumen de decisiones y pendientes del cierre MUST hacerlo el modelo del SM; si no
  responde, el acta MUST indicarlo y el resultado se toma solo del tablero.

**Refinement**

- **FR-026**: MUST existir `ceremonias/refinement.yaml` con la agenda de la User Story 6 y los
  participantes PO, SM, TA, QE, Dev Ana y Dev Bruno.
- **FR-027**: En la estimación, si los valores difieren en más de dos posiciones de la escala
  Fibonacci, MUST haber una vuelta de discusión y una sola re-estimación; si persiste la
  divergencia, MUST registrarse el valor mayor y anotarse la diferencia.
- **FR-028**: Los textos de las agendas MUST describir solo el proceso, sin dominio de la Feature.

**Conocimiento**

- **FR-029**: `roles/<rol>/conocimiento/` MUST incluir el DoR con sus criterios y dueños, el formato
  de user story y lo que se espera de ese rol en el Refinement, sin dominio de la Feature.
- **FR-030**: El conocimiento de cada rol MUST respetar un límite de tamaño configurado.

### Key Entities

- **Agenda de ceremonia**: nombre, objetivo, participantes, criterios de entrada y salida, timebox
  y lista ordenada de pasos.
- **Paso**: nombre, tipo, responsable, participantes, lo que se espera, límite de turnos; si es "por
  story", sus pasos internos.
- **Corrida**: identificador, ceremonia, inicio, fin, proveedor y modelo, límites usados, cómo
  terminó y motivo.
- **Turno**: corrida, paso, story (si aplica), número, agente, resultado (habló, pasó, sin
  respuesta, falla) y texto.
- **Acta**: la corrida, sus turnos, el resumen de cierre, el resultado por story (estado final, DoR,
  story points, criterios faltantes) y los cambios del tablero de la corrida.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El usuario dispara un Refinement con un solo comando y, sin intervenir, obtiene una
  carpeta de acta en el 100% de las corridas, incluidas las interrumpidas.
- **SC-002**: Con el proveedor falso, dos corridas con la misma agenda y las mismas respuestas
  producen la misma secuencia de pasos y turnos.
- **SC-003**: Ninguna corrida supera el límite de turnos por ceremonia configurado (por defecto, 60).
- **SC-004**: El 100% de los cambios del tablero hechos durante una corrida aparecen en su acta, y
  el acta no incluye cambios de otras corridas.
- **SC-005**: El estado final y el DoR de cada story en el acta coinciden en el 100% de los casos
  con el tablero al terminar.
- **SC-006**: Una persona que no vio la terminal puede decir, leyendo solo el acta en menos de 5
  minutos, qué stories quedaron en Ready, cuáles no y qué les falta.
- **SC-007**: Agregar o modificar un paso de una agenda con los tipos existentes no requiere
  cambios de código.
- **SC-008**: Un Refinement de 1 story entra en la cuota diaria del plan gratuito del proveedor
  compatible configurado.

## Assumptions

- **Cierre**: lo resume el modelo del SM, porque es su rol; el estado de las stories sale siempre
  del tablero, no del resumen (pregunta abierta de la entrada, se adopta la propuesta).
- **Orden de turnos**: el de la agenda, fijo; el SM no elige quién habla (se adopta la propuesta).
- **Límites por defecto**: 3 stories por ceremonia y 60 turnos por ceremonia, pensados para la
  cuota gratuita de Gemini (se adopta la propuesta). Discusiones: 2 vueltas en la aclaración y en el
  ajuste de candidatas, y 1 vuelta en dependencias y en el DoR, donde cada uno registra lo suyo una
  vez. Los turnos por story se fijan en el plan de forma coherente con estos valores.
- **Estimación divergente**: más de dos posiciones de distancia en la escala; una vuelta de
  discusión y una re-estimación; si persiste, queda la mayor (se adopta la propuesta).
- **Orden de candidatas**: el de prioridad del tablero; ante empate, el de su identificador.
- **Prioritized → Refining**: lo hace el PO durante la presentación, como indica el proceso
  (`docs/user-stories-y-estados.md`).
- El comando de disparo extiende el cliente de línea de comandos de la spec 002; el lanzador y el
  identificador de ceremonia en los mensajes también son de la spec 002.
- El tiempo de espera por turno es configurable, con un valor por defecto que tolera los reintentos
  por límite de uso del proveedor.
- Fuera de alcance: las demás ceremonias y la cadena completa (spec 004), la validación de agentes
  y la comparación del experimento (spec 005), la participación del usuario como stakeholder (spec
  007) y las ceremonias en paralelo.
