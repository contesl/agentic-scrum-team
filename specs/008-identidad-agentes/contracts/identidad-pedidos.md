# Contrato: identidad en los pedidos al tablero

## Pedido válido

Todo pedido de herramienta al tablero MCP lleva:

| Encabezado | Valor | Obligatorio |
|---|---|---|
| `Authorization` | `Bearer <clave del agente>` | Sí |
| `X-Agente` | id del agente (por ejemplo `po`, `dev-ana`) | Sí |
| `X-Ceremonia` | id de la ceremonia, como hoy | No |

Reglas:

1. La identidad es la del agente dueño de la clave.
2. `X-Agente` debe ser ese mismo agente; si no, se rechaza.
3. Después de la identidad se aplican, sin cambios, el chequeo de ceremonia y las reglas de estados y permisos de la spec 001.

## Rechazos

| Caso | Mensaje al agente | Historial |
|---|---|---|
| Sin `Authorization`, vacío o sin el esquema `Bearer` | "Pedido rechazado: falta la clave del agente." | actor `no autenticado`; motivo con el nombre declarado |
| Con esquema `Bearer`: clave inventada, de otro agente o `X-Agente` que no coincide | "Pedido rechazado: la identidad no pudo comprobarse." | ídem |

- Los tres casos con clave presente dan el mismo mensaje.
- La clave recibida no se escribe en el historial ni en los logs.
- Un rechazo no cambia stories, sprints ni registros.

## Entrega de claves a los procesos

| Proceso | Variable de entorno | Contenido |
|---|---|---|
| Agente | `AGENTE_CLAVE` | su clave |
| Tablero | `TABLERO_CLAVES` | JSON `{"po": "...", "sm": "..."}` de los agentes levantados |

El tablero no arranca si `TABLERO_CLAVES` falta o es inválida. Los agentes no arrancan si falta `AGENTE_CLAVE`.

## Qué no cambia

- Herramientas del tablero, sus parámetros y respuestas.
- Estados, transiciones y permisos por rol.
- `tablero.admin`: usa la base directamente, sin clave.
