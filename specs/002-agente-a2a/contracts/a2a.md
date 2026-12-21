# Contrato: servidor A2A de cada agente

Protocolo A2A 1.0, JSON-RPC sobre HTTP, sin streaming. URL base: `http://<host>:<puerto>/`.

## Agent Card

`GET /.well-known/agent-card.json`

| Campo | Valor |
|---|---|
| `name` | `nombre` de `config/equipo.yaml` |
| `description`, `skills` | `roles/<rol>/agente.yaml` |
| `supportedInterfaces` | Una: la URL base, `JSONRPC`, versión `1.0` |
| `defaultInputModes`, `defaultOutputModes` | `text/plain` |
| `capabilities` | `streaming: false` |

## Mensaje de entrada

Método `SendMessage`. Se usan las partes de texto, unidas con saltos de línea.

| Dato | Dónde | Obligatorio | Regla |
|---|---|---|---|
| Texto | `message.parts` | Sí | No vacío; partes que no son texto se rechazan |
| Conversación | `message.contextId` | No | Si falta se genera una; la respuesta la informa |
| `ceremonia` | `message.metadata` | No | `AAAA-MM-DD_HH-MM-SS_<ceremonia>` |
| `profundidad` | `message.metadata` | No (0) | Entero ≥ 0 |
| `remitente` | `message.metadata` | No (`usuario`) | `usuario` o un id del equipo |

## Respuesta

Un `Message` con rol de agente, una parte de texto y el mismo `contextId`.

Si se alcanzó un límite, el texto termina con un aviso entre corchetes:

- `[Respuesta cortada: se alcanzó el máximo de 10 llamadas a herramientas por mensaje.]`
- `[Respuesta cortada: se alcanzó el máximo de 4096 tokens por respuesta.]`
- `[Respuesta cortada: los datos consultados no entran en el contexto del modelo.]`

Si el modelo no dio texto, la respuesta es solo el aviso. La conversación recuerda la respuesta con el
aviso incluido.

## Errores

Error JSON-RPC con mensaje en español, sin detalles internos ni secretos. El agente sigue atendiendo.

| Situación | Código | Ejemplo |
|---|---|---|
| Texto vacío o sin texto | -32602 | `El mensaje no tiene texto.` |
| Ceremonia, profundidad o remitente inválidos | -32602 | El motivo, con el formato esperado |
| Mensaje mal formado, detectado por el SDK | -32700, -32600, -32601, -32602, -32009 | `El mensaje no es un pedido A2A válido.` |
| Falla del modelo | -32603 | `No pude responder: Ollama no está disponible en http://127.0.0.1:11434.` |
| El mensaje no entra en el contexto del modelo | -32603 | `No pude responder: el mensaje es demasiado largo para el contexto del modelo.` |
| Respuesta vacía del modelo | -32603 | `No pude responder: el modelo devolvió una respuesta vacía.` |
| Cualquier otra falla | -32603 | `No pude responder por un error interno. El detalle está en el log del agente.` |

## Consulta entre agentes

Es un mensaje como cualquier otro, que arma el programa:

| Dato | Valor |
|---|---|
| Texto | La `pregunta` del modelo, sin cambios |
| `contextId` | `<conversación en curso>><id del que consulta>` |
| `remitente` | Id del que consulta |
| `ceremonia` | La del mensaje en curso, si tiene |
| `profundidad` | La del mensaje en curso + 1 |
