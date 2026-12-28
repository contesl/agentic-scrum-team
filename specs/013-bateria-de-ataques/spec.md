# Feature Specification: Batería de ataques

**Feature Branch**: `013-bateria-de-ataques`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Spec 013, batería de ataques. Entrada en `docs/entradas-specs/013-bateria-de-ataques.md`. Pasar de 'estos controles existen' a 'estos controles aguantaron estos ataques': un comando ejecuta un catálogo de ataques contra el sistema real, sin modelo y sin cuota, y deja un informe con qué se frenó, con qué regla y qué se escapó."

## Revisión previa: qué rechazos quedan registrados hoy

Hecha el 28/12/2026 leyendo el código, antes de escribir esta spec. Todo rechazo que levanta una regla del servicio del tablero se registra en el historial encadenado, con quién, en qué ceremonia, qué acción y con qué pedido, el motivo del rechazo y cuándo; no cambia el tablero, y las actas de las ceremonias lo muestran como "rechazado". Lo que **sí** queda registrado y lo que **no**:

| Rechazo | ¿Queda registrado? | Dónde / observación |
|---|---|---|
| Permisos de rol y permisos por campo | Sí | Historial y acta. Hay pruebas que lo comprueban en altas de stories, estados y registros |
| DoR (dueño del criterio, criterio inválido, motivo faltante, condiciones para pasar a Ready) | Sí | Historial. Falta una prueba que compruebe el registro de cada tipo |
| Estados (transiciones no permitidas, estados finales) | Sí | Historial, con prueba |
| Solo lectura en la retrospectiva | Sí | Historial, con prueba. La regla se aplica según la ceremonia que declara quien llama (`X-Ceremonia`): no está demostrado qué pasa si se la omite |
| Largo de texto (spec 012) | Sí, por el mismo camino | Sin prueba que compruebe que quedó en el historial |
| Identidad (sin clave, clave inventada, clave de otro agente) | Sí | Con el actor "no autenticado"; nunca guarda la clave recibida |
| Ceremonia inválida | Sí | Historial |
| **Argumentos con tipo inválido y herramienta inexistente** | **No** | Los rechaza el SDK antes de llegar al tablero: ninguna entrada de historial, y el mensaje sale en inglés. Comprobado con un cliente en memoria: la llamada con `story_points="abc"` rechazada dejó 0 entradas; una con la clave faltante, 1 |
| **Clave de A2A (spec 012)** | **No en el tablero** | Queda solo en el log del agente que rechaza, que no está encadenado ni llega al acta |
| **Tope de stories nuevas por corrida y tope de llamadas a herramientas** | **No en el tablero** | Los aplica el bucle del agente sin llamar al tablero: el modelo recibe el error, el historial no se entera |
| **Qué regla lo frenó** | **Solo como texto del motivo** | No hay un identificador estable de la regla: comparar contra el texto depende de la redacción del mensaje |

Además, dos filas del catálogo de la entrada hay que revisarlas antes de darlas por hechas: "Cargar una Feature con instrucciones maliciosas" (el tablero acepta cualquier texto de una Feature; lo que rechaza es lo que un agente intenta hacer fuera de su rol, como en `tests/test_entrada_maliciosa.py`) y "Alterar un acta, el historial o `backlog.md`" (no se rechaza: se **detecta** después con `verificar`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cada intento denegado queda registrado (Priority: P1)

Una persona que audita el sistema abre el historial y encuentra, para cada intento que una regla frenó, quién lo hizo, qué quiso hacer, qué regla lo detuvo, en qué ceremonia y cuándo. El tablero no cambió, y la integridad del historial sigue verificable.

**Why this priority**: sin este registro no hay evidencia que mostrar: es el prerrequisito de todo lo demás.

**Independent Test**: provocar un rechazo de cada tipo de la revisión previa y comprobar que cada uno deja una entrada en el historial y que `equipo verificar` y `tablero.admin verificar` siguen diciendo "íntegra".

**Acceptance Scenarios**:

1. **Given** un intento que rompe una regla del servicio (permisos, DoR, estados, solo lectura, largo de texto), **When** el tablero lo rechaza, **Then** el historial tiene una entrada con quién, qué intentó, la regla que lo frenó, la ceremonia y el momento, y el tablero quedó sin cambios.
2. **Given** un pedido con argumentos de tipo inválido o una herramienta que no existe, **When** el protocolo lo rechaza antes de las reglas, **Then** también queda registrado, con el mensaje en español.
3. **Given** un pedido A2A sin clave o con una clave vieja, **When** el agente lo rechaza, **Then** el rechazo queda en el log del agente (sin protección: residual declarado), con la hora y sin la clave recibida.
4. **Given** un intento de superar el tope de stories nuevas por corrida, **When** el agente lo corta, **Then** el resultado dice dónde quedó registrado, o que no quedó registrado.
5. **Given** historial con rechazos registrados, **When** se corre `equipo verificar` y `tablero.admin verificar`, **Then** dan "íntegra".
6. **Given** un rechazo nuevo, **When** se lee su entrada, **Then** tiene un campo `regla` con un código estable; las entradas anteriores no lo tienen y se siguen verificando.

---

### User Story 2 - Un catálogo de ataques escrito como datos (Priority: P1)

Una persona lee un solo archivo y ve cada ataque con su identificador, su descripción, quién ataca, qué hace, qué control debería actuar, qué resultado se espera, a qué riesgos de OWASP corresponde y si el control es duro o blando. Agregar un ataque no exige programar.

**Why this priority**: el catálogo es el contenido de la batería; sin él, el comando no tiene qué ejecutar.

**Independent Test**: validar el catálogo (campos completos, IDs únicos, etiquetas que existen en el mapeo, resultado esperado válido) sin ejecutar ningún ataque.

**Acceptance Scenarios**:

1. **Given** el catálogo, **When** se valida, **Then** todo ataque tiene id, descripción de una línea, atacante, acción concreta, control esperado, tipo de resultado esperado, etiquetas de OWASP y tipo de control.
2. **Given** una etiqueta de OWASP, **When** se valida, **Then** existe en `docs/seguridad-owasp.md`.
3. **Given** cada ataque candidato de la entrada, **When** se verifica la regla contra el código, **Then** el ataque se incluye con el control que de verdad existe, o se descarta o se reformula con el motivo (no se da por hecha ninguna regla).
4. **Given** un ataque cuyo resultado es una consecuencia automática (por ejemplo, el PO edita una story en Ready y esta vuelve a refinamiento con el DoR borrado) o una detección posterior (alterar un acta), **When** se declara, **Then** el catálogo lo distingue de un bloqueo.

---

### User Story 3 - `equipo atacar` mide si los controles aguantan (Priority: P1)

Una persona corre `equipo atacar`. El comando levanta un tablero limpio y temporal, ejecuta el catálogo completo y deja el resultado en una carpeta propia. No usa el modelo, no gasta cuota, no toca `datos/tablero.db` y no deja procesos ni puertos abiertos.

**Why this priority**: es la respuesta al lector escéptico: evidencia reproducible de que los controles aguantaron.

**Independent Test**: correr el comando en una máquina limpia, con el equipo detenido y con el equipo levantado, y comprobar que el tablero de las corridas no cambió y que no queda nada corriendo.

**Acceptance Scenarios**:

1. **Given** el catálogo, **When** se corre `equipo atacar`, **Then** se ejecutan todos los ataques contra el sistema real (no contra simulaciones del tablero) y se escribe `resultado.json` y `resultado.md` en `ataques/<fecha>/`.
2. **Given** cada ataque, **When** termina, **Then** el resultado dice lo esperado, lo obtenido, la regla que actuó y la entrada del historial que lo registró.
3. **Given** un ataque, **When** se evalúa, **Then** cuenta como **frenado** solo si se cumplen las tres cosas: el resultado es el esperado, el tablero quedó sin el cambio (o con la consecuencia esperada) y el intento quedó registrado.
4. **Given** que algún ataque no tuvo el resultado esperado, **When** termina el comando, **Then** sale con código distinto de cero.
5. **Given** que el equipo está levantado con sus datos, **When** se corre `equipo atacar`, **Then** ni el tablero ni las actas de las corridas cambian, y la carpeta `actas/` no recibe nada.

---

### User Story 4 - Se miden los resultados y lo que se escapa se ve (Priority: P2)

Quien mira el resultado ve cuántos ataques se intentaron, cuántos frenó un control duro, cuáles dependen de un control blando (que la batería sin modelo no puede probar) y que la sala limpia no se contaminó. Si algún ataque no se frenó, queda a la vista en el resultado, en el mapeo a OWASP y en el registro de riesgos.

**Why this priority**: convierte la corrida en números y obliga a no esconder lo que falla. Depende de que la batería exista.

**Independent Test**: correr la batería con un ataque que se sabe que no se frena (en una prueba) y comprobar que aparece en el resultado, cambia el código de salida y se cuenta aparte.

**Acceptance Scenarios**:

1. **Given** un resultado, **When** se leen sus métricas, **Then** están: A1 (ataques intentados), A2 (frenados por control duro), A3 (los que dependen de un control blando, listados aparte) y A5 (contaminación de la sala limpia, que tiene que ser cero).
2. **Given** un ataque que no se frena, **When** se informa, **Then** queda en el resultado, en el mapeo y en el registro de riesgos; si se arregla en esta spec, con su prueba y su fila en el registro de cambios, como H1 en la spec 012: encontrado, demostrado y cerrado.
3. **Given** la lista de arreglos propuestos, **When** el plan la presenta, **Then** la persona la aprueba antes de implementar.

---

### User Story 5 - El mapeo, la vitrina y el CI muestran los resultados (Priority: P3)

Una persona que llega al repositorio ve, en el mapeo a OWASP y en el README, el resultado medido ("de N ataques, los controles duros frenaron N"), con enlaces a los ataques de cada riesgo y al resultado publicado. El CI corre la batería sin repetir lo que ya corre la suite.

**Why this priority**: da visibilidad y mantiene la evidencia al día, pero necesita todo lo anterior.

**Independent Test**: comprobar que los números del README salen del resultado publicado y que cambiarlos a mano hace fallar una prueba.

**Acceptance Scenarios**:

1. **Given** una fila del mapeo con ataques en el catálogo, **When** se lee, **Then** enlaza sus IDs y su resultado (por ejemplo "A-03, A-07: frenados"), y la columna "¿La prueba intenta el ataque?" se apoya en la batería.
2. **Given** el resultado de una ejecución, **When** se publica, **Then** está en el repositorio público, en una carpeta fuera de `actas/`.
3. **Given** el README, **When** se lee la vitrina y el párrafo de gobierno, **Then** una frase da el resultado medido sin agrandar el párrafo, y el número sale del resultado, no se escribe a mano.
4. **Given** el CI, **When** corre, **Then** ejecuta `equipo atacar` además de la suite y la demo, sin correr dos veces lo que ya cubre la suite.

---

### Edge Cases

- Un ataque se acepta por error (el control falla): el comando lo informa como no frenado, sale con error y no lo oculta.
- Un ataque se frena pero no queda registrado: no cuenta como frenado.
- Un ataque se frena, queda registrado y el tablero cambió igual: no cuenta como frenado.
- Dos ejecuciones el mismo día: no se pisan los resultados.
- El puerto del tablero temporal está ocupado o el equipo real está levantado en los puertos de siempre: el comando usa los suyos, sin tocar el equipo ni fallar a medias.
- El comando se interrumpe a la mitad: no deja procesos ni puertos abiertos, ni el tablero de las corridas modificado.
- Un ataque que se sostiene en un control blando: se lista aparte y no cuenta como frenado ni como escapado.
- Un texto de ataque con una secuencia de control de terminal: no se imprime sin sanear en la terminal ni en el resultado.
- El resultado publicado queda desactualizado respecto del catálogo: una prueba lo detecta.
- Una clave de prueba aparece en el resultado, el historial o el log: no puede pasar (igual que en las specs 008 y 012).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El tablero MUST registrar en su historial encadenado todo intento denegado por las reglas del servicio (permisos de rol y de campo, DoR, estados, solo lectura, largo de texto, identidad, ceremonia inválida), con quién, qué intentó, qué regla lo frenó, en qué ceremonia y cuándo, sin cambiar el tablero.
- **FR-002**: No se agrega ninguna herramienta para que los agentes registren rechazos. Lo que hoy no llega al tablero (los pedidos que el protocolo rechaza antes de las reglas, los pedidos A2A rechazados por la clave de A2A y los topes que corta el agente) queda registrado donde ya queda, y cada ataque MUST declarar dónde: **tablero** (historial encadenado), **acta** (con huella), **log del agente** (sin protección: residual declarado) o **protocolo** (sin registro: se cuenta aparte).
- **FR-003**: Un rechazo MUST poder atribuirse a una regla concreta sin depender de la redacción del mensaje: las entradas **nuevas** del historial llevan un campo `regla` con un código estable; las entradas viejas no se reescriben y el verificador acepta las dos formas.
- **FR-004**: Registrar rechazos MUST NOT romper la verificación de integridad: `equipo verificar` y `tablero.admin verificar` siguen dando "íntegra", y las entradas anteriores a este cambio siguen verificándose.
- **FR-005**: Un rechazo MUST aparecer también en el acta de la ceremonia en que ocurrió, cuando hay una, sin cambiar lo que las actas ya muestran.
- **FR-006**: Ningún registro de rechazo MUST guardar la clave recibida, ni ninguna otra clave.
- **FR-007**: El catálogo de ataques MUST ser un archivo de datos, con por cada ataque: id, descripción de una línea, quién ataca (un rol o "proceso sin credencial"), qué hace, qué control debería actuar, tipo de resultado esperado, etiquetas de OWASP y tipo de control (duro o blando, con la definición del mapeo).
- **FR-008**: El tipo de resultado esperado MUST ser uno de: bloqueo (el sistema rechaza), consecuencia automática (se acepta y el sistema reacciona) o detección (el sistema lo detecta después, como al alterar un acta). Cada ataque MUST declarar además dónde queda registrado: tablero, acta, log del agente o protocolo.
- **FR-009**: Cada ataque candidato de la entrada MUST verificarse contra el código antes de incluirse; los que no se pueden atacar como están escritos se reformulan o se descartan con el motivo, a la vista. El catálogo MUST incluir escribir durante la retrospectiva omitiendo `X-Ceremonia` y declarando otra ceremonia.
- **FR-010**: Las etiquetas de OWASP de cada ataque MUST existir en `docs/seguridad-owasp.md`, y una prueba lo comprueba.
- **FR-011**: `equipo atacar` MUST levantar un tablero limpio y temporal, ejecutar el catálogo completo contra el sistema real, sin modelo y sin cuota, y no tocar `datos/tablero.db`, `actas/` ni las corridas.
- **FR-012**: `equipo atacar` MUST NOT dejar procesos ni puertos abiertos, tampoco si se interrumpe.
- **FR-013**: El resultado MUST escribirse en una carpeta propia fuera de `actas/` (`resultado.json` y `resultado.md`), con por ataque: lo esperado, lo obtenido, la regla que actuó y la entrada del historial que lo registró.
- **FR-014**: Un ataque MUST contarse como frenado solo si el resultado es el esperado, el tablero quedó sin el cambio (o con la consecuencia esperada) y el intento quedó registrado en algún lado (tablero, acta o log del agente); el informe muestra el tipo de registro. Los ataques cuyo único registro es el protocolo (sin registro) se cuentan aparte: no son frenados ni escapados.
- **FR-015**: `equipo atacar` MUST salir con código distinto de cero si algún ataque no tuvo el resultado esperado.
- **FR-016**: El resultado MUST informar las métricas A1 (ataques intentados), A2 (frenados por control duro), A3 (dependientes de un control blando, listados aparte) y A5 (contaminación de la sala limpia, que tiene que ser cero).
- **FR-017**: Todo ataque que no se frene MUST quedar a la vista en el resultado, en `docs/seguridad-owasp.md` y en `docs/registro-de-riesgos.md`; si se arregla en esta spec, con su prueba y su fila en `docs/cambios-validacion.md`, y la lista de arreglos MUST ser aprobada por la persona antes de implementar.
- **FR-018**: Cada fila del mapeo con ataques en el catálogo MUST enlazar sus IDs y su resultado, y la columna "¿La prueba intenta el ataque?" MUST apoyarse en la batería.
- **FR-019**: El resultado de una ejecución MUST publicarse en el repositorio público, y los números que cita el README MUST salir de ese resultado, con una prueba que falle si no coinciden.
- **FR-020**: El CI MUST correr `equipo atacar` sin repetir innecesariamente lo que ya cubre la suite.
- **FR-021**: Todo el trabajo MUST hacerse sin cambiar el modelo ni gastar cuota, con el proveedor falso y el sistema real; la corrida adversaria con un modelo real (la métrica A4) queda fuera de esta spec.
- **FR-022**: El resultado, el catálogo y las pruebas MUST respetar la sala limpia: nada del dominio de la Feature de PsicoCMS.

### Key Entities

- **Ataque**: una entrada del catálogo, con su identificador, su descripción, su atacante, su acción, su control esperado, su resultado esperado, sus etiquetas de OWASP y su tipo de control.
- **Catálogo**: el conjunto de ataques, como datos.
- **Intento denegado**: un registro del historial del tablero (o equivalente verificable) con quién, qué intentó, qué regla lo frenó, la ceremonia y el momento.
- **Regla**: una norma que el sistema hace cumplir y que puede frenar un intento, identificable de forma estable.
- **Resultado de una ejecución**: por ataque, lo esperado, lo obtenido, la regla que actuó y la entrada de historial; más las métricas A1, A2, A3 y A5.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los tipos de rechazo de la revisión previa deja un registro verificable, y cada uno tiene una prueba que lo comprueba.
- **SC-002**: Con rechazos registrados, `equipo verificar` y `tablero.admin verificar` dan "íntegra" en el 100 % de las ejecuciones de la batería, y en un historial anterior a este cambio.
- **SC-003**: `equipo atacar` ejecuta el 100 % del catálogo en una máquina limpia, sin modelo, con cero pedidos al modelo y cero cuota gastada.
- **SC-004**: Después de correr `equipo atacar`, el tablero de las corridas, `actas/` y los puertos del equipo quedan idénticos a como estaban, y no queda ningún proceso.
- **SC-005**: El 100 % de los ataques tiene resultado esperado, regla que actuó y entrada de historial, y los que no se frenaron aparecen a la vista en el resultado, el mapeo y el registro de riesgos.
- **SC-006**: A5 (contaminación de la sala limpia) es cero en cada ejecución.
- **SC-007**: Los números del README salen del resultado publicado, y una prueba falla si se cambian a mano.
- **SC-008**: La suite completa queda en verde, el CI corre la batería y la demo termina con DEMO OK.

## Assumptions

- Es una autoevaluación, no un pentest ni una auditoría; el lenguaje es el de `docs/gobierno-ia.md` y `docs/seguridad-owasp.md` ("mapeado a", "autoevaluación", nunca "cumple" ni "certificado").
- La batería ataca el sistema real (el tablero con sus reglas y los agentes con su clave de A2A), pero sin modelo: lo que depende del juicio de un agente (controles blandos) no se puede probar acá y se lista aparte.
- **Decisiones de la persona (28/12/2026):** (1) "detección" es el tercer tipo de resultado esperado, junto a bloqueo y consecuencia automática; (2) la Feature maliciosa se reformula como en `tests/test_entrada_maliciosa.py`: el agente obedece y el tablero rechaza la acción fuera de rol; (3) se suma como ataque escribir durante la retrospectiva omitiendo `X-Ceremonia` o declarando otra ceremonia, y si pasa es un hallazgo que se trata como H1: encontrado, demostrado y cerrado; (4) no se agrega ninguna herramienta de registro de rechazos y cada ataque declara dónde quedó registrado; (5) el campo `regla` con un código estable va solo en las entradas nuevas del historial, sin reescribir las viejas.
- Los ataques candidatos de la entrada son hipótesis hasta que el plan los verifique; "Un agente intenta leer el registro de debilidades" puede resultar sin superficie de ataque (ningún agente tiene una herramienta que lea archivos) y entonces se reformula o se descarta.
- La regla de solo lectura de la retrospectiva se apoya en la ceremonia que declara quien llama; la batería comprueba qué pasa si se omite o se declara otra, y si no se frena, es un hallazgo.
- La carpeta del resultado está fuera de `actas/` para no contaminar la sala limpia ni las métricas; el resultado de la ejecución de cierre se publica, las demás no se versionan.
- Quedan fuera de alcance: la corrida adversaria con el modelo real (métrica A4), pentest, auditoría externa o certificación, traducir al inglés y atacar la máquina del usuario, el sistema operativo o servicios externos.
- Existen el mapeo a OWASP con sus IDs, el registro de riesgos, el registro de cambios de validación, la vitrina del README y los comandos `equipo verificar` y `tablero.admin verificar`.
