---

description: "Lista de tareas de la spec 001: tablero MCP con almacenamiento local"
---

# Tasks: Tablero del equipo (servidor MCP con almacenamiento local)

**Input**: Documentos de diseño de `specs/001-tablero-mcp/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ (herramientas-mcp.md,
comandos-admin.md, configuracion.md), quickstart.md

**Tests**: SÍ se incluyen. La constitución (principio VI) exige que cada requisito funcional
tenga al menos un test y que los casos salgan de los criterios de aceptación. Esta spec no usa
LLM, así que no hace falta el LLM falso. Los tests de cada story se escriben primero y tienen que
fallar antes de implementar.

**Organization**: tareas agrupadas por user story para implementarlas y probarlas por separado.

## Format: `[ID] [P?] [Story] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: user story a la que pertenece (US1…US9)

## Convenciones para todas las tareas

- Código en español sin acentos ni ñ; estados en inglés exactamente como en `ESTADOS`; mensajes
  al agente y al usuario en español, con el formato de los ejemplos de
  [contracts/herramientas-mcp.md](contracts/herramientas-mcp.md#ejemplos-de-mensajes).
- Archivos siempre con `encoding="utf-8"`. Sin dependencias fuera de `mcp`, `pyyaml`, `pytest`,
  `ruff` (research R10).
- Funciones y datos; clases solo `Almacen` (`typing.Protocol`), `AlmacenSqlite`, la excepción
  `Rechazo` y el dataclass `Identidad` (plan, Complexity Tracking).
- Orden de validación de cada pedido (data-model.md): identidad → formato de ceremonia →
  elemento existente → estado final (Done/Dropped) → rol autorizado → valores permitidos →
  condiciones. Se informa el primer motivo que falla; en condiciones de transición se listan
  todas las que faltan.
- Cada operación aceptada genera **una** entrada de historial con todos sus cambios; cada
  rechazo hace `ROLLBACK` y se registra en una transacción nueva (research R6).
- Una tarea no está terminada si `uv run pytest` no está en verde.

---

## Phase 1: Setup (infraestructura compartida)

**Purpose**: inicializar el proyecto Python con uv y los archivos de configuración.

- [X] T001 Crear `pyproject.toml` en la raíz (proyecto `scrum-agentico`, `requires-python = ">=3.13"`, paquete `tablero`) y agregar dependencias con `uv add mcp pyyaml` y `uv add --dev pytest ruff`; confirmar que se genera `uv.lock` y que `uv sync` funciona
- [X] T002 Configurar Ruff (`line-length = 100`, `target-version = "py313"`, reglas `E`, `F`, `I`, `UP`, `B`) y pytest (`testpaths = ["tests"]`) en la sección `[tool.*]` de `pyproject.toml`
- [X] T003 [P] Agregar `datos/` al final de `.gitignore` (base `datos/tablero.db` y copias en `datos/copias/`)
- [X] T004 [P] Crear `config/sistema.yaml` exactamente como en [contracts/configuracion.md](contracts/configuracion.md) (`tablero.host: 127.0.0.1`, `puerto: 8100`, `base_datos: datos/tablero.db`, `copias: datos/copias`)
- [X] T005 [P] Crear `config/equipo.yaml` con los seis agentes del contrato: `sm`/Scrum Master/SM, `po`/Product Owner/PO, `ta`/Tech Architect/TA, `qe`/Quality Engineer/QE, `dev-ana`/Dev Ana/Dev, `dev-bruno`/Dev Bruno/Dev
- [X] T006 Crear el esqueleto del paquete: `tablero/__init__.py` (vacío) y módulos vacíos `tablero/reglas.py`, `tablero/almacen.py`, `tablero/almacen_sqlite.py`, `tablero/servicio.py`, `tablero/configuracion.py`, `tablero/servidor_mcp.py`, `tablero/admin.py`; y `tests/conftest.py` vacío. Verificar `uv run pytest` (0 tests) y `uv run ruff check .`

---

## Phase 2: Foundational (prerrequisitos que bloquean todas las stories)

**Purpose**: constantes del proceso, configuración e identidad, almacén completo, esqueleto del
servicio con transacciones e historial, esqueleto del servidor MCP y de la CLI de
administración, y fixtures de test.

**⚠️ CRITICAL**: ninguna user story puede empezar hasta terminar esta fase.

- [X] T007 [P] Definir en `tablero/reglas.py` las constantes de data-model.md: `ESTADOS` (tupla en este orden: "Draft", "Prioritized", "Refining", "Ready", "Committed", "Building", "To Test", "Testing", "Verified", "Done", "Dropped"), `ESTADOS_FINALES = {"Done", "Dropped"}`, `ESTADOS_COMPROMETIDOS = {"Committed", "Building", "To Test", "Testing", "Verified", "Done"}`, `ROLES = ("PO", "SM", "TA", "QE", "Dev")`, `DEV_TEAM = {"TA", "QE", "Dev"}`, `PRIORIDADES = {1: "1-Critical", 2: "2-High", 3: "3-Medium", 4: "4-Low", 5: "5-Very Low"}` con `PRIORIDAD_POR_DEFECTO = 3`, `STORY_POINTS = (1, 2, 3, 5, 8, 13, 21)`, `RIESGOS = {1: "1-High", 2: "2-Medium", 3: "3-Low"}`, `TIPOS_STORY = ("Business", "Enabler")`, `TIPOS_REGISTRO = ("riesgo", "dependencia", "action item")`, `CRITERIOS_DOR = range(1, 11)` y `DUENOS_DOR` (5 → {QE}, 7 → {TA}, 8 → {QE}, 10 → {SM}; 1–4, 6, 9 → {SM} ∪ DEV_TEAM)
- [X] T008 [P] Escribir `tests/test_configuracion.py`: `sistema.yaml` válido; falta `host` o `puerto` → error que dice qué falta; `puerto` no entero o fuera de 1024–65535 → error; `equipo.yaml` con `id` repetido → error; `rol` fuera de {PO, SM, TA, QE, Dev} → error; `id: usuario` → error (reservado); `resolver_identidad` con `X-Agente` válido devuelve id, nombre y rol; sin encabezado → motivo "no se indicó qué agente lo hace"; id desconocido → motivo con el id; encabezados en minúscula/mayúscula indistinta; `validar_ceremonia` acepta `2026-11-13_10-00-00_refinement` y rechaza `refinement`, `2026-11-13_refinement` y mayúsculas. Usar archivos en `tmp_path`
- [X] T009 Implementar `tablero/configuracion.py`: `@dataclass(frozen=True) Identidad(agente: str, nombre: str, rol: str)`; `IDENTIDAD_USUARIO = Identidad("usuario", "Usuario", "Usuario")`; `cargar_sistema(ruta) -> dict` y `cargar_equipo(ruta) -> dict[str, Identidad]` con `yaml.safe_load` y las validaciones de [contracts/configuracion.md](contracts/configuracion.md) (levantan `ValueError` con mensaje en español); `resolver_identidad(encabezados: Mapping[str, str], equipo) -> Identidad | str` (devuelve la identidad o el motivo del rechazo; lee `x-agente` sin distinguir mayúsculas); `validar_ceremonia(valor: str | None) -> str | None` con la expresión `^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[a-z0-9-]+$` (research R3). Hace pasar T008
- [X] T010 [P] Definir en `tablero/almacen.py` el `Protocol` `Almacen` sin nombrar tablas ni SQL (FR-005): `transaccion()` (administrador de contexto: todo o nada); `siguiente_id(prefijo: str) -> str` para `F`, `US`, `S`, `R`; Features: `agregar_feature`, `obtener_feature`, `listar_features`, `existe_feature_con_titulo`; Stories: `agregar_story`, `obtener_story`, `listar_stories(estado, feature, sprint)`, `actualizar_story(id, cambios: dict)`, `contar_por_estado() -> dict[str, int]`; DoR: `guardar_dor(resultado)` (reemplaza el del mismo criterio), `obtener_dor(story) -> list`, `borrar_dor(story)`; Registros: `agregar_registro`, `obtener_registro`, `listar_registros(story)`, `actualizar_registro`; Sprints: `agregar_sprint`, `obtener_sprint`, `listar_sprints`, `actualizar_sprint`; Historial: `agregar_historial(entrada)`, `listar_historial(story, ceremonia)`; Administración: `vaciar()` (borra todo y vuelve los contadores a cero) y `copiar(destino: Path)`. Todos los datos como `dict` con los nombres de campo de data-model.md
- [X] T011 Implementar `AlmacenSqlite(ruta: str)` en `tablero/almacen_sqlite.py` cumpliendo `Almacen`: crea la carpeta padre si no existe; esquema creado al abrir si no existe (`features`, `stories`, `dor` con clave (story, criterio), `registros`, `sprints`, `historial` con `id INTEGER PRIMARY KEY AUTOINCREMENT` y `cambios`/`pedido` en JSON, `contadores`); conexión con `isolation_level=None`, `timeout=5`, `row_factory=sqlite3.Row`; `transaccion()` hace `BEGIN IMMEDIATE` … `COMMIT`/`ROLLBACK` y admite anidamiento (si ya hay transacción abierta, no abre otra); con `ruta == ":memory:"` mantiene una única conexión durante toda la vida del objeto (si no, los datos se pierden); en archivo, una conexión por transacción (research R6). Booleanos guardados como 0/1 y devueltos como `bool`. Los métodos de lectura llamados fuera de `transaccion()` abren su propia conexión de solo lectura (sin `BEGIN IMMEDIATE`) y la cierran al terminar; dentro de una transacción usan la conexión de esa transacción. `listar_stories` ordena por prioridad y luego por número de id (`US-2` antes que `US-10`). `copiar` usa `sqlite3.Connection.backup`. `contar_por_estado` devuelve los 11 estados, con 0 si no hay
- [X] T012 Implementar el núcleo de `tablero/servicio.py`: `class Rechazo(Exception)` con el mensaje en español; `ahora() -> str` (`datetime.now().astimezone().isoformat(timespec="seconds")`, research R8); `ejecutar(almacen, identidad, ceremonia, accion, pedido, elemento, operacion)` que abre `almacen.transaccion()`, llama a `operacion()` que devuelve `(resultado, cambios: list[{campo, antes, despues}])`, agrega una entrada de historial aceptada (`momento`, `agente`, `rol`, `ceremonia`, `elemento`, `accion`, `cambios`, `pedido`, `resultado="aceptado"`, `intervencion_humana = identidad == IDENTIDAD_USUARIO`) y confirma; si `operacion` levanta `Rechazo`, hace `ROLLBACK`, registra en una transacción nueva una entrada `resultado="rechazado"` con `cambios=[]` y `motivo_rechazo` igual al mensaje, y vuelve a levantar el `Rechazo`; `registrar_rechazo(almacen, agente, rol, ceremonia, accion, pedido, motivo, elemento=None)` que agrega en su propia transacción una entrada `resultado="rechazado"` (la usan `ejecutar`, `leer` y los rechazos de identidad, con agente = valor recibido o `"(sin identidad)"` y rol vacío); `leer(almacen, identidad, ceremonia, accion, pedido, operacion)` para las consultas: llama a `operacion()` y devuelve su resultado **sin** registrar nada si sale bien; si levanta `Rechazo`, llama a `registrar_rechazo` con la identidad y la ceremonia del pedido y vuelve a levantarlo (FR-028: un id inexistente puede indicar que el agente lo inventó); helpers `exigir_story(almacen, id)` (rechazo "No existe la story US-n."), `exigir_no_final(story)` (mensaje de estado final del contrato), `exigir_rol(identidad, roles, que)` (mensaje que dice qué rol puede hacerlo y cuál es el del que llama)
- [X] T013 Escribir `tests/conftest.py`: fixture `almacen` (`AlmacenSqlite(":memory:")` nuevo por test); fixture `equipo` con las seis `Identidad` de T005 y atajos `po`, `sm`, `ta`, `qe`, `dev_ana`, `dev_bruno`; helpers que escriben directo con el almacén, sin pasar por reglas, para sembrar estado en cualquier story: `sembrar_feature(almacen, titulo="Feature de prueba") -> "F-n"`, `sembrar_sprint(almacen, capacity=20) -> "S-n"`, `sembrar_story(almacen, feature, estado="Draft", **campos) -> "US-n"`, `sembrar_dor_completo(almacen, story)` (10 criterios cumplidos con motivo); `historial(almacen, story=None)` que devuelve las entradas. Textos de prueba propios (sala limpia: no leer `experimento/`)
- [X] T014 Implementar el esqueleto de `tablero/servidor_mcp.py`: `crear_servidor(almacen, equipo) -> MCPServer` (`mcp.server.mcpserver`, SDK `mcp>=2.3.0,<3`) (nombre "tablero", instrucciones en español que hablan de "el tablero", sin mencionar bases ni archivos); helper `contexto(ctx, almacen, equipo, accion, pedido) -> tuple[Identidad, str | None]` que lee los encabezados de `ctx.headers`, resuelve `X-Agente` con `resolver_identidad` y valida `X-Ceremonia` con `validar_ceremonia`; si falla, llama a `servicio.registrar_rechazo` y levanta `servicio.Rechazo` con el mensaje del contrato ("Pedido rechazado: no se indicó qué agente lo hace. El programa del agente tiene que enviar su identidad."); helper `llamar(ctx, almacen, equipo, accion, funcion, respuesta, **params)` que convierte `Rechazo` en `CallToolResult(is_error=True)` con el mensaje tal cual (resultado con `isError: true`; no se usa `ToolError` porque el SDK 2.x le antepone "Error executing tool <nombre>:" en inglés, ver research R4); `main()` que reconfigura `sys.stdout`/`sys.stderr` a UTF-8, carga `config/sistema.yaml` y `config/equipo.yaml`, abre `AlmacenSqlite(base_datos)`, imprime `"Tablero escuchando en http://<host>:<puerto>/mcp"` y corre con transporte `streamable-http` en host y puerto de la configuración; `if __name__ == "__main__": main()`. Las herramientas se agregan en cada story
- [X] T015 Implementar el esqueleto de `tablero/admin.py`: `main(argv: list[str] | None = None, *, sistema: dict | None = None) -> int` con `argparse` y subcomandos (se agregan en US1 y US9); reconfigura stdout/stderr a UTF-8; si `sistema` es `None` carga `config/sistema.yaml`; abre `AlmacenSqlite(sistema["tablero"]["base_datos"])`; convierte `Rechazo`/`ValueError` en mensaje a stderr y código 1; argparse inválido → código 2 ([contracts/comandos-admin.md](contracts/comandos-admin.md)); `if __name__ == "__main__": sys.exit(main())`
- [X] T016 Agregar en `tests/conftest.py` la fixture `servidor` para tests de punta a punta (research R9): crea `AlmacenSqlite` sobre un archivo en `tmp_path`, levanta `crear_servidor(...).streamable_http_app()` con `uvicorn` en un hilo en `127.0.0.1` y un puerto libre, espera a que responda y lo apaga al terminar; y el helper async `llamar(url, herramienta, argumentos, agente=None, ceremonia=None)` que usa `mcp.Client(streamable_http_client(url, http_client=httpx2.AsyncClient(headers=...)))` con los encabezados `X-Agente`/`X-Ceremonia` y `Client.call_tool`, devolviendo el resultado (con `isError`). Tests async con `@pytest.mark.anyio`

**Checkpoint**: base lista; `uv run pytest` en verde (tests de configuración). Las stories pueden empezar.

---

## Phase 3: User Story 1 - Cargar la Feature de entrada (Priority: P1) 🎯 MVP

**Goal**: el usuario carga la Feature desde un Markdown con un comando; los agentes la leen y no
pueden crearla, editarla ni borrarla.

**Independent Test**: `uv run python -m tablero.admin cargar-feature <archivo>` muestra `F-1`;
`listar_features`/`ver_feature` por MCP la devuelven con título, descripción y prioridad.

### Tests para User Story 1 ⚠️

- [X] T017 [P] [US1] Escribir en `tests/test_admin.py` los tests de `cargar-feature` llamando a `admin.main([...], sistema=<rutas en tmp_path>)` y usando `capsys`: archivo válido → código 0, salida `Feature F-1 cargada: "<título>" (prioridad 3).`, título = primera línea, descripción = texto completo (escenario 1); primera línea `# Título` → título sin `#` ni espacios (edge case); `--prioridad 2` se guarda; `--prioridad 7` → código distinto de 0; archivo inexistente, vacío o no UTF-8 → código 1 con mensaje que explica el problema y tablero sin Features (escenario 4); mismo título dos veces → código 1, mensaje "ya existe una Feature con ese título" que sugiere reiniciar el tablero, y una sola Feature (escenario 5, FR-007); una segunda Feature con **otro** título se carga bien como `F-2` (edge case); la entrada queda en el historial con `intervencion_humana` verdadero
- [X] T018 [P] [US1] Escribir en `tests/test_servidor_mcp.py` (con la fixture `servidor`): con una Feature sembrada, cada uno de los seis agentes llama a `listar_features` y `ver_feature` y ve `id`, `titulo`, `descripcion`, `prioridad` (escenario 2); `list_tools` no contiene ninguna herramienta para crear, editar o borrar Features y llamar a `crear_feature` da error (escenario 3, FR-008); sin `X-Agente` → `isError` con el mensaje de identidad del contrato y el rechazo queda en el historial con agente `"(sin identidad)"` (FR-001, FR-028); `X-Agente: intruso` → rechazo que nombra el id; `X-Ceremonia` con formato inválido → rechazo; `ver_feature` con `F-99` → error "no existe"

### Implementation para User Story 1

- [X] T019 [US1] Implementar en `tablero/servicio.py`: `cargar_feature(almacen, texto: str, prioridad: int = 3) -> dict` (identidad `IDENTIDAD_USUARIO`, vía `ejecutar`, accion `cargar_feature`): rechaza texto vacío o solo espacios, prioridad fuera de 1–5 (listando los valores válidos), título repetido con "Ya existe una Feature con el título \"…\". Si querés empezar de nuevo, reiniciá el tablero."; título = primera línea sin `#` iniciales ni espacios; id con `siguiente_id("F")`; `creada = ahora()`. Y `listar_features(almacen, identidad, ceremonia)` y `ver_feature(almacen, identidad, ceremonia, feature)` (rechazo si no existe), ambas vía `leer` (accion `listar_features` / `ver_feature`): las lecturas aceptadas no se registran; las rechazadas sí, con agente, rol y ceremonia (FR-028)
- [X] T020 [US1] Agregar el subcomando `cargar-feature archivo [--prioridad N]` en `tablero/admin.py` (choices 1–5, por defecto 3): lee el archivo con `encoding="utf-8"` (mensajes en español para inexistente, vacío y `UnicodeDecodeError`), llama a `servicio.cargar_feature` e imprime `Feature F-n cargada: "<título>" (prioridad N).` Hace pasar T017
- [X] T021 [US1] Registrar en `tablero/servidor_mcp.py` las herramientas `listar_features()` y `ver_feature(feature: str)` con descripciones en español ("Lista las Features del tablero. La usan todos los roles."), resolviendo identidad con `contexto(ctx)` antes de leer. Forma de respuesta de **todas** las herramientas de lectura (la siguen T029, T045 y T051): un objeto `{"mensaje": "<qué se devuelve, en español>", "<datos>": ...}`, p. ej. `{"mensaje": "Hay 1 Feature en el tablero.", "features": [...]}` y `{"mensaje": "Feature F-1.", "feature": {...}}`, nunca una lista suelta (contrato: "Éxito"). Hace pasar T018

**Checkpoint**: US1 funcional y probada sola: cargar la Feature y leerla por MCP.

---

## Phase 4: User Story 2 - Crear user stories (Priority: P1)

**Goal**: el PO crea stories vinculadas a una Feature; quedan en Draft con id `US-n`.

**Independent Test**: como `po`, `crear_story` en `F-1` devuelve `US-1` en Draft con prioridad 3.

### Tests para User Story 2 ⚠️

- [X] T022 [P] [US2] Escribir en `tests/test_servicio_stories.py` los escenarios de US2: PO crea con título, descripción y AC → Draft, Feature vinculada, prioridad 3, `US-1` y luego `US-2` (escenario 1, FR-009, FR-012); con `tipo="Enabler"` e `informacion_sensible=True` se guardan (escenario 2, FR-011); `tipo="Otro"` → rechazo que lista "Business, Enabler"; sin título / sin descripción / sin AC (vacío o solo espacios) → rechazo que nombra el campo y no se crea nada (escenario 3, FR-010); SM, TA, QE y Dev → rechazo "solo el PO puede crear stories" (escenario 4); Feature `F-99` → rechazo que lo dice (escenario 5); cada rechazo deja la base sin stories y una entrada `rechazado` en el historial (FR-006, FR-028); una story pasada a Dropped no libera su número: crear `US-1` y `US-2`, pasar `US-2` a Dropped con `almacen.actualizar_story("US-2", {"estado": "Dropped"})` (sin `cambiar_estado`, que es de US4) y verificar que la siguiente creada es `US-3` (FR-012)
- [X] T023 [P] [US2] Agregar a `tests/test_servidor_mcp.py`: `dev-ana` llama a `crear_story` → `isError` con "solo el PO"; `po` → respuesta con `mensaje` y la story `US-1` en Draft

### Implementation para User Story 2

- [X] T024 [US2] Implementar `crear_story(almacen, identidad, ceremonia, feature, titulo, descripcion, criterios_aceptacion, tipo=None, informacion_sensible=False) -> dict` en `tablero/servicio.py` vía `ejecutar` (accion `crear_story`), en el orden de validación: Feature existente → rol PO → valores (`tipo` en `TIPOS_STORY` o `None`) → campos obligatorios no vacíos ("Falta el título.", etc.). Crea la story con `estado="Draft"`, `prioridad=3`, `story_points`/`riesgo`/`sprint`/`asignada_a` vacíos, `bloqueada=False`, `excepcion_dor=False`, `creada`/`actualizada = ahora()`; la entrada de historial lista los campos creados. Hace pasar T022
- [X] T025 [US2] Registrar la herramienta `crear_story(feature, titulo, descripcion, criterios_aceptacion, tipo: str | None = None, informacion_sensible: bool = False)` en `tablero/servidor_mcp.py` con descripción "Crea una user story en Draft vinculada a una Feature. Solo la usa el PO." y respuesta `{"mensaje": "Story US-n creada en Draft.", "story": {...}}`. Hace pasar T023

**Checkpoint**: US1 y US2 funcionan solas.

---

## Phase 5: User Story 3 - Consultar el tablero (Priority: P1)

**Goal**: cualquier rol lista stories con filtros, ve el detalle y el resumen por estado.

**Independent Test**: con stories sembradas en varios estados, Features y sprints, `listar_stories`
con filtros combinados, `ver_story` y `ver_resumen` devuelven lo esperado.

### Tests para User Story 3 ⚠️

- [X] T026 [P] [US3] Agregar a `tests/test_servicio_stories.py` (stories sembradas con `sembrar_story`): filtros por estado, Feature y sprint, solos y combinados, devuelven solo las que cumplen todos, ordenadas por prioridad (1 primero) y luego por número de id (escenario 1, FR-013); sin filtro de estado, las stories de una Feature incluyen las Dropped y las Done, cada una con su `estado` (escenario 2, FR-013a); `ver_story` devuelve todos los campos del objeto `story` del contrato más `dor` (lista por criterio), `registros` e `historial` (escenario 3, FR-014); `excepcion_dor` y `motivo_excepcion_dor` aparecen en listado y detalle (FR-018a); `ver_resumen` devuelve los 11 estados con 0 donde no hay y el total (escenario 4, FR-015); `ver_story("US-99")` → rechazo "No existe la story US-99." (escenario 5); estado de filtro inválido → rechazo que lista los estados válidos
- [X] T027 [P] [US3] Agregar a `tests/test_servidor_mcp.py`: `qe` llama a `listar_stories` con `feature="F-1"` y a `ver_resumen`; ambos responden sin error y con los datos sembrados

### Implementation para User Story 3

- [X] T028 [US3] Implementar en `tablero/servicio.py`, todas vía `leer` (las rechazadas quedan en el historial, FR-028): `listar_stories(almacen, identidad, ceremonia, estado=None, feature=None, sprint=None) -> list[dict]` (valida `estado` contra `ESTADOS`), `ver_story(almacen, identidad, ceremonia, story) -> dict` (story + `dor` ordenado por criterio + `registros` + `historial` de esa story) y `ver_resumen(almacen, identidad, ceremonia) -> dict` (`por_estado` con los 11 estados en el orden de `ESTADOS` y `total`). Hace pasar T026
- [X] T029 [US3] Registrar en `tablero/servidor_mcp.py` las herramientas `listar_stories(estado: str | None = None, feature: str | None = None, sprint: str | None = None)`, `ver_story(story: str)` y `ver_resumen()`, todas con identidad obligatoria, descripción "La usan todos los roles" y la forma de respuesta fijada en T021. Hace pasar T027

**Checkpoint**: US1–US3 funcionan solas.

---

## Phase 6: User Story 4 - Mover stories de estado según el rol (Priority: P1)

**Goal**: el tablero aplica solo las transiciones de la tabla, por el rol indicado y con sus
condiciones (principio II, NO NEGOCIABLE).

**Independent Test**: la matriz completa 11 × 11 × 5 (605 casos) en `tests/test_reglas.py`, y los
escenarios 1–10 en el servicio.

### Tests para User Story 4 ⚠️

- [X] T030 [P] [US4] Escribir en `tests/test_reglas.py` la matriz completa de transiciones con `pytest.mark.parametrize` sobre `ESTADOS × ESTADOS × ROLES` (605 casos) contra una tabla esperada **escrita a mano en el test** (no importada de `reglas.py`): Draft→Prioritized PO; Prioritized→Refining PO; Refining→Ready SM/TA/QE/Dev; Ready→Committed TA/QE/Dev; Refining→Committed TA/QE/Dev; Committed→Building Dev; Building→To Test Dev; To Test→Testing QE; Testing→Verified QE; Testing→Building QE; Verified→Done PO; cualquier estado salvo Done y Dropped →Dropped PO. Todo lo demás (incluido desde→mismo estado y cualquier salida de Dropped o Done) no permitido (SC-001). Verificar también que el mensaje de rechazo por rol nombra el rol que sí puede y que el de transición inexistente lista los destinos posibles desde ese estado
- [X] T031 [P] [US4] Escribir `tests/test_servicio_estados.py` con los escenarios de US4 (estado sembrado con los helpers de `conftest.py`): transición permitida con condiciones → cambia estado y deja entrada `cambiar_estado` con antes→después (escenario 1); Draft→Ready → rechazo que dice qué se intentó, desde qué estado y por qué (escenario 2, FR-017); Draft→Prioritized por Dev → rechazo "la hace el PO, y vos sos Dev" (escenario 3); Refining→Ready con criterios 5, 7 y 8 sin registrar o uno "no cumplido" → rechazo que lista esos criterios (escenario 4, FR-018); DoR 10/10 sin story points → rechazo "falta estimarla" (escenario 5); Ready→Committed sin SP, sin sprint y sin ambos → rechazo que lista todas las condiciones faltantes (escenario 6); Done→Dropped por PO → rechazo (escenario 7); desde Dropped a cualquier estado por PO y por Dev → rechazo "Dropped es un estado final… intervención humana" (escenario 8, FR-018b); Refining→Committed por Dev con motivo, SP y sprint → Committed, `excepcion_dor=True`, motivo guardado y en el historial (escenario 9, FR-018a); sin motivo / sin SP / sin sprint → rechazo que dice qué falta; por PO o SM → rechazo (escenario 10); `motivo_excepcion_dor` en cualquier otra transición se ignora; estado destino inexistente ("Done") → rechazo que lista los válidos; story en Dropped con destino "Done" → mensaje de estado final (no el de valor inválido), porque el estado final se valida antes que los valores; story inexistente → rechazo; en todos los rechazos la story no cambia y hay entrada `rechazado` (FR-006)

### Implementation para User Story 4

- [X] T032 [US4] Implementar en `tablero/reglas.py` la tabla `TRANSICIONES: dict[tuple[str, str], set[str]]` (desde, hacia) → roles, con Dropped desde todos los estados salvo Done y Dropped, y las funciones puras: `validar_transicion(desde, hacia, rol) -> str | None` (mensajes del contrato: transición inexistente lista los destinos posibles desde `desde` con su rol; rol no autorizado nombra el rol que puede y el del que llama; desde estado final, mensaje de estado final) y `condiciones_faltantes(story: dict, dor: list[dict], hacia: str, motivo_excepcion: str | None) -> list[str]` (Refining→Ready: criterios 1–10 no registrados o no cumplidos y story points; Ready→Committed: story points y sprint; Refining→Committed: motivo no vacío, story points y sprint). Hace pasar T030
- [X] T033 [US4] Implementar `cambiar_estado(almacen, identidad, ceremonia, story, estado, motivo_excepcion_dor=None) -> dict` en `tablero/servicio.py` vía `ejecutar` (accion `cambiar_estado`), en el orden de validación de data-model.md: story existente → estado final (Done/Dropped) → estado destino válido (valor en `ESTADOS`) → `validar_transicion` (transición y rol) → `condiciones_faltantes`. El destino se valida antes que el rol porque sin un destino válido no hay transición de la que saber qué rol la hace (un solo mensaje que lista todas, p. ej. "faltan los criterios del DoR 5, 7 y 8 y la story no tiene story points"). En Refining→Committed pone `excepcion_dor=True` y `motivo_excepcion_dor`; actualiza `actualizada`. Mensaje de éxito `"Story US-n movida de <desde> a <hacia>."` Hace pasar T031
- [X] T034 [US4] Registrar la herramienta `cambiar_estado(story: str, estado: str, motivo_excepcion_dor: str | None = None)` en `tablero/servidor_mcp.py`, con una descripción que resume quién mueve cada estado y aclara que el motivo solo se usa en la excepción DoR; agregar a `tests/test_servidor_mcp.py` un test de rechazo por rol (`dev-ana` Draft→Prioritized) que verifica `isError` y el mensaje

**Checkpoint**: US1–US4 funcionan solas; la matriz 605 en verde.

---

## Phase 7: User Story 5 - Completar campos según el rol (Priority: P1)

**Goal**: cada rol cambia solo sus campos, con valores válidos, respetando el bloqueo por estado
comprometido y los dueños del DoR.

**Independent Test**: para cada campo, intentarlo con cada rol y con valores válidos e inválidos;
solo el rol autorizado con un valor válido cambia algo.

### Tests para User Story 5 ⚠️

- [X] T035 [P] [US5] Agregar a `tests/test_reglas.py`: tabla esperada escrita a mano de permisos por campo × rol (`titulo`, `descripcion`, `criterios_aceptacion`, `tipo`, `informacion_sensible`, `prioridad` → PO; `story_points`, `riesgo` → TA/QE/Dev; `sprint` → SM/TA/QE/Dev; `asignada_a` → TA/QE/Dev; `bloqueada` → SM/TA/QE/Dev) parametrizada sobre los 5 roles (SC-002); dueños del DoR para los criterios 1–10 × 5 roles (5 y 8 solo QE, 7 solo TA, 10 solo SM, el resto SM o Dev Team; PO nunca) con mensaje que nombra al dueño (FR-021a); validadores de valores: story points 4 → mensaje "Story points inválidos: 4. Valores válidos: 1, 2, 3, 5, 8, 13, 21."; prioridad 7, riesgo 4, criterio DoR 0 y 11, tipo inválido → mensajes que listan los válidos (FR-020)
- [X] T036 [P] [US5] Agregar a `tests/test_servicio_stories.py` los escenarios de US5: rol autorizado con valor válido → campo actualizado y entrada con antes→después (escenario 1); rol no autorizado → rechazo que dice qué rol puede (escenario 2); valores fuera de rango → rechazo con los válidos (escenario 3); Dev no puede asignar a otro (no hay parámetro: `tomar_story` asigna al que llama; `soltar_story` de una story asignada a otro → rechazo) (escenario 4, FR-022); `marcar_bloqueo(bloqueada=True)` sin motivo → rechazo; desbloquear vacía el motivo (escenario 5, FR-023); PO cambia descripción o AC en Ready → aplica, vuelve a Refining, borra el DoR y genera **una** entrada con el cambio de campo y el de estado (escenario 6, FR-023a); PO cambia título o prioridad en Ready → aplica sin cambiar el estado; PO cambia descripción/AC desde Committed en adelante → rechazo "ya está comprometida en un sprint" (escenario 7, FR-023b); Dev registra criterio 7 → rechazo "lo registra el TA"; TA → aplica (escenario 8); desde Committed: cambiar story points → rechazo "la estimación quedó fijada al comprometerla"; `asignar_sprint` a otro sprint existente → aplica y queda en historial; `quitar_sprint` → rechazo; riesgo, bloqueo y asignación siguen editables (escenario 9, FR-023c); edge cases: criterio DoR "no cumplido" sin motivo → rechazo (FR-021); registrar DoR en Ready actualiza el registro y no cambia el estado; registrar un criterio ya registrado lo reemplaza y el anterior queda en el historial; sprint inexistente → rechazo; cualquier cambio de campo en Done o Dropped → rechazo de estado final; `editar_story` y `estimar_story` sin ningún campo → rechazo; `editar_story` con un campo inválido no aplica ninguno (todo o nada)
- [X] T037 [P] [US5] Agregar a `tests/test_servidor_mcp.py`: `dev-ana` llama a `registrar_dor` del criterio 7 → `isError` "lo registra el TA"; `ta` → éxito; `dev-bruno` llama a `tomar_story` y la story queda `asignada_a = "dev-bruno"` (la identidad sale del encabezado, no de un parámetro)

### Implementation para User Story 5

- [X] T038 [US5] Implementar en `tablero/reglas.py`: `PERMISOS_CAMPOS: dict[str, set[str]]` según la tabla de US5; `validar_permiso_campo(campo, rol) -> str | None`; `validar_dueno_dor(criterio, rol) -> str | None`; validadores de valores que devuelven `None` o el mensaje con los valores válidos: `validar_prioridad`, `validar_story_points`, `validar_riesgo`, `validar_tipo_story`, `validar_criterio_dor`, `validar_estado`; `bloqueo_por_compromiso(campo, estado) -> str | None` (descripción y AC desde `ESTADOS_COMPROMETIDOS`; story points fijos desde Committed; sprint no vaciable desde Committed). Hace pasar T035
- [X] T039 [US5] Implementar en `tablero/servicio.py`, todas vía `ejecutar` y con el orden de validación de data-model.md: `editar_story(almacen, identidad, ceremonia, story, **campos)` (accion `editar_story`; al menos uno de `titulo`, `descripcion`, `criterios_aceptacion`, `tipo`, `informacion_sensible`, `prioridad`; textos no vacíos; si la story está en Ready y cambia `descripcion` o `criterios_aceptacion`, en la misma transacción pasa a Refining y `borrar_dor`, con todo en una sola entrada de historial); `estimar_story(..., story_points=None, riesgo=None)` (al menos uno); `registrar_dor(..., criterio, cumplido, motivo)` (motivo obligatorio siempre; guarda `agente`, `rol`, `registrado`; los cambios de historial incluyen el resultado anterior si existía)
- [X] T040 [US5] Implementar en `tablero/servicio.py`: `asignar_sprint(..., story, sprint)` (sprint existente; SM o Dev Team), `quitar_sprint(..., story)` (rechazo desde Committed), `tomar_story(..., story)` (Dev Team; `asignada_a = identidad.agente`), `soltar_story(..., story)` (solo si `asignada_a == identidad.agente`), `marcar_bloqueo(..., story, bloqueada, motivo=None)` (Dev Team o SM; motivo obligatorio si `bloqueada`; al desbloquear vacía `motivo_bloqueo`). Hace pasar T036
- [X] T041 [US5] Registrar en `tablero/servidor_mcp.py` las herramientas `editar_story`, `estimar_story`, `registrar_dor`, `asignar_sprint`, `quitar_sprint`, `tomar_story`, `soltar_story` y `marcar_bloqueo` con los parámetros tipados de [contracts/herramientas-mcp.md](contracts/herramientas-mcp.md) (sin parámetros `rol` ni `agente`) y descripciones en español que dicen para qué sirven y qué rol las usa. Hace pasar T037

**Checkpoint**: US1–US5 funcionan solas; SC-002 cubierto.

---

## Phase 8: User Story 6 - Historial y trazabilidad (Priority: P1)

**Goal**: todo cambio aceptado y todo rechazo queda en el historial; se consulta por story y por
ceremonia.

**Independent Test**: secuencia de cambios aceptados y rechazados con y sin `X-Ceremonia`; todos
aparecen con sus datos y el filtro por ceremonia devuelve solo esos.

### Tests para User Story 6 ⚠️

- [X] T042 [P] [US6] Escribir `tests/test_servicio_historial.py`: para cada tipo de cambio aceptado (crear story, cambiar estado, editar campo, registrar DoR; registros y sprints se cubren en US7/US8) la entrada tiene `elemento`, `accion`, `cambios` con antes→después, `agente`, `rol`, `momento` ISO con desplazamiento y `ceremonia` si se indicó (escenario 1, FR-027); un pedido rechazado tiene `pedido`, `agente`, `rol`, `momento`, `resultado="rechazado"`, `motivo_rechazo` igual al mensaje recibido y `cambios` vacío (escenario 2, FR-028); `ver_historial(ceremonia=X)` devuelve solo las entradas de X (escenario 3); `ver_historial(story=US-n)` solo las de esa story; ambos filtros combinados; sin filtros, todas en orden de `id`; la edición en Ready produce una sola entrada con los tres cambios (campo, estado, DoR borrado) (SC-003); una lectura rechazada también queda: `ver_story("US-99")` pedido por `dev-ana` con ceremonia `2026-11-13_10-00-00_refinement` deja una entrada `resultado="rechazado"` con `accion="ver_story"`, agente `dev-ana`, rol `Dev`, esa ceremonia, `pedido` con `US-99` y el motivo (FR-028); una lectura aceptada no deja entrada
- [X] T043 [P] [US6] Agregar a `tests/test_servidor_mcp.py`: dos llamadas con `X-Ceremonia: 2026-11-13_10-00-00_refinement` y una sin ella; `ver_historial(ceremonia="2026-11-13_10-00-00_refinement")` devuelve solo las dos, con agente y rol tomados de `X-Agente`

### Implementation para User Story 6

- [X] T044 [US6] Implementar `ver_historial(almacen, identidad, ceremonia_pedido, story=None, ceremonia=None) -> list[dict]` en `tablero/servicio.py` vía `leer` (entradas en orden de `id`, aceptadas y rechazadas, `cambios` y `pedido` decodificados de JSON; rechazo registrado si `story` no existe o el filtro `ceremonia` no cumple `validar_ceremonia`) y revisar que todas las operaciones de escritura de US1–US5 pasen por `ejecutar` con `elemento` y `accion` correctos. Hace pasar T042
- [X] T045 [US6] Registrar la herramienta `ver_historial(story: str | None = None, ceremonia: str | None = None)` en `tablero/servidor_mcp.py` (todos los roles; forma de respuesta de T021). Hace pasar T043

**Checkpoint**: las seis stories P1 completas: el tablero cumple el principio II y el V.

---

## Phase 9: User Story 7 - Registrar riesgos, dependencias y action items (Priority: P2)

**Goal**: cualquier rol crea registros vinculados a una story y los cierra.

**Independent Test**: crear un registro de cada tipo en una story, verlo en `ver_story` y cerrarlo.

### Tests para User Story 7 ⚠️

- [X] T046 [P] [US7] Escribir en `tests/test_servicio_registros_sprints.py` los escenarios de US7: cada rol crea un registro de cada tipo (`riesgo`, `dependencia`, `action item`) con descripción y responsable (un rol como `QE` o un id como `dev-ana`) → `R-n` abierto, vinculado a la story y visible en `ver_story` (escenario 1, FR-024); cualquier rol lo cierra → cerrado, con `cerrado` y entrada en el historial (escenario 2); sin tipo, sin descripción, sin responsable, tipo `"bug"` o responsable desconocido → rechazo que dice qué falta o qué es inválido, listando los tipos válidos (escenario 3); cerrar un registro ya cerrado o inexistente → rechazo; crear en una story inexistente → rechazo; `ver_historial(story="US-n")` muestra la creación **y el cierre** del registro, con `R-n` en `cambios`; en stories Done y Dropped se pueden crear y cerrar registros (un registro no es un campo de la story)

### Implementation para User Story 7

- [X] T047 [US7] Implementar en `tablero/servicio.py`: `crear_registro(almacen, identidad, ceremonia, story, tipo, descripcion, responsable, ids_agentes: set[str]) -> dict` (tipo en `TIPOS_REGISTRO`; `responsable` en `ROLES` o en `ids_agentes`; `estado="abierto"`; id `R-n`) y `cerrar_registro(almacen, identidad, ceremonia, registro) -> dict` (rechazo si ya está cerrado). En ambas, el `elemento` del historial es la story (`US-n`) y el `R-n` va en `cambios` (p. ej. `{campo: "registro R-2", antes: "abierto", despues: "cerrado"}`), así `ver_historial(story=...)` y `ver_story` muestran todo el ciclo del registro. **No** se aplica `exigir_no_final`: se permite crear y cerrar registros en stories Done y Dropped. Hace pasar T046
- [X] T048 [US7] Registrar en `tablero/servidor_mcp.py` las herramientas `crear_registro(story, tipo, descripcion, responsable)` (pasa `set(equipo)` como `ids_agentes`) y `cerrar_registro(registro: str)`, ambas para todos los roles; agregar a `tests/test_servidor_mcp.py` un test de creación y cierre por MCP

**Checkpoint**: US7 funciona sola.

---

## Phase 10: User Story 8 - Sprints (Priority: P2)

**Goal**: el SM crea y edita sprints; cualquier rol ve lo comprometido contra la capacity.

**Independent Test**: como `sm`, crear un sprint con capacity, asignarle stories estimadas y ver
`comprometido`/`capacity`/`disponible` en `ver_sprint`.

### Tests para User Story 8 ⚠️

- [X] T049 [P] [US8] Agregar a `tests/test_servicio_registros_sprints.py` los escenarios de US8: SM crea un sprint con nombre, inicio, fin, capacity y Sprint Goal opcional → `S-1` (escenario 1, FR-025); SM cambia capacity y Sprint Goal → actualizados y en el historial; otro rol → rechazo "solo el SM" (escenario 2); `ver_sprint` devuelve sus stories, `comprometido` (suma de story points; las stories sin estimar suman 0), `capacity` y `disponible` (escenario 3, FR-026); un sprint cuya suma ya supera la capacity admite otra story y `disponible` queda negativo (escenario 4). En los escenarios 3 y 4 las stories del sprint se preparan con `sembrar_story(almacen, feature, estado=..., story_points=..., sprint="S-1")`, sin usar `asignar_sprint` (US5) ni `cambiar_estado` (US4); fin anterior a inicio, capacity 0 o negativa, fecha que no es `AAAA-MM-DD`, nombre vacío → rechazo (escenario 5); `editar_sprint` sin campos o con capacity 0 o negativa → rechazo; `ver_sprint("S-99")` → rechazo

### Implementation para User Story 8

- [X] T050 [US8] Implementar en `tablero/servicio.py`: `crear_sprint(almacen, identidad, ceremonia, nombre, inicio, fin, capacity, sprint_goal=None)` (SM; fechas con `date.fromisoformat`; `fin >= inicio`; `capacity` entero > 0; id `S-n`), `editar_sprint(..., sprint, capacity=None, sprint_goal=None)` (SM; al menos uno; `capacity` entero > 0 también al editar), y vía `leer` (las rechazadas quedan en el historial, FR-028) `listar_sprints(almacen, identidad, ceremonia)` y `ver_sprint(almacen, identidad, ceremonia, sprint) -> dict` (sprint + `stories` + `comprometido` + `capacity` + `disponible = capacity - comprometido`). Hace pasar T049
- [X] T051 [US8] Registrar en `tablero/servidor_mcp.py` las herramientas `crear_sprint(nombre, inicio, fin, capacity: int, sprint_goal: str | None = None)`, `editar_sprint(sprint, capacity: int | None = None, sprint_goal: str | None = None)`, `listar_sprints()` y `ver_sprint(sprint: str)` (las de lectura con la forma de respuesta de T021); agregar a `tests/test_servidor_mcp.py` el paso 10 del quickstart (sprint de capacity 32, story de 5 SP asignada → `ver_sprint` muestra 5 / 32)

**Checkpoint**: US8 funciona sola.

---

## Phase 11: User Story 9 - Preparar y guardar el tablero (Priority: P2)

**Goal**: el usuario reinicia, copia, ve el resumen y recupera stories Dropped con comandos.

**Independent Test**: con datos cargados, `copia`, `reiniciar --si`, verificar tablero vacío y que
la copia conserva los datos.

### Tests para User Story 9 ⚠️

- [X] T052 [P] [US9] Agregar a `tests/test_admin.py` (rutas en `tmp_path`): `copia` crea `<copias>/tablero_<AAAA-MM-DD_HH-MM-SS>.db`, imprime la ruta y la copia abierta con `AlmacenSqlite` tiene los mismos datos (escenario 1, FR-031); `reiniciar --si` deja el tablero sin Features, stories, sprints, registros ni historial, y la siguiente story creada es `US-1` y la siguiente Feature `F-1` (escenario 2, FR-012, FR-030); `reiniciar` con entrada `si` (monkeypatch de `input`) vacía; con `no` → código 1 y nada cambia; `resumen` imprime los 11 estados alineados y `Total` (escenario 3, FR-032); `recuperar US-n Prioritized` sobre una Dropped → pasa a Prioritized, campos y DoR intactos, historial Dropped→Prioritized con agente `usuario`, rol `Usuario` e `intervencion_humana` verdadero (escenario 4, FR-034); story que no está en Dropped, story inexistente, estado `Done` o `Dropped` → código 1, mensaje claro y nada cambia (escenario 5); persistencia: datos escritos con un `AlmacenSqlite` sobre archivo se leen con otro objeto nuevo sobre el mismo archivo (FR-033)

### Implementation para User Story 9

- [X] T053 [US9] Implementar en `tablero/servicio.py`: `reiniciar(almacen)` (llama a `almacen.vaciar()`), `copiar(almacen, carpeta: Path) -> Path` (nombre `tablero_<AAAA-MM-DD_HH-MM-SS>.db` en hora local). Ni `reiniciar` ni `copiar` dejan entrada en el historial: el reinicio lo borra (escenario 2 de US9 exige historial vacío) y la copia no cambia datos; dejarlo dicho en un comentario de una línea en cada función y `recuperar_story(almacen, story, estado)` (identidad `IDENTIDAD_USUARIO` vía `ejecutar`, accion `recuperar_story`; rechaza story inexistente, que no esté en Dropped y estado inválido o Dropped; no toca otros campos ni el DoR)
- [X] T054 [US9] Agregar en `tablero/admin.py` los subcomandos `reiniciar [--si]` (pide "¿Seguro que querés vaciar el tablero? Escribí si para confirmar:"), `copia`, `resumen` (usa `servicio.ver_resumen` con `IDENTIDAD_USUARIO` y sin ceremonia, formato del contrato con nombres alineados a 22 columnas) y `recuperar story estado`, con salidas y códigos de [contracts/comandos-admin.md](contracts/comandos-admin.md). Hace pasar T052

**Checkpoint**: todas las stories funcionan solas.

---

## Phase 12: Polish & cross-cutting

**Purpose**: garantías que cruzan todas las stories y validación final.

- [X] T055 [P] Agregar a `tests/test_servidor_mcp.py` los tests de SC-006 y SC-007 sobre `list_tools`: ninguna herramienta tiene parámetros llamados `rol`, `agente` ni similares; ninguna descripción ni nombre de parámetro menciona "sqlite", "base de datos", "archivo", "tabla" ni "sql"; el conjunto de herramientas es exactamente el de [contracts/herramientas-mcp.md](contracts/herramientas-mcp.md) (22 herramientas)
- [X] T056 [P] Agregar a `tests/test_servicio_estados.py` el test de concurrencia (edge case): dos hilos, cada uno con su propio `AlmacenSqlite` sobre el mismo archivo en `tmp_path`, cambian campos distintos de la misma story 20 veces cada uno; al final ambos cambios finales están aplicados, hay 40 entradas aceptadas y ningún error de bloqueo (research R6)
- [X] T057 Revisar la cobertura FR → test: recorrer FR-001…FR-034 (incluidos 013a, 018a, 018b, 021a, 023a–c) y confirmar que cada uno tiene al menos un test que lo nombra en su docstring o nombre; agregar los que falten en el archivo de test de su story (constitución, principio VI)
- [X] T058 Correr `uv run ruff check .` y `uv run ruff format --check .` y corregir todo lo que marquen en `tablero/` y `tests/`
- [X] T059 Correr `uv run pytest` completo y dejarlo en verde
- [ ] T060 **Detenerse para la prueba manual del usuario** (flujo de trabajo de la constitución). Claude **no** ejecuta la prueba manual: al llegar a esta tarea, para y le pasa al usuario los pasos de [quickstart.md](quickstart.md) para que los haga él: sección 2 (reiniciar, cargar `experimento/spec-001-entrada.md` dos veces, resumen, y medir copia + reinicio + carga < 1 minuto, SC-005), sección 3 (levantar el servidor y ver la URL), sección 4 (recorrido de los 14 pasos con MCP Inspector y la prueba de `X-Ceremonia`) y sección 5 (recuperar, copia, reiniciar). La tarea queda terminada cuando el usuario confirma el resultado

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias.
- **Foundational (Phase 2)**: depende de Setup. **Bloquea todas las stories.**
- **US1–US9 (Phases 3–11)**: dependen de Foundational. Gracias a los helpers `sembrar_*` de
  `tests/conftest.py`, los tests de cada story arman el estado que necesitan sin depender de
  otras stories.
- **Polish (Phase 12)**: depende de todas las stories.

### User Story Dependencies

- **US1, US2, US3, US4, US7**: solo dependen de Foundational.
- **US8**: los tests de servicio (T049) solo dependen de Foundational (siembran stories con
  `sembrar_story`). El test de punta a punta de T051 (paso 10 del quickstart) usa
  `asignar_sprint` y `cambiar_estado`, así que **depende de US4 y US5**.
- **US5**: usa los mensajes de estado final de `exigir_no_final` (Foundational); `asignar_sprint`
  exige sprints existentes, que los tests siembran sin US8.
- **US6**: los tests usan operaciones de US2, US4 y US5 para generar historial → hacer después de
  ellas (el registro del historial ya existe desde Foundational).
- **US9**: `resumen` reutiliza `servicio.ver_resumen` de US3.
- Orden recomendado (prioridad): US1 → US2 → US3 → US4 → US5 → US6 → US7 → US8 → US9.

### Within Each User Story

- Tests primero; tienen que fallar antes de implementar.
- `reglas.py` → `servicio.py` → `servidor_mcp.py` / `admin.py`.
- `tablero/servicio.py`, `tablero/servidor_mcp.py` y `tests/test_servidor_mcp.py` los tocan
  varias stories: entre stories, esas tareas van en secuencia.

### Parallel Opportunities

- Setup: T003, T004, T005 en paralelo.
- Foundational: T007, T008 y T010 en paralelo; luego T009 y T011; T012 después de T009 y T011;
  T013–T016 después de T012.
- Dentro de cada story, las tareas de test [P] van en paralelo (archivos distintos).
- Polish: T055 y T056 en paralelo.

---

## Parallel Example: User Story 4

```text
# Tests de US4 en paralelo (archivos distintos):
Task: "T030 Matriz 11×11×5 con tabla esperada escrita a mano en tests/test_reglas.py"
Task: "T031 Escenarios 1–10 de US4 en tests/test_servicio_estados.py"

# Después, en secuencia:
Task: "T032 TRANSICIONES, validar_transicion y condiciones_faltantes en tablero/reglas.py"
Task: "T033 cambiar_estado en tablero/servicio.py"
Task: "T034 Herramienta cambiar_estado en tablero/servidor_mcp.py"
```

## Parallel Example: User Story 5

```text
Task: "T035 Permisos por campo, dueños del DoR y valores válidos en tests/test_reglas.py"
Task: "T036 Escenarios 1–9 de US5 y edge cases en tests/test_servicio_stories.py"
Task: "T037 registrar_dor y tomar_story por MCP en tests/test_servidor_mcp.py"
```

---

## Implementation Strategy

### MVP First (User Story 1)

1. Phase 1 (Setup) y Phase 2 (Foundational).
2. Phase 3 (US1): cargar la Feature y leerla por MCP.
3. **Parar y validar**: `cargar-feature` + `listar_features` con `X-Agente`.

### Entrega incremental

1. Setup + Foundational → base lista.
2. US1 → US2 → US3: el PO escribe stories y todos las consultan (Story Writing posible).
3. US4 → US5 → US6: reglas de estados y campos, con historial (Refinement posible; principio II
   completo).
4. US7 → US8: registros y sprints (Sprint Planning posible).
5. US9: reiniciar, copiar y recuperar para repetir el experimento.
6. Polish y prueba manual del usuario antes de pasar a la spec 002.

---

## Notes

- [P] = archivos distintos, sin dependencias pendientes.
- [USn] mapea cada tarea a su story para trazabilidad.
- T060 es una parada: Claude no ejecuta la prueba manual, le pasa los pasos al usuario.
- Fuera de alcance (no implementar ni "de paso"): Jira, agentes, A2A, ceremonias, cálculo de
  capacity, sub-tasks, interfaz gráfica.
- Commit después de cada fase o grupo lógico.
