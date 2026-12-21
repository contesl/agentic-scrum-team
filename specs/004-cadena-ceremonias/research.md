# Research: Cadena de preparación del sprint

Decisiones del plan. "(entrada)" = viene de `docs/entradas-specs/004-cadena-plan.md`; "(decisión)"
= la toma este plan, con su motivo. Las referencias R-n de la spec 003 están en
`specs/003-motor-ceremonias/research.md`.

## R1. Reutilizar el motor; sin dependencias nuevas (entrada)

- **Decision**: las ceremonias nuevas son agendas (`ceremonias/fundamentos.yaml`,
  `story-writing.yaml`, `prioritization.yaml`, `planning.yaml`) que corre el motor de la spec 003.
  El Refinement usa `refinement.yaml` tal como está. Todo lo nuevo va en `ceremonia/`. Sin
  dependencias nuevas (pyyaml, a2a-sdk y mcp ya están).
- **Rationale**: principio III (agenda como dato) y VII (simple, no romper lo anterior).
- **Alternatives considered**: un orquestador aparte para la cadena → rechazado: duplicaría el
  manejo de turnos, actas y detención que ya resuelve el SM.

## R2. Misma agenda para la vuelta 1 y la 2 (entrada + decisión)

- **Decision**: Story Writing #1 y #2 usan `story-writing.yaml`; Prioritization #1 y #2 usan
  `prioritization.yaml`. La vuelta viaja en la corrida (`vuelta: 1|2`) y en el encabezado de cada
  turno (`Vuelta: 2 de la cadena`). Una agenda puede declarar una sección opcional
  `segunda_vuelta` que reemplaza `criterio_entrada` y `contexto` para la vuelta 2 (ver
  contracts/agenda.md). Story Writing: vuelta 1 con entrada `features: true` y vuelta 2 con
  `estados: [Refining]` + contexto `dor_faltante`. El `pendiente` por story del contexto
  `dor_faltante` lo lee el runner del acta del último Refinement terminado de la cadena y lo pasa
  al eslabón (en una corrida suelta, solo lo del tablero).
- **Rationale**: el proceso es el mismo; cambia sobre qué trabaja. Duplicar agendas duplicaría los
  textos de `se_espera` y se desincronizarían.
- **Alternatives considered**: `story-writing-1.yaml` y `story-writing-2.yaml` → rechazado por la
  duplicación. Dejar todo en `se_espera` sin cambiar la entrada → la vuelta 2 no tendría criterio
  de entrada propio y no podría terminar "sin candidatas" (spec US4 escenario 7).

## R3. Criterio de entrada "hay Features" (decisión)

- **Decision**: `criterio_entrada` admite, además de `estados: [...]` (spec 003), la forma
  `features: true`: se cumple si el tablero tiene al menos una Feature. La usan Fundamentos, Story
  Writing #1 y Planning. Con `features: true` no hay stories candidatas en el sentido de la spec
  003: `candidatas` del acta queda vacía y el motor no corta por "sin candidatas" mientras haya
  Features.
- **Rationale**: esas ceremonias trabajan sobre la Feature o sobre el sprint, no sobre stories en
  un estado. El Planning corre aunque no haya nada en Ready (spec US6 escenario 9).
- **Alternatives considered**: criterio de entrada opcional → rechazado: el principio III pide
  criterios de entrada explícitos.

## R4. Contexto de los turnos lo arma el código (entrada)

- **Decision**: cada agenda declara `contexto: [...]` con bloques de una lista fija; el motor los
  arma leyendo el tablero y la carpeta de la cadena y los agrega al texto del turno bajo
  "Contexto de la ceremonia". Bloques:

  | Bloque | Contenido | Fuente | Cuándo va |
  | --- | --- | --- | --- |
  | `features` | id, título, prioridad y texto de cada Feature | tablero (`listar_features`, `ver_feature`) | primer turno de cada agente en la corrida |
  | `requerimientos` | requerimientos técnicos dados | carpeta de la cadena | primer turno |
  | `fundamentos` | documento de fundamentos técnicos | carpeta de la cadena | primer turno |
  | `backlog` | stories de las Features: id, título, estado, prioridad, story points | tablero | cada turno (corto) |
  | `dor_faltante` | por story en Refining: criterios del DoR no cumplidos con su motivo, y lo pendiente del acta del Refinement anterior | tablero + acta anterior | primer turno |
  | `compuerta` | resultado de la compuerta (R12) | calculado por el motor | cada turno |
  | `sprint` | sprint a crear (nombre, fechas, capacity) o el sprint de la corrida: capacity, comprometido, disponible y stories | tablero + parámetros | cada turno |

  Un bloque sin datos **no aparece** (ni su título ni una línea vacía); si ningún bloque tiene
  datos, tampoco aparece "Contexto de la ceremonia". Así, en una ceremonia suelta (sin cadena) no
  se ven requerimientos ni fundamentos que no existen.

  Agendas: todas las que corren después de Fundamentos declaran `features`, `requerimientos` y
  `fundamentos` (FR-017). Incluye `refinement.yaml`, que suma
  `contexto: [features, requerimientos, fundamentos]` (no `backlog`: el Refinement ya trabaja
  story por story con la story en curso); suelta, solo muestra la Feature.

  Los bloques estáticos (Features, requerimientos, fundamentos, DoR faltante) van solo en el
  **primer turno de cada agente** en la corrida, porque la conversación de cada agente es una por
  ceremonia (spec 003 R5) y su memoria los conserva; repetirlos en cada turno multiplicaría los
  tokens. Los dinámicos (backlog, compuerta, sprint) van en cada turno porque cambian.
- **Límite**: `MAX_CARACTERES_CONTEXTO` en `.env` (por defecto 8000) para el bloque de contexto de
  un turno. Si se supera, se recorta primero `fundamentos`, después `requerimientos`, después
  `features`, cada uno con la marca `(recortado: el texto completo está en actas/<id_cadena>/…)`,
  y el acta del eslabón registra el aviso.
- **Rationale**: debilidades D1 y D3 de `docs/debilidades-agentes.md` (el turno trae lo que
  necesita, sin depender de que el modelo lo busque). Spec FR-017 y FR-022.
- **Alternatives considered**: contexto completo en cada turno → más tokens por minuto y riesgo
  de recorte del historial del agente; dejar que el agente lo lea con herramientas → justo lo que
  falló con el modelo Lite (D1).

## R5. Tipo de paso `documento` (entrada)

- **Decision**: tipo nuevo. Un solo turno del responsable, que responde con el documento completo
  en Markdown. El motor guarda la respuesta en `<carpeta del acta>/<archivo>` (campo `archivo` del
  paso; en Fundamentos, `fundamentos.md`), con el mismo enmascarado de secretos que el acta. Si
  la respuesta está vacía, es "Paso.", o el turno falla, no se guarda: el acta lo indica
  (`documento: null`) y la ceremonia sigue (spec US3 escenario 6). El motor no valida secciones:
  la agenda pide principios técnicos, decisiones y preguntas abiertas o riesgos.
- En una cadena, el runner (R8) copia el documento a `actas/<id_cadena>/fundamentos.md` y lo usa
  para el bloque `fundamentos` de los eslabones siguientes.
- La escritura es una función de `ceremonia/acta.py` (`escribir_documento(carpeta, archivo, texto,
  ocultar)`), así se prueba sin red.
- **Rationale**: el documento no vive en el tablero (que no tiene dónde guardarlo); es parte del
  acta. FR-016.
- **Alternatives considered**: tomar el cierre del SM como documento → el autor tiene que ser el
  TA.

## R6. Tipo de paso `pull` y capacity garantizada (decisión)

- **Decision**: tipo nuevo para el Sprint Planning. Participantes: el Dev Team (dev-ana,
  dev-bruno, qe, ta), en orden fijo, por vueltas (`max_vueltas`). En cada turno el agente ve las
  candidatas en Ready por prioridad (con story points), las Refining con story
  points (posibles excepciones), la capacity, lo comprometido y lo ya tomado. Responde con una
  línea `Tomo: US-n`, o `Tomo: US-n — excepción DoR: <motivo>`, o `Paso.`. El motor valida la
  decisión (salida estructurada, principio III):
  - la story existe y está en Ready, o en Refining con motivo de excepción no
    vacío;
  - tiene story points;
  - entra en lo que queda de capacity (leído con `ver_sprint`).
  Si es válida, le da a ese agente un turno de **registro**: `Asigná US-n al sprint S-x con
  asignar_sprint y pasala a Committed con cambiar_estado` (con `motivo_excepcion_dor` si
  corresponde). Si no es válida, la rechaza con el motivo en el acta y en el turno siguiente del
  agente. Termina cuando en una vuelta todos pasan, cuando ninguna candidata entra en lo que
  queda, o al llegar a `max_vueltas`.
- Al cerrar, el motor lee el sprint y registra en el acta lo comprometido contra la capacity; si
  algún agente asignó stories por fuera del pull y se superó la capacity, el acta lo marca como
  incumplimiento (`capacity_superada: true`).
- **Rationale**: el tablero no impide superar la capacity (spec 001 FR-026) y no se cambian sus
  reglas. Validar antes de aplicar es el patrón de la estimación (spec 003 R8). Una story en Committed
   no se puede sacar del sprint, así que el control tiene que ser previo. FR-029 a FR-031.
- **Alternatives considered**: que cada agente asigne libremente y el motor verifique al final →
  no se puede deshacer; agregar el control de capacity al tablero → cambia la spec 001.

## R7. Máximo de stories nuevas, garantizado en el agente (decisión)

- **Decision**: metadata A2A nueva `max_stories_nuevas` (entero ≥ 0) en los turnos del PO en Story
  Writing. El motor la calcula como el máximo menos las stories creadas en la corrida (del
  historial del tablero filtrado por la ceremonia). En ese mensaje, el agente ejecuta
  `crear_story` como mucho esa cantidad de veces; las siguientes no llegan al tablero y el modelo
  recibe "Se alcanzó el máximo de stories nuevas de esta ceremonia (N)." El agente agrega al final
  de su respuesta una línea `(Sistema: se rechazaron k pedidos de crear_story por el máximo de
  stories nuevas.)`, que queda en el acta con el turno. Mismo mecanismo que `sin_consultas` (spec
  003 R17): sin la metadata, nada cambia.
- **Rationale**: FR-021 pide rechazar y registrar en el acta; el motor no puede bloquear una
  llamada MCP del agente y el tablero no conoce el máximo.
- **Alternatives considered**: límite en el tablero → cambia la spec 001 y el tablero no conoce
  la configuración de la cadena; propuesta en texto y creación en otro turno → duplica pedidos al
  modelo.

## R8. La cadena corre dentro del SM (entrada)

- **Decision**: `ceremonia/cadena.py` carga y valida `ceremonias/cadena.yaml` y corre los
  eslabones uno tras otro, en una tarea `asyncio` en segundo plano dentro del SM, igual que una
  ceremonia (spec 003 R3). El facilitador se reorganiza para que la cadena pueda **esperar** cada
  ceremonia: se separa "preparar la corrida" de "correrla" y la tarea en curso puede ser una
  ceremonia o una cadena (una sola a la vez, FR-008).
- Un eslabón que termina completo, por timebox o sin candidatas no corta la cadena; uno
  interrumpido sí (FR-007).
- Antes de arrancar (y al continuar), el SM verifica: `cadena.yaml` válida y cada agenda válida;
  todos los participantes de todos los eslabones levantados; al menos una Feature en el tablero;
  requerimientos no vacíos (solo al iniciar).
- **Rationale**: entrada; reutiliza detención, actas y avance.

## R9. Estado persistente y continuación (entrada + decisión)

- **Decision**: `actas/<id_cadena>/cadena.json`, escrito con la escritura atómica de la spec 003
  (con los reintentos para Windows) después de cada eslabón, de cada cambio de tramo y cuando
  cambia el eslabón en curso. Guarda: la configuración con la que arrancó (copia de `cadena.yaml`
  validada), estado (`en_curso`, `cortada`, `terminada`, `descartada`), eslabones con sus corridas
  y cómo terminó cada una, tramos, compuerta, sprint y conteos (data-model.md).
- **Continuar**: toma la cadena pendiente (la única en `cortada`), arranca desde el primer eslabón
  no terminado. Un eslabón interrumpido se corre completo de nuevo en una corrida nueva; la
  interrumpida queda en su carpeta y en la lista de corridas del eslabón.
- **Pendiente única**: iniciar con una cadena en `cortada` se rechaza; `descartar` la pasa a
  `descartada` (no borra nada).
- **Entrada fija**: al iniciar se copia el archivo de requerimientos a la carpeta de la cadena y
  se guarda la configuración; continuar usa esas copias (la corrida del experimento tiene una sola
  entrada). Se ajustó el caso borde correspondiente de la spec.
- **SM cerrado de golpe**: al arrancar, el SM marca como interrumpidas las actas en curso (ahora
  también dentro de carpetas de cadena: búsqueda recursiva) y pasa las cadenas `en_curso` a
  `cortada`, cerrando el tramo con el motivo "el SM se cerró sin terminar".
- **Rationale**: spec US2; FR-010 a FR-014.

## R10. Corte por límite del proveedor (decisión)

- **Decision**: en una cadena, el motor interrumpe la ceremonia si hay
  `max_fallidos_seguidos` turnos seguidos (por defecto 6, en `cadena.yaml`) con resultado
  `sin_respuesta` o `falla`, con motivo "el modelo dejó de responder (posible límite de uso del
  proveedor)". La cadena queda cortada y se continúa al día siguiente. Fuera de la cadena el límite
  no se aplica (sin el parámetro, la spec 003 no cambia).
- **Rationale**: con la cuota diaria agotada, todos los turnos fallan y la ceremonia "terminaría"
  vacía; seguir con el eslabón siguiente desperdiciaría la cadena. Seis es una vuelta del equipo
  completo.
- **Alternatives considered**: detectar el error 429 en el texto → depende del proveedor.

## R11. Parámetros de las ceremonias nuevas en `cadena.yaml` (entrada + decisión)

- **Nombre reservado**: `cadena` no es una ceremonia. `listar_ceremonias` no la incluye y
  `equipo ceremonia cadena` se rechaza con un mensaje que indica el comando de la cadena.
- **Decision**: `cadena.yaml` tiene `parametros` (máximo de stories nuevas en Story Writing,
  integrantes de ejecución, story points por integrante, reserva, duración del sprint, umbral de la
  compuerta, turnos fallidos seguidos) y una lista de `eslabones`, cada uno con `ceremonia`,
  `vuelta` y límites opcionales (`max_turnos`, `max_stories`) que **reemplazan** los de la agenda
  (a diferencia de `--stories`, que solo achica). Cuando una ceremonia nueva se dispara suelta con
  `equipo ceremonia <nombre>`, usa los `parametros` de `cadena.yaml`.
- **Capacity**: `floor(integrantes × puntos × (100 − reserva) / 100)`; con 4 × 8 y 25 %: 24. La
  reserva se valida entre 20 y 25 (spec, Assumptions); la capacity resultante tiene que ser ≥ 1.
- **Refinement en la cadena**: con hasta 4 stories, los 60 turnos de la agenda no alcanzan (unos
  14 de presentación, ajuste y cierre + hasta 40 por story). El eslabón fija `max_turnos: 140` y
  `max_stories: 4`.
- **Rationale**: FR-001; un único lugar para los números que afectan la cuota.

## R12. Compuerta calculada por el motor (entrada)

- **Decision**: antes del Planning (bloque de contexto `compuerta`), el motor lee el tablero:
  candidatas = stories de las Features que no están en Dropped; listas = las que están en Ready
  . Porcentaje = listas / candidatas × 100; cumplida si es **mayor** al umbral (90). Con
  0 candidatas: no cumplida (0 de 0). Lo que falta: cada candidata no lista con su estado y los
  criterios del DoR no cumplidos. El resultado va al contexto del Planning, al acta del Planning y
  al resumen de la cadena; nunca sale de lo que dicen los agentes.
- Las stories ya comprometidas (Committed en adelante) cuentan como candidatas no listas: en
  esta spec no hay sprints anteriores, así que no aparecen.
- **Rationale**: FR-027 y FR-028.

## R13. Sprint Planning con las herramientas que ya existen (entrada)

- **Decision**: verificado en `tablero/servicio.py`: `crear_sprint` y `editar_sprint` (sprint goal
  incluido) son **solo del SM**; `asignar_sprint` lo puede hacer el SM o el Dev Team; Ready
   → Committed y la excepción DoR son del Dev Team. La agenda se ajusta a eso:
  1. **Compuerta y faltantes** (discusión SM, PO; 1 vuelta): el SM informa el resultado y, si no
     se cumplió, qué falta; el PO responde.
  2. **Creación del sprint** (exposición SM): `crear_sprint` con el nombre, las fechas y la
     capacity que da el bloque `sprint`. El motor identifica el sprint de la corrida por el
     historial (`crear_sprint` aceptado en esta ceremonia). Si no lo hay, el pull no se ejecuta y
     el acta lo explica.
  3. **Objetivo y candidatas** (exposición PO).
  4. **Pull** (tipo `pull`, Dev Team; R6).
  5. **Sprint goal, riesgos y dependencias** (discusión PO, Dev Team, SM; 1 vuelta): acuerdan el
     goal; riesgos y dependencias con `crear_registro`.
  6. **Registro del sprint goal** (exposición SM): `editar_sprint` con el goal acordado.
  7. **Cierre** (SM).
- Fechas: inicio = fecha del Planning; fin = inicio + `duracion_sprint_dias` − 1 (por defecto 14
  días). Nombre: `Sprint <n>`, con n = sprints existentes + 1.
- Al terminar, el acta registra goal, capacity, comprometido y si falta el goal (incumplimiento).
- **Rationale**: entrada (no cambiar las reglas del tablero); FR-029 a FR-032.

## R14. Motivo de Dropped (decisión)

- **Decision**: `cambiar_estado` no tiene campo de motivo y no se cambia el tablero. El paso de
  decisión de Prioritization pide al PO terminar su respuesta con una línea por story:
  `US-n: Prioritized, prioridad <p>` o `US-n: Dropped — <motivo>`. El motor extrae el motivo de las
  líneas `Dropped` (patrón fijo) de los turnos del PO de la corrida y lo guarda en el resultado de
  esa story; el estado y la prioridad salen siempre del tablero. Sin línea, el acta dice "motivo no
  indicado".
- **Rationale**: spec FR-025 ("con motivo") sin tocar la spec 001.
- **Alternatives considered**: `crear_registro` con el motivo → sus tipos son riesgo, dependencia
  y action item; no corresponde.

## R15. Pasos de Prioritization y llamadas por turno (decisión)

- **Decision**: con hasta 6 stories, aplicar prioridad y estado en un solo turno serían 12
  llamadas a herramientas, más que `MAX_LLAMADAS_HERRAMIENTAS=10`. La agenda separa:
  1. **Propuesta de prioridades** (exposición PO): asigna prioridad con `editar_story` (≤ 6).
  2. **Opiniones** (discusión TA, QE, PO; 1 vuelta): dependencias técnicas que obligan a un orden;
     el PO ajusta.
  3. **Decisión** (exposición PO): Prioritized o Dropped con `cambiar_estado` (≤ 6) y las líneas de
     R14.
  4. **Cierre** (SM).
  Story Writing #1 con 6 stories: `ver_feature` opcional + 6 `crear_story` = 7 llamadas.
- **Rationale**: no subir límites globales que acotan el costo (principio VIII).

## R16. Agendas de Fundamentos y Story Writing (decisión)

- **Fundamentos** (`fundamentos.yaml`, participantes ta, qe, po, sm; entrada `features: true`;
  contexto `features`, `requerimientos`):
  1. **Propuesta técnica** (exposición TA): principios, decisiones y preguntas abiertas.
  2. **Aportes** (discusión QE, PO, TA; 2 vueltas): el QE aporta estándares de testing; el PO
     valida que los requisitos no funcionales tengan sentido para el negocio.
  3. **Documento de fundamentos** (documento TA, `archivo: fundamentos.md`).
  4. **Cierre** (SM).
  No cambia el tablero (FR-018): el `se_espera` lo dice y el acta lista los cambios del tablero de
  la corrida (deberían ser ninguno).
- **Story Writing** (`story-writing.yaml`, participantes po, ta, qe, sm; contexto `features`,
  `requerimientos`, `fundamentos`, `backlog`; vuelta 2 agrega `dor_faltante`):
  1. **Escritura** (exposición PO): vuelta 1, partir la Feature en stories y crearlas en Draft con
     el formato del equipo; vuelta 2, corregir, dividir o crear para las que quedaron en Refining
     .
  2. **Revisión** (discusión TA, QE, PO; 2 vueltas): el TA señala el diseño de bajo nivel y lo que
     falta; el QE, lo que no se puede probar; el PO ajusta con `editar_story`.
  3. **Cierre** (SM).
  Sin `por_story`: con hasta 6 stories, una revisión conjunta usa menos pedidos que un bloque por
  story.
- Participantes según el reparto de responsabilidades por evento (`docs/diseno.md` §4); los Devs no participan de Fundamentos ni de
  Story Writing ni de Prioritization (en el calendario de referencia no son obligatorios).

## R17. Resultados por story en ceremonias sin `por_story` (decisión)

- **Decision**: en las agendas sin `por_story`, el resultado por story del acta incluye las
  stories que la corrida tocó (aparecen en su historial con un cambio aceptado) y, en la vuelta 2,
  las candidatas. Mismo formato que la spec 003 (estado final, story points, DoR faltante), más
  `prioridad` y `motivo_dropped`.
- **Rationale**: la evolución del backlog y el resumen salen del tablero (FR-036).

## R18. Carpeta del acta de la cadena (entrada)

- **Decision**: `actas/<id_cadena>/` con `cadena.json`, `resumen.md`, `requerimientos.md` (copia),
  `fundamentos.md` y una subcarpeta por corrida de eslabón con el nombre de la spec 003
  (`AAAA-MM-DD_HH-MM-SS_<ceremonia>/acta.json|acta.md`). Id de la cadena:
  `AAAA-MM-DD_HH-MM-SS_cadena`. Las ceremonias sueltas siguen en `actas/<id>/`.
- Principio V (constitución 1.1.1): "las ceremonias que corren dentro de una cadena dejan su acta
  dentro de la carpeta de la cadena (`actas/<id_cadena>/`), junto con el resumen de la cadena".
  Cada eslabón conserva su carpeta con el nombre y el formato de la spec 003, anidada en la de su
  cadena; una ceremonia suelta sigue en `actas/<id>/`. `cerrar_actas_en_curso` pasa a buscar
  `**/acta.json`.
- `cadena.json` es la versión estructurada del resumen (estado + resumen en un solo archivo);
  `resumen.md` se arma a partir de él, como `acta.md` a partir de `acta.json`. Se reescriben al
  terminar cada eslabón y al cortarse un tramo (FR-035).
- Proveedor y modelo por tramo; si difieren entre tramos, el resumen lo marca con un aviso
  (principio VI: un único proveedor y modelo por corrida del experimento).

## R19. Comando y avance (entrada)

- **Decision**: `uv run python -m equipo cadena iniciar --requerimientos <archivo>`,
  `… cadena continuar`, `… cadena descartar`, `… cadena --detener`. El comando lee el archivo de
  requerimientos (UTF-8, no vacío, ≤ `MAX_CARACTERES_CONTEXTO`) y manda su contenido en la
  metadata (el SM no lee rutas del usuario). Muestra el avance leyendo `cadena.json` (eslabón en
  curso y cómo terminó cada uno) y los turnos del eslabón en curso con el mismo formato de `equipo
  ceremonia`. Ctrl+C solo deja de mostrar. Contrato: contracts/comando-cadena.md.
- `equipo ceremonia --detener` durante una cadena detiene la ceremonia en curso; como el eslabón
  queda interrumpido, la cadena queda cortada. Es lo mismo que `cadena --detener`.
- La Feature se carga antes con `uv run python -m tablero.admin cargar-feature` (spec 001).

## R20. Cuota del plan gratuito (entrada)

- **Decision**: el quickstart documenta la estimación (1 a 3 pedidos por turno, spec 003 R15):

  | Eslabón | Turnos | Pedidos |
  | --- | --- | --- |
  | Fundamentos | 6 a 9 | 10 a 20 |
  | Story Writing #1 (6 stories) | 8 a 10 | 20 a 35 |
  | Prioritization #1 | 6 a 8 | 15 a 25 |
  | Refinement #1 (4 stories) | hasta 140 | 215 a 350 |
  | Story Writing #2 | 5 a 10 | 15 a 30 |
  | Prioritization #2 | 4 a 8 | 10 a 20 |
  | Refinement #2 (1 a 3 stories) | 40 a 110 | 75 a 270 |
  | Sprint Planning | 20 a 35 | 40 a 70 |
  | **Cadena completa** | | **400 a 820** |

  Con 500 pedidos por día (gemini-3.5-flash-lite), la cadena lleva uno o dos días: la continuación
  es central. La prueba final usa máximos chicos (2 stories) para entrar en un día.

## R21. Tests y suite lenta (entrada + decisión)

- **Decision**: proveedor falso; por capa:
  1. `test_cadena_config.py`: `cadena.yaml` real válida; cada error de validación; capacity.
  2. `test_agendas_cadena.py`: las cuatro agendas nuevas válidas, con los pasos, tipos y
     participantes de R13, R15 y R16; `segunda_vuelta`; `features: true`; tipos `documento` y
     `pull` (validación).
  3. `test_contexto.py`: cada bloque, primer turno contra los siguientes, recorte con aviso.
  4. `test_motor_cadena.py`: paso documento (guardado, vacío, falla); pull (válido, fuera de
     capacity, sin story points, excepción con y sin motivo, termina por vuelta sin aportes);
     compuerta (cumplida, no cumplida, 0 candidatas); motivo de Dropped; máximo de stories
     nuevas; turnos fallidos seguidos.
  5. `test_cadena.py`: runner con ceremonias simuladas: orden, cortes en distintos eslabones,
     eslabón a medias, continuar, descartar, pendiente única, SM cerrado de golpe, acta de la
     cadena (Markdown + JSON, sin secretos, conteos del tablero).
  6. `test_cadena_comando.py`: comando y metadata A2A (incluida `max_stories_nuevas` en el
     agente).
  7. `test_cadena_punta_a_punta.py`: tablero real + seis agentes con
     `tests/guiones/cadena.yaml`, cadena completa con máximos chicos (2 stories), cortada una vez
     y continuada.
  8. `test_conocimiento.py` (existente): ya recorre todos los roles; se agregan términos y casos
     si hace falta.
- **Suite lenta**: hoy tarda unos 9 minutos. Se registra un marcador `lento` en `pyproject.toml`
  y `tests/conftest.py` lo aplica por nombre de archivo a los tests que levantan servidores
  (`test_*punta_a_punta.py`, `test_servidor_mcp.py`, `test_agente_a2a.py`, `test_equipo.py`,
  `test_ceremonia_comando.py`, `test_cadena_comando.py`) en `pytest_collection_modifyitems`, sin
  editar esos archivos. Durante la implementación se puede correr `uv run pytest -m "not lento"`;
  el criterio de terminado sigue siendo `uv run pytest` completo en verde (principio VI).
- **Rationale**: cada FR con al menos un test; no tocar los tests existentes.

## R22. Conocimiento de los roles (entrada)

- **Decision**: un documento breve por rol y por ceremonia en la que participa:
  `fundamentos-<rol>.md` (ta, qe, po, sm), `story-writing-<rol>.md` (po, ta, qe, sm),
  `prioritization-<rol>.md` (po, ta, qe, sm), `planning-<rol>.md` (todos). Hoy el conocimiento de
  cada rol suma entre 5100 y 5400 caracteres de 12000; quedan unos 6600 por rol, unos 1500 por
  documento nuevo en los roles con cuatro (po, ta, qe, sm).
  Si no entra, se achican los textos (también los existentes) antes que subir el límite. Solo
  proceso; el test de sala limpia los cubre.
- `roles/sm/agente.yaml`: `facilita` suma `fundamentos`, `story-writing`, `prioritization`,
  `planning` y `cadena`.

## R23. Prueba final del usuario (entrada)

- **Decision**: `scripts/recorrido_cadena.py`: guarda una copia del tablero, lo reinicia, carga
  una Feature de prueba propia y un archivo de requerimientos de prueba (en `scripts/datos/`, sin
  dominio del experimento), escribe una `cadena.yaml` temporal con máximos chicos (2 stories) o usa
  `--stories 2`, levanta el equipo, dispara la cadena y muestra el avance. Si se corta, dice cómo
  continuar (`--continuar`). Al final comprueba: actas de todos los eslabones, `fundamentos.md`,
  compuerta evaluada, sprint con goal, comprometido ≤ capacity, sin secretos. Con Gemini
  (gemini-3.5-flash-lite). No lo ejecuta el agente de código.
- Para no tocar `ceremonias/cadena.yaml`, el comando `cadena iniciar` acepta `--stories N` (como
  `equipo ceremonia`): achica el máximo de stories nuevas de Story Writing y el de los
  Refinements de esa corrida.
