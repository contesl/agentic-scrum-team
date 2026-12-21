---

description: "Lista de tareas de la spec 004: cadena de preparación del sprint"
---

# Tasks: Cadena de preparación del sprint

**Input**: Documentos de diseño de `specs/004-cadena-ceremonias/`

**Prerequisites**: plan.md, spec.md, research.md (R1–R23), data-model.md, contracts/
(cadena-yaml.md, agenda.md, a2a-cadena.md, comando-cadena.md, acta-cadena.md), quickstart.md

**Tests**: SÍ se incluyen. La constitución (principio VI) exige que cada requisito funcional tenga al
menos un test y que los casos salgan de los criterios de aceptación. Todos usan el proveedor falso,
participantes simulados o ceremonias simuladas. Los tests de cada story se escriben primero y tienen
que fallar antes de implementar.

**Organization**: tareas agrupadas por user story. Todas son P1 salvo US8. Las fases van en orden de
dependencia técnica: primero cada ceremonia nueva (US3 a US6, que se pueden disparar sueltas con
`equipo ceremonia`), después la cadena que las encadena (US1), su acta (US7) y la continuación (US2).

## Format: `[ID] [P?] [Story] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: user story a la que pertenece (US1…US8)

## Convenciones para todas las tareas

- Las de la spec 003 siguen valiendo: código en español sin acentos ni ñ; textos de los contratos
  tal cual; `encoding="utf-8"`; funciones que reciben `raiz: Path`; sin dependencias nuevas;
  funciones y `@dataclass`; sin jerarquías de clases.
- `ceremonia/` no importa `tablero.almacen*` ni `tablero.servicio`. El motor y el runner **no
  escriben** en el tablero: leen como `sm` y le piden a un agente que registre.
- `ceremonia/motor.py`, `ceremonia/contexto.py`, `ceremonia/compuerta.py` y `ceremonia/cadena.py`
  (el runner) no hacen red: reciben por parámetro `hablar`, el lector del tablero y la función que
  corre un eslabón. La red está solo en `ceremonia/facilitador.py`.
- Campos nuevos de dataclasses existentes siempre **con valor por defecto**, para que los tests y
  las actas de la spec 003 sigan valiendo.
- Ningún test usa Gemini, Ollama, Claude ni red externa, ni lee `.env`, `datos/`, `logs/`, `actas/`
  ni `experimento/` del repo. Textos de prueba propios (sala limpia).
- Tests async con `pytest.mark.anyio`. `uv run pytest` y `uv run ruff check .` se corren como
  comandos sueltos. Durante la implementación se puede usar `uv run pytest -m "not lento"`; una
  tarea no está terminada si `uv run pytest` completo no está en verde, incluidas las specs 001 a
  003.

---

## Phase 1: Setup (infraestructura compartida)

**Purpose**: configuración, marcador de tests lentos y datos de prueba.

- [X] T001 [P] Agregar a `.env.example`, después de `MAX_CARACTERES_CONOCIMIENTO`, la variable vacía `MAX_CARACTERES_CONTEXTO` con el comentario "Máximo de caracteres del contexto de la ceremonia que recibe un turno (1 o más). Por defecto: 8000"
- [X] T002 [P] Registrar en `pyproject.toml` (`[tool.pytest.ini_options]`) el marcador `markers = ["lento: levanta servidores; se puede excluir con -m 'not lento'"]`, y agregar en `tests/conftest.py` un `pytest_collection_modifyitems` que marca `lento` a los tests de los archivos `test_servidor_mcp.py`, `test_agente_a2a.py`, `test_equipo.py`, `test_ceremonia_comando.py`, `test_cadena_comando.py` y `test_*punta_a_punta.py`, sin editar esos archivos (research R21)
- [X] T003 [P] Crear `scripts/datos/feature-prueba.md` (una Feature de prueba propia, chica, de un dominio ajeno al experimento: por ejemplo, una lista de tareas personales con fecha de vencimiento) y `scripts/datos/requerimientos-prueba.md` (lenguaje, framework, base de datos y herramientas de test genéricos), sin nada de PsicoCMS (principio IV)

---

## Phase 2: Foundational (prerrequisitos que bloquean todas las stories)

**Purpose**: variable de entorno, extensiones de la agenda, del modelo de la corrida, del lector del
tablero, del armado de contexto y de los helpers de test.

**⚠️ CRITICAL**: ninguna user story puede empezar hasta terminar esta fase.

- [X] T004 [P] Agregar en `tests/test_agente_entorno.py`: `MAX_CARACTERES_CONTEXTO` por defecto 8000, entero 1 o más (si no, el error nombra la variable); el test que compara `.env.example` con las variables conocidas sigue pasando
- [X] T005 Agregar en `agente/entorno.py` el campo `max_caracteres_contexto: int` a `Entorno` y a `VARIABLES` (`(8000, _entero(1))`). Hace pasar T004
- [X] T006 [P] Agregar en `tests/test_agenda.py` los casos de contracts/agenda.md "Campos nuevos de la agenda": `criterio_entrada: {features: true}` carga con `CriterioEntrada(estados=(), features=True)`; `estados` y `features` juntos, o ninguno, dan `'criterio_entrada' lleva 'estados' o 'features: true', no los dos.` (o el mensaje de falta de la spec 003); `contexto` con los siete nombres válidos carga en orden; nombre desconocido da `contexto desconocido '<x>'. Contextos válidos: …`; repetido da error; `titulo` opcional (por defecto el `nombre`) y no vacío; `max_stories_nuevas` booleano; `segunda_vuelta` con `criterio_entrada` y/o `contexto` se valida con las mismas reglas y queda en `Agenda.segunda_vuelta`; `refinement.yaml` sigue cargando sin cambios
- [X] T007 [P] Agregar en `tests/test_agenda.py` los casos de los tipos `documento` y `pull` (contracts/agenda.md): `documento` exige `archivo` que cumpla "`[a-z0-9-]+\.md`" y no lleva `participantes` ni `max_vueltas`; `pull` exige `participantes` cuyos roles sean TA, QE o Dev ("'po' no es del Dev Team; en un paso pull participan TA, QE y Devs.") y `max_vueltas` ≥ 1, y no lleva `archivo`; ninguno de los dos dentro de un `por_story`; dos `pull` dan `solo puede haber un paso pull.`; contexto `sprint` o `compuerta` sin `pull` da `el contexto 'sprint' necesita un paso pull.`, y `pull` sin esos dos contextos también es un error
- [X] T008 Extender `ceremonia/agenda.py`: `TIPOS` suma `documento` y `pull`; `CriterioEntrada(estados, features=False)`; `Paso.archivo: str | None = None`; `Agenda` suma `titulo`, `contexto: tuple[str, ...] = ()`, `max_stories_nuevas: bool = False` y `segunda_vuelta: SegundaVuelta | None = None` (`@dataclass(frozen=True) SegundaVuelta(criterio_entrada, contexto)`, cada uno opcional); constante `CONTEXTOS = ("features", "requerimientos", "fundamentos", "backlog", "dor_faltante", "compuerta", "sprint")`; función `para_vuelta(agenda, vuelta) -> Agenda` que devuelve la agenda con `criterio_entrada` y `contexto` reemplazados por los de `segunda_vuelta` cuando `vuelta == 2`. Todos los problemas se juntan como en la spec 003. Hace pasar T006 y T007
- [X] T009 [P] Agregar en `tests/test_acta.py`: una `Corrida` nueva convertida con `a_dict` tiene además las claves de data-model.md §3 con sus valores por defecto (`cadena: None`, `vuelta: 1`, `contexto_recortado: []`, `documento: None`, `compuerta: None`, `sprint: None`, `rechazos_motor: []`) y cada `ResultadoStory` tiene `prioridad` y `motivo_dropped`; `Compuerta`, `SprintPlanning` y `RechazoMotor` se serializan con las claves de data-model.md; un `acta.json` de la spec 003 (sin las claves nuevas) sigue armando `acta.md` con `armar_markdown`; `cerrar_actas_en_curso` también encuentra un acta en curso anidada en `actas/<id_cadena>/<id>/acta.json`
- [X] T010 Extender `ceremonia/acta.py`: campos nuevos de `Corrida` y `ResultadoStory` (con valores por defecto); dataclasses `Compuerta(candidatas, listas, porcentaje, umbral, cumplida, faltan)`, `SprintPlanning(a_crear, id, capacity, comprometido, sprint_goal, stories, tomas, capacity_superada, incumplimientos)` y `RechazoMotor(turno, agente, pedido, motivo)`; constante `PULL = "pull"` para `Turno.tipo`; `armar_markdown` tolera las claves faltantes (`datos.get`); `cerrar_actas_en_curso` busca con `glob("**/acta.json")`. Hace pasar T009
- [X] T011 Extender `ceremonia/motor.py` `Tablero` con las lecturas `listar_features()`, `ver_feature(id)`, `listar_todas()` (stories sin filtro), `ver_resumen()`, `listar_sprints()` y `ver_sprint(id)`, todas async y **con valor por defecto** (una función que devuelve vacío), así los `Tablero(...)` de la spec 003 siguen construyéndose; y en `ceremonia/facilitador.py` `_tablero(...)` las arma con las herramientas MCP homónimas (`listar_stories` sin `estado` para `listar_todas`)
- [X] T012 Extender `tablero_simulado` en `tests/conftest.py` (sin cambiar lo existente) con `features`, `sprints` y las lecturas de T011 sobre los datos en memoria; `ver_sprint` calcula `comprometido` y `disponible` como `tablero/servicio.py` (`ver_sprint`); `ver_resumen` cuenta por estado en el orden de `tablero.reglas.ESTADOS`; agregar `ceremonia_simulada(resultados)` para el runner de la cadena (devuelve, por eslabón, el `como_termino` que diga el test, puede levantar una excepción o cambiar el tablero simulado)
- [X] T013 [P] Escribir `tests/test_contexto.py` (research R4, contracts/a2a-cadena.md §2): `armar_contexto(bloques, datos, primer_turno, limite)` devuelve el texto "Contexto de la ceremonia:" con las secciones `## Features` (id, título, prioridad con su nombre de `PRIORIDADES` y texto), `## Requerimientos técnicos dados`, `## Fundamentos técnicos`, `## Backlog` (una línea por story con estado, prioridad y story points o "sin story points"), en el orden de la agenda; los bloques `features`, `requerimientos`, `fundamentos` y `dor_faltante` solo con `primer_turno=True`; `backlog`, `compuerta` y `sprint` siempre; un bloque sin datos no aparece (ni su título ni una línea vacía) y, si ninguno tiene datos, tampoco aparece "Contexto de la ceremonia:"; si el total supera `limite`, se recortan en este orden `fundamentos`, `requerimientos` y `features`, cada uno con `(recortado: el texto completo está en <ruta>)`, y la función devuelve también la lista de bloques recortados; sin bloques devuelve ""
- [X] T014 Implementar `ceremonia/contexto.py` con `armar_contexto` y una función por bloque, funciones puras sobre los datos ya leídos (`DatosContexto(features, requerimientos, fundamentos, ruta_cadena, stories, dor_faltante, compuerta, sprint)`). Hace pasar T013
- [X] T015 Integrar el contexto en `ceremonia/motor.py`: `ejecutar(...)` recibe `datos_contexto: Callable[[], Awaitable[DatosContexto]] | None = None` y `limite_contexto: int = 8000`; en cada turno (también exposición, ronda y cierre) arma el bloque con `armar_contexto(agenda.contexto, …)` y lo agrega después de "Qué se espera"; `primer_turno` es verdadero la primera vez que ese agente habla en la corrida; con `corrida.vuelta == 2` agrega la línea `Vuelta: 2 de la cadena <id_cadena>`; los bloques recortados se agregan a `corrida.contexto_recortado` sin repetir. Agregar en `tests/test_motor.py` un caso con agenda de prueba que lo verifique, y que sin `contexto` el texto del turno es idéntico al de la spec 003

**Checkpoint**: `uv run pytest` en verde; las agendas aceptan los campos nuevos y los turnos traen
contexto.

---

## Phase 3: User Story 3 - Fundamentos técnicos (Priority: P1)

**Goal**: el TA, con aportes del QE y validación del PO, escribe el documento de fundamentos
técnicos a partir de la Feature y de los requerimientos dados; el documento se guarda junto al acta.

**Independent Test**: correr `fundamentos` con participantes simulados sobre una Feature y unos
requerimientos de prueba: queda `fundamentos.md` en la carpeta del acta, el tablero no cambia, y
sin documento la ceremonia termina igual y el acta lo dice.

### Tests para User Story 3 ⚠️

- [X] T016 [P] [US3] Agregar en `tests/test_motor_cadena.py` (nuevo) el paso `documento` (research R5): un solo turno del responsable; con `al_documento(archivo, texto)` simulado, una respuesta con texto llama a `al_documento("fundamentos.md", texto)` y deja `corrida.documento == "fundamentos.md"`; una respuesta vacía, "Paso." o un turno con `ErrorConsulta` no lo llaman, dejan `corrida.documento = None` y la ceremonia sigue hasta el cierre (US3 escenario 6); el texto del turno del documento incluye el contexto `features` y `requerimientos`
- [X] T017 [P] [US3] Agregar en `tests/test_agendas_cadena.py` (nuevo): `ceremonias/fundamentos.yaml` real carga con `cargar_agenda` y tiene `participantes [ta, qe, po, sm]`, `criterio_entrada: {features: true}`, `contexto [features, requerimientos]` y los pasos de research R16 en orden ("Propuesta técnica" exposición TA; "Aportes" discusión `[qe, po, ta]` con `max_vueltas: 2`; "Documento de fundamentos" documento TA con `archivo: fundamentos.md`; "Cierre" SM), `max_turnos: 20`; con `criterio_entrada: features` y un tablero simulado sin Features, el motor termina `sin_candidatas`; con Features, no
- [X] T018 [P] [US3] Agregar en `tests/test_acta.py` (sin red) que `escribir_documento(carpeta, archivo, texto, ocultar)` escribe `<carpeta>/<archivo>` en UTF-8, de forma atómica, con el enmascarado de secretos: una API key de prueba en el texto no aparece en el archivo

### Implementation para User Story 3

- [X] T019 [US3] Implementar en `ceremonia/motor.py` el paso `documento` (`ejecutar(..., al_documento=...)`, por defecto no hace nada) y el criterio `features: true` en `candidatas()` (sin Features → `sin_candidatas`; con Features, `corrida.candidatas` queda vacía y la ceremonia sigue). Hace pasar T016 y la parte del motor de T017
- [X] T020 [US3] Escribir `ceremonias/fundamentos.yaml` con la agenda de research R16 y contracts/agenda.md: `titulo: Fundamentos técnicos`, objetivo y criterio de salida de proceso; `se_espera` de cada paso: el TA propone principios técnicos, decisiones y preguntas abiertas a partir de la Feature y de los requerimientos dados, y registra como pregunta o riesgo lo que no sabe (sin suponerlo); el QE aporta estándares de testing; el PO valida que los requisitos no funcionales tengan sentido para el negocio; el documento final en Markdown con las secciones "Principios técnicos", "Decisiones" y "Preguntas abiertas y riesgos"; nadie cambia el tablero. Solo proceso, nada de dominio. Agregar `fundamentos` a `facilita` en `roles/sm/agente.yaml`. Hace pasar T017
- [X] T021 [US3] Implementar en `ceremonia/acta.py` `escribir_documento(carpeta, archivo, texto, ocultar)` (reusar `_reemplazar`); en `ceremonia/facilitador.py`, `al_documento` la llama con la carpeta del acta de la corrida y `registro.ocultar`; `datos_contexto` lee Features con `listar_features` + `ver_feature`, y requerimientos y fundamentos de la carpeta de la cadena si la corrida es parte de una (en una ceremonia suelta, vacíos); pasar `limite_contexto=entorno.max_caracteres_contexto`. Hace pasar T018

**Checkpoint**: `uv run python -m equipo ceremonia fundamentos` corre en el proyecto de test y deja
`fundamentos.md` en el acta.

---

## Phase 4: User Story 4 - Story Writing (Priority: P1)

**Goal**: el PO escribe las stories de la Feature con el TA y el QE (vuelta 1) y corrige lo que quedó
en Refining (vuelta 2), sin pasar el máximo de stories nuevas.

**Independent Test**: vuelta 1 sobre una Feature sin stories: stories en Draft, hasta el máximo, el
exceso rechazado y anotado en el turno; vuelta 2 con una story en Refining: el PO recibe los
criterios del DoR que fallaron con su motivo; sin stories en Refining, `sin_candidatas`.

### Tests para User Story 4 ⚠️

- [X] T022 [P] [US4] Agregar en `tests/test_agente_a2a.py` o `tests/test_bucle.py` (contracts/a2a-cadena.md §4): metadata `max_stories_nuevas` entero ≥ 0 llega a `Pedido.max_stories_nuevas`; un valor inválido da `'max_stories_nuevas' tiene que ser un número entero, 0 o más.`; con `max_stories_nuevas=1` y un modelo falso que pide tres `crear_story`, solo la primera llega al tablero, las otras dos devuelven al modelo `Se alcanzó el máximo de stories nuevas de esta ceremonia (<máximo>).` y la respuesta termina con `(Sistema: se rechazaron 2 pedidos de crear_story por el máximo de stories nuevas.)`; sin la metadata, nada cambia
- [X] T023 [P] [US4] Agregar en `tests/test_motor_cadena.py`: en una agenda con `max_stories_nuevas: true`, los turnos de un agente con `crear_story` llevan la metadata con el máximo (parámetro) menos las `crear_story` aceptadas en el historial simulado de la corrida, nunca menos de 0 (`hablar` recibe `max_stories_nuevas=`); los turnos de los demás no la llevan; en la vuelta 2 (`para_vuelta`) las candidatas son las stories en Refining y el contexto `dor_faltante` lista, por story, los criterios no cumplidos con su motivo, los no registrados como "sin registrar" y el `pendiente` del resultado del Refinement anterior si `datos_contexto` lo trae; sin stories en Refining termina `sin_candidatas` (US4 escenario 7); en las agendas sin `por_story` los resultados por story son las stories con un cambio aceptado en el historial de la corrida más las candidatas, con `prioridad` (research R17)
- [X] T024 [P] [US4] Agregar en `tests/test_agendas_cadena.py`: `ceremonias/story-writing.yaml` real carga con `participantes [po, ta, qe, sm]`, entrada `features: true`, contexto `[features, requerimientos, fundamentos, backlog]`, `max_stories_nuevas: true`, `segunda_vuelta` con `estados: [Refining]` y contexto `[features, requerimientos, fundamentos, backlog, dor_faltante]`, y los pasos "Escritura" (exposición PO), "Revisión" (discusión `[ta, qe, po]`, `max_vueltas: 2`) y "Cierre" (SM), `max_turnos: 20`

### Implementation para User Story 4

- [X] T025 [US4] Agregar en `agente/servidor_a2a.py` la lectura de `max_stories_nuevas` de la metadata, en `agente/bucle.py` `Pedido.max_stories_nuevas: int | None = None` y su aplicación a las llamadas `crear_story` de ese mensaje (contador por pedido; el rechazo no llama al tablero; la línea de sistema al final de la respuesta). Mismo patrón que `sin_consultas` (spec 003 R17). Hace pasar T022
- [X] T026 [US4] Implementar en `ceremonia/motor.py`: `hablar(agente, texto, sin_consultas=False, max_stories_nuevas=None)` y el cálculo de lo que queda del máximo (parámetro `parametros.max_stories_nuevas` que recibe `ejecutar`) leyendo `ver_historial`; candidatas según `para_vuelta(agenda, corrida.vuelta)`; resultados por story de las agendas sin `por_story` en `terminar()` (research R17), leyendo `prioridad`; en `ceremonia/contexto.py` el bloque `dor_faltante` (`## Lo que les falta (DoR)`). En `ceremonia/facilitador.py`, `hablar` pasa `max_stories_nuevas` a la metadata. Hace pasar T023
- [X] T027 [US4] Escribir `ceremonias/story-writing.yaml` (research R16): `titulo: Story Writing`; `se_espera` de "Escritura": en la vuelta 1, leer la Feature del contexto y partirla en stories (lo que habría dejado el PI Planning) y crearlas en Draft con `crear_story`, con descripción "Como… quiero… para…" y criterios "Dado / Cuando / Entonces", sin duplicar las que ya están en el backlog y sin pasar el máximo; en la vuelta 2, para cada story del contexto "Lo que les falta (DoR)", corregirla con `editar_story`, dividirla o crear las nuevas que hagan falta; "Revisión": el TA señala diseño de bajo nivel a partir de la Feature y de los fundamentos y lo que falta, el QE lo que no se puede probar, el PO ajusta con `editar_story`. Agregar `story-writing` a `facilita` del SM. Hace pasar T024

**Checkpoint**: `equipo ceremonia story-writing` crea stories en Draft sin pasar el máximo.

---

## Phase 5: User Story 5 - Prioritization (Priority: P1)

**Goal**: el PO asigna prioridad a cada story en Draft y la pasa a Prioritized o a Dropped con motivo; el
acta muestra estado y prioridad del tablero.

**Independent Test**: tres stories en Draft con participantes simulados: cada una termina en Prioritized
con prioridad o en Dropped con el motivo extraído de la línea del PO; sin stories en Draft,
`sin_candidatas`.

### Tests para User Story 5 ⚠️

- [X] T028 [P] [US5] Agregar en `tests/test_motor_cadena.py` (research R14): al terminar, para cada story que pasó a Dropped en la corrida, `motivo_dropped` sale de una línea `US-n: Dropped — <motivo>` (también con `-` o `–`, sin importar mayúsculas en "Dropped") de algún turno del PO de la corrida; si no hay línea, el resultado dice `motivo no indicado` en `acta.md`; el estado y la prioridad del resultado salen del tablero simulado aunque la línea del PO diga otra cosa; una story que quedó en Draft figura como pendiente (US5 escenario 4)
- [X] T029 [P] [US5] Agregar en `tests/test_agendas_cadena.py`: `ceremonias/prioritization.yaml` real carga con `participantes [po, ta, qe, sm]`, entrada `estados: [Draft]`, contexto `[features, requerimientos, fundamentos, backlog]` y los pasos de research R15 ("Propuesta de prioridades" exposición PO; "Opiniones" discusión `[ta, qe, po]` con `max_vueltas: 1`; "Decisión" exposición PO; "Cierre" SM), `max_turnos: 16`; sin `segunda_vuelta` (la vuelta 2 usa la misma entrada)

### Implementation para User Story 5

- [X] T030 [US5] Implementar en `ceremonia/motor.py` la extracción del motivo de Dropped con un patrón fijo (`^\s*(US-\d+)\s*:\s*Dropped\s*[—–-]\s*(.+)$`, multilínea) sobre los turnos del PO, y en `ceremonia/acta.py` la columna "Prioridad" y la línea de motivo para las Dropped en "Resultado por story". Hace pasar T028
- [X] T031 [US5] Escribir `ceremonias/prioritization.yaml`: `titulo: Prioritization`; "Propuesta de prioridades": partir de la prioridad de la Feature (contexto) y asignar a cada story en Draft su prioridad con `editar_story`; "Opiniones": el TA y el QE señalan dependencias técnicas que obligan a un orden; "Decisión": el PO pasa cada story a Prioritized o a Dropped con `cambiar_estado` y termina con una línea por story, `US-n: Prioritized, prioridad <p>` o `US-n: Dropped — <motivo>`. Agregar `prioritization` a `facilita` del SM. Hace pasar T029

**Checkpoint**: `equipo ceremonia prioritization` deja cada story en Prioritized o Dropped con prioridad.

---

## Phase 6: User Story 6 - Sprint Planning (Priority: P1)

**Goal**: con la compuerta evaluada desde el tablero, el SM crea el sprint con la capacity de la
configuración, el Dev Team toma stories (pull) sin pasarla y el sprint queda con su goal.

**Independent Test**: con participantes simulados, candidatas por encima y por debajo del umbral:
compuerta correcta en el contexto y el acta; tomas válidas registradas e inválidas rechazadas con su
motivo; comprometido ≤ capacity; goal registrado; sin nada en Ready, sprint vacío y acta que lo
explica.

### Tests para User Story 6 ⚠️

- [X] T032 [P] [US6] Escribir en `tests/test_compuerta.py` (nuevo) (research R11 y R12): `capacity(parametros)` = "`floor(integrantes_ejecucion × puntos_por_integrante × (100 − reserva) / 100)`" (4, 8, 25 → 24; 4, 8, 20 → 25); `evaluar_compuerta(stories, umbral)`: candidatas = no Dropped, listas = Ready, porcentaje, `cumplida` solo si "`porcentaje > umbral`" (90 % exacto no se cumple), 0 candidatas → "0 de 0" no cumplida, `faltan` con estado y criterios del DoR no cumplidos en el orden de prioridad; `sprint_a_crear(sprints_existentes, hoy, parametros)` → nombre `Sprint <n>`, inicio hoy, fin hoy + `duracion_sprint_dias` − 1, capacity
- [X] T033 [P] [US6] Agregar en `tests/test_motor_cadena.py` el paso `pull` (research R6, contracts/a2a-cadena.md §3): turnos en el orden de `participantes`, con el contexto `sprint` y `backlog` actualizados; `Tomo: US-n` de una story en Ready con story points que entra → turno `registro` al mismo agente con `Asigná US-n al sprint S-x con asignar_sprint y pasala a Committed con cambiar_estado.`; con `— excepción DoR: <motivo>` sobre una Refining con story points → registro con `Usá motivo_excepcion_dor: "<motivo>".`; rechazos con cada motivo del contrato (`no existe`, `no está en Ready`, `no tiene story points`, `no entra en lo que queda de capacity (quedan 3, tiene 5)`, `falta el motivo de la excepción DoR`, `ya está en el sprint`) en `corrida.rechazos_motor`, en `sprint.tomas` y en el siguiente turno del agente (`No se tomó US-n: <motivo>.`); termina cuando en una vuelta todos pasan, cuando ninguna candidata entra en lo que queda, o en `max_vueltas`; sin sprint de la corrida en el historial, el pull queda `no_ejecutado` y `sprint.incumplimientos` lo dice
- [X] T034 [P] [US6] Agregar en `tests/test_motor_cadena.py`: al terminar el Planning, `corrida.sprint` sale del tablero simulado (`ver_sprint`): id del `crear_sprint` aceptado en el historial de la corrida, capacity, comprometido, goal y stories con su excepción; si un agente asignó por fuera del pull y se superó la capacity, `capacity_superada` y el incumplimiento; sin goal, el incumplimiento "el sprint no tiene sprint goal"; la compuerta se calcula antes del primer turno, queda en `corrida.compuerta` y en el contexto de cada turno; con 0 stories en Ready, el Planning corre igual (entrada `features: true`) y deja el sprint sin stories (US6 escenario 9)
- [X] T035 [P] [US6] Agregar en `tests/test_agendas_cadena.py`: `ceremonias/planning.yaml` real carga con `participantes [sm, po, dev-ana, dev-bruno, qe, ta]`, entrada `features: true`, contexto `[features, requerimientos, fundamentos, backlog, compuerta, sprint]` y los siete pasos de research R13 en orden y con esos tipos y participantes (pull con `[dev-ana, dev-bruno, qe, ta]` y `max_vueltas: 3`), `max_turnos: 50`

### Implementation para User Story 6

- [X] T036 [US6] Implementar `ceremonia/compuerta.py` con `capacity`, `evaluar_compuerta` y `sprint_a_crear`, funciones puras. Hace pasar T032
- [X] T037 [US6] Implementar en `ceremonia/motor.py` el paso `pull` (validación de `Tomo: …` con patrón fijo, turnos de registro con `Turno.tipo="registro"` y de toma con `"pull"`, lectura de `ver_sprint` antes de cada validación), el cálculo de la compuerta al empezar si la agenda pide el contexto `compuerta` (con `parametros.umbral_compuerta`), `sprint.a_crear` con `sprint_a_crear`, la identificación del sprint de la corrida por el historial y la lectura final del sprint en `terminar()`; en `ceremonia/contexto.py` los bloques `## Compuerta` y `## Sprint` con los textos del contrato. Hace pasar T033 y T034
- [X] T038 [US6] Agregar en `ceremonia/acta.py` las secciones de `acta.md` "Compuerta" y "Sprint" (goal, capacity, comprometido, stories con excepción, tomas aceptadas y rechazadas, incumplimientos) (contracts/acta-cadena.md), con un caso en `tests/test_acta.py`
- [X] T039 [US6] Escribir `ceremonias/planning.yaml` (research R13): `titulo: Sprint Planning`; "Compuerta y faltantes": el SM informa el resultado del contexto y, si no se cumplió, le dice al PO qué stories y criterios faltan, el PO responde; "Creación del sprint": el SM crea el sprint con `crear_sprint` con exactamente el nombre, las fechas y la capacity del contexto; "Objetivo y candidatas": el PO presenta el objetivo y las candidatas en orden de prioridad; "Pull": texto del contrato; "Sprint goal, riesgos y dependencias": acuerdan el goal y registran riesgos y dependencias con `crear_registro`; "Registro del sprint goal": el SM lo registra con `editar_sprint`. Agregar `planning` a `facilita` del SM. Hace pasar T035

**Checkpoint**: `equipo ceremonia planning` crea un sprint con goal y comprometido ≤ capacity.

---

## Phase 7: User Story 1 - Disparar la cadena (Priority: P1) 🎯 MVP

**Goal**: un comando le pide al SM la cadena; el SM corre los eslabones de `cadena.yaml` en orden,
cada uno con su acta dentro de la carpeta de la cadena, y el comando muestra el avance.

**Independent Test**: con ceremonias simuladas, el runner corre los ocho eslabones en orden y sigue
ante timebox o sin candidatas; con el equipo de test y el modelo falso, el comando valida todo
antes de empezar y no hace nada si falta algo.

### Tests para User Story 1 ⚠️

- [X] T040 [P] [US1] Escribir `tests/test_cadena_config.py` (contracts/cadena-yaml.md): `ceremonias/cadena.yaml` real carga en `ConfigCadena` con los parámetros por defecto de data-model.md §1 y los ocho eslabones en el orden del contrato, Refinements con `max_turnos: 140` y `max_stories: 4`; cada error de la tabla del contrato con su mensaje, parametrizados ("`reserva` 20 a 25", "`umbral_compuerta` 0 a 100", capacity 0, último eslabón no `planning`, agenda inexistente o inválida con el número de eslabón, `vuelta` fuera de 1–2, `max_stories` en una ceremonia sin `por_story`, SM sin `facilita`), juntos en un solo `ErrorConfiguracion`; `aplicar_stories(config, n)` achica `max_stories_nuevas` y cada `max_stories`, sin agrandarlos; `titulo_eslabon` agrega `#n` solo a las ceremonias repetidas; `listar_ceremonias(raiz)` no incluye `cadena` (nombre reservado, contracts/cadena-yaml.md)
- [X] T041 [P] [US1] Escribir `tests/test_cadena.py` (nuevo) con `ceremonia_simulada` y `tablero_simulado`: el runner corre los eslabones en orden, cada uno con `vuelta`, los límites del eslabón y el id de la cadena; un eslabón `completa`, `timebox` o `sin_candidatas` no corta (FR-007); uno `interrumpida` corta: `estado: cortada`, los siguientes quedan `pendiente`; al terminar cada eslabón guarda `conteo` de `ver_resumen`; el documento de Fundamentos se copia a `actas/<id_cadena>/fundamentos.md` y pasa a los eslabones siguientes; `cadena.json` se escribe al empezar y al terminar cada eslabón; la corrida de cada eslabón queda en `actas/<id_cadena>/<id>/`; `max_fallidos_seguidos` llega a cada eslabón; Story Writing #2 recibe en `datos_contexto` el `pendiente` por story del acta del último Refinement terminado de la cadena (research R2)
- [X] T042 [P] [US1] Agregar en `tests/test_motor_cadena.py` (research R10): con `max_fallidos_seguidos=3`, tres turnos seguidos `sin_respuesta` o `falla` interrumpen la ceremonia con el motivo `el modelo dejó de responder (posible límite de uso del proveedor)`; un turno que habla o pasa reinicia la cuenta; sin el parámetro, la spec 003 no cambia
- [X] T043 [P] [US1] Escribir `tests/test_cadena_comando.py` (contracts/comando-cadena.md y a2a-cadena.md §1): validaciones locales con sus mensajes (sin acción, `--detener` con acción, `iniciar` sin `--requerimientos`, `--requerimientos` o `--stories` sin `iniciar`, archivo inexistente, no UTF-8, vacío, más largo que `MAX_CARACTERES_CONTEXTO`, `--stories` < 1, `cadena.yaml` inválida) sin hablar con el SM; con el SM de test: `iniciar` responde `Cadena iniciada: <id>`; errores del SM sin iniciar nada: sin Feature en el tablero, participantes caídos (unión de todos los eslabones), cadena o ceremonia en curso (y `equipo ceremonia` con una cadena en curso), un agente que no es el SM; `--detener` con y sin cadena en curso; `equipo ceremonia --detener` durante una cadena la deja cortada; el avance muestra `[n/7] <título> — empieza (<id>)`, los turnos como `equipo ceremonia` y `[n/7] <título> — <cómo terminó>`; código 0 al terminar, 1 si queda cortada; Ctrl+C solo deja de mostrar; `iniciar` responde con el id en menos de 5 segundos (plan, Performance Goals); `equipo ceremonia cadena` y la metadata `facilitar: cadena` se rechazan con `'cadena' no es una ceremonia. Para la cadena: uv run python -m equipo cadena iniciar --requerimientos <archivo>` sin iniciar nada

### Implementation para User Story 1

- [X] T044 [US1] Implementar en `ceremonia/cadena.py` la configuración: `Parametros`, `Eslabon`, `ConfigCadena` (inmutables), `cargar_cadena(raiz, equipo) -> ConfigCadena` con los mensajes de contracts/cadena-yaml.md (cada agenda con `cargar_agenda`), `aplicar_stories`, `titulo_eslabon`; `listar_ceremonias` en `ceremonia/agenda.py` excluye el nombre reservado `cadena`. Escribir `ceremonias/cadena.yaml` con el contenido del contrato (comentarios solo de proceso). Hace pasar T040
- [X] T044a [US1] Agregar `contexto: [features, requerimientos, fundamentos]` a `ceremonias/refinement.yaml` (research R4, contracts/agenda.md), sin tocar sus pasos. Tests: en `tests/test_agendas_cadena.py`, la agenda real carga con ese contexto; en `tests/test_motor_cadena.py`, en una corrida suelta (sin cadena: sin requerimientos ni fundamentos) el primer turno de cada agente muestra solo `## Features`, sin títulos ni líneas de los bloques sin datos, y en una corrida de cadena muestra los tres bloques. Después correr `uv run pytest tests/test_agenda.py`, `uv run pytest tests/test_motor.py`, `uv run pytest tests/test_ceremonia_comando.py` y `uv run pytest tests/test_ceremonia_punta_a_punta.py` (spec 003) y dejarlos en verde; si algún test de la spec 003 compara el texto completo de un turno, ajustar solo la expectativa del bloque de contexto nuevo, sin cambiar lo que prueba
- [X] T045 [US1] Implementar en `ceremonia/motor.py` el corte por `max_fallidos_seguidos` (en `corrida.limites`, `None` por defecto). Hace pasar T042
- [X] T046 [US1] Implementar en `ceremonia/cadena.py` el runner: `CorridaCadena`, `EslabonCorrido`, `Tramo` (data-model.md §4, mutables), `async correr_cadena(estado, config, correr_eslabon, tablero, al_cambiar)` que recorre los eslabones desde el primero no terminado, marca `en_curso`/`terminado`/`interrumpido`, guarda las corridas y el `conteo`, copia el documento de Fundamentos, le pasa a Story Writing #2 el `pendiente` por story leído del `acta.json` del último Refinement terminado, y deja `terminada` o `cortada` con el tramo cerrado; una cancelación cierra el tramo con su motivo y se vuelve a levantar. `escribir_acta_cadena(carpeta, estado, ocultar)` escribe por ahora solo `cadena.json` atómico (en `ceremonia/acta_cadena.py`, reusando `_reemplazar`); T050 le agrega `resumen.md`. Hace pasar T041
- [X] T047 [US1] Reorganizar `ceremonia/facilitador.py` (research R8): separar `preparar_corrida(nombre, vuelta, limites, carpeta_base, id_cadena)` de `correr(corrida)` para que la cadena pueda esperar cada eslabón; `en_curso` guarda una tarea que puede ser ceremonia o cadena, con su tipo e id (FR-008, mensajes del contrato); metadata `cadena` (`iniciar` con `requerimientos`, `requerimientos_archivo` y `stories`; `detener`) con las verificaciones de research R8: `cadena.yaml` y agendas válidas, participantes de todos los eslabones levantados, al menos una Feature (`listar_features`), requerimientos no vacíos; crea `actas/<id>_cadena/`, copia `requerimientos.md`, guarda la configuración en el estado, arranca `correr_cadena` en segundo plano con un tramo nuevo (proveedor y modelo) y responde enseguida. Agregar la lectura de esa metadata en `agente/servidor_a2a.py` y `agente/bucle.py` (`Pedido.cadena`, `requerimientos`, `requerimientos_archivo`) y `cadena` a `facilita` del SM; `rechazar_ceremonias` también rechaza `cadena` en los demás agentes; `facilitar('cadena')` (desde `equipo ceremonia cadena`) se rechaza con el mensaje de contracts/cadena-yaml.md, y `equipo ceremonia cadena` en `equipo/__main__.py` lo rechaza antes de hablar con el SM
- [X] T048 [US1] Agregar en `equipo/__main__.py` el subcomando `cadena` (`accion` opcional en `iniciar|continuar|descartar`, `--requerimientos`, `--stories`, `--detener`) con las validaciones locales y el avance: leer `cadena.json` con `leer_acta`, mostrar el inicio y el fin de cada eslabón y, mientras corre, los turnos del acta del eslabón en curso reutilizando `_mostrar_avance`; al final, el resumen corto del contrato y la ruta de `resumen.md`; mismos tiempos y manejo de SM caído y Ctrl+C que `seguir_avance`. Hace pasar T043

**Checkpoint**: en el proyecto de test, `equipo cadena iniciar --requerimientos <archivo>` corre los
ocho eslabones y deja una carpeta por eslabón dentro de `actas/<id>_cadena/`.

---

## Phase 8: User Story 7 - El acta de la cadena (Priority: P1)

**Goal**: `resumen.md` y `cadena.json` cuentan toda la cadena, con datos del tablero.

**Independent Test**: una cadena con ceremonias simuladas, cortada y continuada: el resumen tiene
cada sección de contracts/acta-cadena.md, coincide con el tablero simulado y no tiene secretos.

### Tests para User Story 7 ⚠️

- [X] T049 [P] [US7] Escribir `tests/test_acta_cadena.py` (nuevo): `armar_resumen(datos)` arma las secciones de contracts/acta-cadena.md ("Datos", "Eslabones" con ruta al acta de cada uno, "Evolución del backlog" con las columnas de los estados que tuvieron alguna story en el orden de `ESTADOS` más Total, "Compuerta", "Sprint", "Pendiente", "Tramos"); un eslabón interrumpido y después completo se muestra `interrumpida → completa al continuar`; proveedor o modelo distinto entre tramos agrega el aviso; una cadena cortada dice `cortada en el eslabón <n> (<motivo>)`; `escribir_acta_cadena` escribe `cadena.json` y `resumen.md` atómicos y con `ocultar` (una API key de prueba no aparece); `pendiente`, `compuerta` y `sprint` del resumen salen del tablero simulado aunque el acta del Planning diga otra cosa (FR-036)

### Implementation para User Story 7

- [X] T050 [US7] Implementar en `ceremonia/acta_cadena.py` `armar_resumen(datos) -> str` y completa `escribir_acta_cadena(carpeta, estado, ocultar)` de T046 con `resumen.md`; en `ceremonia/cadena.py`, al terminar o cortar: leer `compuerta` y `sprint` del acta del Planning y volver a leer del tablero las stories para `pendiente` (no Dropped y no comprometidas, con DoR faltante) y el sprint (`ver_sprint`); los avisos de proveedor y modelo. Se reescribe al cambiar el eslabón en curso, al terminar cada eslabón y al cerrar un tramo (FR-035). Hace pasar T049

**Checkpoint**: `resumen.md` permite entender la cadena en pocos minutos (SC-006).

---

## Phase 9: User Story 2 - Continuar la cadena otro día (Priority: P1)

**Goal**: una cadena cortada se continúa desde el eslabón siguiente al último terminado; se puede
descartar; si el SM se cerró de golpe, queda cortada.

**Independent Test**: con ceremonias simuladas, cortar en distintos eslabones y continuar: no se
repiten los terminados, el interrumpido se corre en una corrida nueva, los tramos quedan en el acta y
el resultado final en el tablero es el mismo que sin cortes (SC-002).

### Tests para User Story 2 ⚠️

- [X] T051 [P] [US2] Agregar en `tests/test_cadena.py`: cortar en el eslabón 0, 3 y 7 y continuar: no se vuelve a llamar a los terminados (SC-003); el interrumpido corre una corrida nueva y la anterior queda en `corridas` y en su carpeta; dos tramos con inicio, fin y motivo; el resultado final del tablero simulado es igual al de una cadena sin cortes con las mismas respuestas (SC-002); continuar usa la configuración y los requerimientos guardados aunque `ceremonias/cadena.yaml` haya cambiado; `buscar_pendiente(raiz)` encuentra la única cadena `cortada`; `cerrar_cadenas_en_curso(raiz)` pasa a `cortada` una `en_curso` con el motivo `el SM se cerró sin terminar` y fin igual al último momento registrado; una detención entre dos eslabones (cancelación después de que un eslabón terminó y antes de que empiece el siguiente) deja la cadena `cortada` sin ninguna corrida interrumpida, y al continuar arranca en el eslabón siguiente (caso borde de la spec)
- [X] T052 [P] [US2] Agregar en `tests/test_cadena_comando.py`: `continuar` responde `Cadena continuada: <id> (desde el eslabón <n>: <título>)` y sigue el avance; `continuar` y `descartar` sin pendiente dan `No hay ninguna cadena sin terminar.`; `iniciar` con una pendiente da el mensaje del contrato y no arranca; `descartar` deja `descartada` y después `iniciar` funciona; continuar una terminada no es posible (no es pendiente); al arrancar el SM con una cadena `en_curso` en `actas/`, la marca cortada y lo registra como aviso

### Implementation para User Story 2

- [X] T053 [US2] Implementar en `ceremonia/cadena.py` `buscar_pendiente`, `cerrar_cadenas_en_curso` y la continuación (tramo nuevo, desde el primer eslabón no terminado; un `interrumpido` vuelve a `en_curso` con una corrida nueva); en `ceremonia/facilitador.py` las acciones `continuar` y `descartar` con sus respuestas y errores, el rechazo de `iniciar` con pendiente y la llamada a `cerrar_cadenas_en_curso` al arrancar el SM (después de `cerrar_actas_en_curso`); en `equipo/__main__.py` `continuar` y `descartar`. Hace pasar T051 y T052

**Checkpoint**: una cadena cortada se continúa sin repetir eslabones.

---

## Phase 10: User Story 8 - Conocimiento de proceso de las nuevas ceremonias (Priority: P2)

**Goal**: cada rol sabe qué le toca en Fundamentos, Story Writing, Prioritization y Planning.

**Independent Test**: los documentos existen, solo describen proceso y cada rol sigue bajo
`MAX_CARACTERES_CONOCIMIENTO`.

### Tests para User Story 8 ⚠️

- [X] T054 [P] [US8] Agregar en `tests/test_conocimiento.py`: cada rol tiene los documentos de research R22 (`fundamentos-<rol>.md` para ta, qe, po y sm; `story-writing-<rol>.md` y `prioritization-<rol>.md` para po, ta, qe y sm; `planning-<rol>.md` para todos); el test de sala limpia también recorre `ceremonias/cadena.yaml`, las agendas nuevas y los documentos nuevos (FR-039); el total de cada rol sigue ≤ 12000 caracteres

### Implementation para User Story 8

- [X] T055 [P] [US8] Escribir `roles/ta/conocimiento/` y `roles/qe/conocimiento/`: `fundamentos-`, `story-writing-`, `prioritization-` y `planning-<rol>.md` (unos 1500 caracteres cada uno): qué hace el rol en cada ceremonia, qué herramientas usa y qué no le corresponde; el TA registra lo que no sabe como pregunta o riesgo; el QE revisa testeabilidad; en el pull, el formato `Tomo: US-n`. Solo proceso
- [X] T056 [P] [US8] Escribir `roles/po/conocimiento/` y `roles/sm/conocimiento/` con los mismos cuatro documentos (PO: partir la Feature, formato del equipo, máximo de stories, prioridad derivada de la Feature, líneas de decisión de la Prioritization, objetivo del sprint; SM: facilitar, compuerta, crear el sprint con los datos del contexto, registrar el goal) y `roles/dev/conocimiento/planning-dev.md` (pull hasta la capacity, excepción DoR solo con motivo). Si algún rol pasa el límite, achicar los textos (también los existentes) antes que subirlo. Hace pasar T054

**Checkpoint**: los seis agentes arrancan con su conocimiento bajo el límite.

---

## Phase 11: Polish y prueba final

**Purpose**: punta a punta, script de prueba del usuario, documentación y parada.

- [X] T057 Escribir `tests/guiones/cadena.yaml` (guion del modelo falso para los seis agentes, textos propios: Fundamentos con documento, Story Writing #1 con 2 stories, Prioritization que aprueba las dos con prioridad (el Dropped se prueba en T028), Refinement que deja una en Ready y otra en Refining, Story Writing #2 que la corrige, Refinement #2 que la deja en Ready, Planning con dos tomas, un riesgo registrado con `crear_registro` y el goal). En el **primer tramo** el guion no tiene respuestas para el paso "Aclaración" del Refinement #1, así que el modelo falso falla y los 6 turnos seguidos quedan `falla` y cortan la cadena por R10 en un eslabón fijo; para el **segundo tramo** se vuelven a levantar los agentes con el guion completo (como al día siguiente). `tests/test_cadena_punta_a_punta.py`: tablero real y seis agentes en hilos, cadena con `--stories 2`, cortada así y continuada; comprobar que el corte fue en el Refinement #1 con el motivo de R10 y que al continuar no se repiten los eslabones 0 a 2; comprobar actas de todos los eslabones, `fundamentos.md`, ningún cambio del tablero en el historial de Fundamentos (FR-018), compuerta, sprint con goal y comprometido ≤ capacity, el riesgo del Planning en el tablero (FR-032), `resumen.md` coincidente con el tablero, historial del tablero filtrado por cada ceremonia, sin secretos
- [X] T058 [P] Escribir `scripts/recorrido_cadena.py` (research R23, siguiendo `scripts/recorrido_ceremonia.py`): copia del tablero, reinicio, carga de `scripts/datos/feature-prueba.md`, levantar el equipo, `equipo cadena iniciar --requerimientos scripts/datos/requerimientos-prueba.md --stories 2` con el avance; `--continuar` para seguir una cortada; al final comprueba actas de todos los eslabones, `fundamentos.md`, compuerta evaluada, sprint con goal, comprometido ≤ capacity y que la API key del `.env` no aparece en ningún archivo de la carpeta; detiene todo al terminar, también si falla. Si se corta por cuota, dice cómo continuar
- [X] T059 [P] Actualizar `docs/diseno.md` con la cadena (eslabones, compuerta, continuación) y los comandos nuevos, sin dominio de la Feature
- [X] T060 Correr `uv run ruff check .` y `uv run pytest` completos; corregir hasta verde (incluidas las specs 001 a 003). Revisar con quickstart.md §3 que lo que se puede probar con el modelo falso funciona
- [ ] T061 **Parada**: avisar al usuario que la spec está lista para la prueba final con Gemini (`uv run python scripts/recorrido_cadena.py`, quickstart.md §4) y esperar su resultado. Claude no ejecuta la prueba

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias.
- **Foundational (Phase 2)**: depende de Setup; bloquea todas las stories.
- **User Stories (Phases 3–10)**: dependen de Foundational y entre sí según la tabla.
- **Polish (Phase 11)**: depende de todas las stories.

### User Story Dependencies

| Story | Depende de | Motivo |
| --- | --- | --- |
| US3 (Fundamentos) | Foundational | Paso `documento` y contexto |
| US4 (Story Writing) | Foundational; T019 (`features: true`) | Usa el criterio de entrada nuevo |
| US5 (Prioritization) | US4 (T026: resultados sin `por_story`) | Comparte el armado de resultados |
| US6 (Planning) | US4 (T026) | Resultados y lecturas nuevas del tablero |
| US1 (disparo de la cadena) | US3, US4, US5, US6 | `cadena.yaml` valida las cuatro agendas; el runner las encadena |
| US7 (acta de la cadena) | US1 | Escribe el estado del runner |
| US2 (continuar) | US1, US7 | Continúa el estado y actualiza el resumen |
| US8 (conocimiento) | Foundational | Independiente del motor |

Orden recomendado: US3 → US4 → US5 → US6 → US1 → US7 → US2 → US8. T044a (contexto del Refinement) necesita T014, T015 y T021.

### Within Each User Story

- Tests primero; tienen que fallar antes de implementar. Se marcan terminados cuando pasan.
- `ceremonia/motor.py`, `ceremonia/facilitador.py`, `ceremonia/acta.py`, `ceremonia/cadena.py`,
  `roles/sm/agente.yaml`, `tests/test_motor_cadena.py`, `tests/test_agendas_cadena.py`,
  `tests/test_cadena.py` y `tests/test_cadena_comando.py` los tocan varias tareas: entre ellas van
  en secuencia.

### Parallel Opportunities

- Setup: T001–T003 en paralelo.
- Foundational: T004, T006, T007, T009 y T013 en paralelo (archivos distintos); después T005,
  T008, T010, T011, T012, T014 y T015.
- Dentro de cada story, los tests marcados [P] en paralelo.
- US6: T032 y T036 (compuerta) se pueden adelantar apenas termina Foundational.
- US8 completa en paralelo con US3–US2 (T054, T055, T056).
- Polish: T058 y T059 en paralelo con T057.

---

## Parallel Example: después de Foundational

```text
Task: "T016 paso documento en tests/test_motor_cadena.py (US3)"
Task: "T032 tests/test_compuerta.py (US6)"
Task: "T054 tests/test_conocimiento.py (US8)"
```

## Parallel Example: User Story 1

```text
Task: "T040 tests/test_cadena_config.py"
Task: "T041 tests/test_cadena.py"
Task: "T043 tests/test_cadena_comando.py"
```

---

## Implementation Strategy

### MVP First

1. Phase 1 y Phase 2.
2. US3 → US4 → US5 → US6: las cuatro ceremonias nuevas, cada una disparable suelta.
3. US1: la cadena completa desde un comando (MVP de la spec).
4. **Parar y validar**: en el proyecto de test, `equipo cadena iniciar` con el modelo falso deja
   una carpeta con las ocho actas.

### Entrega incremental

1. Foundational → agendas con contexto.
2. US3 a US6 → cada ceremonia nueva probada sola.
3. US1 → la cadena corre de punta a punta.
4. US7 → el resumen de la cadena.
5. US2 → cortar y continuar (necesario para la cuota diaria).
6. US8 → conocimiento de los roles.
7. Polish y parada para la prueba del usuario antes de la spec 005.

---

## Notes

- [P] = archivos distintos, sin dependencias pendientes.
- [USn] mapea cada tarea a su story para trazabilidad.
- T061 es una parada: Claude no ejecuta la prueba con Gemini.
- Fuera de alcance (no implementar ni "de paso"): Daily, Demo, Review y Retrospective; la
  ejecución del sprint (Building en adelante); tareas dentro de una story; eventos del ART
  (PI Planning); validación de agentes y comparación del experimento (spec 005); corregir las
  debilidades de `docs/debilidades-agentes.md` (spec 005); cambios en las reglas del tablero.
- Commit después de cada fase o grupo lógico, cuando el usuario lo pida.
