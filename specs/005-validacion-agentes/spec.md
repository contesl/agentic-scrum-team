# Feature Specification: Validación y endurecimiento de los agentes

**Feature Branch**: `005-validacion-agentes`

**Created**: 2026-12-06

**Status**: Draft

**Input**: User description: contenido de `docs/entradas-specs/005-validacion.md` ("Validación y
endurecimiento de los agentes: medir cómo trabaja el equipo, corregir lo que falla en el proceso y
comprobar con una segunda corrida que mejoró").

## Contexto

Scrum Agéntico ya prepara un sprint completo de punta a punta (specs 001 a 004). Dos corridas
reales con el modelo gratuito `gemini-3.5-flash-lite` mostraron que **el proceso funciona pero el
contenido que produce es superficial**:

- Corrida de prueba (6 de diciembre, Feature simple): 8 de 8 eslabones, 2 stories a Ready.
- Corrida 1 del experimento (6 de diciembre, entrada del experimento,
  `actas/2026-12-06_11-51-51_cadena`): 8 de 8 eslabones en 13 minutos, 3 stories a Ready, 16 de 24
  puntos. Las 3 decisiones de la entrada coinciden con las del usuario, pero **no llegaron a los
  criterios de aceptación** (ninguna edición de criterios en el Refinement), las stories son las
  tres historias de la entrada sin dividir, y el contexto del modelo se llenó (3 respuestas cortadas
  y los fundamentos recortados).

Las debilidades observadas están en `docs/debilidades-agentes.md` (D1 a D19). **Esta spec las trata
en cuatro pasos:**

1. poder **medirlas** de forma repetible;
2. **clasificar** cada una según dónde se corrige;
3. **corregir** lo que es del diseño (instrucciones de los roles, agendas, manejo del contexto y
   motor);
4. **volver a correr** con la misma entrada y el mismo modelo, y comparar antes y después. Lo que
   siga igual después de corregir es el límite del modelo, y se anota como tal.

**Regla central: se endurece el *cómo* trabajan los agentes, no el *qué* deciden.** Las
instrucciones y las agendas dicen cómo se trabaja (leer la Feature, registrar lo decidido, verificar
antes de aprobar, proponer casos límite); nunca contienen pistas del dominio de la Feature del
experimento (principio IV, sala limpia). Quien las escribe conoce la spec del experimento, así que
hace falta una comprobación automática de que no se cuelen.

Esta spec cumple el principio VI(b) de la constitución (validación de los agentes: casos con
resultado esperado, consistencia con N corridas, regresión contra una línea base, bucle de
corrección). Como parte de los arreglos son de código (manejo del contexto, una regla del motor),
aplica la versión 1.2.0 de la constitución (enmienda del 6 de diciembre de 2026): ante una falla se
corrige primero la especificación del agente (instrucciones, conocimiento, configuración) y las
agendas; el código del sistema solo se corrige cuando la causa está demostrada en el sistema, con su
test con el proveedor falso, sin conocimiento del dominio, y registrando la debilidad que ataca y la
métrica que la comprueba. Esta spec no modifica la constitución.

## Clarifications

### Session 2026-12-06

- Q: ¿El comando de medición vive en `equipo` o es un script aparte? → A: es `equipo medir`, junto
  a los demás comandos de `equipo`.
- Q: ¿La meta de cada métrica es un valor fijo o una mejora respecto de la corrida 1? → A: meta
  mixta: valor fijo donde el objetivo es claro (cero respuestas cortadas por contexto; al menos una
  edición de story por cada story refinada) y mejora relativa respecto de la corrida 1 en las demás
  métricas.
- Q: ¿Cuántas repeticiones por versión como mínimo? → A: dos corridas por versión si la cuota lo
  permite; si no alcanza, una, y se anota como limitación en el informe.
- Q: ¿Esta spec incluye casos de prueba contra el modelo real, o solo medición y corridas completas?
  → A: solo medición y corridas completas. La marca de pytest para tests con modelo real se registra
  (y no corre por defecto), pero esta spec no agrega casos con modelo real.

Usuarios:

- El **usuario humano**, que corre la medición, lee el informe y decide si una corrección vale.
- El **equipo de agentes**, que recibe las instrucciones y las agendas corregidas.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Medir una corrida (Priority: P1)

Como usuario, quiero un comando que lea las actas de una cadena y calcule métricas objetivas, para
saber en números cómo trabajó el equipo sin leer cientos de turnos.

**Why this priority**: sin una medición repetible no se puede decir si una corrección ayudó. Es la
base de todo lo demás y no depende de ningún modelo.

**Independent Test**: correr el comando sobre las actas de ejemplo guardadas como datos de prueba
(las de las corridas del 6 de diciembre, sin secretos) y comprobar que produce los valores
esperados de cada métrica, dos veces seguidas con el mismo resultado y sin usar ningún modelo.

**Acceptance Scenarios**:

1. **Given** la carpeta de una cadena terminada, **When** el usuario corre el comando de medición
   con su identificador, **Then** se escriben `metricas.md` y `metricas.json` en esa carpeta, con
   cada métrica con su nombre, definición, valor y, si hay una referencia, el valor de referencia.
2. **Given** la misma carpeta, **When** se corre el comando dos veces, **Then** los dos resultados
   son idénticos y no se hizo ningún pedido a un modelo.
3. **Given** dos cadenas, **When** el usuario corre la medición de la nueva contra la base, **Then**
   ve la diferencia métrica por métrica.
4. **Given** una cadena cortada o en curso, **When** se la mide, **Then** el comando lo informa y
   mide lo que haya, sin fallar.
5. **Given** un identificador que no existe o una carpeta sin actas válidas, **When** se corre el
   comando, **Then** muestra un mensaje claro y no escribe nada.

---

### User Story 2 - Clasificar las debilidades y fijar una meta por cada una (Priority: P1)

Como usuario, quiero que cada debilidad tenga clasificación, corrección prevista, métrica y meta,
para que cada arreglo se pueda comprobar y no sea una opinión.

**Why this priority**: evita corregir a ciegas y deja claro qué es del diseño y qué es del modelo.

**Independent Test**: revisar `docs/debilidades-agentes.md` y comprobar que las 19 debilidades
tienen los cinco campos completos y que cada una apunta a una métrica o a una revisión explícita.

**Acceptance Scenarios**:

1. **Given** el registro de debilidades, **When** se termina esta historia, **Then** cada una de D1
   a D19 tiene: dónde se corrige (instrucciones del rol, agenda, motor o manejo del contexto, o
   límite del modelo), qué se cambia, métrica, valor antes y meta.
2. **Given** una debilidad cuyo arreglo no mejora la métrica en la corrida de comprobación, **When**
   se cierra la spec, **Then** queda marcada "límite del modelo" y no se vuelve a tocar en esta
   spec.

---

### User Story 3 - Corregir instrucciones y agendas (Priority: P1)

Como equipo, queremos que cada rol sepa cómo trabajar mejor, para que las ceremonias produzcan
stories más completas.

**Why this priority**: es la corrección principal: la mayoría de las debilidades se atacan con
reglas de proceso en lo que lee el modelo.

**Independent Test**: un test automático revisa instrucciones, conocimiento y agendas contra la
lista de términos prohibidos y falla si aparece alguno; además cada cambio nombra la debilidad que
ataca.

**Acceptance Scenarios**:

1. **Given** las instrucciones, el conocimiento de cada rol y las agendas corregidas, **When** corre
   la comprobación automática de sala limpia, **Then** pasa; si se agrega un término prohibido a
   cualquiera de esos archivos, falla y nombra el archivo y el término.
2. **Given** un cambio de instrucciones o de agenda, **When** se revisa el registro de cambios,
   **Then** indica qué debilidad ataca.
3. **Given** los roles corregidos, **When** se leen sus instrucciones, **Then** dicen cómo trabajar
   (leer la Feature y la story antes de escribir o consultar, registrar en el tablero lo decidido,
   verificar antes de registrar, proponer casos límite, registrar lo que no se sabe como pregunta o
   riesgo) y no dicen qué decidir.
4. **Given** una ceremonia de Story Writing o de Refinement dentro de la cadena, **When** termina,
   **Then** el TA actualizó el documento de fundamentos con lo que se decidió (un paso "Actualizar
   fundamentos" al final, que el timebox no corta), y los eslabones siguientes reciben esa versión
   (D8).

---

### User Story 4 - Corregir el motor y el manejo del contexto (Priority: P1)

Como equipo, queremos que el modelo reciba lo necesario y no más, para que el contexto no se llene.

**Why this priority**: con contexto lleno las respuestas se cortan y las instrucciones no alcanzan:
es una causa del sistema, no del modelo.

**Independent Test**: con el proveedor falso, correr un Refinement con varias stories y comprobar
que el texto de cada turno trae solo los datos del paso y un resumen de lo cerrado, que no hay
documentos recortados sin aviso, y que la suite completa sigue en verde.

**Acceptance Scenarios**:

1. **Given** un Refinement con varias stories, **When** se arma el turno de una story, **Then**
   incluye los datos de esa story y un resumen de las ya cerradas, no todo el historial.
2. **Given** los fundamentos más largos que el límite de contexto, **When** se arma el turno,
   **Then** entran completos o resumidos de forma explícita, nunca recortados sin aviso.
3. **Given** una primera ronda de estimación con cualquier diferencia entre los valores, **When**
   termina la primera ronda, **Then** el más bajo y el más alto explican y hay una segunda ronda
   antes de registrar.
4. **Given** el tope de stories nuevas, **When** se corre más de una ceremonia de escritura en una
   cadena, **Then** el comportamiento coincide con lo que dice la configuración y está probado.

---

### User Story 5 - Segunda corrida y comparación antes/después (Priority: P1)

Como usuario, quiero volver a correr el experimento con la misma entrada y el mismo modelo, para
saber qué mejoró.

**Why this priority**: es la prueba de que las correcciones sirvieron; sin ella la spec no cierra.

**Independent Test**: con las actas de la corrida 1 y las de la nueva corrida, el informe muestra
la tabla de métricas lado a lado y cada debilidad queda en un estado.

**Acceptance Scenarios**:

1. **Given** la misma entrada, los mismos requerimientos técnicos, el mismo proveedor, modelo y
   parámetros, **When** se corre la cadena con las correcciones, **Then** es comparable con la
   corrida 1: cambia solo lo que corrigió esta spec.
2. **Given** varias corridas de cada versión, **When** se arma el informe, **Then** muestra cuánto
   varía el resultado de una corrida a otra, no un único número.
3. **Given** las métricas antes y después, **When** se cierra cada debilidad, **Then** queda en uno
   de estos estados: corregida (la métrica llegó a la meta), mejorada, sin cambio por límite del
   modelo, o empeoró (se revisa).

---

### Edge Cases

- Una cadena cortada o con un eslabón interrumpido: la medición informa qué eslabones faltan y mide
  el resto.
- Una cadena de una sola vuelta o sin Refinement terminado: las métricas que dependen de él se
  informan como "no aplica" y no como cero.
- Una story sin criterios de aceptación o sin registros: la métrica la cuenta sin fallar.
- Actas de versiones anteriores (sin campos de la spec 004): se leen con valores por defecto.
- Dos corridas de la comparación con distinta cantidad de stories: la diferencia se muestra por
  métrica normalizada y en valores absolutos.
- Un término prohibido dentro de un comentario o de un texto de ejemplo de un archivo que leen los
  agentes: la comprobación también lo detecta.
- El plan gratuito se agota en medio de una corrida de comprobación: se continúa al día siguiente
  (spec 004) y el informe lo indica.
- Una corrección que empeora una métrica: se revisa y se puede revertir sin tocar las demás.

## Requirements *(mandatory)*

### Functional Requirements

**Medición (Historia 1)**

- **FR-001**: MUST existir un comando que, dado el identificador de una cadena, lea las actas de
  `actas/<id_cadena>/` y escriba `metricas.md` y `metricas.json` en esa carpeta. No MUST usar ningún
  modelo: solo lee actas ya guardadas, y su resultado MUST ser repetible y gratuito.
- **FR-002**: Cada métrica MUST tener nombre, definición, valor y, si hay una referencia, el valor
  de referencia, y el informe MUST decir si es una aproximación.
- **FR-003**: MUST calcularse **M1, decisiones registradas en el tablero**: por Refinement, cantidad
  de ediciones del PO sobre cada story refinada. Referencia: corrida 1 = 0 de 3 stories; corrida del
  5 de diciembre = 1 de 1.
- **FR-004**: MUST calcularse **M2, criterios de aceptación con caso de error o límite**: stories
  con al menos un escenario que describe un rechazo, error o valor límite, sobre el total de
  stories. Se detecta con un conjunto de palabras de proceso, no de dominio, y se declara como
  aproximación.
- **FR-005**: MUST calcularse **M3, DoR con variedad**: motivos del DoR distintos entre sí sobre
  motivos totales, y cantidad de criterios marcados "no cumplido".
- **FR-006**: MUST calcularse **M4, registros duplicados**: pares de riesgos, dependencias o action
  items de la misma story con descripción casi igual, y registros de un mismo tema repetidos entre
  ceremonias.
- **FR-007**: MUST calcularse **M5, contexto recortado**: cantidad de respuestas cortadas y de
  ceremonias con contexto recortado por el límite. Objetivo: cero.
- **FR-008**: MUST calcularse **M6, segunda ronda del planning poker**: stories cuya primera ronda
  de estimación no fue unánime, y cuántas tuvieron segunda ronda. Referencia: corrida 1 = 3 stories
  no unánimes, 0 con segunda ronda (el motor actual solo abre la segunda ronda si la distancia en la
  escala supera 2 posiciones).
- **FR-009**: MUST calcularse **M7, fundamentos sin cerrar**: preguntas abiertas del documento de
  fundamentos al final de la cadena, y si el cierre del SM dice "ninguna" mientras el documento
  tiene preguntas.
- **FR-010**: El comando MUST poder comparar dos corridas y mostrar la diferencia métrica por
  métrica.
- **FR-011**: Las métricas MUST probarse con actas de ejemplo guardadas como datos de prueba (las de
  las corridas del 6 de diciembre, sin secretos).
- **FR-012**: El comando de medición MUST ser `equipo medir <id_cadena>`, junto a los demás comandos
  de `equipo`, y la comparación MUST pedirse con `equipo medir <id_nueva> --contra <id_base>`.

**Clasificación y metas (Historia 2)**

- **FR-013**: `docs/debilidades-agentes.md` MUST tener, por cada debilidad, **dónde se corrige**
  (instrucciones del rol, agenda, motor o manejo del contexto, límite del modelo), **qué se
  cambia**, **métrica**, **valor antes** y **meta**.
- **FR-014**: La clasificación inicial MUST ser la de la entrada (D1 a D19 distribuidas entre
  instrucciones, agenda, motor y contexto, con su métrica o revisión), confirmable al planificar.
- **FR-015**: Cada métrica MUST tener una meta de uno de dos tipos, y cada debilidad MUST declarar
  cuál: **valor fijo** donde el objetivo es claro (M5: cero respuestas cortadas por contexto ni
  documentos recortados sin aviso; M1: al menos una edición de story por cada story refinada) y
  **mejora relativa** respecto de la corrida 1 en las demás métricas, salvo que el plan fije un
  valor fijo para alguna.
- **FR-016**: Lo que no mejore después de corregir MUST marcarse "límite del modelo" y no volver a
  tocarse en esta spec.

**Instrucciones y agendas (Historia 3)**

- **FR-017**: MUST actualizarse `roles/<rol>/instrucciones.md`, `conocimiento/` y el texto de cada
  paso de las agendas de `ceremonias/` según la clasificación, con solo reglas de proceso.
- **FR-018**: MUST existir un test automático que falle si un archivo de instrucciones,
  conocimiento o agenda contiene términos del dominio de la Feature del experimento. La lista de
  términos prohibidos MUST vivir en el test, fuera de lo que leen los agentes.
- **FR-019**: Cada cambio MUST registrarse con la debilidad que ataca y la métrica que la comprueba
  (en el mensaje del commit y en `docs/debilidades-agentes.md`).
- **FR-020**: Las instrucciones corregidas MUST decir cómo trabajar y MUST NOT decir qué decidir.

**Motor y contexto (Historia 4)**

- **FR-021**: El turno de cada ceremonia MUST incluir solo los datos del paso y un resumen de lo ya
  cerrado, no todo el historial.
- **FR-022**: Los fundamentos MUST entrar al turno completos o resumidos de forma explícita; nunca
  recortados sin aviso.
- **FR-023**: Ante cualquier diferencia entre las estimaciones de la primera ronda, el más bajo y el
  más alto MUST explicar y MUST haber una segunda ronda antes de registrar.
- **FR-024**: El tope de stories nuevas MUST quedar definido (qué cuenta como "por corrida") y
  probado, con la configuración y el comportamiento alineados.
- **FR-025**: Cada cambio de código MUST tener su test con el proveedor falso, y la suite completa
  MUST seguir en verde, incluidas las specs 001 a 004.

**Segunda corrida y comparación (Historia 5)**

- **FR-026**: La corrida de comprobación MUST usar la misma entrada, los mismos requerimientos
  técnicos, el mismo proveedor y modelo (`gemini-3.5-flash-lite`) y los mismos parámetros que la
  corrida 1; cambia solo lo que corrigió esta spec.
- **FR-027**: Se MUST correr dos veces cada versión (la anterior y la corregida) si la cuota del plan
  gratuito lo permite (500 pedidos por día; una cadena de 3 stories usa entre 250 y 450). Si no
  alcanza, MUST correrse una vez y el informe MUST anotarlo como limitación.
- **FR-028**: MUST producirse un informe con la tabla de métricas de la corrida 1 contra la corrida
  2 (y las repeticiones). La comparación cualitativa contra la spec y la constitución del oráculo la
  hace Claude fuera de este repositorio.
- **FR-029**: Cada debilidad MUST terminar en un estado: corregida, mejorada, sin cambio por límite
  del modelo, o empeoró.

**Reglas generales**

- **FR-030**: Todo MUST estar en español, con nombres de código en español sin acentos ni eñe.
- **FR-031**: Las métricas, sus actas de ejemplo y las instrucciones MUST NOT contener secretos ni
  datos reales.
- **FR-033**: MUST registrarse una marca propia de pytest para los tests que usen un modelo real, y
  esos tests MUST NOT correr por defecto. Esta spec no agrega casos de prueba con modelo real: la
  validación se hace con la medición (FR-001 a FR-012) y las corridas completas de la cadena
  (FR-026 a FR-029).
- **FR-034**: Todas las métricas MUST ser determinísticas: ningún modelo juzga la calidad de otro.

### Key Entities *(include if feature involves data)*

- **Métrica**: nombre, definición, valor, valor de referencia opcional, si es aproximación y, en una
  comparación, la diferencia.
- **Informe de medición**: las métricas de una cadena (`metricas.md` y `metricas.json`), con la
  cadena y la versión del cálculo.
- **Comparación**: dos informes (nueva y base) con la diferencia por métrica.
- **Debilidad**: identificador (D1 a D19), qué se vio, dónde se corrige, qué se cambia, métrica,
  valor antes, meta y estado final.
- **Lista de términos prohibidos**: términos del dominio de la Feature del experimento, que vive en
  el test y no en lo que leen los agentes.
- **Resumen de lo cerrado**: texto corto con las decisiones ya tomadas de una ceremonia, que reemplaza
  al historial en el turno.
- **Informe de comprobación**: tabla antes/después con las repeticiones y el estado de cada
  debilidad.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Una medición completa de una cadena termina en menos de 1 minuto y repetirla da
  exactamente el mismo resultado.
- **SC-002**: Los siete indicadores M1 a M7 se calculan para las corridas de ejemplo con los valores
  de referencia conocidos (por ejemplo, M1 de 0 de 3 en la corrida 1).
- **SC-003**: El 100 % de las debilidades D1 a D19 tiene clasificación, cambio previsto, métrica o
  revisión, valor antes y meta, antes de empezar a corregir.
- **SC-004**: Ningún archivo que leen los agentes contiene términos prohibidos: la comprobación
  automática pasa, y falla en el 100 % de los casos en que se agrega uno.
- **SC-005**: En la corrida de comprobación, no hay respuestas cortadas por contexto ni documentos
  recortados sin aviso (cantidad cero).
- **SC-006**: En la corrida de comprobación, cada story refinada tiene al menos una edición
  registrada en el tablero (meta fija de M1), y la proporción de stories con un caso de error o
  límite supera la de la corrida 1 (meta relativa de M2).
- **SC-007**: Cada debilidad queda en un estado final, y el informe muestra cuánto varía cada
  métrica entre repeticiones.
- **SC-008**: La suite completa de tests sigue en verde y no corre ningún pedido a un modelo real
  salvo con la marca explícita.

## Assumptions

- Las specs 001 a 004 están terminadas y la cadena corre completa; las actas de las corridas del 6
  de diciembre existen y se pueden anonimizar para usarlas como datos de prueba.
- Las actas ya tienen los datos que las métricas necesitan (turnos, cambios del tablero, DoR,
  registros, cortes de contexto); si falta alguno, el plan decide si se agrega al acta o se infiere.
- La constitución 1.2.0 ya permite corregir código del sistema cuando la causa está demostrada;
  esta spec lo usa solo para el manejo del contexto y una regla del motor, y mantiene el resto como
  corrección de especificación.
- El proveedor y el modelo de las corridas de comprobación son los de la corrida 1; probar otro
  modelo queda fuera de alcance.
- Las corridas con modelo real las hace el usuario, no el agente de código; el plan gratuito no se
  supera y no se activa facturación (antes FR-032: es una regla de proceso, no algo que el sistema
  pueda comprobar con un test).
- Las palabras de proceso que detectan casos de error o límite (M2) son una aproximación y no
  contienen términos del dominio.
- Fuera de alcance: cambiar de modelo o proveedor, un modelo que juzgue a otro, Jira, interfaz en
  vivo, otras ceremonias (Daily, Review, Retro) y cualquier cambio que agregue conocimiento del
  dominio de la Feature a los agentes.
