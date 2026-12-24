# Investigación: Identidad por agente

Respuestas a las tres preguntas que la entrada dejó para el plan, más las decisiones de diseño que salen de leer el código.

## D1. Cómo recibe cada proceso su clave sin escribirla en disco

- **Decisión**: variable de entorno del proceso hijo. `lanzador.lanzar` ya arma el entorno de cada hijo (`os.environ | {...}`); ahí se agrega `AGENTE_CLAVE=<clave>` al agente y `TABLERO_CLAVES=<json id→clave>` al tablero.
- **Razón**: no pasa por disco ni por la línea de comandos (que otros procesos pueden listar); es lo más simple y cumple FR-002 y FR-003. La entrada estándar de los hijos ya se usa para el cierre ordenado (`equipo/hijo.py`), así que no se mezcla.
- **Alternativas**: entrada estándar al arrancar (choca con el uso actual de stdin); archivo temporal con permisos (toca disco, lo que la spec prohíbe); argumentos de línea de comandos (visibles en la lista de procesos).
- **Cuidados**: el lanzador quita `AGENTE_CLAVE` y `TABLERO_CLAVES` heredados de su propio entorno antes de armar el del hijo, para que nadie reciba claves ajenas; cada agente lee su clave, la borra de `os.environ` y la suma a `Entorno.secretos`, que el registro ya usa para ocultar secretos. Riesgo residual declarado: otro programa del mismo usuario puede leer el entorno de un proceso.

## D2. Qué pasa si el tablero arranca sin claves

- **Decisión**: `tablero.servidor_mcp.main()` termina con un mensaje claro si falta `TABLERO_CLAVES`, está vacío, tiene ids que no son del equipo o claves vacías. `crear_servidor` exige el parámetro `claves` (sin valor por defecto): no existe forma de levantarlo abierto.
- **Alternativas**: arrancar abierto con un aviso (viola FR-009).

## D3. Encabezado nuevo o reemplazo de `X-Agente`

- **Decisión**: `Authorization: Bearer <clave>` se suma; `X-Agente` se conserva como identidad **declarada**. La identidad válida sale de la clave, y debe coincidir con la declarada.
- **Razón**: el spec pide rechazar la clave "que no corresponde al agente que dice ser", lo que exige seguir recibiendo lo que dice ser. `Authorization: Bearer` es el estándar. Los mensajes de error y el historial siguen pudiendo nombrar al agente declarado.
- **Alternativas**: solo la clave (pierde el chequeo de coincidencia y el nombre declarado en el motivo); clave dentro de `X-Agente` (mezcla identidad y secreto).

## D4. Comparación en tiempo constante

- **Decisión**: se recorren siempre todas las claves del mapa con `hmac.compare_digest` sobre bytes, sin cortar al primer acierto; la identidad es la del acierto. Claves de `secrets.token_urlsafe(32)`.
- **Razón**: no filtra por tiempo cuál es el agente ni cuántos caracteres coinciden.

## D5. Quién usa el tablero además de los agentes

- **Facilitador**: corre **dentro del proceso del SM** (`crear_facilitador` en `agente/__main__.py`) y usa `config.identidad.agente`, que es el SM. Usa la clave del SM, sin identidad nueva.
- **Comprobación de arranque del lanzador** (`tablero_listo`): solo hace `list_tools`, que no es un pedido de herramienta y no pasa por `contexto`; se le pasa igual la clave de un agente levantado por prolijidad.
- **Scripts que leen el historial** (`recorrido_ceremonia.py`, `recorrido_equipo.py`): son procesos ajenos al lanzador y no pueden recibir claves sin disco. Pasan a **leer la base SQLite directamente en solo lectura**, igual que `tablero.admin`, que la spec ya deja usando la base. No se define una identidad nueva.
- **`recorrido_quickstart.py`** (spec 001): levanta su propio tablero con claves de ese recorrido.
- **Decisión**: no se crea una identidad de "observador"; una clave de lectura fuera del equipo ampliaría la superficie.

## D6. Rechazo de identidad en el historial

- **Decisión** (clarificación): actor `no autenticado`, rol vacío, el nombre declarado solo en el motivo, sin la clave. Se reutiliza `registrar_rechazo`, sin cambios de esquema.
- **Cuidado**: `intervencion_humana` es `agente == "usuario"`; con `no autenticado` queda en falso, correcto.

## D7. Mensaje de error

- **Decisión**: dos mensajes: "Pedido rechazado: falta la clave del agente" cuando no hay `Authorization`, y "Pedido rechazado: la identidad no pudo comprobarse" para clave inventada, de otro agente o declaración que no coincide. Los tres casos con clave presente dan el mismo mensaje, para no revelar qué parte falló.

## D8. Levantar solo algunos agentes

- **Decisión**: el lanzador genera claves solo para los ids que levanta; el tablero recibe ese mapa. Un agente no levantado no tiene clave válida (caso borde de la spec).

## D9. Las claves y los tests

- **Decisión**: `tests/conftest.py` define un mapa fijo de claves de prueba (`CLAVES`), distinto de cualquier valor real; `conectar`/`llamar` mandan `Authorization` cuando se les da agente. La prueba de no filtración usa claves de ese mapa y busca esos valores en actas, logs y salida.

## D10. Numeración

- **Decisión**: esta es la spec 008; la hoja de ruta del segundo kit (Review y Retrospectiva) corre su numeración, como adelantaba la entrada. Se anota en `docs/diseno.md` al implementar.
