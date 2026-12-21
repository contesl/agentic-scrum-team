# Research: Programa genérico de agente (spec 002)

Fase 0 del plan. Las decisiones base vienen de `docs/entradas-specs/002-agente-plan.md`; acá se
registran esas decisiones y se resuelven los puntos que el documento dejaba abiertos.

Lo marcado como **Verificado** se probó el 2026-12-04 en un entorno descartable (Windows 10,
Python 3.13.2) con las versiones que instala hoy `uv add`: `a2a-sdk` 1.4.0, `anthropic` 2.17.0 y
`mcp` 2.3.0.

## R1. Servidor y cliente A2A

- **Decision**: `a2a-sdk[http-server]>=1.4,<2`, protocolo A2A 1.0, enlace **JSON-RPC** sobre HTTP,
  sin streaming. Cada agente es una app Starlette servida con `uvicorn`:
  `create_agent_card_routes(tarjeta)` + `create_jsonrpc_routes(manejador, rpc_url="/")`, con
  `DefaultRequestHandler(agent_executor, InMemoryTaskStore(), agent_card)`.
- El agente responde con un único `Message` (no crea un `Task`): es el flujo "respuesta inmediata"
  que admite el SDK y alcanza para texto completo, sin envío parcial (Assumptions de la spec).
- **Cliente** (`agente/cliente_a2a.py`): `A2ACardResolver` + `ClientFactory(ClientConfig(
  httpx_client=..., streaming=False))`. Lo usan las consultas entre agentes y el comando `mensaje`.
- **Verificado**:
  - La API 1.x usa tipos protobuf (`Message`, `Part(text=...)`, `Role.ROLE_USER`), no los modelos
    pydantic de la 0.x. Los números de la metadata vuelven como `float` (`1` → `1.0`): la
    profundidad se valida y se convierte a entero.
  - El cliente acepta un `httpx2.AsyncClient`, así que el proyecto usa una sola librería HTTP.
  - Una cadena A → B → A funciona: A atiende mientras espera a B (FR-014).
  - Dos mensajes del mismo `contextId` se ejecutan **a la vez**: el SDK no los serializa. Ver R5.
- **Alternatives considered**: enlace REST o gRPC (no aportan nada acá; gRPC suma dependencias);
  responder con `Task` (estados y artefactos que nadie usa todavía).

## R2. Errores por A2A en español

- **Decision**: el ejecutor atrapa **toda** excepción. Los mensajes inválidos se responden con
  `InvalidParamsError(message=<español>)` y las fallas con `InternalError(message=<español>)`, sin
  el texto de la excepción original. El detalle técnico va solo al archivo de log del agente.
- Los errores que el SDK detecta **antes** del ejecutor (JSON roto, método inexistente, mensaje sin
  partes, versión no soportada) vienen en inglés. La ruta JSON-RPC se envuelve en una función que
  reemplaza su mensaje por uno en español según el código. Solo toca errores del SDK: los propios ya
  están en español.
- El logger `a2a` se silencia en la terminal: el SDK imprime la traza completa por cada error, aun
  por un mensaje inválido.
- **Verificado**: una excepción sin atrapar llega al cliente con su texto interno (`secreto
  interno`); los errores propios llegan con su mensaje; el reemplazo funciona para los códigos
  -32700, -32601 y -32602. Una parte que no es texto llega como texto vacío, así que la valida el
  ejecutor.
- **Alternatives considered**: devolver el error como texto normal (quien consulta no lo distingue
  de una respuesta); dejar los errores del SDK en inglés (incumple FR-012).

## R3. Metadata del mensaje

- **Decision**: viajan en `message.metadata`: `ceremonia` (opcional), `profundidad` (entero, 0 si
  falta) y `remitente` (id del agente que consulta; `usuario` si falta). Contrato en
  [contracts/a2a.md](contracts/a2a.md).
- La ceremonia se valida con `tablero.configuracion.validar_ceremonia`, la misma regla del tablero,
  antes de llamar al modelo (FR-024). Profundidad negativa o no entera, o remitente desconocido:
  mensaje inválido.
- Esos datos forman un `Pedido` inmutable que se pasa a las herramientas. El modelo nunca los ve como
  parámetros ni puede cambiarlos (FR-016, FR-022, FR-025), y dos mensajes simultáneos no se mezclan
  porque no hay estado global.
- El modelo sí sabe quién le habla: el texto que recibe empieza con `[Mensaje de <nombre> (<id>)]`.
- **Alternatives considered**: encabezados HTTP (se pierden si cambia el transporte A2A); una
  extensión formal de A2A (más ceremonia que valor entre agentes propios).

## R4. Profundidad de consultas

- **Decision**: con profundidad recibida `p` y máximo `M`, una consulta se envía solo si `p < M`, y
  viaja con `p + 1`. Con `M = 2`: el usuario le escribe a A (0), A consulta a B (1), B a C (2) y C ya
  no puede. Con `M = 0` nadie consulta.
- Al llegar al límite la herramienta **sigue ofrecida** y devuelve el error que explica el límite,
  como pide FR-022. Además, la lista de herramientas no cambia dentro de una conversación (ver R8).
- **Alternatives considered**: no ofrecer las consultas al llegar al límite (contradice la spec).

## R5. Memoria y concurrencia

- **Decision**: un diccionario en memoria por `contextId` con los mensajes y un `asyncio.Lock`. Los
  mensajes de una conversación se procesan de a uno, en orden de llegada; los de conversaciones
  distintas, a la vez (FR-013, FR-014).
- **Conversación de una consulta**: A, en la conversación `X`, consulta a B en la conversación
  `X>a` (con el id de A). Es estable, así que A puede repreguntar; es distinta de la del usuario con
  B; y en A → B → A la consulta de vuelta entra en `X>a>b`, que no es `X`. Por eso nunca espera el
  candado que tiene tomado el mensaje original y no hay bloqueo mutuo.
- La memoria guarda el intercambio completo, con llamadas y resultados. Si se guardara solo el texto,
  los modelos chicos verían respuestas como "creé la story" sin ninguna llamada y tenderían a
  imitarlas sin usar la herramienta.
- Un intercambio se agrega a la memoria solo si terminó con respuesta. Si falló, la conversación
  queda como estaba; los cambios ya hechos en el tablero quedan y se pueden volver a consultar.
- **Recorte**: al empezar cada mensaje, si el historial previo (estimado en caracteres / 3) ocupa más de
  la mitad de lo que admite el proveedor, se descartan intercambios completos desde el más antiguo y
  se avisa en el log. La otra mitad queda para las instrucciones, las herramientas y el mensaje en
  curso.
- **Control antes de cada llamada al modelo**: se estima el pedido completo, también a mitad del bucle.
  - Si no entra en la primera llamada, el agente responde con un error claro.
  - Si deja de entrar por los últimos resultados de herramientas, que el modelo todavía no vio, se
    reemplazan por un error corto y se hace la última llamada sin herramientas; la respuesta termina
    con un aviso de corte. Si ni así entra, la respuesta es solo el aviso.
  - Dentro del bucle no se toca nada que el modelo ya haya visto (R8). Así ningún proveedor recibe un
    pedido que cortaría sin avisar, como hace Ollama.
- **Alternatives considered**: resumir lo viejo con el modelo (costo y complejidad); contar tokens
  exactos (cada proveedor cuenta distinto y Ollama no ofrece cómo hacerlo antes de pedir).

## R6. Tablero por MCP

- **Decision**: `mcp.Client` + `streamable_http_client` con un `httpx2.AsyncClient` que lleva
  `X-Agente` y, si hay, `X-Ceremonia`, igual que `conectar()` en `tests/conftest.py`. Se abre una
  conexión **por llamada**: los encabezados salen del `Pedido` en curso, y si el tablero se cae y
  vuelve no hay nada que reconectar (FR-019).
- Al arrancar se pide `list_tools()` una vez: valida los nombres de `agente.yaml` y da las
  descripciones y esquemas que se le ofrecen al modelo. Si el tablero no responde, el agente no
  arranca y dice cómo levantarlo.
- Un resultado con `is_error` vuelve al modelo con el texto sin modificar (FR-017). Una herramienta
  no ofrecida se rechaza en el agente sin llamar al tablero (FR-015).
- **Verificado**: con el tablero caído el SDK levanta un `ExceptionGroup`, que se convierte en un
  error en español. El tablero sigue funcionando con campos nuevos en `equipo.yaml` y secciones
  nuevas en `sistema.yaml`, sin tocar su código.
- **Límite conocido**: si el modelo manda argumentos de tipo inválido, el SDK de MCP responde en
  inglés y el pedido no queda en el historial (research R4 de la spec 001). Se le pasa tal cual al
  modelo, que igual puede corregir.
- **Alternatives considered**: una conexión permanente por agente (obliga a reconectar y fija los
  encabezados, que cambian con cada mensaje).

## R7. Interfaz de los proveedores

- **Decision**: un proveedor es una función `responder(sistema, mensajes, herramientas,
  permitir_herramientas) -> Respuesta`, más su nombre, modelo y contexto disponible. Cada proveedor
  traduce desde y hacia un formato neutro ([data-model.md](data-model.md)). El mensaje del asistente
  guarda además `crudo`: la respuesta original, que solo entiende el proveedor que la produjo y que
  se reenvía sin cambios.
- El bucle no sabe qué proveedor usa. Los errores de cada SDK se convierten en
  `ErrorModelo(<español>)`.
- **Alternatives considered**: usar el formato de Claude como neutro (ata los tests y Ollama a un
  proveedor); LiteLLM o similar (dependencia grande para dos proveedores).

## R8. Claude

- **Decision**: SDK oficial `anthropic>=2.17,<3`, `AsyncAnthropic`, `messages.create` sin streaming y
  bucle propio. El bucle no puede ser el del SDK porque tiene que servir igual para los tres
  proveedores.
- **Modelo por defecto** `claude-opus-5-5`, configurable. `CLAUDE_ESFUERZO` (`output_config.effort`)
  por defecto `medium`, también si está vacío; con `ninguno` no se envía, para modelos que no lo
  admiten. No se envía `thinking`: en
  este modelo siempre es adaptativo y desactivarlo da error.
- **Bloques de razonamiento**: hay que devolverlos sin cambios y el historial previo no se puede
  editar, o la API puede rechazar el pedido. Por eso:
  - `crudo` guarda los bloques tal como llegaron;
  - las instrucciones y la lista de herramientas son fijas mientras el agente está levantado;
  - cuando se recorta el historial (R5), se quitan **todos** los bloques de razonamiento de los
    mensajes que quedan, que es una edición permitida.
- **Cierre por límite**: la última llamada va con `tool_choice: {"type": "none"}`, sin quitar las
  herramientas. Forzar una herramienta (`any`/`tool`) no se usa: este modelo no lo admite.
- **Caché de prompt**: `cache_control={"type": "ephemeral"}` en cada pedido; abarata las vueltas del
  bucle, que reenvían el mismo prefijo.
- **Rechazo del modelo** (`stop_reason: "refusal"`): el agente responde que el modelo se negó. **No**
  se activa el cambio automático a otro modelo (`fallbacks`): mezclaría modelos en silencio dentro
  de una corrida del experimento, cuyos resultados tienen que salir del modelo configurado.
- **API key**: se lee de `.env` y se pasa explícita al cliente. No se usa la variable de entorno del
  sistema ni un perfil guardado, para que una corrida nunca gaste con una credencial que el usuario
  no puso ahí (constitución, VIII).
- **Errores**: del más específico al más general: autenticación, permiso, modelo inexistente, límite
  de uso, otros estados, conexión. Los reintentos los hace el SDK (2 por defecto).
- **Verificado**: el cliente acepta un transporte simulado (`DefaultAsyncHttpxClient(transport=
  httpx2.MockTransport(...))`), así que la traducción se prueba sin red.

## R9. Ollama

- **Decision**: `POST {OLLAMA_URL}/api/chat` con `httpx2`, `stream: false`, `tools` en formato
  `{"type": "function", "function": {...}}`, `think` y `options: {num_ctx, num_predict}`. Sin
  paquete extra.
- El resultado de una herramienta vuelve como `{"role": "tool", "tool_name": ..., "content": ...}`.
  Ollama no da id de llamada: lo genera el proveedor. El mensaje del asistente se reenvía completo,
  con su `thinking`, como indica la documentación.
- Corte por tokens: `done_reason == "length"`. Cierre por límite: se pide sin `tools`.
- Contexto por defecto 16384: entran las instrucciones, unas 20 herramientas y una Feature con sus
  stories, y es razonable para `qwen3:8b` en una PC. Todos los agentes usan el mismo valor, así
  Ollama no recarga el modelo entre uno y otro.
- **Fuente**: documentación oficial (`docs.ollama.com/api/chat` y `/capabilities/tool-calling`). No
  se probó contra un modelo real: eso lo hace el usuario en la prueba final (quickstart, sección 5).
- **Alternatives considered**: paquete `ollama` (dependencia para un solo pedido HTTP).

## R10. Proveedor falso

- **Decision**: un guion de respuestas por agente, con texto y/o llamadas. En cada pedido se usa la
  primera respuesta no usada cuyo `cuando` (opcional) esté contenido en el mensaje que se procesa.
  `cuando` hace repetibles los tests con mensajes simultáneos. Guion agotado: error claro.
- Dentro de pytest el guion es una lista de Python. Para procesos separados (lanzador) se lee de un
  archivo YAML indicado en `MODELO_GUION`.
- **Rationale**: FR-027 y principio VI; el usuario puede probar el equipo completo sin modelo.

## R11. `.env`

- **Decision**: un lector propio de pocas líneas en `agente/entorno.py` (`CLAVE=valor`, comentarios,
  comillas opcionales). Solo se lee el archivo, no el entorno del sistema. Una variable vacía o
  ausente toma su valor por defecto. `.env.example` lista todas sin valores, con el valor por
  defecto en un comentario.
- **Rationale**: "si se puede resolver en pocas líneas sin dependencia, mejor"; leer solo el archivo
  hace que la corrida dependa únicamente de lo que el usuario ve ahí.
- **Alternatives considered**: `python-dotenv` (dependencia por ~15 líneas).

## R12. Límites y tiempos por defecto

| Variable | Por defecto | Motivo |
|---|---|---|
| `MAX_LLAMADAS_HERRAMIENTAS` | 10 | Fijado en la spec |
| `MAX_TOKENS_RESPUESTA` | 4096 (Ollama), 16000 (Claude) | Incluye el razonamiento. En Ollama sale del mismo contexto; en Claude un valor bajo corta respuestas a la mitad |
| `MAX_PROFUNDIDAD_CONSULTAS` | 2 | Fijado en la spec |
| `TIEMPO_MAXIMO_MODELO` | 300 s por llamada | Un modelo local puede tardar minutos |
| `TIEMPO_MAXIMO_CONSULTA` | 600 s | Una consulta son varias llamadas al modelo |
| `TIEMPO_MAXIMO_MENSAJE` | 1800 s | Espera del comando `mensaje`: incluye consultas encadenadas |
| `TIEMPO_MAXIMO_ARRANQUE` | 60 s en total | Objetivo de SC-009. Es un único plazo para el tablero y todos los agentes, no uno por etapa |

- **Al alcanzar el límite de llamadas**: las que no entran devuelven un error al modelo, se hace una
  última llamada sin herramientas para que responda con lo que tiene, y el programa agrega el aviso
  de corte. El bucle hace como mucho `MAX_LLAMADAS_HERRAMIENTAS + 2` llamadas al modelo.
- **Corte por tokens**: no se ejecuta ninguna llamada de esa respuesta, se devuelve el texto generado
  y se agrega el aviso.
- **Memoria después de un corte** (por llamadas, tokens o contexto): se guarda el texto final **con el
  aviso** y sin `crudo`. Así nunca queda un mensaje del asistente vacío, que la API de Claude rechaza
  en el mensaje siguiente.
- Si vence el tiempo de una consulta, el consultado puede terminar igual su trabajo: no se cancela.
  Cancelar a mitad de una escritura en el tablero sería peor.

## R13. Instrucciones y conocimiento

- **Decision**: las instrucciones de sistema se arman una vez al arrancar, en orden fijo: identidad
  (nombre, rol, id), integrantes del equipo, `instrucciones.md`, personalidad, documentos de
  `conocimiento/` (`.md` y `.txt`, por nombre).
- El conocimiento va completo en las instrucciones. En esta spec las carpetas quedan vacías (con
  `.gitkeep`); si en las specs 003 y 004 crece demasiado, ahí se evalúa una herramienta de lectura.
- El modelo no tiene herramientas de archivos, así que no puede leer nada más (FR-005).
- **Personalidad**: campo `personalidad` en `config/equipo.yaml`, por agente.
- **Cuándo consultar a un rol**: campo `cuando_consultarlo` en el `agente.yaml` del rol
  **consultado**. Se escribe una vez y lo usan todos los que pueden consultarlo.
- **Alternatives considered**: leer la descripción de la Agent Card del otro (no está disponible si
  ese agente no está levantado).

## R14. Terminal y log

- **Decision**: `agente/registro.py` escribe cada evento en la terminal (con color) y en
  `logs/<id>.log` (sin color, con fecha, ceremonia y conversación). Formato en
  [contracts/comandos-y-log.md](contracts/comandos-y-log.md).
- Cada línea de la terminal lleva el nombre del agente y se escribe en una sola operación, para que
  no se mezclen las de seis procesos.
- Colores ANSI: en Windows se habilitan con `os.system("")`. No se usan si la salida no es una
  terminal o si está definida `NO_COLOR`.
- **Secretos**: todo texto que sale (terminal, log, respuesta, error) pasa por una función que
  reemplaza la API key por `***`. Es la segunda barrera; la primera es no escribirla nunca.

## R15. Lanzador en Windows

- **Decision**: cada proceso se lanza con `equipo/hijo.py <módulo> [argumentos]`, que ejecuta el
  módulo sin cambios y vigila su entrada estándar. Cuando el lanzador la cierra, el hijo se interrumpe
  a sí mismo (`signal.raise_signal(SIGINT)`) y `uvicorn` cierra en orden. Si el lanzador muere de
  golpe (ventana cerrada), el sistema operativo cierra esa entrada y los hijos también terminan: no
  quedan huérfanos.
- Los hijos van en un grupo de procesos propio para que Ctrl+C llegue solo al lanzador, que los
  detiene en orden: primero los agentes, después el tablero. Si uno no termina en 10 s, se fuerza.
- El lanzador trata `SIGBREAK` igual que Ctrl+C (`SIGINT`). En Windows es la única de las dos señales
  que un test le puede mandar a otro proceso, así que permite probar ese cierre (FR-037).
- **Detener desde otra terminal**: el lanzador escucha en `lanzador.puerto` (`config/sistema.yaml`,
  solo `127.0.0.1`). `detener` se conecta, pide el cierre y espera a que termine. Sin conexión: "no hay
  nada que detener". El mismo puerto evita levantar el equipo dos veces.
- **Sin números de proceso guardados**: no hay archivo que quede viejo ni riesgo de detener un proceso
  ajeno (FR-037).
- **Arranque**: se valida la configuración y que los puertos estén libres; se levanta el tablero y se
  espera que responda; después, los agentes en paralelo hasta que cada Agent Card tenga el nombre
  esperado. La salida del tablero va a `logs/tablero.log`, porque `uvicorn` escribe una línea por
  pedido y taparía la conversación.
- **Verificado**: con el tablero real, cerrar la entrada estándar lo detuvo en 1,5 s y liberó el
  puerto. El hijo tiene que atrapar el `KeyboardInterrupt` final para no mostrar una traza. El tablero
  tardó unos 8 s en arrancar en esta PC.
- **Alternatives considered**: `CTRL_BREAK_EVENT` (no llega desde otra consola ni cubre la muerte del
  lanzador); archivo con números de proceso (pueden reutilizarse); `psutil` (dependencia).

## R16. Directorio de trabajo

- **Decision**: igual que el tablero, los programas leen `config/`, `roles/`, `.env` y escriben
  `logs/` relativos al directorio actual.
- **Rationale**: los tests del lanzador arman una carpeta temporal con su propia configuración,
  puertos y base, y ejecutan ahí los comandos reales sin tocar los datos del usuario.

## R17. Tests

- **Decision**: todos con el proveedor falso; ninguno usa red externa, Ollama ni Claude (FR-027).
  - Por capa: configuración y `.env`, proveedores (con `httpx2.MockTransport`), bucle, herramientas,
    registro.
  - Punta a punta en el proceso de test: tablero real (fixture `servidor` de la spec 001) y dos o
    tres agentes con `uvicorn` en hilos y puertos libres.
  - Lanzador y comandos: procesos reales en una carpeta temporal (R16), pocos casos porque cada
    arranque tarda varios segundos.
  - Configuración real: los seis agentes de `config/` y `roles/` pasan la validación, y las
    herramientas de cada rol coinciden con una tabla escrita a mano en el test.
- **Prueba final**: `scripts/recorrido_equipo.py`, que corre el usuario con Ollama. Guarda una copia
  del tablero antes de reiniciarlo.

## R18. Dependencias

| Dependencia | Tipo | Justificación |
|---|---|---|
| `a2a-sdk[http-server]>=1.4,<2` | runtime | SDK oficial de A2A (constitución). El extra declara `starlette` y `sse-starlette`, que ya trae `mcp` |
| `anthropic>=2.17,<3` | runtime | SDK oficial de Claude (constitución; opcional desde la 1.1.0) |

Ninguna otra. `httpx2`, `uvicorn` y `starlette` ya están por `mcp`, como en la spec 001.

## R19. Proveedor compatible con OpenAI (enmienda del 04/12)

- **Decisión**: `agente/proveedor_compatible.py` habla con la API Chat Completions
  (`POST {COMPATIBLE_URL}chat/completions`, encabezado `Authorization: Bearer <key>`) con `httpx2`,
  que ya está por `mcp`. Sin dependencias nuevas (no se agrega el SDK `openai`).
- **Por qué**: decisión del usuario de no gastar (constitución 1.1.0). Google Gemini ofrece esa API
  en `https://generativelanguage.googleapis.com/v1beta/openai/` con llamadas a herramientas
  estándar; el mismo proveedor sirve para otros servicios con el mismo formato.
- **Traducción**: `system` como primer mensaje; herramientas como `{"type": "function", "function":
  {name, description, parameters}}`; respuesta en `choices[0].message` (`content`, `tool_calls` con
  `id`, `function.name` y `function.arguments` como texto JSON); resultados como mensajes `tool` con
  `tool_call_id`; `finish_reason: "length"` → `cortada`; `permitir_herramientas=False` → sin `tools`.
  Argumentos que no son JSON válido → la llamada no se ejecuta y el modelo recibe un error claro.
- **Reenvío** (documentación de Gemini): los modelos con razonamiento agregan a cada llamada una firma
  en `extra_content` y rechazan el pedido siguiente si no vuelve. Por eso `crudo` guarda `content`,
  `tool_calls` y `extra_content` tal como llegaron, salvo los argumentos inválidos, que se reenvían
  como `{}`.
- **Key inválida en Gemini**: responde 400 (no 401) con "Please pass a valid API key" (comprobado el
  04/12 con una key ficticia). Un 400 que menciona la API key se trata igual que un 401.
- **Límites del plan gratuito y fallas transitorias**: ante 429, 500, 502, 503 o 504 se reintenta con espera (respetando `Retry-After` si
  viene; si no, espera creciente) mientras quede `TIEMPO_MAXIMO_MODELO`; después, error en español:
  con 429, que se llegó al límite de uso del plan gratuito (por minuto o por día); con los demás, que
  el servicio no está disponible en este momento. Los 5xx se agregaron porque en la prueba T068
  Gemini respondió 503 "high demand", que es transitorio. 401/403: key
  inválida, sin mostrarla. 404: modelo inexistente, sugiere revisar `COMPATIBLE_MODELO`.
- **Contexto**: `COMPATIBLE_CONTEXTO` (por defecto 32768) aunque Gemini admita mucho más: cada pedido
  reenvía el historial y el plan gratuito limita tokens por minuto.
- **Alternativas descartadas**: SDK `openai` (dependencia nueva innecesaria); SDK nativo de Google
  (solo serviría para Gemini); Ollama Cloud (pide crédito: error 402); API de Claude (paga).

## Sin NEEDS CLARIFICATION pendientes

Todos los puntos del Technical Context quedaron resueltos arriba.
