# Contrato: comandos, terminal y log

Los comandos se corren desde la raíz del repo. Salida en español y UTF-8. Código de salida 0 si salió
bien, 1 si falló (mensaje en stderr), 2 si los argumentos son inválidos.

## Comandos

| Comando | Efecto | Errores |
|---|---|---|
| `uv run python -m agente --agente <id>` | Levanta un agente. Muestra nombre, URL, proveedor y modelo. Ctrl+C lo detiene | Los de [validación al arrancar](configuracion.md#validación-al-arrancar); tablero apagado: dice cómo levantarlo |
| `uv run python -m equipo levantar [id ...]` | Levanta el tablero y los agentes indicados (todos si no se indica). Espera a que respondan, muestra la URL de cada uno y queda en primer plano con la actividad de todos. Ctrl+C detiene todo | Configuración inválida, puerto ocupado, equipo ya levantado: no levanta nada. Un componente que no arranca, o que no está listo al vencer `TIEMPO_MAXIMO_ARRANQUE` (plazo total): dice cuál y por qué, y detiene los demás |
| `uv run python -m equipo detener` | Detiene lo que levantó `levantar`, desde otra terminal. Espera a que termine | Nada levantado: lo dice, código 0. Puerto usado por otro programa: lo dice, no toca nada, código 1 |
| `uv run python -m equipo mensaje <id> "<texto>" [--ceremonia <ceremonia>] [--conversacion <conversación>]` | Manda el mensaje y muestra la respuesta y la conversación | Id desconocido, texto vacío, ceremonia mal formada, agente no levantado, tiempo vencido, error del agente |

Salida de ejemplo:

```text
> uv run python -m equipo levantar sm po
Levantando el tablero...
Levantando 2 agentes (modelo: ollama, qwen3:8b)...
Product Owner en http://127.0.0.1:8002/ (modelo: ollama, qwen3:8b)
Scrum Master en http://127.0.0.1:8001/ (modelo: ollama, qwen3:8b)
Equipo listo:
  Tablero        http://127.0.0.1:8100/mcp
  Scrum Master   http://127.0.0.1:8001/
  Product Owner  http://127.0.0.1:8002/
Ctrl+C para detener todo.

> uv run python -m equipo mensaje po "¿Qué Features hay?"
Hay una Feature: F-1.
(conversación: 161b129c-c964-41ef-99dd-baedd8b984de)
```

### Pedido de cierre

`levantar` escucha en `127.0.0.1:<lanzador.puerto>`. Al conectarse alguien, escribe
`scrum-agentico`. Si recibe la línea `detener`, cierra todo y responde `listo`. Cualquier otra cosa se
ignora.

## Terminal

Una línea por evento, con el color del rol. Un contenido de varias líneas repite el nombre en cada
una.

| Rol | Color |
|---|---|
| SM | cian |
| PO | amarillo |
| TA | magenta |
| QE | verde |
| Dev | azul claro (Ana y Bruno se distinguen por el nombre) |

```text
Quality Engineer | ◄ usuario: Revisá US-1
Quality Engineer | ⚙ ver_story {"story": "US-1"}
Quality Engineer |   ✔ aceptado: Story US-1 en Draft.
Quality Engineer | ► consulta a Product Owner: ¿Qué pasa si falla?
Product Owner    | ◄ Quality Engineer: ¿Qué pasa si falla?
Product Owner    | ■ Se muestra un mensaje.
Quality Engineer |   ◄ Product Owner: Se muestra un mensaje.
Quality Engineer | ⚙ registrar_dor {"story": "US-1", "criterio": 7, ...}
Quality Engineer |   ✘ rechazado: El criterio 7 del DoR lo registra el TA, y vos sos QE.
Quality Engineer | ■ Revisé US-1.
```

Además, `!` marca los avisos y `✖` los errores.

De un resultado aceptado del tablero la terminal muestra solo el `mensaje`; el log, el contenido
completo.

## Log

`logs/<id>.log`: se agrega al final, UTF-8, sin colores. `logs/` está en `.gitignore`.

```text
2026-12-04T15:42:10-03:00 | 2026-12-04_15-40-00_refinement | 161b129c | recibido | usuario: Revisá US-1
2026-12-04T15:42:12-03:00 | 2026-12-04_15-40-00_refinement | 161b129c | herramienta | ver_story {"story": "US-1"}
```

- Columnas: momento, ceremonia (`-` si no hay), conversación completa, tipo, contenido.
- Las líneas siguientes de un contenido largo van con sangría.
- Los errores internos incluyen la traza, solo en el archivo.
- La API key se reemplaza por `***` en todas las salidas.
- `logs/tablero.log` guarda la salida del tablero cuando lo levanta `equipo levantar`.
