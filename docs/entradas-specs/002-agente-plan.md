# Decisiones técnicas para el plan de la spec 002 (programa genérico de agente)

Usar junto con la constitución y la spec. Donde algo no esté decidido acá, el plan lo decide y lo justifica en research.md.

## SDKs y dependencias
- **A2A:** `a2a-sdk` (SDK oficial de Python del protocolo A2A). Verificar en el código instalado la API de la versión que instale `uv add` (en la spec 001 pasó que el SDK de MCP era más nuevo que lo previsto). Fijar la versión mayor en `pyproject.toml`.
- **MCP (cliente del tablero):** el mismo SDK `mcp` que ya usa el tablero (`mcp.Client` + `streamable_http_client`, con los encabezados `X-Agente` y `X-Ceremonia`, igual que `conectar()` en `tests/conftest.py`).
- **Claude:** SDK oficial `anthropic`.
- **Ollama:** su API HTTP local (`/api/chat` con herramientas), con el cliente HTTP que ya está en el entorno. Sin paquete extra.
- Cualquier otra dependencia (por ejemplo para leer `.env`) se justifica en research.md; si se puede resolver en pocas líneas sin dependencia, mejor.
- Cada dependencia nueva se agrega con `uv add` y se justifica.

## Estructura (propuesta; el plan puede ajustarla)
- Paquete `agente/`: configuración (leer y validar `roles/`, `equipo.yaml`, `sistema.yaml`, `.env`), proveedores de modelo, bucle del agente (modelo ↔ herramientas), herramientas (tablero por MCP y consultas por A2A), servidor A2A, salida en terminal y log.
- Paquete `equipo/`: lanzador (levantar y detener tablero + agentes) y cliente de línea de comandos para mandar un mensaje.
- `roles/{sm,po,ta,qe,dev}/` con `instrucciones.md`, `conocimiento/` y `agente.yaml`.
- El paquete `agente/` **no importa** nada del almacenamiento del tablero (`tablero.almacen*`, `tablero.servicio`): habla con el tablero solo por MCP (principio I). Puede reutilizar funciones puras de lectura de configuración si no rompe esa regla.

## Proveedores de modelo
- Una interfaz común mínima: recibe instrucciones de sistema, historial de mensajes y lista de herramientas; devuelve texto y/o llamadas a herramientas. Cada proveedor traduce a y desde su formato.
- **Falso:** guion de respuestas predefinidas (texto y llamadas a herramientas, en orden), definido por cada test. Si el guion se agota, error claro.
- **Ollama:** modelo por defecto `qwen3:8b`; `think` y `num_ctx` configurables.
- **Claude:** modelo configurable; API key solo desde `.env`.
- Variables en `.env` (y listadas sin valores en `.env.example`): proveedor, modelo, URL de Ollama, think, num_ctx, API key, máximo de llamadas a herramientas por mensaje (10), máximo de tokens por respuesta, profundidad máxima de consultas (2), tiempos máximos.

## A2A
- Un proceso por agente: `uv run python -m agente --agente <id>`.
- Agent Card: nombre desde `equipo.yaml`; descripción y skills desde `roles/<rol>/agente.yaml`.
- La ceremonia y la profundidad de consulta viajan en la **metadata** del mensaje A2A. La memoria es por contexto A2A (`contextId`), solo en memoria.
- El servidor es asíncrono: un agente que espera la respuesta de una consulta puede atender otra consulta entrante (decisión 5 de la spec).
- Las consultas son herramientas `consultar_<id>(pregunta)`, una por agente consultable.

## Configuración
- Puertos: todo en `config/sistema.yaml` (el tablero ya está; agregar los seis agentes, por ejemplo 8001–8006). Es el único archivo de puertos.
- `config/equipo.yaml`: agregar a cada agente su personalidad (texto corto). El tablero tiene que seguir funcionando con los campos nuevos.
- `roles/<rol>/agente.yaml`: descripción, skills, herramientas del tablero permitidas (nombres exactos de las herramientas MCP) y agentes consultables (lista de ids o "todos").
- Validación al arrancar: rol existente, archivos presentes, herramientas existentes en el tablero (se consulta `list_tools`), agentes consultables existentes. Si falla, no arranca y dice qué falta.

## Instrucciones básicas de los roles
- Claude Code las escribe a partir de `docs/diseno.md` §3 (responsabilidades de cada rol) y `docs/user-stories-y-estados.md` (quién mueve cada estado).
- **Sala limpia (principio IV):** solo el rol y el proceso. Nada sobre el dominio del producto, la entrada del experimento ni decisiones esperadas.
- Son básicas a propósito: las completas se escriben en las specs 003 y 004.

## Terminal y logs
- Un color por rol con códigos ANSI (habilitarlos en Windows sin dependencias). Mostrar: mensaje recibido, herramientas usadas con argumentos y resultado (aceptado o rechazado), consultas enviadas y recibidas, respuesta final.
- Log por agente en `logs/<agente>.log`, UTF-8, sin secretos. Agregar `logs/` al `.gitignore`.

## Lanzador y cliente
- `uv run python -m equipo levantar [agentes...]`: levanta el tablero y los agentes pedidos (todos por defecto) como subprocesos, espera a que respondan (tablero y Agent Cards), muestra las URLs. Si uno falla, detiene los demás. Ctrl+C detiene todo en orden. Tiene que funcionar en Windows.
- `uv run python -m equipo detener`: si hace falta para el caso en que el lanzador quedó en otra terminal.
- `uv run python -m equipo mensaje <agente> "<texto>" [--ceremonia <id>]`: manda el mensaje por A2A y muestra la respuesta.

## Tests (principio VI, nivel a)
- Todos con el proveedor falso. Ningún test usa Ollama ni Claude ni red externa.
- Por capa: configuración (validaciones), proveedores (traducción de formatos, sin red: Ollama y Claude con respuestas simuladas), bucle (herramientas, rechazos, límites), herramientas (filtrado por rol, `X-Agente` fijo, ceremonia propagada).
- Punta a punta: tablero real + dos o tres agentes levantados en el proceso de test (como el fixture `servidor` de la 001), con LLM falso. Casos mínimos: el PO crea una story y el historial del tablero la muestra con `X-Agente: po`; un agente consulta a otro y recibe la respuesta; el límite de profundidad corta la cadena; la ceremonia queda en el historial; una herramienta no permitida no se ofrece.
- Los tests de la spec 001 siguen en verde.

## Prueba final (lo que en la 001 fue T060)
- Automatizada con un script como `scripts/recorrido_quickstart.py`: levanta el equipo con el proveedor que diga `.env`, manda dos o tres mensajes (por ejemplo al PO: "creá una story de prueba en F-1"), muestra respuestas y el historial del tablero, y termina con un resumen OK/FALLA.
- El usuario lo corre con Ollama (`qwen3:8b`), sin costo. Claude no ejecuta esta prueba.
- Se detiene al final para la revisión del usuario (flujo de trabajo de la constitución).
