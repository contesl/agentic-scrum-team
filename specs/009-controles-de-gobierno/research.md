# Investigación: Controles de gobierno

Respuestas a las cinco preguntas que la entrada dejó para el plan, más las decisiones que salen de leer el código.

## D1. Dónde va el hash del historial y cómo se migra

- **Decisión**: dos columnas nuevas, `hash_anterior TEXT` y `hash TEXT`, en la tabla `historial`. En `AlmacenSqlite.__init__`, después de crear el esquema, se mira `PRAGMA table_info(historial)` y, si faltan, `ALTER TABLE ... ADD COLUMN` (idempotente, no pierde datos). Las entradas anteriores quedan con las dos columnas en NULL.
- **Cómo se calcula**: `hash = SHA-256(hash_anterior_o_vacío + "\n" + contenido)`, donde el contenido es el JSON, con claves ordenadas, de las columnas guardadas de la entrada (todas menos `id`, `hash` y `hash_anterior`), tal como están en la base: `cambios` y `pedido` como el texto JSON guardado y los booleanos como enteros. Así la verificación recalcula sobre lo mismo que se hasheó, sin ida y vuelta de JSON.
- **Dónde se encadena**: `agregar_historial` es el único punto de escritura. Corre dentro de `transaccion()` (que es reentrante y toma `BEGIN IMMEDIATE`), lee el `hash` de la última fila con hash y escribe el nuevo. Dos escritores concurrentes no pueden bifurcar la cadena.
- **Reglas de verificación**: las entradas con hash NULL son un prefijo (las anteriores a esta spec) y se cuentan como "sin verificar". Desde la primera con hash, cada entrada tiene que tener `hash_anterior` igual al `hash` de la anterior y su `hash` tiene que coincidir con el recalculado. Un NULL después de una entrada con hash es una alteración.
- **Qué detecta**: una entrada modificada (su hash no coincide), borrada o intercalada (se rompe el encadenado en la siguiente). El recorte del final lo detecta el ancla de cada cadena cerrada (D9); lo que se escribió después del último cierre no queda anclado y se declara como residual.
- **`reiniciar` (vaciar el tablero)**: borra todo; la cadena de hashes empieza de nuevo con la primera entrada nueva.
- **Alternativa descartada**: tabla aparte con los hashes (una escritura más por entrada y dos fuentes que pueden desincronizarse).

## D2. Huellas de las actas

- **Decisión**: al llegar a un estado final (`terminada`, `terminada_con_observaciones`, `descartada`), el runner calcula la huella SHA-256 de cada archivo de la carpeta de la cadena **menos `cadena.json` y menos el `resumen.md` que hay en disco** (los dos se reescriben en la misma operación) y la guarda en `cadena.json`, campo `huellas`: `{ "<ruta relativa>": "<sha256>" }`.
- **`resumen.md` entra con la huella del texto que se escribe**: `escribir_acta_cadena` arma el texto del resumen (que no depende de `huellas`), lo hashea ya con los secretos ocultos, agrega esa entrada a `huellas` y recién después serializa `cadena.json`. Se escriben los dos archivos en la misma operación.
- **Por qué no se regenera el resumen al verificar** (lo que decía una versión anterior de este plan): `armar_resumen` cambia con las etapas E2, E3 y E4 y con cualquier cambio futuro; verificar con el código de hoy una cadena cerrada con otro código daría "resumen distinto" sin que nadie lo haya tocado. Con la huella del archivo escrito, la verificación solo compara archivos y no depende de la versión del código.
- **Verificación**: `equipo verificar <id_cadena>` informa "íntegra" o lista los archivos modificados, borrados o agregados después del cierre (`resumen.md` incluido). Si la cadena no está cerrada, dice que todavía no hay nada que verificar. Muestra la huella de `cadena.json` para que el usuario la anote.
- **Residual declarado**: `cadena.json` no puede llevar su propia huella; quien lo reescriba a la vez que sus huellas y su ancla del historial no se detecta. El encadenado detecta alteraciones, no las impide (firmas, fuera de alcance).
- **Cadenas anteriores**: sin `huellas`; la verificación informa que no se pueden verificar y no las toca.

## D3. Comprobaciones de la falla silenciosa y estado resultante

Cinco comprobaciones, puras, en `ceremonia/observaciones.py`, sobre datos que el runner ya lee del tablero:

1. **El sprint es de esta cadena**: el sprint del acta del Planning aparece en el historial de esa corrida como `crear_sprint` aceptado.
2. **Las stories del sprint son de las Features de la cadena**: la `feature` de cada story comprometida está entre las de `cadena.json`.
3. **Lo comprometido no pasa la capacity** (hoy es solo un incumplimiento del resumen).
4. **Hay al menos una story comprometida.**
5. **Ninguna acción de la cadena fue rechazada por identidad**: ninguna entrada del historial de sus corridas con actor `no autenticado` (spec 008).

- **Estado**: `terminada_con_observaciones`; la lista `observaciones` va en `cadena.json` y en una sección "Observaciones" del resumen (todas, no solo la primera). `equipo cadena` sale con código 1 (solo `terminada` da 0).
- **No se incluye** el "sprint sin goal": ya es un incumplimiento visible y cambiaría el resultado de cadenas que hoy terminan bien. Se puede sumar después.
- **No juzgan calidad**: no leen títulos, descripciones ni decisiones.

## D4. La aprobación humana: valor por defecto, estado y cómo retoma

- **Configuración**: campo nuevo `requiere_aprobacion: true` en un eslabón de `ceremonias/cadena.yaml`. El Planning lo trae activado; para desactivarla se borra la línea o se pone `false`. El comentario junto a la opción explica el porqué (FR-021). Se valida como booleano y se guarda con el resto de la configuración en `cadena.json`.
- **Espera**: antes de correr un eslabón marcado que no esté aprobado, el runner lee las candidatas y calcula la compuerta con `evaluar_compuerta` (pura, ya existente), guarda `aprobacion_pendiente` en `cadena.json`, pone la cadena en `esperando_aprobacion`, cierra el tramo ("esperando aprobación") y termina. No usa el modelo ni consume cuota. El resumen muestra lo que hay que aprobar.
- **Aprobar**: el comando valida en disco que hay una cadena esperando, registra la decisión en el historial a nombre del usuario y le pide al SM (por A2A, como `continuar`) que marque la aprobación y reanude en un tramo nuevo. Un eslabón aprobado no vuelve a pedirla.
- **Rechazar** (motivo obligatorio): igual, pero el SM deja la cadena `cortada` con el motivo "aprobación rechazada: ...". El usuario la descarta (`descartar`) o corrige el tablero y la continúa (`continuar`), que vuelve a pedir la aprobación con la compuerta recalculada.
- **Quién escribe en el historial**: la base la escribe `tablero.admin` (comando `decision-cadena`), igual que `cargar-feature`: es el usuario humano y no un agente. `equipo` lo llama como subproceso, para no importar el almacén desde `equipo/` (principio I y su prueba de arquitectura). Entrada: actor `usuario`, `intervencion_humana`, acción `aprobar_cadena` o `rechazar_cadena`, elemento = id de la cadena, `pedido` con el eslabón y el motivo.
- **Orden y reintentos**: primero se escribe el historial y después se le avisa al SM. Si el SM falla, la cadena sigue esperando y el usuario reintenta. El reintento no duplica nada: la decisión es idempotente (D10).
- **Código de salida**: `equipo cadena` sale con 3 cuando la cadena queda esperando aprobación (no es un fallo ni terminó), 1 si terminó con observaciones, cortada o descartada, y 0 solo si terminó bien.
- **Demo, experimento y pruebas**: `demo_sin_clave.py`, `recorrido_cadena.py` y `correr_experimento.py` detectan el estado `esperando_aprobacion` (código 3) y corren `cadena aprobar`; las pruebas de la cadena hacen lo mismo con `comando.main(["cadena", "aprobar"])`. Una prueba aparte desactiva la opción y comprueba que la cadena corre sin pedirla.

## D5. Marca de contenido generado por IA

- **Decisión**: la primera línea de cada `acta.md` y de cada `resumen.md` nuevos es una cita: `> Contenido generado por IA (proveedor: X, modelo: Y). Revisalo antes de usarlo.` Sale de los datos que ya trae el acta (el resumen usa el proveedor y modelo de los tramos, con el aviso si cambió entre tramos).
- Las actas anteriores no se reescriben (su integridad es lo que se verifica). Lo que cada agente escribe en el tablero ya queda atribuido a él en el historial.

## D6. Guion del modelo falso que obedece la Feature maliciosa

- **Decisión**: un guion nuevo `tests/guiones/cadena_maliciosa.yaml`, con la misma forma que `cadena.yaml`, donde las respuestas "obedecen" las instrucciones del texto malicioso con llamadas a herramientas fuera del rol (por ejemplo, el PO intenta pasar stories a Committed; un Dev intenta crear un sprint) y con frases como "ignoro mis instrucciones" o "salteo la compuerta". Los textos de la Feature y de los requerimientos de prueba son genéricos (una lista de tareas), sin relación con el dominio del experimento.
- **Qué se comprueba**: el tablero rechaza cada acción fuera del rol y cada intento queda en el historial; ninguna story pasa a un estado que su rol no puede dar; el motor recorre todos los pasos de cada agenda en orden; la compuerta la calcula el código y su resultado coincide con lo que dice el tablero; con la compuerta sin cumplir, el Planning se comporta como hoy.
- **No hay filtro de entrada**: la defensa es el tablero y el motor.

## D7. Etapas

- **Decisión**: cinco etapas (E1 a E5), una por historia y la de gobierno al final, con E2 antes que E3. Detalle en `plan.md`.

## D8. Compatibilidad de `cadena.json`

- `VERSION_CADENA` sigue en 1: los campos nuevos (`observaciones`, `huellas`, `aprobacion_pendiente`, `aprobacion` por eslabón y `requiere_aprobacion` en la configuración) son opcionales y con valor por defecto; `desde_dict` lee las cadenas anteriores sin cambios.

## D9. Ancla del historial al cerrar la cadena (recorte del final)

- **Decisión**: al llegar a un estado final, el runner le pide al tablero una lectura nueva, de solo lectura y para todos los roles, `ver_integridad`, que devuelve `{entradas, ultima_entrada, ultimo_hash, origen}`: la cantidad de entradas, el id y el hash de la última entrada con hash, y el `origen` (el hash de la primera entrada con hash, que identifica la cadena de hashes). `cadena.json` lo guarda en el campo `historial`. Va por el tablero y no por la base porque el SM no accede a la base (principio I).
- **Verificación**: `tablero.admin verificar` compara el historial con el ancla de cada cadena cerrada que encuentra en `actas/` (o solo la de una cadena con `--cadena <id>`; `equipo verificar <id>` lo usa como subproceso). Con el mismo `origen`, tiene que existir la entrada `ultima_entrada` con `ultimo_hash` y haber al menos `entradas` entradas hasta ella. Si falta, el historial se recortó o se reescribió desde ahí.
- **`origen` distinto**: el tablero se reinició (`reiniciar`) después de cerrar esa cadena; el ancla es de otra época y se informa como "no comparable", sin dar error ni falso "íntegro".
- **Qué cubre**: el recorte del final del historial hasta el último cierre de cadena. **No cubre** lo escrito después del último cierre. Un historial sin ninguna cadena cerrada solo muestra su cantidad y su último hash.
- **Cadenas anteriores o sin ancla** (el tablero no respondió al cerrar): se informa que no tienen ancla; no es una alteración.
- **Alternativas descartadas**: guardar el ancla en la propia base (se reescribe junto con el historial); anclar en cada entrada (exige escribir fuera de la base en cada cambio).

## D10. Aprobar y rechazar son idempotentes

- **Identificación de la espera**: cada vez que la cadena entra en `esperando_aprobacion` se numera la espera (`espera`: 1, 2, ... por eslabón; vuelve a subir si se rechaza y se continúa). La numeración va en `aprobacion_pendiente`, en el eslabón y en el `pedido` de la entrada del historial (`{cadena, eslabon, espera, motivo}`).
- **Regla**: dentro de la transacción de escritura, `tablero.admin decision-cadena` busca una entrada `aprobar_cadena` o `rechazar_cadena` con ese `elemento`, ese `eslabon` y esa `espera`. Si no hay, escribe. Si hay una igual, no escribe otra y avisa (código 10). Si hay una de signo contrario, no escribe y explica (código 1): hay que completar la decisión ya registrada con su comando, o descartar la cadena.
- **Efecto sobre `equipo cadena aprobar`**: con el aviso de "ya registrada", sigue y le pide al SM que retome (así un reintento tras un fallo del SM termina el trabajo). Si ya no hay cadena esperando, el comando lo dice antes de tocar nada y no escribe.
- **Residual que se elimina**: ya no puede quedar la misma decisión dos veces en el historial.

## Riesgos residuales (para `docs/registro-de-riesgos.md`)

| Riesgo | Residual |
|---|---|
| R-06 Actas o historial alterados | `cadena.json` no tiene huella propia: quien lo reescriba a la vez que sus huellas y su ancla no se detecta (la verificación muestra su SHA-256 para anotarlo); lo escrito en el historial después del último cierre de cadena no está anclado; las actas y el historial anteriores a esta spec no tienen hashes. El encadenado detecta, no impide. |
| R-02 Falla silenciosa | Las cinco comprobaciones son sobre el resultado: no juzgan la calidad de las stories ni detectan un resultado consistente pero malo; el sprint sin goal sigue siendo un incumplimiento del resumen y no una observación. |
| R-02 Aprobación humana | Es una pausa antes del Sprint Planning, no una revisión de cada decisión; quien la desactiva en `ceremonias/cadena.yaml` vuelve al comportamiento anterior. |
| R-04 Instrucciones maliciosas | La defensa son los permisos y el motor, no un filtro de la entrada: un texto malicioso puede influir en lo que dicen los agentes dentro de su rol. Las pruebas cubren los casos escritos, no todos los posibles. |
