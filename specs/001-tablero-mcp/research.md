# Research: Tablero del equipo (spec 001)

Fase 0 del plan. Las decisiones base vienen de `docs/entradas-specs/001-tablero-plan.md`; acá se
registran esas decisiones y se resuelven los puntos que el documento dejaba abiertos.

## R1. Transporte MCP y servidor

- **Decision**: un único proceso con `MCPServer` (`mcp.server.mcpserver`) del SDK oficial `mcp`,
  versión `>=2.3.0,<3`, transporte **Streamable HTTP**, en
  `127.0.0.1:<puerto de config/sistema.yaml>`. Comando: `uv run python -m tablero.servidor_mcp`.
- **Versión del SDK**: el plan original nombraba `FastMCP`, la clase del SDK 1.x. Al implementar,
  `uv add mcp` instaló la 2.3.0, donde esa clase pasó a llamarse `MCPServer` y cambiaron el
  acceso a los encabezados y el cliente (ver R2 y R9). Se fija `mcp>=2.3.0,<3` en
  `pyproject.toml` para no depender de la API vieja ni de una 3.x futura.
- **Rationale**: seis agentes usan el tablero a la vez; stdio es un cliente por proceso.
  Streamable HTTP es el transporte HTTP vigente del SDK.
- **Alternatives considered**: stdio (un servidor por agente sobre la misma base: duplica
  procesos y la identidad dependería de cómo se lanza cada uno); SSE (transporte heredado).

## R2. Identidad del que llama

- **Decision**: encabezado HTTP `X-Agente: <id>`, que pone el programa del agente (spec 002). El
  servidor lo lee de los encabezados HTTP del contexto de la herramienta (`ctx.headers` en el
  SDK 2.x), lo busca en `config/equipo.yaml` y obtiene nombre y
  rol. La resolución vive en una función pura `resolver_identidad(encabezados, equipo)` que
  devuelve la identidad o el motivo del rechazo.
- Sin encabezado o con un id desconocido: se rechaza con un error en español y se registra en el
  historial como pedido rechazado (agente = valor recibido o `"(sin identidad)"`, rol vacío).
- Ninguna herramienta tiene parámetros `rol` ni `agente` (SC-006): el modelo no puede elegirlos.
- **Rationale**: FR-001 y principio II; la identidad la fija la configuración, no el modelo.
- **Alternatives considered**: parámetro `agente` en cada herramienta (lo controlaría el modelo:
  viola FR-001); un puerto por agente (más configuración sin ganar nada en un sistema local).
- **Verificado al implementar**: el acceso a los encabezados desde el `Context` depende de la
  versión del SDK; con `mcp` 2.x es `ctx.headers`. La versión queda fijada en `pyproject.toml` y
  `uv.lock`, y los tests de punta a punta lo cubren (R9).

## R3. Ceremonia en curso

- **Decision**: encabezado opcional `X-Ceremonia` con formato `<AAAA-MM-DD_HH-MM-SS>_<ceremonia>`
  (mismo nombre que la carpeta del acta). Se valida con la expresión
  `^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[a-z0-9-]+$`. Si viene con formato inválido, el pedido se
  rechaza (es un error del programa del agente y conviene verlo enseguida).
- **Rationale**: FR-027 y FR-029 (consultar historial por ceremonia); resuelve el punto que
  `/speckit-clarify` dejó para el plan: texto libre validado solo por formato.
- **Alternatives considered**: lista cerrada de ceremonias (obligaría a tocar el tablero al
  agregar ceremonias); ignorar valores inválidos (se perderían cambios del acta sin aviso).

## R4. Respuestas y errores de las herramientas

- **Decision**: una herramienta exitosa devuelve un objeto con `mensaje` (español, qué se hizo)
  y los datos afectados. Un rechazo hace que la herramienta devuelva directamente un
  `CallToolResult(is_error=True)` con el mensaje en español como único contenido de texto; el
  cliente recibe un resultado con `isError: true`. El mensaje dice qué se pidió, desde qué estado
  o con qué valor, por qué no se permite y, si aplica, quién puede hacerlo o qué falta.
- **Por qué no `ToolError`**: en el SDK 2.x, el servidor le antepone al mensaje de `ToolError` el
  texto en inglés `"Error executing tool <nombre>: "`. El contrato pide que el agente reciba el
  mensaje en español tal cual (FR-003, idioma de los mensajes). Un `CallToolResult` devuelto por
  la herramienta el SDK lo pasa sin tocar. Por eso el servicio levanta `Rechazo`, y
  `servidor_mcp.py` lo convierte en ese resultado (helper `error()`).
- **Límite conocido**: si el agente manda parámetros con tipo inválido, el SDK los rechaza antes
  de llegar a la herramienta y responde con su propio mensaje en inglés.
- **Rationale**: FR-003, FR-017, SC-004. El agente recibe el error y sigue (principio II).
- **Alternatives considered**: devolver `{ok: false}` como resultado normal (el agente podría
  tomarlo como éxito); levantar `ToolError` (agrega el prefijo en inglés).

## R5. Herramientas por intención, no un "cambiar campo" genérico

- **Decision**: herramientas agrupadas por quién las usa (`editar_story` para los campos del PO,
  `estimar_story` para story points y riesgo, `registrar_dor`, `asignar_sprint`, `tomar_story` y
  `soltar_story`, `marcar_bloqueo`, `cambiar_estado`, etc.; ver
  [contracts/herramientas-mcp.md](contracts/herramientas-mcp.md)). Los permisos se validan
  igual en el servicio, contra la tabla de `reglas.py`.
- **Rationale**: parámetros tipados son más claros para un modelo que un `valor` libre, y
  facilitan que en la spec 002 cada `agente.yaml` habilite solo las herramientas de su rol.
- **Alternatives considered**: `cambiar_campo(story, campo, valor)` (un solo esquema laxo; más
  errores de tipo del modelo).
- **Features**: no hay herramientas para crear, editar ni borrar Features. Un intento llega como
  "herramienta desconocida" desde el SDK; los tests verifican que esas herramientas no existen
  (FR-008).

## R6. Almacenamiento SQLite y transacciones

- **Decision**: `sqlite3` de la biblioteca estándar, sin ORM. Archivo `datos/tablero.db` (ruta
  en `config/sistema.yaml`; `datos/` en `.gitignore`). El esquema se crea al abrir si no existe.
  Una conexión por operación, `isolation_level=None` y transacción explícita
  `BEGIN IMMEDIATE` … `COMMIT`/`ROLLBACK`, con `timeout` de 5 s para esperar el bloqueo.
- Flujo de un pedido en el servicio: abrir transacción → leer → validar con `reglas.py` →
  escribir cambios + historial → `COMMIT`. Si se rechaza: `ROLLBACK` y, en una transacción nueva,
  registrar el rechazo en el historial. Así un rechazo nunca cambia datos (FR-006) y siempre queda
  registrado (FR-028).
- **Rationale**: escrituras serializadas también entre procesos (servidor y comandos de
  administración); sin dependencias nuevas.
- **Alternatives considered**: SQLAlchemy (dependencia no justificada); una conexión compartida
  con lock en memoria (no protege contra el proceso de administración).

## R7. Interfaz de almacenamiento intercambiable

- **Decision**: `tablero/almacen.py` define la interfaz como `typing.Protocol` (operaciones de
  lectura y escritura + un administrador de contexto `transaccion()`); `almacen_sqlite.py` la
  implementa. El servicio recibe el almacén por parámetro.
- **Rationale**: FR-005 y la spec 005 (Jira) exigen reemplazar solo el almacenamiento. Un
  `Protocol` documenta y verifica (Ruff/tipos) qué tiene que implementar `almacen_jira.py`.
- **Alternatives considered**: módulos con funciones que reciben una conexión `sqlite3` (atan la
  firma a SQLite). Ver Complexity Tracking del plan: es la única clase que no exige un SDK.

## R8. Fechas, horas y consola de Windows

- **Decision**: marcas de tiempo en **hora local del sistema con su desplazamiento**, ISO 8601 a
  segundos (`datetime.now().astimezone().isoformat(timespec="seconds")`, p. ej.
  `2026-11-13T15:42:10-03:00`). Nombres de copias con `AAAA-MM-DD_HH-MM-SS` en hora local.
- **Rationale**: la PC del usuario está en hora de Argentina, así que da el mismo resultado que
  America/Argentina/Buenos_Aires. En Windows, `zoneinfo` no trae la base de husos horarios y
  nombrar la zona exigiría agregar la dependencia `tzdata`, que el documento de entrada no
  autoriza.
- **Alternatives considered**: `ZoneInfo("America/Argentina/Buenos_Aires")` + `tzdata` (una
  dependencia más solo para eso).
- **Consola**: `admin.py` y `servidor_mcp.py` llaman a `sys.stdout.reconfigure(encoding="utf-8")`
  y `sys.stderr.reconfigure(...)` al arrancar; los archivos se abren siempre con
  `encoding="utf-8"`. El quickstart recomienda `chcp 65001` en CMD.

## R9. Tests

- **Decision**:
  - `tests/test_reglas.py`: matriz completa 11 × 11 × 5 (605 casos) con `pytest.mark.parametrize`
    contra una tabla esperada escrita a mano en el test (no derivada de `reglas.py`); tabla de
    permisos por campo; dueños del DoR; valores válidos.
  - `tests/test_servicio_*.py`: `AlmacenSqlite(":memory:")` nuevo por test (fixture). Un test por
    escenario de aceptación de la spec, más "rechazo no cambia nada + queda en historial".
  - `tests/test_servidor_mcp.py`: pocos tests de punta a punta. Levanta la app Streamable HTTP
    con `uvicorn` (ya es dependencia de `mcp`) en un hilo y puerto libre, y se conecta con
    `mcp.Client(streamable_http_client(url, http_client=...))`. El cliente HTTP es un
    `httpx2.AsyncClient` (lo trae `mcp` 2.x) con los encabezados `X-Agente`/`X-Ceremonia`.
    Verifica identidad,
    rechazo sin identidad, que ninguna herramienta tenga parámetros `rol`/`agente` ni mencione el
    almacenamiento, y el formato de los errores. Tests async con el plugin de pytest de `anyio`
    (viene con `anyio`, dependencia de `mcp`).
  - `tests/test_admin.py`: cada comando con `tmp_path` (base y archivos temporales).
- **Rationale**: principio VI (tests del software determinísticos, sin LLM); esta spec no usa
  modelos. La tabla esperada independiente evita que un error en `reglas.py` se "confirme" a sí
  mismo.
- **Alternatives considered**: `create_connected_server_and_client_session` (memoria) para todo:
  no pasa por HTTP y no permite probar encabezados; se usa solo si hace falta un test rápido de
  herramientas.

## R10. Dependencias

| Dependencia | Tipo | Justificación |
|---|---|---|
| `mcp>=2.3.0,<3` | runtime | SDK oficial de MCP (constitución, Restricciones técnicas). Trae `uvicorn`, `starlette`, `httpx2`, `anyio`, `pydantic`. Versión fijada por la API 2.x (R1). |
| `pyyaml` | runtime | Leer `config/sistema.yaml` y `config/equipo.yaml`. |
| `pytest` | dev | Tests (constitución). |
| `ruff` | dev | Lint y formato (constitución). |

Ninguna otra. `argparse`, `sqlite3`, `datetime` y `re` son de la biblioteca estándar.

## Sin NEEDS CLARIFICATION pendientes

Todos los puntos del Technical Context quedaron resueltos arriba.
