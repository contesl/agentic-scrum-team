Decisiones técnicas para el plan de la spec 001 (tablero MCP). Respetar la constitución 1.0.0.

## Proyecto
- Python 3.13, proyecto con uv (`pyproject.toml`, `uv.lock`). Lint y formato con Ruff. Tests con pytest (`uv run pytest`).
- Dependencias de esta spec: el SDK oficial de MCP para Python (`mcp`) y PyYAML. De desarrollo: pytest y Ruff. Ninguna otra sin justificar en el plan. Esta spec **no usa ningún LLM** (ni falso ni real).
- Todo en UTF-8; los comandos de línea de comandos MUST mostrar bien los acentos en la consola de Windows.

## Organización del código (paquete `tablero/`)
Separar en capas, para que después Jira reemplace solo el almacenamiento:
- `tablero/reglas.py`: las reglas del proceso como **datos + funciones puras**, sin acceso a datos: tabla de transiciones (desde, hacia, roles, condiciones), tabla de permisos por campo, valores válidos, dueños de los criterios del DoR. Toda la matriz estados × roles se prueba acá.
- `tablero/almacen.py`: la interfaz de almacenamiento (qué operaciones necesita el tablero) y `tablero/almacen_sqlite.py`, su implementación con SQLite. Más adelante, `almacen_jira.py` implementa la misma interfaz.
- `tablero/servicio.py`: los casos de uso (crear story, cambiar estado, cambiar campo, registrar DoR, sprints, registros, historial). Combina reglas + almacén, registra en el historial los pedidos aceptados y rechazados, y garantiza que un pedido rechazado no cambia nada.
- `tablero/servidor_mcp.py`: las herramientas MCP. Son delgadas: reciben el pedido, obtienen la identidad del que llama, llaman al servicio y devuelven el resultado o el error en español. Ninguna herramienta recibe el rol ni el agente como parámetro, y ninguna menciona el almacenamiento.
- `tablero/admin.py`: los comandos del usuario humano (cargar Feature, reiniciar con confirmación, guardar copia, resumen, recuperar una story Dropped). Usan el servicio, no el servidor MCP. Con `argparse` de la biblioteca estándar.

## Servidor MCP
- Un único proceso servidor, con transporte **HTTP (Streamable HTTP)** del SDK oficial, porque lo usan seis agentes a la vez. stdio no sirve para varios clientes simultáneos.
- Host `127.0.0.1` y puerto leídos de `config/sistema.yaml` (archivo único de puertos del sistema, que después también usan los agentes).
- Se levanta con un comando, p. ej. `uv run python -m tablero.servidor_mcp`.

## Identidad del que llama
- El equipo se define en `config/equipo.yaml`: cada agente con su identificador (`sm`, `po`, `ta`, `qe`, `dev-ana`, `dev-bruno`), su nombre visible ("Dev Ana") y su rol (`SM`, `PO`, `TA`, `QE`, `Dev`).
- Cada pedido HTTP trae el identificador del agente en un encabezado (p. ej. `X-Agente: dev-ana`). Lo pone el **programa** del agente a partir de su configuración (spec 002); el modelo no lo ve ni lo puede cambiar.
- El servidor busca el agente en `config/equipo.yaml` y obtiene su rol. Sin encabezado o con un agente desconocido: el pedido se rechaza y queda en el historial.
- La ceremonia en curso viaja en otro encabezado opcional (p. ej. `X-Ceremonia`), también puesto por el programa del agente, con el mismo formato que la carpeta del acta: `<AAAA-MM-DD_HH-MM-SS>_<ceremonia>`. Es texto libre validado solo por formato.
- Alcance: es un sistema local de la PC del usuario; no hace falta autenticación más allá de esto.

## Almacenamiento SQLite
- `sqlite3` de la biblioteca estándar, sin ORM. Archivo `datos/tablero.db` (la carpeta `datos/` va al `.gitignore`).
- El esquema lo crea el código al arrancar si no existe.
- Cada pedido es una transacción: se valida todo y se escribe todo, o no se escribe nada. Las escrituras se serializan (p. ej. `BEGIN IMMEDIATE`) para que dos agentes que cambian la misma story a la vez no pisen sus cambios.
- Copias: `datos/copias/tablero_<AAAA-MM-DD_HH-MM-SS>.db`, con la API de backup de `sqlite3`.
- Fechas y horas en hora local (America/Argentina/Buenos_Aires), en formato ISO.

## Tests
- `reglas.py`: la matriz completa de transiciones (11 estados × 11 destinos × 5 roles) y de permisos por campo, con tests parametrizados.
- `servicio.py`: con SQLite en memoria (`:memory:`), un tablero nuevo por test. Cubren cada escenario de aceptación y que los rechazos no cambian nada y quedan en el historial.
- `servidor_mcp.py`: unos pocos tests de punta a punta con un cliente MCP de prueba (las utilidades de test del SDK), verificando la identidad por encabezado, que las herramientas no exponen rol ni almacenamiento, y los mensajes de error.
- `admin.py`: tests de cada comando con archivos temporales.

## Fuera del plan
Agentes, A2A, ceremonias, Jira, LLM, interfaz gráfica.
