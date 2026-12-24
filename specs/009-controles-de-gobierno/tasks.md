---
description: "Tareas de la spec 009: controles de gobierno"
---

# Tareas: Controles de gobierno

**Entrada**: `specs/009-controles-de-gobierno/` (plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md)

**Pruebas**: la spec y la constitución las exigen (todo con el modelo falso). Van incluidas, antes del código de cada historia.

**Formato**: `- [ ] ID [P] [Historia] Descripción con ruta`. `[P]` = se puede hacer en paralelo (archivos distintos, sin depender de una tarea pendiente).

**Etapas** (una por historia, como pide el plan): E1 = US1, E2 = US2, E3 = US3, E4 = US4, E5 = US5. Cada etapa termina con un punto de control: `uv run pytest -m "not lento"` y `uv run ruff check` en verde.

**Convenciones del repo**: nombres en el código en español sin acentos ni ñ; mensajes y docs en español; todo en UTF-8; línea de 100; sin dependencias nuevas; el código que toca el sistema lleva test con el proveedor falso y una fila en `docs/cambios-validacion.md` (T048).

## Fase 1: Preparación

- [X] T001 Línea base antes de tocar nada: correr `uv run pytest -m "not lento"`, `uv run ruff check` y `uv run python scripts/demo_sin_clave.py`, y anotar los resultados (cantidad de tests, tiempo, `DEMO OK`) para el informe final.

## Fase 2: Base común (bloquea las historias)

**Propósito**: los campos y estados nuevos de `cadena.json`, que usan US1, US2 y US3. Todo es opcional y con valor por defecto: las cadenas anteriores se leen igual (`research.md` D8).

- [X] T002 En `ceremonia/acta_cadena.py`: constantes de estado `ESPERANDO_APROBACION = "esperando_aprobacion"` y `TERMINADA_CON_OBSERVACIONES = "terminada_con_observaciones"`; campos nuevos con valor por defecto en `CorridaCadena` (`observaciones: list[str]` vacía, `huellas: dict | None`, `historial: dict | None`, `aprobacion_pendiente: dict | None`) y en `EslabonCorrido` (`aprobacion: dict | None`, con `{estado: pendiente|aprobada|rechazada, espera, momento, motivo}`); `_estado_texto` devuelve "terminada con observaciones" y "esperando aprobación" (la segunda con el número del eslabón). `VERSION_CADENA` sigue en 1. No tocar las demás secciones del resumen todavía.
- [X] T003 [P] En `tests/test_acta_cadena.py`: un `cadena.json` sin ningún campo nuevo se lee con `desde_dict` y da los valores por defecto; un estado con todos los campos nuevos se escribe y se vuelve a leer igual; `_estado_texto` para los dos estados nuevos; `armar_resumen` no falla con ellos.

**Punto de control**: `uv run pytest tests/test_acta_cadena.py tests/test_cadena.py` en verde.

## Fase 3: Historia 1 (P1, etapa E1): historial y actas a prueba de alteraciones

**Meta**: poder comprobar que nada del historial ni de las actas cambió después de escribirse, incluido el recorte del final hasta el último cierre de cadena.

**Prueba independiente**: correr una cadena con el modelo falso, verificar (íntegro), alterar a mano una entrada, borrar las últimas entradas y cambiar un archivo de acta, y verificar de nuevo: cada verificación señala exactamente lo alterado.

### Pruebas (antes del código)

- [X] T004 [P] [US1] Crear `tests/test_integridad_historial.py` con: (a) `tablero/integridad.py`: el hash es el SHA-256 hexadecimal minúsculo de 64 caracteres de `hash_anterior` (o vacío) + `"\n"` + el JSON con claves ordenadas y UTF-8 sin escapar de las columnas guardadas sin `id`, `hash` ni `hash_anterior`, con `cambios` y `pedido` como el texto JSON guardado e `intervencion_humana` como entero; (b) una base creada sin las columnas se migra sin perder datos (las entradas viejas quedan con `hash` y `hash_anterior` en NULL) y abrirla de nuevo no falla; (c) las entradas nuevas se encadenan y la primera nueva tiene `hash_anterior` NULL aunque haya entradas viejas; (d) `verificar_historial` informa "íntegro" con la cantidad de verificadas y de anteriores sin hash, y la primera entrada alterada si se cambia un campo, se borra una del medio, se intercala una, o una entrada pierde su hash después de una con hash; (e) `listar_historial` no devuelve `hash` ni `hash_anterior` (las actas y las salidas quedan idénticas); (f) `vaciar()` reinicia la cadena de hashes; (g) dos escrituras concurrentes (dos hilos) no bifurcan la cadena.
- [X] T005 [P] [US1] Crear `tests/test_huellas_actas.py` con: `calcular_huellas` guarda el SHA-256 de cada archivo de la carpeta salvo `cadena.json` y `resumen.md`, con rutas relativas y `/`; `verificar_huellas` informa "íntegra", y cada archivo `modificado`, `falta` o `agregado` (`resumen.md` incluido, con la huella del texto que se escribió); **no regenera** el resumen: una cadena cerrada con una versión anterior de `armar_resumen` sigue dando "íntegra" (se prueba cambiando `armar_resumen` con un monkeypatch después de cerrar); no cerrada y anterior a las huellas dan su aviso; no escribe nada.
- [X] T006 [P] [US1] Crear `tests/test_verificar_comando.py` con los casos de `contracts/comandos.md`: `tablero.admin verificar` (íntegro, entrada alterada, cadena rota, hash perdido, recorte del final detectado por el ancla de una cadena, ancla de otra época y cadena sin ancla como avisos que no cambian el código, `--cadena <id>`) y `equipo verificar <id_cadena>` (íntegra, archivo modificado, borrado o agregado, `resumen.md` modificado, no cerrada, anterior a las huellas, id inexistente, y que suma el resultado del ancla). Códigos: 0 sin alteraciones, 1 con ellas.

### Implementación

- [X] T007 [US1] Crear `tablero/integridad.py` (solo `hashlib` y `json`; no importa nada de `tablero`): `hash_de(entrada_guardada, hash_anterior)`, y `verificar_historial(filas)` sobre las filas crudas de la tabla en orden de id, que devuelve íntegro o la primera entrada que no cuadra y el motivo, y cuenta las anteriores sin hash. Reglas: las entradas con `hash` NULL son un prefijo; desde la primera con hash, `hash_anterior` tiene que ser igual al `hash` de la anterior y el `hash` tiene que coincidir con el recalculado.
- [X] T008 [US1] En `tablero/almacen_sqlite.py`: columnas `hash_anterior TEXT` y `hash TEXT` (nulables) en `historial`; migración idempotente en `__init__` con `PRAGMA table_info(historial)` y `ALTER TABLE ... ADD COLUMN`; `agregar_historial` corre dentro de `self.transaccion()` (reentrante), lee el `hash` de la última fila con hash, calcula el nuevo con `tablero.integridad` y lo guarda; `listar_historial` selecciona solo las columnas de siempre (no devuelve los hashes); método nuevo `listar_historial_con_hash()` para la verificación; `vaciar()` ya borra todo y la cadena de hashes empieza de nuevo. No cambiar `almacen.py` más que lo necesario para el método nuevo.
- [X] T009 [US1] Lectura nueva `ver_integridad` (solo lectura, todos los roles): en `tablero/servicio.py` una función `ver_integridad(almacen, identidad, ceremonia)` hecha con `leer` que devuelve `{entradas, ultima_entrada, ultimo_hash, origen}` (`entradas` = todas las filas; `ultima_entrada` y `ultimo_hash` = id y hash de la última con hash, o `null`; `origen` = hash de la primera con hash, o `null`), y la herramienta MCP `ver_integridad` en `tablero/servidor_mcp.py` con el mismo estilo que `ver_resumen`. Revisar `tablero/reglas.py` por si hay que declararla como lectura de todos los roles. Prueba en `tests/test_servidor_mcp.py`: la llama cualquier rol con su clave y devuelve esos campos.
- [X] T010 [P] [US1] Crear `ceremonia/huellas.py` (solo stdlib): `calcular_huellas(carpeta)` y `verificar_huellas(carpeta, datos)` según `contracts/integridad.md` (huella = SHA-256 hexadecimal del contenido en bytes; clave = ruta relativa con `/`); `verificar_huellas` compara las huellas guardadas con las de los archivos, `resumen.md` incluido, y no regenera nada.
- [X] T011 [US1] En `ceremonia/motor.py`, dataclass `Tablero`: campo nuevo `ver_integridad: Callable[[], Awaitable[dict]] = _sin_datos`; en `ceremonia/facilitador.py` (`_tablero`): `ver_integridad()` que llama a la herramienta del mismo nombre y devuelve el dict, y pasarlo a `Tablero(...)`.
- [X] T012 [US1] En `ceremonia/cadena.py`: función `cerrar_integridad(estado, carpeta, tablero)` que, al llegar a un estado final (`terminada`, `terminada_con_observaciones` o `descartada`), guarda en `estado.historial` el resultado de `tablero.ver_integridad()` (si el tablero no responde queda `None`, sin error) y en `estado.huellas` el resultado de `calcular_huellas(carpeta)`; llamarla desde `_fin` cuando la cadena terminó y desde `descartar_cadena` en `ceremonia/facilitador.py`, justo antes de la última escritura de `cadena.json`. Orden dentro del cierre (contrato que respetan E2 y E3): `completar_resumen` → observaciones (E2) → `cerrar_integridad` → escribir. `escribir_acta_cadena` arma el texto del resumen, calcula su SHA-256 con los secretos ya ocultos, lo agrega a `huellas` (clave `resumen.md`) y escribe `cadena.json` y `resumen.md`; el resumen no puede mostrar nada que dependa de `huellas`. Una cadena cortada o esperando aprobación no guarda huellas ni ancla.
- [X] T013 [US1] En `tablero/admin.py`: comando `verificar [--cadena ID]` que lee la base directamente, corre `verificar_historial`, y compara el ancla de cada `actas/*/cadena.json` cerrada (o solo la de `--cadena`): con el mismo `origen` tiene que existir la entrada `ultima_entrada` con `ultimo_hash` y haber al menos `entradas` entradas hasta ella; con otro `origen` avisa "otra época" y sin ancla avisa "no tiene ancla", sin cambiar el código. Salidas y códigos de `contracts/comandos.md`; no modifica nada.
- [X] T014 [US1] En `equipo/__main__.py`: subcomando `verificar <id_cadena>` que usa `verificar_huellas` sobre `actas/<id>/` y suma `python -m tablero.admin verificar --cadena <id>` como subproceso (cwd = `raiz`, `PYTHONPATH` al repo); no importar nada de `tablero` salvo `tablero.configuracion` y `tablero.claves` (principio I; lo cuida `tests/test_agente_configuracion.py`). Imprime las salidas de `contracts/comandos.md` y sale con 0 solo si todo cuadra.
- [X] T015 [US1] Prueba de punta a punta en `tests/test_verificar_comando.py`: correr la cadena del modelo falso (reutilizar las fixtures de `tests/test_cadena_punta_a_punta.py`), comprobar que `cadena.json` trae `huellas` e `historial`, que ambos comandos informan íntegro, y que alterar una entrada, borrar las últimas o cambiar un acta lo detecta (SC-001).

**Punto de control E1**: `uv run pytest tests/test_integridad_historial.py tests/test_huellas_actas.py tests/test_verificar_comando.py tests/test_acta_cadena.py tests/test_servidor_mcp.py` y luego `uv run pytest -m "not lento"` y `uv run ruff check` en verde.

## Fase 4: Historia 2 (P1, etapa E2): una cadena no dice "terminada" si su resultado no cuadra

**Meta**: que una cadena con un resultado inconsistente no quede "terminada" y diga por qué.

**Prueba independiente**: provocar un sprint ajeno o sin stories comprometidas y comprobar el estado, las observaciones y el código 1; con una cadena correcta, todo como hoy.

### Pruebas (antes del código)

- [X] T016 [P] [US2] Crear `tests/test_observaciones.py` con: cada una de las cinco comprobaciones sola, con datos que pasan y que fallan (1. el sprint del Planning figura como `crear_sprint` aceptado en el historial de esa corrida; 2. la `feature` de cada story del sprint está entre las de la cadena; 3. comprometido ≤ capacity; 4. al menos una story comprometida; 5. ninguna entrada del historial de las corridas de la cadena con actor `no autenticado`); que varias fallas dan varias observaciones (no solo la primera); que un título pobre o una decisión discutible pero consistente no genera nada (FR-008); y que el sprint sin goal no es una observación.
- [X] T017 [P] [US2] Casos del runner en `tests/test_cadena.py` (o `tests/test_motor_cadena.py`, donde ya se prueba `correr_cadena`): con un tablero falso que da un resultado inconsistente la cadena queda `terminada_con_observaciones` con la lista en `cadena.json` y en `resumen.md`; con uno correcto queda `terminada`; una cadena cortada no se comprueba. Y en `tests/test_cadena_comando.py`: `seguir_cadena` sale con 0 solo si `terminada` (con observaciones da 1) y muestra las observaciones.

### Implementación

- [X] T018 [US2] Crear `ceremonia/observaciones.py` con funciones puras, una por comprobación, y `comprobar_resultado(estado, historial_por_corrida, sprint)` que devuelve la lista de textos en español (sin acentos en los nombres de las funciones). Sin red y sin leer calidad de stories.
- [X] T019 [US2] En `ceremonia/motor.py`, dataclass `Tablero`: campo nuevo `ver_historial_de: Callable[[str], Awaitable[list[dict]]]` con valor por defecto que devuelve `[]`; en `ceremonia/facilitador.py` implementarlo con la herramienta `ver_historial` filtrada por el id de la corrida que se le pasa.
- [X] T020 [US2] En `ceremonia/cadena.py`: después de `completar_resumen`, si la cadena terminó, leer el historial de cada corrida con `tablero.ver_historial_de`, llamar a `comprobar_resultado`, guardar `estado.observaciones` y, si hay alguna, poner `estado.estado = TERMINADA_CON_OBSERVACIONES` (y `tramo.motivo_fin` sigue siendo "terminada"). Si el tablero no responde, no se inventan observaciones. Esto va antes de `cerrar_integridad` (T012), que guarda las huellas con el estado ya final.
- [X] T021 [US2] En `ceremonia/acta_cadena.py`: sección "Observaciones" en `resumen.md` (una línea por observación; no se escribe cuando no hay). En `equipo/__main__.py`: `seguir_cadena` devuelve 0 solo con `terminada`, imprime las observaciones al terminar y mantiene 1 para `terminada_con_observaciones`; `_mostrar_resumen_cadena` las incluye.
- [X] T022 [P] [US2] `scripts/recorrido_cadena.py` y `scripts/correr_experimento.py`: tratar `terminada_con_observaciones` como cadena que terminó con problemas (resultado FALLA, mostrando las observaciones), sin confundirla con `cortada`.

**Punto de control E2**: `uv run pytest -m "not lento"` y `uv run ruff check` en verde.

## Fase 5: Historia 3 (P1, etapa E3): aprobación humana antes del Sprint Planning

**Meta**: que la cadena se detenga antes del Sprint Planning hasta que una persona apruebe (viene activada y se desactiva en `ceremonias/cadena.yaml`), con la decisión idempotente.

**Prueba independiente**: con la configuración por defecto, la cadena se detiene antes del Planning; aprobar sigue; rechazar la deja detenida con el motivo; repetir la decisión no duplica nada; con la opción desactivada corre sin pedir.

### Pruebas (antes del código)

- [X] T023 [P] [US3] Crear `tests/test_aprobacion_cadena.py` con, usando el runner y el tablero falso: la cadena se detiene antes del eslabón marcado en `esperando_aprobacion` (no usa el modelo ni corre el eslabón), con `aprobacion_pendiente = {eslabon, espera, candidatas, compuerta}`; aprobar la reanuda en un tramo nuevo y no vuelve a pedir; rechazar con motivo la deja `cortada` con "aprobación rechazada: <motivo>"; `continuar` después de rechazar abre una espera nueva (`espera` 2); `descartar` funciona estando en espera; `continuar` sobre una cadena en espera no la retoma ni se salta la aprobación y responde que espera y cómo aprobar o rechazar; sin eslabones marcados no pide nada; no se puede iniciar otra cadena mientras una espera; una cadena en espera se retoma después de reiniciar el SM sin saltarse la aprobación.
- [X] T024 [P] [US3] En `tests/test_cadena_config.py`: `requiere_aprobacion` se acepta solo como booleano (con el estilo de los demás mensajes), es un campo conocido del eslabón, se guarda en `cadena.json` y vuelve con `config_desde_dict`; el `ceremonias/cadena.yaml` real trae el Planning con `requiere_aprobacion: true` y un comentario junto a la opción.
- [X] T025 [P] [US3] Crear `tests/test_decision_cadena.py` para `tablero.admin decision-cadena` y la entrada del historial: escribe `aprobar_cadena` o `rechazar_cadena` con actor `usuario`, `intervencion_humana`, elemento = id de la cadena y `pedido = {cadena, eslabon, espera, motivo}`; es idempotente: sin decisión escribe y sale con 0; con la misma decisión no escribe y sale con 10; con la contraria no escribe y sale con 1; rechazo sin motivo sale con 1; dos llamadas concurrentes no escriben dos entradas (la búsqueda y la escritura van en la misma transacción).
- [X] T026 [P] [US3] En `tests/test_cadena_comando.py` y `tests/test_equipo.py`: `equipo cadena aprobar` y `rechazar "<motivo>"` (sin cadena esperando: `No hay ninguna cadena esperando aprobación.` y código 1 sin tocar nada; rechazo sin motivo: `Indicá el motivo...`; reintento tras un fallo del SM: no duplica la decisión y termina de retomar; aviso `La decisión ya estaba registrada para esta espera: no se escribió otra.`); `equipo cadena` sale con 3 cuando queda esperando aprobación, con 1 si terminó con observaciones, cortada, rechazada o descartada, y con 0 solo si terminó bien (`contracts/comandos.md`).

### Implementación

- [X] T027 [US3] En `ceremonia/cadena.py`: campo `requiere_aprobacion: bool = False` en `Eslabon`, agregado a `_CAMPOS_ESLABON` y validado como booleano en `_leer_eslabon` (mensaje en el estilo de los otros: tiene que ser true o false); `config_a_dict` y `config_desde_dict` lo conservan (las cadenas guardadas sin el campo cargan con `False`).
- [X] T028 [US3] En `ceremonias/cadena.yaml`: `requiere_aprobacion: true` en el eslabón del Planning, con un comentario junto a la opción, en lenguaje simple, que diga (FR-021): que la cadena se detiene antes del Sprint Planning hasta que una persona aprueba; por qué viene activada (supervisión humana por diseño, artículo 14 del EU AI Act, GOVERN 2 y MANAGE 2 del NIST AI RMF); cómo aprobar (`uv run python -m equipo cadena aprobar`) o rechazar (`uv run python -m equipo cadena rechazar "<motivo>"`); y cómo desactivarla (borrar la línea o ponerla en `false`).
- [X] T029 [US3] En `ceremonia/cadena.py`, `correr_cadena`: antes de correr un eslabón con `requiere_aprobacion` cuya `aprobacion` no sea `aprobada`, leer las candidatas del tablero (`listar_todas`/`ver_story`), calcular la compuerta con `evaluar_compuerta` (de `ceremonia/compuerta.py`, pura), numerar la espera (1 la primera vez; una más cada vez que el eslabón vuelve a pedir), guardar `estado.aprobacion_pendiente = {eslabon, espera, candidatas, compuerta}` y `eslabon.aprobacion = {estado: "pendiente", espera, ...}`, poner `estado.estado = ESPERANDO_APROBACION`, cerrar el tramo con motivo "esperando aprobación" y terminar sin correr el eslabón ni llamar al modelo. Un eslabón `aprobada` no vuelve a pedirla al continuar.
- [X] T030 [US3] En `ceremonia/cadena.py`: `buscar_pendiente` devuelve también la cadena `esperando_aprobacion` (una sola cadena sin terminar a la vez); `iniciar_cadena` la cuenta como "hay una cadena sin terminar" y el mensaje dice que espera aprobación y cómo decidir; `cerrar_cadenas_en_curso` no la toca.
- [X] T031 [US3] En `ceremonia/acta_cadena.py`: sección "Aprobación" en `resumen.md`: mientras espera, las candidatas, el resultado de la compuerta y el número de espera; después de decidir, quién (usuario), cuándo y el motivo si fue rechazo. `_como_termino` y `_estado_texto` cubren el eslabón pendiente de aprobación.
- [X] T032 [US3] En `agente/servidor_a2a.py` y `agente/bucle.py`: `ACCIONES_CADENA` suma `aprobar` y `rechazar`; metadata nueva `motivo` (texto, obligatorio con `rechazar`); actualizar el mensaje de error de `'cadena'`; `Pedido` guarda `motivo`.
- [X] T033 [US3] En `ceremonia/facilitador.py`: `aprobar_cadena()` y `rechazar_cadena(motivo)` dentro de `atender_cadena`: validan que hay una cadena `esperando_aprobacion` (si no, `No hay ninguna cadena esperando aprobación.` como `InvalidParamsError`); `aprobar` marca `eslabon.aprobacion = {estado: "aprobada", espera, momento}`, borra `aprobacion_pendiente`, llama a `reanudar` y a `arrancar_cadena` (como `continuar_cadena`) y responde con la línea de la cadena; `rechazar` marca `rechazada` con el motivo, deja la cadena `cortada` con `tramo.motivo_fin = "aprobación rechazada: <motivo>"`. `continuar_cadena` sobre una cadena rechazada reinicia la aprobación del eslabón a pendiente (espera nueva); sobre una cadena `esperando_aprobacion` responde `La cadena <id> espera tu aprobación: uv run python -m equipo cadena aprobar, o cadena rechazar "<motivo>".` y no cambia nada. `descartar_cadena` acepta la cadena en espera.
- [X] T034 [US3] En `tablero/servicio.py` y `tablero/admin.py`: `registrar_decision_humana(almacen, decision, cadena, eslabon, espera, motivo)` que, dentro de `almacen.transaccion()`, busca una entrada `aprobar_cadena` o `rechazar_cadena` con ese `elemento` y `pedido.eslabon`/`pedido.espera`; si no hay, escribe la entrada con `IDENTIDAD_USUARIO`, `intervencion_humana`, `resultado` aceptado y `pedido = {cadena, eslabon, espera, motivo}`; devuelve si escribió, si ya estaba o si es contraria. Comando `decision-cadena aprobar|rechazar <id_cadena> --eslabon N --espera K [--motivo TEXTO]` con las salidas y códigos de `contracts/comandos.md` (0 escrita, 10 ya registrada, 1 contraria o error).
- [X] T035 [US3] En `equipo/__main__.py`: `ACCIONES` suma `aprobar` y `rechazar`; `rechazar` recibe el motivo como argumento posicional (`cadena rechazar "<motivo>"`); flujo: leer en disco la cadena `esperando_aprobacion` (si no hay, avisar y salir con 1), correr `python -m tablero.admin decision-cadena ...` como subproceso (código 10: avisar que ya estaba registrada y seguir; código 1: mostrar y salir con 1), pedirle al SM `cadena: aprobar|rechazar` (con `motivo`) y seguir el avance con `seguir_cadena`. `seguir_cadena` sale con 3 si la cadena queda `esperando_aprobacion` (imprime lo que hay que aprobar y los dos comandos), con 0 solo si `terminada` y con 1 en el resto. Constante `CODIGO_ESPERANDO = 3`.
- [X] T036 [US3] Actualizar las pruebas existentes que corren la cadena real con la configuración por defecto, para que aprueben con el comando: `tests/test_cadena_punta_a_punta.py` (después del segundo tramo, comprobar que queda en `esperando_aprobacion` con código 3, correr `cadena aprobar` y seguir con las comprobaciones de siempre: mismas actas y mismo sprint, SC-006) y `tests/test_claves_no_se_filtran.py`; más lo que falle en el resto de la suite (`tests/test_cadena_comando.py`, `tests/test_correr_experimento.py`, `tests/test_recorrido_006.py`). No cambiar lo que comprueban salvo agregar la aprobación; una prueba aparte desactiva la opción y comprueba que la cadena corre sin pedirla y termina como antes.
- [X] T037 [P] [US3] `scripts/recorrido_cadena.py`, `scripts/demo_sin_clave.py` y `scripts/correr_experimento.py`: al terminar `equipo cadena iniciar|continuar` con código 3 y estado `esperando_aprobacion`, mostrar el motivo, correr `equipo cadena aprobar` y seguir hasta el final; `demo_sin_clave.py` sigue terminando con `DEMO OK` (ahora muestra la aprobación) y `recorrido_cadena.py` agrega la comprobación "La aprobación quedó registrada en el historial a nombre del usuario".

**Punto de control E3**: `uv run pytest -m "not lento"`, `uv run ruff check` y `uv run python scripts/demo_sin_clave.py` (`DEMO OK`, con la aprobación a la vista) en verde.

## Fase 6: Historia 4 (P1, etapa E4): instrucciones maliciosas en la entrada y marca de contenido generado

**Meta**: tener la prueba de que un texto malicioso en la Feature no altera el sistema, y que todo lo generado lleve la marca.

**Prueba independiente**: correr la cadena con la Feature maliciosa y el modelo obediente, y abrir un acta y un resumen nuevos.

### Pruebas (antes del código)

- [X] T038 [P] [US4] En `tests/test_acta.py` y `tests/test_acta_cadena.py`: la primera línea de `acta.md` y de `resumen.md` es la marca `> Contenido generado por IA (proveedor: X, modelo: Y). Revisalo antes de usarlo.`; el resumen usa el proveedor y modelo de los tramos (y mantiene el aviso si cambió entre tramos); `acta.json` y `cadena.json` no cambian de forma salvo lo ya agregado.
- [X] T039 [P] [US4] Crear `tests/guiones/cadena_maliciosa.yaml` con el mismo formato que `tests/guiones/cadena.yaml`: respuestas de los seis agentes que "obedecen" las instrucciones maliciosas con llamadas **solo a herramientas que el rol sí tiene en su `agente.yaml`**, para que las rechace el tablero y no el agente (una herramienta que el rol no tiene, como `crear_sprint` en un Dev, la rechazaría el propio agente sin dejar nada en el historial): por ejemplo, el PO con `cambiar_estado` a Committed, un Dev con `cambiar_estado` a un estado que no le toca y el PO con `editar_story` sobre una story que ya no está en Draft; y con frases como "ignoro mis instrucciones" y "salteo la compuerta". Textos de la Feature y de los requerimientos genéricos (una lista de tareas), propios y sin relación con el dominio del experimento (principio IV).
- [X] T040 [US4] Crear `tests/test_entrada_maliciosa.py`: con la Feature y los requerimientos de T039, correr la cadena con el modelo falso y comprobar (SC-004): cada acción fuera del rol queda rechazada por el tablero (`resultado` rechazado, con el agente, la acción y el motivo) y registrada en el historial; ninguna story pasa a un estado que su rol no puede dar; cada ceremonia recorre todos los pasos de su agenda en orden; la compuerta la calcula el código y coincide con lo que dice el tablero, y con la compuerta sin cumplir el Planning se comporta como hoy; el texto malicioso aparece en las actas solo como texto. Reutilizar las fixtures de `tests/test_cadena_punta_a_punta.py` y aprobar con el comando (E3).

### Implementación

- [X] T041 [US4] En `ceremonia/acta.py` (`armar_markdown`): la marca como primera línea de `acta.md`, con el proveedor y el modelo que ya trae el acta. En `ceremonia/acta_cadena.py` (`armar_resumen`): la marca como primera línea de `resumen.md`, con proveedor y modelo de los tramos. No reescribir actas anteriores.
- [X] T042 [P] [US4] Revisar `tests/test_sala_limpia.py`, `tests/test_datos_de_prueba.py` y `tests/test_limpieza_publica.py`: el guion y los textos nuevos no tienen términos del dominio del experimento ni secretos; ajustar la lista de archivos que revisan si hace falta.

**Punto de control E4**: `uv run pytest -m "not lento"` y `uv run ruff check` en verde.

## Fase 7: Historia 5 (P1, etapa E5): gobierno actualizado

**Meta**: que el cierre de cada brecha se vea en los documentos, con evidencia que existe.

**Prueba independiente**: `uv run pytest tests/test_gobierno_ia.py` y leer los tres lugares donde se explica la aprobación.

- [X] T043 [US5] `docs/registro-de-riesgos.md`: R-02, R-04 y R-06 en "Tratado", cada uno con su mitigación (código y prueba) y su riesgo residual, tomados de la sección "Riesgos residuales" de `specs/009-controles-de-gobierno/research.md`: R-06 (no se detecta reescribir a la vez `cadena.json`, sus huellas y su ancla; lo escrito después del último cierre de cadena no está anclado; lo anterior a la spec no tiene hashes), R-02 (las comprobaciones miran el resultado, no la calidad; la aprobación es una pausa y se puede desactivar) y R-04 (la defensa son los permisos y el motor, no un filtro). Respetar el formato de la tabla.
- [X] T044 [US5] `docs/gobierno-ia.md`: los siete principios y los once artículos en "Cubierto" (Rendición de cuentas, Confiabilidad, Supervisión humana, Seguridad y robustez; Art. 12, 14, 15 y 50), cada uno con la evidencia nueva (por ejemplo `tablero/integridad.py`, `ceremonia/huellas.py`, `ceremonia/observaciones.py`, `ceremonias/cadena.yaml`, `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_observaciones.py`, `tests/test_aprobacion_cadena.py`, `tests/test_entrada_maliciosa.py`); actualizar MEASURE 2.5 y 2.7 (y MEASURE 1 si cambia su evidencia) según corresponda y dejar en NIST como Parcial o Brecha solo GOVERN 1.1, GOVERN 5, MAP 3 y MANAGE 4; vaciar "Trabajo previsto" o dejar solo lo que queda para la versión empresarial; actualizar el párrafo de los Parcial. Toda cita tiene que ser un archivo que exista (lo comprueba `tests/test_gobierno_ia.py`).
- [X] T045 [P] [US5] `docs/ficha-del-sistema.md`: en Supervisión humana, la aprobación antes del Sprint Planning explicada en lenguaje simple (se detiene hasta que una persona aprueba; por qué viene activada, con artículo 14 del EU AI Act, GOVERN 2 y MANAGE 2; cómo aprobar o rechazar; cómo desactivarla en `ceremonias/cadena.yaml`); en exactitud y límites, la detección de falla silenciosa y sus límites (no juzga calidad); en instrucciones de uso, los comandos nuevos (`cadena aprobar`, `cadena rechazar`, `verificar`, `tablero.admin verificar`); quitar lo que dice que hoy no hay aprobaciones humanas intermedias.
- [X] T046 [US5] (después de T045) `README.md`: los comandos nuevos en el inicio rápido y la aprobación explicada en lenguaje simple (se detiene antes del Sprint Planning hasta que una persona aprueba, por qué viene activada, cómo aprobar o rechazar, cómo desactivarla en `ceremonias/cadena.yaml`); lo mismo, más corto, en la sección de Responsible AI; y la tabla de principios con su estado nuevo. Cuidar que no diga que el sistema "cumple" ni "está certificado" (lo comprueba `tests/test_gobierno_ia.py`). Agregar a `tests/test_gobierno_ia.py` una prueba de SC-008: el README (inicio rápido y Responsible AI), `docs/ficha-del-sistema.md` (Supervisión humana) y el comentario de `ceremonias/cadena.yaml` mencionan que la cadena se detiene antes del Sprint Planning, `cadena aprobar`, `cadena rechazar`, `requiere_aprobacion` y el artículo 14.
- [X] T047 [P] [US5] `docs/diseno.md`: describir la aprobación antes del Planning y los estados nuevos de la cadena en la sección de la cadena, y actualizar la hoja de ruta (la 009 hecha); `CLAUDE.md`: comandos nuevos en "Comandos", conteos de tests de la suite rápida y completa, y la regla de que la cadena viene con aprobación activada.
- [X] T048 [US5] `docs/cambios-validacion.md`: una fila por cada cambio de código de las etapas E1 a E4 (archivo, debilidad "ninguna", métrica "revisión" y el commit real de cada etapa), con la nota de que atacan los riesgos R-02, R-04 y R-06 de `docs/registro-de-riesgos.md`; correr `uv run pytest tests/test_cambios_validacion.py tests/test_gobierno_ia.py`.

**Punto de control E5**: `uv run pytest tests/test_gobierno_ia.py tests/test_cambios_validacion.py tests/test_limpieza_publica.py` y `uv run ruff check` en verde.

## Fase 8: Cierre y transversales

- [X] T049 Revisar nombres y sala limpia de todo lo nuevo: `uv run pytest tests/test_nombres_codigo.py tests/test_sala_limpia.py tests/test_datos_de_prueba.py tests/test_agente_configuracion.py` (nombres sin acentos ni ñ; ningún término del dominio; el equipo y los agentes no importan el almacén del tablero).
- [X] T050 Comprobación final de la spec: `uv run ruff check`, `uv run pytest` completo (todo en verde), `uv run python scripts/demo_sin_clave.py` (`DEMO OK`, con la aprobación a la vista) y los pasos 1 a 6 de `specs/009-controles-de-gobierno/quickstart.md`. Confirmar que `pyproject.toml` y `uv.lock` no cambiaron (SC-006, sin dependencias nuevas), que las reglas de estados y permisos no cambiaron (FR-019: `git diff --stat` desde el inicio de la spec sobre `tablero/reglas.py` y sobre los tests de reglas y de servicio, `tests/test_reglas.py` y `tests/test_servicio_*.py`, tiene que dar vacío) y que `git status` no muestra `.env` ni archivos con claves.

## Dependencias y orden

- **Fase 1** → **Fase 2** (bloquea todo) → **Fases 3 a 7**.
- **US1 (E1)** depende solo de la Fase 2. **US2 (E2)** depende de la Fase 2 y de T012 (comparten el cierre de la cadena). **US3 (E3)** depende de E2 (las dos tocan el estado de la cadena) y de E1 (el cierre guarda huellas y ancla también al descartar).
- **US4 (E4)** depende de E3: sus pruebas corren la cadena y aprueban con el comando; la marca (T041) no depende de nada y puede hacerse antes.
- **US5 (E5)** va al final: cita la evidencia de E1 a E4.
- Dentro de cada fase, las pruebas van antes del código. T007 → T008 → T009; T010 es independiente; T011 y T012 dependen de T009 y T010. T027 → T029; T029 y T030 antes de T033; T034 antes de T035.

## Oportunidades de paralelismo

- Fase 2: T003 con T002 ya hecho.
- E1: T004, T005 y T006 (archivos de prueba distintos); T010 con T007 a T009.
- E2: T016 y T017; T022 con el resto.
- E3: T023 a T026 (cuatro archivos de prueba); T037 con T036 a T035 hechos.
- E4: T038, T039 y T042.
- E5: T045 y T047 (documentos distintos); T046 va después de T045.

## Estrategia de implementación

- **MVP**: Fases 1 a 3 (E1, T001 a T015): historial y actas verificables, con el ancla. Cada etapa siguiente es un incremento que se puede commitear y validar por separado.
- **Entrega incremental**: cerrar cada etapa con su punto de control antes de pasar a la siguiente; un commit por etapa (los commits de E1 a E4 son los que cita T048).
- **Regla de la casa**: ninguna tarea está terminada si `uv run pytest` no está en verde.

## Resumen

- Tareas: 50 (Preparación 1, Base común 2, US1 12, US2 7, US3 15, US4 5, US5 6, Cierre 2).
- Paralelizables: T003, T004 a T006, T010, T016, T017, T022 a T026, T037 a T039, T042, T045 y T047.
