---

description: "Lista de tareas de la spec 002: programa genérico de agente (A2A + tablero por MCP)"
---

# Tasks: Programa genérico de agente (A2A + tablero por MCP)

**Input**: Documentos de diseño de `specs/002-agente-a2a/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ (a2a.md, configuracion.md,
herramientas-del-modelo.md, comandos-y-log.md), quickstart.md

**Tests**: SÍ se incluyen. La constitución (principio VI) exige que cada requisito funcional tenga al
menos un test y que los casos salgan de los criterios de aceptación. Todos usan el proveedor falso. Los
tests de cada story se escriben primero y tienen que fallar antes de implementar.

**Organization**: tareas agrupadas por user story para implementarlas y probarlas por separado.

## Format: `[ID] [P?] [Story] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: user story a la que pertenece (US1…US9)

## Convenciones para todas las tareas

- Código en español sin acentos ni ñ; mensajes, instrucciones y logs en español. Los textos que fijan
  los contratos se usan tal cual.
- Archivos siempre con `encoding="utf-8"`. Rutas relativas al directorio de trabajo; las funciones
  reciben `raiz: Path` para poder probarlas con `tmp_path` (research R16).
- Dependencias nuevas: solo `a2a-sdk[http-server]` y `anthropic` (R18). HTTP siempre con `httpx2`.
- `agente/` y `equipo/` importan del tablero **solo** `tablero.configuracion`. El código de `tablero/`
  no se modifica.
- Clases solo las de Complexity Tracking del plan, que incluye `Consultable`, `Resultado` y
  `ErrorConsulta`. Datos que el modelo no puede cambiar:
  `@dataclass(frozen=True)`.
- Ningún test usa Ollama, Claude ni red externa, ni lee `.env`, `datos/` o `logs/` del repo. Textos de
  prueba propios (sala limpia).
- Tests async con `pytest.mark.anyio`, como en la spec 001.
- `uv run pytest` y `uv run ruff check .` se corren como comandos sueltos.
- Una tarea no está terminada si `uv run pytest` no está en verde, incluidos los tests de la spec 001.
  Por eso, una tarea de test se escribe primero pero se marca `[X]` recién cuando sus tests pasan, junto
  con la tarea que los hace pasar.

---

## Phase 1: Setup (infraestructura compartida)

**Purpose**: dependencias, archivos de configuración y esqueleto de los paquetes.

- [X] T001 Agregar las dependencias con `uv add "a2a-sdk[http-server]>=1.4,<2" "anthropic>=2.17,<3"`; actualizar `description` en `pyproject.toml` para nombrar el tablero y los agentes; confirmar que `uv run pytest` sigue en verde con los tests de la spec 001
- [X] T002 [P] Agregar `logs/` a `.gitignore` (hoy el archivo termina en `datos/` sin salto de línea: agregarlo antes)
- [X] T003 [P] Extender `config/sistema.yaml` como en [contracts/configuracion.md](contracts/configuracion.md): secciones `agentes` (`host: 127.0.0.1`, `puertos` 8001–8006 para `sm`, `po`, `ta`, `qe`, `dev-ana`, `dev-bruno`) y `lanzador` (`puerto: 8000`), sin cambiar `tablero`
- [X] T004 [P] Agregar `personalidad` a `dev-ana` y `dev-bruno` en `config/equipo.yaml` con los textos del contrato
- [X] T005 [P] Crear `.env.example` con las 16 variables de la tabla de [contracts/configuracion.md](contracts/configuracion.md), todas sin valor (`VARIABLE=`), cada una con un comentario que diga para qué sirve, los valores admitidos y el valor por defecto
- [X] T006 [P] Crear `agente/__init__.py` y `equipo/__init__.py` vacíos. Los demás módulos se crean en su tarea

---

## Phase 2: Foundational (prerrequisitos que bloquean todas las stories)

**Purpose**: entorno, proveedor falso, registro básico y fixtures.

**⚠️ CRITICAL**: ninguna user story puede empezar hasta terminar esta fase.

- [X] T007 [P] Escribir `tests/test_agente_entorno.py`: `leer_env` admite comentarios, líneas vacías, espacios alrededor de `=`, comillas simples y dobles, valores con `=` y UTF-8 con BOM; archivo inexistente o variable vacía → valores por defecto de la tabla del contrato; **no** lee `os.environ` (con `monkeypatch.setenv("ANTHROPIC_API_KEY", ...)` la key sigue ausente); `MAX_TOKENS_RESPUESTA` por defecto 4096 con `ollama` y 16000 con `claude`; casos de error que nombran la variable: proveedor desconocido (lista los válidos), `falso` sin `MODELO_GUION`, `claude` sin `ANTHROPIC_API_KEY`, entero o segundos no numéricos, `MAX_LLAMADAS_HERRAMIENTAS=0`, `MAX_PROFUNDIDAD_CONSULTAS=-1` (0 es válido), `OLLAMA_CONTEXTO` ≤ `MAX_TOKENS_RESPUESTA`, `OLLAMA_RAZONAMIENTO` distinto de `si`/`no`, `CLAUDE_ESFUERZO` desconocido; varios errores se informan juntos; la API key no aparece en `repr(entorno)` ni en ningún mensaje de error; `.env.example` tiene exactamente las variables que conoce `entorno.py`, todas vacías (FR-031)
- [X] T008 Implementar `agente/entorno.py`: excepción `ErrorConfiguracion(problemas: list[str])` (su texto es un problema por línea); `leer_env(ruta: Path) -> dict[str, str]`; `@dataclass(frozen=True) Entorno` con un campo por variable y la API key en `field(repr=False)`; tabla `VARIABLES` con nombre, valor por defecto y validador; `cargar_entorno(raiz: Path) -> Entorno` que lee `raiz/.env` y junta todos los problemas. Hace pasar T007
- [X] T009 [P] Escribir en `tests/test_proveedores.py` los casos del proveedor falso (R10): respuestas en orden, con texto, con llamadas (cada una con `id` único) y con ambos; `cuando` elige la primera no usada cuyo texto esté en el último mensaje `usuario`; `cortada: true`; guion agotado → `ErrorModelo("El guion del modelo falso no tiene más respuestas para <id>.")`; guion YAML con varios agentes; guion inexistente, mal formado o sin ese agente → `ErrorConfiguracion` que nombra el archivo; el mismo guion desde cero da las mismas respuestas (FR-027)
- [X] T010 Implementar `agente/proveedores.py` (R7, data-model.md): dataclasses `Llamada(id, nombre, argumentos)`, `Respuesta(texto, llamadas, cortada, crudo)` y `Proveedor(nombre, modelo, contexto, responder)`, donde `contexto` es el máximo de tokens de entrada y `responder` es `async (sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta`; `ErrorModelo(Exception)` con mensaje en español; `crear_falso(id_agente, guion: list[dict]) -> Proveedor`, que además guarda los pedidos recibidos en una lista accesible desde los tests; `leer_guion(ruta, id_agente)`; `crear_proveedor(entorno, id_agente, raiz) -> Proveedor`, que por ahora resuelve `falso` (Ollama y Claude en US6). Hace pasar T009
- [X] T011 [P] Escribir `tests/test_registro.py` con lo básico: un evento se escribe en `logs/<id>.log` con las columnas `momento | ceremonia o - | conversación | tipo | contenido`; dos registros en el mismo proceso no se mezclan; la API key se reemplaza por `***` en terminal, log y en `ocultar(texto)` (FR-031)
- [X] T012 Implementar `agente/registro.py`: clase `Registro(id, nombre, rol, raiz, secretos, salida=sys.stdout)` con `ocultar(texto) -> str` y `evento(tipo, contenido, pedido=None, detalle=None)`; crea `logs/` si no existe y agrega al final. En esta fase la terminal muestra texto simple; el formato completo se hace en US7. Hace pasar T011
- [X] T013 Agregar en `tests/conftest.py`, sin cambiar lo existente: fixture `proyecto` que arma en `tmp_path` un proyecto mínimo válido (`config/equipo.yaml` con los seis agentes, `config/sistema.yaml` con puertos libres distintos para agentes y lanzador, los cinco `roles/<rol>/` con textos de prueba cortos y `.env` con proveedor falso) y devuelve su `Path`; y helpers para cambiarlo desde un test: `editar_yaml(ruta, cambio)`, `escribir_env(raiz, **variables)` y `usar_tablero(raiz, url)`, que escribe en `config/sistema.yaml` el host y el puerto de la fixture `servidor`. Todo test que combine `proyecto` y `servidor` llama a `usar_tablero`; sin eso, el puerto del tablero del proyecto queda libre, para los casos de tablero apagado

**Checkpoint**: `uv run pytest` en verde; hay modelo falso, entorno y log.

---

## Phase 3: User Story 1 - Configurar un rol sin programar (Priority: P1) 🎯 MVP

**Goal**: los seis agentes se definen solo con configuración, y un error de configuración se detecta
al arrancar con un mensaje que alcanza para corregirlo.

**Independent Test**: los seis agentes reales pasan la validación; cada error provocado impide el
arranque y nombra el problema.

### Tests para User Story 1 ⚠️

- [X] T014 [P] [US1] Escribir en `tests/test_agente_configuracion.py` los casos con la fixture `proyecto`: los seis agentes cargan; Dev Ana y Dev Bruno comparten instrucciones, herramientas y conocimiento y difieren en personalidad; cambiar instrucciones, personalidad o conocimiento cambia las instrucciones de sistema al volver a cargar; orden de las instrucciones (identidad y equipo, `instrucciones.md`, personalidad, conocimiento por nombre de archivo, con el nombre como título) y que no incluyan el conocimiento de otro rol (FR-005); `consultas: todos` = todos menos el propio; la lista descarta el propio id; agregar un séptimo agente con rol existente funciona solo con `equipo.yaml` y `sistema.yaml` (SC-001); carpeta `conocimiento/` ausente o vacía es válida
- [X] T015 [US1] Escribir en `tests/test_agente_configuracion.py` los errores, parametrizados, verificando que el mensaje nombra el archivo y el problema (FR-004, SC-007): id desconocido (lista los válidos); carpeta del rol, `instrucciones.md` o `agente.yaml` faltante o vacío; YAML mal formado; falta `descripcion`, `cuando_consultarlo`, `skills`, `herramientas` o `consultas`; skill sin `id`, `nombre`, `descripcion` o `etiquetas`; herramienta repetida; consultable inexistente; `personalidad` vacía; archivo de conocimiento que no es `.md` ni `.txt` (los que empiezan con punto se ignoran); puerto faltante, no entero, fuera de 1024–65535 o repetido entre agentes, tablero y lanzador; varios problemas a la vez se informan juntos; `validar_herramientas` nombra las que el tablero no tiene
- [X] T016 [US1] Escribir en `tests/test_agente_configuracion.py` los casos sobre la configuración **real** del repo: los seis agentes cargan; las herramientas de cada rol son exactamente las de la tabla "Herramientas del tablero por rol" del contrato, escrita a mano en el test (FR-007); todas existen en el tablero real (fixture `servidor`); Ana y Bruno tienen personalidad; ningún archivo de `roles/` ni `config/equipo.yaml` menciona el producto (`psicocms`, `psicólog`, `paciente`, sin distinguir mayúsculas; sala limpia); y ningún módulo de `agente/` ni `equipo/` importa `tablero.` salvo `tablero.configuracion` (recorrer los archivos con `ast`)
- [X] T017 [US1] Escribir en `tests/test_agente_configuracion.py` los casos de `agente.__main__.main(argv, raiz)`: con un error de configuración devuelve 1 y lo escribe en stderr; con errores en `.env` y en `roles/` muestra ambos; sin tablero levantado devuelve 1 y dice cómo levantarlo (`uv run python -m tablero.servidor_mcp`); con una herramienta inexistente en `agente.yaml` y el tablero levantado (fixture `servidor` + `usar_tablero`) devuelve 1 y la nombra; con el puerto del agente ocupado devuelve 1 y lo dice; sin `--agente` sale con código 2

### Implementation para User Story 1

- [X] T018 [US1] Implementar `agente/configuracion.py`: `@dataclass(frozen=True)` `Consultable(id, nombre, rol, url, cuando_consultarlo)` y `ConfigAgente` (identidad, personalidad, host, puerto, url, descripcion, skills, herramientas, consultables, equipo, url_tablero, sistema); `cargar_agente(raiz, id) -> ConfigAgente` que usa `cargar_equipo` y `cargar_sistema` de `tablero.configuracion` (convierte su `ValueError` en problema), lee `personalidad` del YAML, mapea rol → carpeta en minúsculas, lee `cuando_consultarlo` del `agente.yaml` del rol de cada consultable y junta todos los problemas en un `ErrorConfiguracion`; `armar_instrucciones(...) -> str` según [contracts/herramientas-del-modelo.md](contracts/herramientas-del-modelo.md#instrucciones-de-sistema); `validar_herramientas(config, disponibles) -> list[str]`. Hace pasar T014 y T015
- [X] T019 [US1] Crear en `agente/herramientas.py` la conexión al tablero: `conectar_tablero(url, id_agente, ceremonia, tiempo)` (administrador de contexto async con `httpx2.AsyncClient` y `mcp.Client`, igual que `conectar()` de `tests/conftest.py`) y `listar_herramientas_tablero(url, id_agente) -> dict[str, Tool]`; un tablero que no responde (el SDK levanta un `ExceptionGroup`, R6) se convierte en `ErrorConfiguracion` con el comando para levantarlo
- [X] T020 [US1] Implementar `agente/__main__.py`: `main(argv=None, raiz=Path("."), servir=...) -> int` con `argparse` (`--agente`), stdout y stderr en UTF-8; carga entorno y configuración juntando los problemas de ambos; después revisa el puerto, pide las herramientas al tablero y las valida. Por ahora, si todo está bien, muestra nombre, URL, proveedor y modelo y termina con 0; el servidor se agrega en US2. Hace pasar T017
- [X] T021 [P] [US1] Escribir `roles/sm/agente.yaml` e `instrucciones.md`, `roles/po/agente.yaml` e `instrucciones.md`, con `conocimiento/.gitkeep` en cada una. Fuentes únicas: `docs/diseno.md` §3 y `docs/user-stories-y-estados.md`. Instrucciones básicas (menos de una página): quién es el rol, sus responsabilidades, qué estados mueve y qué campos completa, qué criterios del DoR registra, cuándo consultar a otros, y responder en español, breve y sin inventar datos del tablero. Nada del dominio del producto. `herramientas` según la tabla del contrato; `consultas: todos`
- [X] T022 [P] [US1] Escribir del mismo modo `roles/ta/`, `roles/qe/` y `roles/dev/` (`agente.yaml`, `instrucciones.md`, `conocimiento/.gitkeep`). En `roles/dev/`, nada que sea propio de Ana o de Bruno: eso va en `personalidad`. Con T021 hace pasar T016

**Checkpoint**: la configuración real es válida y cada error se detecta antes de arrancar.

---

## Phase 4: User Story 2 - Un agente atiende mensajes por A2A (Priority: P1)

**Goal**: un agente levantado publica su Agent Card, responde mensajes de texto, recuerda la
conversación y no se cae con errores.

**Independent Test**: tablero y PO con el modelo falso; leer la Agent Card, mandar un mensaje y recibir
la respuesta del guion.

### Tests para User Story 2 ⚠️

- [X] T023 [P] [US2] Escribir `tests/test_bucle.py` con el proveedor falso y sin herramientas: el modelo recibe las instrucciones de sistema y el texto con la línea `[Mensaje del usuario]` o `[Mensaje de <nombre> (<id>)]`; devuelve el texto; un segundo mensaje de la misma conversación incluye el intercambio anterior y uno de otra conversación no (FR-013); respuesta vacía → `ErrorModelo` con el texto del contrato; si el modelo falla, la conversación queda como estaba y el mensaje siguiente funciona; dos mensajes simultáneos de una conversación se procesan de a uno y en orden, y los de conversaciones distintas a la vez (FR-014); recorte (R5): con `contexto` chico se descartan intercambios completos desde el más antiguo hasta que el historial ocupe como mucho la mitad, se quita `crudo` de los que quedan y se registra un `aviso`; un mensaje que no entra ni solo → el error del contrato sin llamar al modelo
- [X] T024 [P] [US2] Escribir `tests/test_agente_a2a.py`, punta a punta por HTTP, con agentes en hilos: Agent Card con los campos de [contracts/a2a.md](contracts/a2a.md#agent-card) para `po` y `dev-ana` (FR-010); mensaje y respuesta con el mismo `contextId`; memoria por conversación; texto vacío, parte que no es texto y `remitente` desconocido → error en español; JSON roto, método inexistente y mensaje sin partes → "El mensaje no es un pedido A2A válido."; excepción interna provocada con un texto reconocible → el mensaje genérico del contrato, sin ese texto, que sí queda en el log; quien mandó el mensaje se desconecta antes de la respuesta (cliente con tiempo corto y modelo falso demorado) → el agente sigue levantado y responde el mensaje siguiente, también en la misma conversación; después de **cada** error, un mensaje válido se responde bien (FR-012, SC-006)

### Implementation para User Story 2

- [X] T025 [US2] Implementar en `agente/bucle.py`: `@dataclass(frozen=True) Pedido(texto, conversacion, remitente, ceremonia, profundidad)`; memoria `dict` conversación → mensajes + `asyncio.Lock`; `crear_agente(config, instrucciones, proveedor, herramientas, entorno, registro)` que devuelve `async procesar(pedido) -> str`; `estimar(...)` (caracteres / 3 sobre instrucciones, herramientas y mensajes), `recortar(mensajes, contexto)` al empezar el mensaje y control del pedido completo antes de llamar al modelo; guarda el intercambio solo si terminó bien. Por ahora un único pedido al modelo, sin herramientas. Hace pasar T023
- [X] T026 [US2] Implementar `agente/servidor_a2a.py` (R1, R2, R3): `crear_tarjeta(config) -> AgentCard`; `leer_pedido(contexto) -> Pedido`, que valida texto y `message.metadata` (`remitente`; `ceremonia` con `validar_ceremonia`; `profundidad` entera ≥ 0, recordando que llega como `float`) y levanta `InvalidParamsError` en español; la clase ejecutora (única exigida por el SDK), que llama a `procesar`, responde un `Message` y convierte `ErrorModelo` en `No pude responder: <motivo>` y cualquier otra excepción en el mensaje genérico con la traza solo en el log; toda respuesta y error pasa por `registro.ocultar`; función que envuelve la ruta JSON-RPC y traduce los errores previos al ejecutor (códigos -32700, -32600, -32601, -32009 y -32602 con mensaje `Validation failed`); `crear_app(...) -> Starlette`; logger `a2a` silenciado
- [X] T027 [US2] Implementar `agente/cliente_a2a.py`: `enviar(url, texto, *, conversacion=None, metadata=None, tiempo) -> tuple[str, str]` (texto y conversación) con `A2ACardResolver` y `ClientFactory(ClientConfig(httpx_client=..., streaming=False))` sobre `httpx2`; excepciones del SDK convertidas en una sola, `ErrorConsulta(tipo, mensaje)`, con `tipo` en `no_disponible`, `tiempo`, `error`
- [X] T028 [US2] Agregar en `tests/conftest.py` la fixture `levantar_agente`: función que recibe id, guion y cambios opcionales de entorno, arma el agente con la fixture `proyecto` y el tablero de la fixture `servidor` (conectados con `usar_tablero`), lo sirve con `uvicorn` en un hilo en su puerto configurado, espera a que responda y lo apaga al terminar; devuelve URL, pedidos que recibió el modelo falso y ruta del log
- [X] T029 [US2] Completar `agente/__main__.py`: arma proveedor, registro y app, y sirve con `uvicorn` (`log_level="warning"`, `timeout_graceful_shutdown=5`); Ctrl+C termina sin traza. Con T026–T028 hace pasar T024

**Checkpoint**: `uv run python -m agente --agente po` responde con el modelo falso.

---

## Phase 5: User Story 3 - Usar el tablero solo con las herramientas del rol (Priority: P1)

**Goal**: el modelo ve y usa solo las herramientas de su rol, siempre con la identidad del agente.

**Independent Test**: con el modelo falso, el PO crea una story y el Dev recibe un rechazo; se verifica
el historial, lo ofrecido al modelo y que el agente sigue.

### Tests para User Story 3 ⚠️

- [X] T030 [P] [US3] Escribir `tests/test_herramientas.py` contra la fixture `servidor`: las herramientas ofrecidas son las de `agente.yaml`, en ese orden, con la descripción y el esquema del tablero sin cambios (SC-002); el pedido lleva `X-Agente` con el id del agente aunque los argumentos traigan `agente`, `rol` o `X-Agente` (SC-003); un rechazo vuelve con `error=True` y el texto idéntico al que da el tablero (FR-017); una herramienta que `agente.yaml` permite pero el tablero no a ese rol se rechaza sin cambios (FR-018); argumentos inválidos → error al modelo; tablero caído → "El tablero no responde. No se pudo usar <herramienta>." y, al volver, funciona sin recrear nada (FR-019)
- [X] T031 [P] [US3] Agregar en `tests/test_bucle.py` los casos con herramientas simuladas: una llamada y después texto; varias llamadas en una respuesta se ejecutan en orden y cada una tiene su resultado; varias vueltas; herramienta no ofrecida → "La herramienta <nombre> no está disponible para vos." sin ejecutar nada (FR-015); argumentos que no son un objeto → error del contrato; una herramienta que levanta una excepción inesperada → error al modelo sin detalle interno, y el agente sigue; la memoria guarda llamadas y resultados
- [X] T032 [P] [US3] Agregar en `tests/test_agente_a2a.py`: el PO crea una story y el historial del tablero la muestra aceptada con agente `po` y rol `PO`; `dev-ana` pide `cambiar_estado` de Draft a Prioritized, recibe el rechazo, responde y atiende el mensaje siguiente; el rechazo queda a nombre de `dev-ana`

### Implementation para User Story 3

- [X] T033 [US3] Implementar en `agente/herramientas.py`: dataclasses `Herramienta(nombre, descripcion, esquema, ejecutar)` y `Resultado(texto, error)`; `herramientas_tablero(config, disponibles, entorno) -> list[Herramienta]`, con una conexión por llamada, encabezados tomados de `config` y `Pedido`, y el texto del resultado sin modificar. Hace pasar T030
- [X] T034 [US3] Agregar en `agente/bucle.py` el ciclo modelo ↔ herramientas: ejecuta las llamadas de a una, arma el mensaje `herramientas` con un resultado por llamada en el mismo orden y sigue hasta una respuesta sin llamadas (data-model.md, "Procesamiento de un mensaje"). Registra `herramienta` y `resultado`. Hace pasar T031
- [X] T035 [US3] Conectar las herramientas del tablero en `agente/__main__.py` y en la fixture `levantar_agente` de `tests/conftest.py`. Hace pasar T032

**Checkpoint**: un agente trabaja sobre el tablero con su identidad.

---

## Phase 6: User Story 4 - Consultar a otro agente (Priority: P1)

**Goal**: un agente le pregunta a otro por A2A, con límite de profundidad y sin caerse si el otro falla.

**Independent Test**: el QE consulta al PO y la respuesta del PO llega a la respuesta final del QE.

### Tests para User Story 4 ⚠️

- [X] T036 [P] [US4] Agregar en `tests/test_herramientas.py`: una herramienta `consultar_<id>` por consultable y ninguna otra; ni Ana se consulta a sí misma ni Bruno a sí mismo (FR-020); descripción y parámetro `pregunta` como en [contracts/herramientas-del-modelo.md](contracts/herramientas-del-modelo.md#herramientas-de-consulta); `pregunta` vacía o faltante → error del contrato; con `profundidad` igual al máximo, o máximo 0 → error que explica el límite y **no** se envía nada (FR-022); un argumento `profundidad` del modelo no cambia nada; agente no levantado, que no responde a tiempo (servidor de prueba lento y tiempo corto) y que devuelve un error → los tres textos del contrato, con su nombre (FR-023)
- [X] T037 [P] [US4] Agregar en `tests/test_agente_a2a.py`: QE consulta a PO, el modelo del PO recibe la línea `[Mensaje de Quality Engineer (qe)]` y la respuesta vuelve al QE (FR-021); cadena A → B → C con máximo 2, donde C recibe el error de límite y los tres responden (SC-005); A → B → A dentro del límite sin bloquearse (con un tiempo máximo en el test); dos consultas de A a B en la misma conversación comparten memoria en B, y no se mezclan con la conversación del usuario con B; A sigue respondiendo si B no está levantado

### Implementation para User Story 4

- [X] T038 [US4] Implementar en `agente/herramientas.py` `herramientas_consulta(config, entorno) -> list[Herramienta]` con `cliente_a2a.enviar`: conversación `<conversación en curso>><id propio>` (R5), metadata `remitente`, `profundidad + 1` y `ceremonia` si hay, y `TIEMPO_MAXIMO_CONSULTA`; textos del contrato. Hace pasar T036
- [X] T039 [US4] Conectar las consultas en `agente/__main__.py` y en `levantar_agente` de `tests/conftest.py`, después de las del tablero. Registrar el evento `consulta` en `agente/bucle.py`. Hace pasar T037

**Checkpoint**: dos agentes colaboran.

---

## Phase 7: User Story 5 - La ceremonia viaja con el mensaje (Priority: P1)

**Goal**: todo lo que provoca un mensaje queda en el historial con su ceremonia.

**Independent Test**: un mensaje con ceremonia provoca un cambio propio y otro de un agente consultado;
el historial filtrado por esa ceremonia muestra los dos.

### Tests para User Story 5 ⚠️

- [X] T040 [P] [US5] Agregar en `tests/test_agente_a2a.py`: con ceremonia, el QE consulta al PO y este al TA, los tres escriben en el tablero, y el historial filtrado trae los cambios y rechazos de los tres (SC-004); sin ceremonia las entradas quedan sin ella, aunque el mensaje anterior de la conversación la trajera; ceremonia mal formada → error con el formato esperado, sin llamar al modelo ni tocar el tablero (FR-024); dos mensajes simultáneos al mismo agente con ceremonias distintas (guion con `cuando`) dejan cada cambio en la suya; un argumento `ceremonia` del modelo en una herramienta de escritura no cambia la registrada (FR-025)
- [X] T041 [P] [US5] Agregar en `tests/test_herramientas.py` que la ceremonia del `Pedido` sale como `X-Ceremonia` y que sin ella el encabezado no se envía

### Implementation para User Story 5

- [X] T042 [US5] Verificación: la ceremonia sale siempre del `Pedido` en curso en `agente/herramientas.py`, `agente/bucle.py` y `agente/servidor_a2a.py`, nunca de un estado compartido. Terminada cuando pasan T040 y T041; si ya pasan por T026, T033 y T038, no se cambia código

**Checkpoint**: el historial se puede filtrar por ceremonia en toda la cadena.

---

## Phase 8: User Story 6 - Proveedor de modelo configurable (Priority: P1)

**Goal**: el mismo agente funciona con Falso, Ollama o Claude según `.env`, con límites.

**Independent Test**: mismo resultado del bucle con las tres traducciones simuladas; con un límite bajo,
la respuesta avisa el corte.

### Tests para User Story 6 ⚠️

- [X] T043 [P] [US6] Agregar en `tests/test_bucle.py` los límites (FR-029): con máximo 2, el modelo pide exactamente 2 y responde → sin aviso; pide una tercera → no se ejecuta, recibe el error del contrato, se hace una última llamada con `permitir_herramientas=False` y la respuesta termina con el aviso; pide 3 juntas → se ejecutan 2; las llamadas rechazadas, inválidas y las consultas cuentan; la última sin texto → solo el aviso; nunca más de `MAX_LLAMADAS_HERRAMIENTAS + 2` pedidos al modelo; respuesta `cortada` → texto con el aviso de tokens, sin ejecutar sus llamadas; `cortada` sin texto → solo el aviso; después de cualquier corte la memoria guarda el texto **con el aviso**, sin llamadas ni `crudo`, nunca un mensaje vacío, y el mensaje siguiente funciona; contexto (R5): un resultado de herramienta que no entra → se reemplaza por el error del contrato, se hace la última llamada sin herramientas y la respuesta termina con el aviso de contexto, sin cambiar los mensajes que el modelo ya vio; si ni así entra → solo el aviso, sin llamar al modelo
- [X] T044 [P] [US6] Agregar en `tests/test_proveedores.py` Ollama con `httpx2.MockTransport` (R9): cuerpo enviado a `/api/chat` (`model`, `stream: false`, `think`, `options.num_ctx`, `options.num_predict`, `tools` con `type: function`, `messages` con `system`, `user`, `assistant` con `tool_calls` y `tool` con `tool_name`); el mensaje del asistente se reenvía tal como llegó si tiene `crudo`; respuesta con texto y con llamadas (ids generados únicos); `done_reason: "length"` → `cortada`; `permitir_herramientas=False` → sin `tools`; errores en español: sin conexión (nombra la URL), modelo no instalado (404: sugiere `ollama pull <modelo>`), tiempo vencido, 500 y respuesta que no es JSON (FR-028, FR-030)
- [X] T045 [US6] Agregar en `tests/test_proveedores.py` Claude con `AsyncAnthropic(http_client=DefaultAsyncHttpxClient(transport=httpx2.MockTransport(...)))` (R8): cuerpo enviado (`model`, `max_tokens`, `system`, `tools` con `input_schema`, `cache_control`, `output_config.effort`; con `CLAUDE_ESFUERZO=ninguno` no va `output_config`; nunca `thinking` ni `temperature`); bloques de razonamiento reenviados sin cambios; todos los `tool_result` en un solo mensaje `user`, con `is_error`; asistente sin `crudo` armado desde `texto` y `llamadas`, sin bloques de texto vacíos; `stop_reason` `tool_use`, `end_turn`, `max_tokens` → `cortada`, y `refusal` → `ErrorModelo` que dice que el modelo se negó; `permitir_herramientas=False` → `tool_choice: none` con las mismas `tools`; errores 401, 403, 404, 429, 500 y sin conexión en español y sin la key (FR-030); se usa la key del entorno cargado, aunque haya otra en `os.environ`
- [X] T046 [P] [US6] Agregar en `tests/test_agente_a2a.py`: con el modelo no disponible el agente responde el error y atiende el mensaje siguiente; una herramienta o un mensaje que contiene la API key configurada no la muestra en la respuesta, la terminal ni el log (SC-011); repetir el mismo mensaje desde cero da las mismas llamadas y la misma respuesta

### Implementation para User Story 6

- [X] T047 [US6] Agregar en `agente/bucle.py` los límites de llamadas, de tokens y de contexto (control antes de **cada** llamada al modelo) según [data-model.md](data-model.md#procesamiento-de-un-mensaje), con los avisos de [contracts/a2a.md](contracts/a2a.md#respuesta) y un evento `aviso` en el registro. Hace pasar T043
- [X] T048 [P] [US6] Implementar `agente/proveedor_ollama.py`: `crear_ollama(entorno, transporte=None) -> Proveedor` con `contexto = OLLAMA_CONTEXTO - MAX_TOKENS_RESPUESTA` y `TIEMPO_MAXIMO_MODELO`. Hace pasar T044
- [X] T049 [P] [US6] Implementar `agente/proveedor_claude.py`: `crear_claude(entorno, transporte=None) -> Proveedor` con `contexto = 150000`, `TIEMPO_MAXIMO_MODELO` y la API key explícita; excepciones del SDK de la más específica a la más general. Hace pasar T045
- [X] T050 [US6] Completar `crear_proveedor` en `agente/proveedores.py` con `ollama` y `claude`, importando cada módulo solo cuando se elige, y mostrar proveedor y modelo al arrancar en `agente/__main__.py`. Hace pasar T046

**Checkpoint**: cambiar de modelo es cambiar `.env`.

---

## Phase 9: User Story 7 - Ver qué hace cada agente (Priority: P1)

**Goal**: terminal y logs alcanzan para reconstruir qué pasó.

**Independent Test**: un mensaje con un pedido aceptado, uno rechazado y una consulta aparece completo y
en orden en la terminal y en el log.

### Tests para User Story 7 ⚠️

- [X] T051 [P] [US7] Completar `tests/test_registro.py` según [contracts/comandos-y-log.md](contracts/comandos-y-log.md): símbolo y formato de cada tipo de evento; nombre del agente alineado y repetido en cada línea de un contenido largo; color del rol cuando la salida es una terminal (Ana y Bruno con el mismo color y distinto nombre); sin códigos ANSI si no es terminal o con `NO_COLOR`; resultado aceptado: solo el `mensaje` en la terminal y el contenido completo en el log; rechazo con el motivo; cada evento se escribe con una sola llamada a `write`; log sin ANSI, con fecha y hora con desplazamiento, ceremonia o `-`, conversación completa y sangría en las líneas siguientes; acentos, ñ y símbolos intactos en UTF-8 (FR-032, FR-033, FR-034)
- [X] T052 [P] [US7] Agregar en `tests/test_agente_a2a.py`: tras un mensaje al QE con un pedido aceptado, uno rechazado y una consulta al PO, `logs/qe.log` tiene los eventos en orden y `logs/po.log` muestra que preguntó Quality Engineer, con la misma ceremonia (SC-010)

### Implementation para User Story 7

- [X] T053 [US7] Completar `agente/registro.py` con el formato, los colores y los símbolos del contrato; habilitar ANSI en Windows con `os.system("")` solo si la salida es una terminal (R14). Hace pasar T051
- [X] T054 [US7] Verificación: `agente/bucle.py` y `agente/servidor_a2a.py` registran los siete eventos de data-model.md (`recibido`, `herramienta`, `resultado`, `consulta`, `respuesta`, `aviso`, `error`), cada uno con su `Pedido`. Terminada cuando pasa T052; se agrega solo el evento que falte

**Checkpoint**: todas las stories P1 completas.

---

## Phase 10: User Story 8 - Levantar y detener el equipo (Priority: P2)

**Goal**: un comando levanta tablero y agentes; otro, o Ctrl+C, detiene todo sin dejar restos.

**Independent Test**: levantar con el modelo falso, verificar que responden, detener y verificar que no
quedan procesos ni puertos ocupados.

### Tests para User Story 8 ⚠️

- [X] T055 [P] [US8] Escribir `tests/test_equipo.py` con procesos reales en la fixture `proyecto` (directorio de trabajo = carpeta temporal, `PYTHONPATH` = raíz del repo; R16), con tiempos máximos en cada espera: levantar `sm` y `po` muestra las tres URLs y ambos responden su Agent Card; `detener` desde otro proceso termina todo con código 0 y los puertos quedan libres; la interrupción del lanzador (`CTRL_BREAK_EVENT` en Windows, que se trata igual que Ctrl+C; `SIGINT` en otros sistemas) termina todo en orden, sin trazas y con los puertos libres (FR-037); matar el lanzador de golpe también termina los hijos; un agente que no arranca (herramienta inexistente en su `agente.yaml`) → código 1, nombra al agente y el motivo, y no queda nada levantado; con `TIEMPO_MAXIMO_ARRANQUE=1` el plazo vence, dice qué componente faltó y no queda nada levantado (FR-036)
- [X] T056 [US8] Agregar en `tests/test_equipo.py` los casos sin levantar procesos: id desconocido, configuración inválida y puerto ocupado → código 1 sin lanzar nada; equipo ya levantado → lo dice; `detener` sin nada levantado → lo dice, código 0; puerto de control usado por otro programa → código 1 y no se le manda nada; el puerto de control ignora cualquier línea distinta de `detener`; sin subcomando → código 2. Verificar que sin ids se lanzan el tablero y los seis agentes, reemplazando el lanzamiento de procesos

### Implementation para User Story 8

- [X] T057 [P] [US8] Implementar `equipo/hijo.py` (R15): un hilo lee `sys.stdin` hasta el cierre y hace `signal.raise_signal(signal.SIGINT)`; ejecuta el módulo pedido con `runpy.run_module(..., run_name="__main__", alter_sys=True)`; atrapa el `KeyboardInterrupt` final para salir con 0 sin traza
- [X] T058 [US8] Implementar `equipo/lanzador.py`: valida la configuración de todos los agentes pedidos y los puertos; `lanzar` con `subprocess.Popen` sobre `equipo.hijo`, `stdin=PIPE`, grupo de procesos propio y `PYTHONUTF8=1`; salida del tablero a `logs/tablero.log` y la de los agentes a la terminal; espera al tablero y después a los agentes en paralelo hasta que cada Agent Card tenga el nombre esperado, o hasta que venza `TIEMPO_MAXIMO_ARRANQUE` (un único plazo desde el comienzo, para el tablero y los agentes), o hasta que un proceso termine; cierre en orden (agentes, después tablero), cerrando `stdin` y forzando a los 10 s, tanto con `SIGINT` como con `SIGBREAK` y también durante el arranque; si un hijo termina solo con el equipo levantado, lo avisa en la terminal y sigue
- [X] T059 [US8] Agregar en `equipo/lanzador.py` el puerto de control (`lanzador.puerto`, solo `127.0.0.1`) con el protocolo de [contracts/comandos-y-log.md](contracts/comandos-y-log.md#pedido-de-cierre), y `detener(raiz) -> int`
- [X] T060 [US8] Implementar `equipo/__main__.py`: `main(argv=None, raiz=Path(".")) -> int` con `argparse`, subcomandos `levantar [id ...]` y `detener`, UTF-8 y la salida de ejemplo del contrato. Hace pasar T055 y T056

**Checkpoint**: el equipo se maneja con dos comandos.

---

## Phase 11: User Story 9 - Mandarle un mensaje a un agente desde la terminal (Priority: P2)

**Goal**: mandar un mensaje y ver la respuesta sin otra herramienta.

**Independent Test**: con el PO levantado, mandar mensajes con y sin ceremonia y ver la respuesta.

### Tests para User Story 9 ⚠️

- [X] T061 [P] [US9] Agregar en `tests/test_equipo.py`, con `levantar_agente` y llamando a `main` de `equipo`: muestra la respuesta y la conversación; `--ceremonia` llega al historial del tablero; `--conversacion` continúa la anterior y sin ella empieza una nueva; código 1 y mensaje en español en stderr para id desconocido (lista los válidos), texto vacío, ceremonia mal formada (sin enviar nada), agente no levantado (sugiere cómo levantarlo), tiempo vencido y error del agente (FR-038)

### Implementation para User Story 9

- [X] T062 [US9] Agregar en `equipo/__main__.py` el subcomando `mensaje <id> "<texto>" [--ceremonia] [--conversacion]` con `cliente_a2a.enviar` y `TIEMPO_MAXIMO_MENSAJE`. Hace pasar T061

**Checkpoint**: todas las stories completas.

---

## Phase 12: Polish & cross-cutting

**Purpose**: guion de ejemplo, prueba final y verificación de toda la spec.

- [X] T063 [P] Crear `tests/guiones/ejemplo.yaml` con las respuestas de los pasos 1 a 3 de la sección 2 de [quickstart.md](quickstart.md) (`po` crea una story en `F-1` y responde la consulta del QE; `dev-ana` intenta `crear_story`; `qe` consulta al PO), usando `cuando` para no depender del orden, y al menos una respuesta para cada uno de los otros agentes. Agregar en `tests/test_proveedores.py` que el guion se puede leer para los seis
- [X] T064 [P] Implementar `scripts/recorrido_equipo.py` (quickstart, sección 5): verifica que el equipo no esté levantado; guarda una copia del tablero, lo reinicia y carga una Feature de prueba propia con `tablero.admin`; muestra al empezar y al terminar la ruta de la copia y cómo volver a ella (con el equipo detenido, copiar ese archivo sobre `datos/tablero.db`); levanta el equipo con el proveedor de `.env`; manda los mensajes con una ceremonia; muestra respuestas e historial; hace las cuatro comprobaciones de la tabla; detiene todo siempre, también si algo falla; termina con el resumen OK/FALLA y código 0 o 1. No es un test de pytest
- [X] T065 Recorrer la spec y anotar en `specs/002-agente-a2a/checklists/cobertura.md` qué test cubre cada FR (001–038), SC y edge case; escribir los tests que falten en el archivo que corresponda de `tests/`
- [X] T066 Correr `uv run ruff check .`, `uv run ruff format --check .` y `uv run pytest` 10 veces seguidas (SC-008), sin Ollama levantado; corregir cualquier test inestable en `tests/`
- [X] T067 Ejecutar las secciones 2, 3 y 4 de [quickstart.md](quickstart.md) con el modelo falso, usando una carpeta temporal con copia de `config/`, `roles/`, `tests/guiones/` y un `.env` propio, para no tocar el tablero ni el `.env` del usuario; medir el arranque completo (menos de 1 minuto, SC-009); corregir `specs/002-agente-a2a/quickstart.md` si algo no coincide
### Enmienda del 04/12: proveedor compatible con OpenAI (Gemini gratis) — US6, FR-028a, R19

Se agregan después de T067 y **se ejecutan antes de T068**.

- [X] T069 [P] [US6] Agregar en `tests/test_agente_entorno.py`: `MODELO_PROVEEDOR=compatible` exige `COMPATIBLE_MODELO` y `COMPATIBLE_API_KEY` (el mensaje nombra la variable y nunca muestra la key); `COMPATIBLE_URL` por defecto es la de Gemini y tiene que empezar con `http://` o `https://` (se acepta con o sin `/` final); `COMPATIBLE_CONTEXTO` por defecto 32768 y mayor que `MAX_TOKENS_RESPUESTA` (por defecto 4096 con `compatible`); la key se lee solo de `.env`
- [X] T070 [P] [US6] Agregar en `tests/test_proveedores.py` el proveedor compatible con `httpx2.MockTransport` (R19): `POST .../chat/completions` con `Authorization: Bearer`, `model`, `max_tokens`, `messages` (`system`, `user`, `assistant` con `tool_calls`, `tool` con `tool_call_id`) y `tools` con `type: function` y `parameters`; `permitir_herramientas=False` → sin `tools`; respuesta con texto y con llamadas (argumentos en texto JSON → dict); argumentos inválidos → no se ejecutan y el modelo recibe un error claro; `finish_reason: "length"` → `cortada`; 429 → reintenta con espera (con y sin `Retry-After`) y responde bien si el segundo intento sale; 429 persistente → error en español de límite de uso del plan gratuito, sin superar `TIEMPO_MAXIMO_MODELO`; 401/403 (key inválida, sin mostrarla), 404 (modelo; nombra `COMPATIBLE_MODELO`), 500, sin conexión (nombra la URL) y respuesta que no es JSON, todos en español (FR-028a, FR-030, FR-031)
- [X] T071 [US6] Agregar en `tests/test_agente_a2a.py` un punta a punta con el proveedor compatible contra un servidor falso local que habla Chat Completions (sin internet): el PO crea una story y el historial del tablero la muestra a su nombre; una consulta del QE al PO funciona igual que con el falso
- [X] T072 [US6] Implementar `agente/proveedor_compatible.py`: `crear_compatible(entorno, transporte=None) -> Proveedor` con `httpx2`, `contexto = COMPATIBLE_CONTEXTO - MAX_TOKENS_RESPUESTA` y `TIEMPO_MAXIMO_MODELO`; agregar las variables a `agente/entorno.py` y a `.env.example` (con un comentario que explica cómo sacar la key gratis en Google AI Studio y que no hay que activar la facturación); agregar `compatible` en `crear_proveedor` (`agente/proveedores.py`), importado solo cuando se elige; mostrar proveedor y modelo al arrancar. Hace pasar T069, T070 y T071
- [X] T073 [US6] Actualizar `scripts/recorrido_equipo.py`: con `compatible`, antes de tocar el tablero verificar con `GET {COMPATIBLE_URL}models` que la key funciona y que `COMPATIBLE_MODELO` existe (si no, listar algunos modelos disponibles y terminar sin cambios). Actualizar `quickstart.md` (cómo usar Gemini gratis: crear la key en AI Studio, no activar la facturación, completar el `.env`, ver los límites en AI Studio) y `checklists/cobertura.md` con FR-028a
- [X] T074 Correr `uv run ruff check .` y `uv run pytest` completos; dejar todo en verde

- [X] T068 **PARADA**: pedirle al usuario que haga la prueba final con Gemini a través del proveedor compatible, o con Ollama local (`uv run python scripts/recorrido_equipo.py`, sección 5 de [quickstart.md](quickstart.md)) y revise las instrucciones de `roles/`. Claude no ejecuta esta prueba. La spec se cierra con su confirmación. **Hecha por el usuario con Gemini (`gemini-3.8-flash`): 4 de 4 OK**

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias.
- **Foundational (Phase 2)**: depende de Setup; bloquea todas las stories.
- **User Stories (Phases 3–11)**: dependen de Foundational y entre sí según la tabla.
- **Polish (Phase 12)**: depende de todas las stories.

### User Story Dependencies

| Story | Depende de | Motivo |
|---|---|---|
| US1 | Foundational | — |
| US2 | US1 | Un agente se arma con su configuración |
| US3 | US2 | Las herramientas se usan dentro del bucle |
| US4 | US3 | Usa `Herramienta` y el ciclo de herramientas |
| US5 | US4 | La propagación pasa por tablero y consultas |
| US6 | US3 (límites); T046 usa US2 | Los proveedores (T044, T045, T048, T049) solo necesitan Foundational |
| US7 | US4 | T052 necesita una consulta; T051 y T053 solo Foundational |
| US8 | US2 | Levanta agentes completos |
| US9 | US2 | Manda mensajes con `cliente_a2a`; comparte `equipo/__main__.py` con US8 |

Orden recomendado: US1 → US2 → US3 → US4 → US5 → US6 → US7 → US8 → US9.

### Within Each User Story

- Tests primero; tienen que fallar antes de implementar. Se marcan terminados cuando pasan.
- `agente/bucle.py`, `agente/herramientas.py`, `agente/__main__.py`, `tests/conftest.py`,
  `tests/test_bucle.py` y `tests/test_agente_a2a.py` los tocan varias stories: entre stories, esas
  tareas van en secuencia.
- T014–T017 escriben en el mismo archivo, igual que T044 y T045, y T055 y T056: van en secuencia.

### Parallel Opportunities

- Setup: T002–T006 en paralelo, después de T001.
- Foundational: T007, T009 y T011 en paralelo; T008 antes de T010 (usa `ErrorConfiguracion`); T012
  independiente.
- US1: T021 y T022 en paralelo con T018–T020.
- US6: T048 y T049 en paralelo, y se pueden adelantar apenas termina Foundational.
- Polish: T063 y T064 en paralelo.

---

## Parallel Example: User Story 1

```text
# Roles reales, mientras se implementa la validación:
Task: "T021 roles/sm y roles/po"
Task: "T022 roles/ta, roles/qe y roles/dev"
Task: "T018 agente/configuracion.py"
```

## Parallel Example: User Story 6

```text
Task: "T048 agente/proveedor_ollama.py"
Task: "T049 agente/proveedor_claude.py"
Task: "T047 límites en agente/bucle.py"
```

---

## Implementation Strategy

### MVP First

1. Phase 1 y Phase 2.
2. US1: configuración válida y errores claros.
3. US2: un agente responde por A2A. Es el primer punto en que hay algo para probar a mano.
4. **Parar y validar**: `uv run python -m agente --agente po` con el modelo falso.

### Entrega incremental

1. US1 + US2 → un agente que conversa.
2. US3 → trabaja sobre el tablero con los permisos de su rol (principio II).
3. US4 + US5 → los agentes colaboran y todo queda asociado a la ceremonia.
4. US6 + US7 → modelos reales con límites, y visibilidad completa. Terminan las P1.
5. US8 + US9 → manejo del equipo con comandos.
6. Polish y parada para la prueba del usuario antes de la spec 003.

---

## Notes

- [P] = archivos distintos, sin dependencias pendientes.
- [USn] mapea cada tarea a su story para trazabilidad.
- T068 es una parada: Claude no ejecuta la prueba con Ollama.
- Fuera de alcance (no implementar ni "de paso"): ceremonias, agendas, actas, timebox por turnos,
  conocimiento de proceso detallado, validación con modelos reales, Jira, AG-UI, memoria persistente.
- Commit después de cada fase o grupo lógico, cuando el usuario lo pida.
