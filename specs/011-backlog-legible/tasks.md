---
description: "Tareas de la spec 011: backlog legible y vitrina"
---

# Tasks: Backlog legible y vitrina

**Input**: documentos de `specs/011-backlog-legible/`: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: obligatorios (constitución VI(a): cada requisito funcional tiene al menos un test, con el proveedor falso o con actas sintéticas). En cada historia se escriben primero y tienen que fallar antes de implementar.

## Reglas para todas las tareas

- Nombres en el código en español sin acentos ni ñ (`vineta`, no `viñeta`); textos en español; archivos en UTF-8.
- Sala limpia: no se tocan `roles/`, `ceremonias/` ni `experimento/`; lo que se agrega a los documentos que ve el público pasa la prueba de limpieza.
- Sin dependencias nuevas, sin llamar al modelo y sin gastar cuota.
- Tests de a un archivo mientras se trabaja: `uv run pytest tests/test_x.py`. La suite completa tarda unos 21 minutos: va al final.
- `[P]`: archivos distintos y sin depender de tareas sin terminar.
- Un commit al cerrar cada fase con código: su hash va en la fila de esa fase en `docs/cambios-validacion.md`.
- El README en inglés y la traducción de documentos no van en esta spec: quedan para después de la 012.

---

## Phase 1: Setup

- [X] T001 Correr `uv run pytest -m "not lento"` y `uv run ruff check` en la rama `011-backlog-legible` y anotar acá la cantidad de tests en verde como línea de base (hoy 2253 pasadas y 195 deseleccionadas, 2448 en total) **Línea de base** (27/12/2026, medida sobre el código de `c7ebb10`, sin cambios de código hasta T002): 2253 pasadas, 195 deseleccionadas (2448 en total); `ruff check` limpio.

---

## Phase 2: Foundational (bloquea las historias)

- [X] T002 En `tests/actas_sinteticas.py`: que `cambio(...)` acepte un `id` (el del historial) y el id de la corrida en `ceremonia`, y que `escribir_cadena(...)` pueda escribir un eslabón con **más de una corrida** (cadena cortada y continuada) y un acta ilegible (archivo con JSON incompleto). Los tests que ya existen no cambian de resultado. Probarlo con `uv run pytest tests/test_metricas_procesos.py tests/test_metricas_resultados.py` Hecho: `cambio(..., id=, ceremonia=)`, `eslabon(..., previas=, danada=)` y `id_de_corrida(...)`; los 221 tests que usan el módulo siguen en verde.

**Checkpoint**: los tests existentes de medición siguen en verde con el helper ampliado.

---

## Phase 3: User Story 1 - Backlog reconstruido desde las actas (P1) 🎯 MVP

**Goal**: el estado final de cada story a partir de las actas, sin tablero y sin modelo.

**Independent Test**: `uv run pytest tests/test_backlog.py` en verde, y el test de punta a punta compara lo reconstruido con el tablero al cerrar.

- [X] T003 [US1] Tests en `tests/test_backlog.py` (nuevo): se juntan las entradas aceptadas de **todas** las corridas de todos los eslabones y se aplican ordenadas por `id` del historial; una cadena con un eslabón de dos corridas (cortada y continuada) da el mismo resultado que la misma cadena sin cortes; una entrada repetida con el mismo `id` vale una vez (FR-001, historia 1 escenarios 1 y 3)
- [X] T004 [US1] Tests en `tests/test_backlog.py`: se aplican los `cambios` de `crear_story`, `editar_story`, `estimar_story`, `cambiar_estado` y `asignar_sprint` a los campos `titulo`, `descripcion`, `criterios_aceptacion`, `estado`, `story_points`, `riesgo`, `prioridad`, `sprint`, `tipo`, `informacion_sensible`, `excepcion_dor` y `motivo_excepcion_dor`; `registrar_dor` guarda `dor[N]` con `cumplido`, `motivo`, `agente` y `rol` del último registro; `crear_registro` guarda o reemplaza `R-n`; `crear_sprint` y `editar_sprint` dan `nombre`, `inicio`, `fin`, `capacity` y `sprint_goal`; `comprometido` se calcula con los story points de las stories del sprint (FR-001, `data-model.md` reglas 2 y 3)
- [X] T005 [US1] Tests en `tests/test_backlog.py`: una entrada con resultado `rechazado` no cambia nada y suma a `rechazos` de su story; un campo que no se reconoce no se aplica y suma a `no_mostrados` (FR-003, `research.md` R2)
- [X] T006 [US1] Tests en `tests/test_backlog.py`: `creada_en` y `lista_en` salen de la entrada `crear_story` y de la última `cambiar_estado` a `Ready`, con el título del eslabón de esa corrida («Story Writing #1»); una story que aparece sin su `crear_story` va a `sin_creacion` y no se inventa nada de lo que falta (FR-005)
- [X] T007 [US1] Tests en `tests/test_backlog.py`: un acta ilegible o ausente va a `faltan` con su eslabón y el resto se reconstruye igual; una cadena sin stories y una sin sprint dan resultados vacíos explícitos, no errores (FR-004)
- [X] T008 [US1] Test en `tests/test_backlog.py`: `ceremonia/backlog.py` no importa nada de `tablero`, de `agente` ni de proveedores de modelo (revisar los `import` con `ast`) y todo lo que lee son archivos de la carpeta de la cadena (FR-002)
- [X] T009 [US1] En `ceremonia/backlog.py` (nuevo): `dataclass` simples `StoryReconstruida`, `SprintReconstruido` y `BacklogDeCadena` con los campos de `data-model.md`, y la función que lee `cadena.json` y el `acta.json` de **todas** las corridas de cada eslabón con `leer_acta` (no solo la última), en el orden de los eslabones. Sin dependencias nuevas
- [X] T010 [US1] En `ceremonia/backlog.py`: `reconstruir_backlog(carpeta)` aplica las reglas de `data-model.md` (orden por `id`, solo aceptados, campos reconocidos, `dor criterio N`, `registro R-n`, sprint, `creada_en`, `lista_en`, rechazos, `faltan`, `sin_creacion`, `no_mostrados`). Hace pasar los tests de esta fase
- [X] T011 [US1] Test en `tests/test_cadena_punta_a_punta.py` (SC-001): después de la cadena con el modelo falso, el backlog reconstruido desde las actas de esa cadena coincide con lo que tiene el tablero al cerrar: mismos títulos, descripciones, criterios, story points, estados, sprint, goal, criterios del DoR y registros. Si difiere, corregir `reconstruir_backlog`, no el test

**Checkpoint**: `uv run pytest tests/test_backlog.py` y el test de SC-001 en verde.

---

## Phase 4: User Story 2 - Un documento de backlog con una ficha legible por story (P1)

**Goal**: el Markdown que GitHub muestra bien, con una ficha por story.

**Independent Test**: `uv run pytest tests/test_backlog_formato.py` en verde, y abrir el backlog de la cadena de ejemplo en el editor.

**Depende de**: US1.

- [X] T012 [US2] Tests en `tests/test_backlog_formato.py` (nuevo): el documento empieza con la marca de contenido generado por IA (`marca_ia`, con proveedor y modelo de los tramos de `cadena.json`), sigue con `# Backlog: <id>`, la sección Datos (cadena y estado, Feature, sprint con goal, capacity y comprometido) y una tabla Resumen con story, título, estado, story points, prioridad y sprint, con un enlace `[US-1](#us-1)` por story; la ficha empieza con `## US-1` y el título de la story va debajo, en negrita (`contracts/backlog-md.md`)
- [X] T013 [US2] Tests en `tests/test_backlog_formato.py`: cada ficha trae estado, story points, prioridad, sprint, «Creada en» y «Lista en», datos sensibles, riesgo, historia de usuario en cita de bloque, criterios, tabla del DoR con criterio, cumplido, motivo y quién, excepciones, registros (`R-n · tipo · estado · responsable — descripción`) y la cantidad de cambios rechazados solo si hay (historia 2 escenario 2)
- [X] T014 [US2] Tests en `tests/test_backlog_formato.py`: una línea que empieza con `Dado`, `Cuando`, `Entonces`, `Y` o `Pero` queda con la palabra en negrita; una línea con `Dado … Cuando … Entonces …` en ese orden se parte en tres; `Escenario:` queda como subtítulo en negrita; si nada se reconoce, el criterio se muestra tal cual. Quitando los marcadores, el texto es el original: no se pierde ni se inventa ninguna palabra (`research.md` R6)
- [X] T015 [US2] Tests en `tests/test_backlog_formato.py`: un título o un motivo con `|` y con saltos de línea no rompe la tabla; una línea de texto libre que empieza con `#`, `>`, `-`, `*`, `+` o `|` no cambia la estructura del documento; el documento no contiene etiquetas HTML ni `\r`; con cadena sin stories dice «No hay stories en las actas de esta cadena.» y con cadena sin sprint «No se creó ningún sprint.»; la sección «Lo que no se pudo reconstruir» aparece solo si hay `faltan` o `sin_creacion` (FR-004, FR-009)
- [X] T016 [US2] En `ceremonia/backlog.py`: `armar_backlog(backlog, pares)` devuelve el Markdown según `contracts/backlog-md.md` (marca de IA, Datos, Resumen, una ficha por story en orden de id, «Lo que no se pudo reconstruir» y el pie con las cantidades). Los criterios se parten como en `research.md` R6 y el texto se escapa como en R7. Hace pasar los tests de esta fase Se llama `armar_backlog(backlog)` (los proveedores y modelos viajan en `backlog.tramos`).
- [X] T017 [US2] En `ceremonia/backlog.py`: `escribir_backlog(carpeta, ocultar)` reconstruye, arma y escribe `backlog.md` de forma atómica, UTF-8 y saltos `\n`, pasando el texto por `ocultar` como las actas (reusar el helper de escritura de `ceremonia/acta_cadena.py`). Devuelve la cantidad de stories. Test en `tests/test_backlog_formato.py` de que escribe sin `\r` y sin dejar archivos `.tmp` Hecho. Al cerrar, `escribir_backlog` recibe el estado de la cadena de memoria: `cadena.json` todavía no lo dice.

**Checkpoint**: `uv run pytest tests/test_backlog.py tests/test_backlog_formato.py` en verde.

---

## Phase 5: User Story 3 - Se genera solo y también a pedido (P1)

**Goal**: `backlog.md` al cerrar cada cadena y `equipo backlog <id>` para cualquier cadena existente.

**Independent Test**: una cadena con el modelo falso termina con `backlog.md` y `equipo verificar` en «íntegra»; el comando genera el de una cadena publicada.

**Depende de**: US2.

- [X] T018 [P] [US3] Tests en `tests/test_cadena_punta_a_punta.py` y `tests/test_huellas_actas.py`: al terminar la cadena (con o sin observaciones) existe `backlog.md` junto a `resumen.md`, figura en `huellas` de `cadena.json` y `verificar_huellas` da «íntegra»; en una cadena descartada o cortada no se escribe solo; si no se puede escribir, el cierre sigue y avisa (FR-010)
- [X] T019 [US3] Tests en `tests/test_huellas_actas.py`: `backlog.md` presente y **no** listado en las huellas se ignora como derivado (no da «agregado») y se informa; `backlog.md` listado en las huellas y modificado da «modificado»; listado y borrado da «falta» (`research.md` R5)
- [X] T020 [P] [US3] Tests en `tests/test_backlog_comando.py` (nuevo), una por fila de `contracts/comando-backlog.md`: sin ids, id con forma inválida, id repetido, id inexistente (dice cuáles hay y no escribe nada de las demás); cadena sin huellas o sin cerrar escribe; con huellas y `backlog.md` listado e igual dice «ya está al día», distinto no pisa y sale con 1; con huellas y no listado escribe y `verificar` sigue en «íntegra»; varias cadenas en una pasada con código 1 si alguna falla; no usa tablero ni modelo (equipo detenido)
- [X] T021 [US3] En `ceremonia/cadena.py`, función `_fin`: si la cadena terminó (`TERMINADA` o `TERMINADA_CON_OBSERVACIONES`), llamar a `escribir_backlog` justo antes de `cerrar_integridad`, bajo `contextlib.suppress(Exception)` y con un aviso si falla, como `completar_resumen`
- [X] T022 [US3] En `ceremonia/huellas.py`: `backlog.md` es un derivado **solo si no figura en las huellas guardadas** (en `verificar_huellas`, ni «agregado» ni comparado; sí en `ignorados`). No se agrega a `DERIVADOS`: en las cadenas que lo protegen se sigue comparando. Actualizar el docstring del módulo
- [X] T023 [US3] En `equipo/__main__.py`, función `verificar`: el mensaje de ignorados dice que `backlog.md` se regenera con `equipo backlog` (los demás derivados siguen diciendo `equipo medir`)
- [X] T024 [US3] En `equipo/__main__.py`: subcomando `backlog` con uno o más ids, en el patrón de `medir`: validar ids (reusar `validar_id` y el aviso de repetidos), leer, aplicar la tabla de `contracts/comando-backlog.md` y mostrar las líneas de ese contrato. Hace pasar los tests de esta fase
- [X] T025 [US3] En `scripts/recorrido_cadena.py`: comprobar que la cadena dejó `backlog.md`, que `equipo verificar` da «íntegra» y que `equipo backlog <id>` dice «ya está al día»
- [X] T026 [US3] Correr `uv run python scripts/demo_sin_clave.py` (con el equipo detenido) y comprobar «DEMO OK» y `backlog.md` en la carpeta de la cadena; corregir lo que falle
- [X] T027 [US3] Generar los backlogs de las siete cadenas publicadas con un solo comando (`quickstart.md` §3) y leer el de `2026-12-27_11-28-53_cadena`: tres fichas completas, Sprint 1 con goal y 16 puntos, `equipo verificar` sigue en «íntegra». Dos de las siete (26/12 y 27/12) tienen huellas y no listan `backlog.md`; las cinco restantes son anteriores a la spec 009. Anotar acá cualquier dato que las cadenas viejas no tengan Hecho: siete backlogs, sin actas que falten, sin stories sin creación y sin campos no reconocidos; el del 27/12 coincide con el tablero real (stories, DoR, registros y sprint). Las cinco cadenas de la validación no tienen huellas; las del 26/12 y 27/12 sí y no listan `backlog.md`, así que `verificar` lo ignora.

**Checkpoint**: `uv run pytest tests/test_backlog_comando.py tests/test_huellas_actas.py tests/test_verificar_comando.py tests/test_cadena_punta_a_punta.py` en verde; demo en verde; siete `backlog.md` generados.

---

## Phase 6: User Story 4 - Una vitrina en el README (P1)

**Goal**: llegar con un clic a los entregables, en los dos repositorios.

**Independent Test**: `uv run pytest tests/test_vitrina.py tests/test_limpieza_publica.py` en verde.

**Depende de**: US3 (necesita los siete `backlog.md`). El detalle de lo ya resuelto sobre las tres cadenas viejas (DU-1) está en `research.md`, R8.

> Entre el MVP y la vitrina: la línea «Retrospectiva» en «Datos» (con la excepción en la huella de `backlog.md`) y la sección «Avisos» de `resumen.md` (spec FR-004 y FR-011 sin cambios; ver `research.md` R5).

- [X] T028 [P] [US4] Tests en `tests/test_vitrina.py` (nuevo): todo enlace relativo de la sección «Vitrina» del README apunta a un archivo que existe y que `git check-ignore` no ignora; los enlaces a `actas/` son solo de las siete cadenas publicadas; los enlaces externos se revisan por su forma (el del CI es de GitHub Actions); la sección tiene, debajo del recorrido, el comentario `<!-- lugar previsto: entregables de la spec 012 -->` y el pie con el comando `equipo backlog` (FR-018, FR-019, FR-020; `contracts/vitrina.md`)
- [X] T029 [US4] En `.gitignore`: reemplazar `/actas/` por `/actas/*` y las excepciones del repositorio público, `!/actas/LEEME.md` y una `!/actas/<id>/` por cada una de las siete cadenas publicadas (las seis del público más `2026-12-26_13-46-29_cadena`). Comentario como el del público. `2026-12-06_11-32-30_cadena` y `2026-12-27_11-08-42_cadena` siguen ignoradas. Comprobar con `git check-ignore -v` (`quickstart.md` §5)
- [X] T030 [US4] Versionar `actas/LEEME.md` y las siete carpetas de cadena con sus `backlog.md` (`git add` de esas rutas, sin tocar el resto de `actas/`); comprobar con `git status` que no entran `2026-12-06_11-32-30_cadena`, `2026-12-27_11-08-42_cadena` ni `2026-12-05_13-42-02_refinement`, y correr `uv run pytest tests/test_limpieza_publica.py` sobre los archivos nuevos (los `backlog.md` incluidos). Los `metricas.*` de `2026-12-27_11-28-53_cadena` se versionan como están en el repositorio de trabajo (M7 corregido)
- [X] T031 [US4] En `README.md`: la sección «Vitrina» entre el índice de enlaces y «En pocas palabras» con los entregables de la cadena de ejemplo `2026-12-27_11-28-53_cadena` (backlog, resumen, el acta del Backlog Refinement y las propuestas de la retrospectiva con `decisiones.json`) y los del proyecto (matriz de gobierno, ficha del sistema, informe de validación, registro de riesgos, CI), una línea de qué es cada uno, el comentario del lugar previsto para la spec 012 sin nombrar su contenido, y el pie con qué abrir tras una corrida propia y `uv run python -m equipo backlog <id>`. Agregar `Vitrina` al índice de arriba. Hace pasar `tests/test_vitrina.py`

**Checkpoint**: `uv run pytest tests/test_vitrina.py tests/test_limpieza_publica.py` en verde.

---

## Phase 7: User Story 5 - Presentar el proyecto como gobierno por diseño (P1)

**Goal**: entender en segundos qué controles hay y cómo comprobarlos.

**Independent Test**: `uv run pytest tests/test_vitrina.py` en verde con los cinco pasos del recorrido.

**Depende de**: US4 (mismo archivo).

- [X] T032 [P] [US5] Tests en `tests/test_vitrina.py`: el README tiene, debajo del título y su frase y antes de las insignias o del índice, un párrafo «Gobierno por diseño para agentes de IA» que nombra Responsible AI, NIST AI RMF y EU AI Act y enlaza a `docs/gobierno-ia.md`; la vitrina tiene el recorrido de cinco minutos con los cinco pasos en orden (backlog, aprobación y propuestas, matriz de gobierno, registro de riesgos, insignia del CI) y cada uno con al menos un enlace; el título del proyecto sigue siendo «Scrum agéntico» (FR-021, SC-005)
- [X] T033 [US5] En `README.md`: el párrafo «Gobierno por diseño para agentes de IA» (`contracts/vitrina.md`: seis agentes preparan un sprint; los controles no dependen del modelo: permisos por rol impuestos por el tablero, identidad por clave, aprobación humana antes de comprometer el sprint, historial que detecta alteraciones, entrada maliciosa que no altera el sistema; mapeados a Responsible AI, NIST AI RMF y EU AI Act, con pruebas y brechas a la vista) y el recorrido de cinco minutos al comienzo de la vitrina, con el resto de los entregables debajo. No cambia el nombre del proyecto. Antes de escribir cada afirmación del párrafo, comprobar en `docs/gobierno-ia.md` y en las pruebas que el control existe

**Checkpoint**: `uv run pytest tests/test_vitrina.py tests/test_gobierno_ia.py` en verde.

---

## Phase 8: User Story 6 - Conteos de pruebas verdaderos (P2)

**Goal**: que README y CLAUDE.md digan las cantidades reales, tomadas de la recolección de pytest.

**Independent Test**: `uv run pytest tests/test_contar_pruebas.py` en verde; la ejecución real va en el cierre, con la suite terminada.

- [X] T034 [P] [US6] Tests en `tests/test_contar_pruebas.py` (nuevo): la función que lee los totales de la salida de `pytest --collect-only -q` (`N tests collected` y `X/N tests collected (M deselected)`) y la que reemplaza «(N tests, unos 21 minutos)» y «(N tests, unos 12 minutos)» en un texto de README y de CLAUDE.md, sin tocar lo demás ni la insignia «2000+»; `--comprobar` informa la diferencia y sale con 1 (FR-022)
- [X] T035 [US6] `scripts/contar_pruebas.py` (nuevo, solo biblioteca estándar): corre `pytest --collect-only -q` dos veces (suite completa y `-m "not lento"`), lee los totales y, con `--escribir`, reescribe los dos números en `README.md` y `CLAUDE.md`; con `--comprobar`, solo informa si difieren. Los números salen de la salida de pytest, no de una constante

**Checkpoint**: `uv run pytest tests/test_contar_pruebas.py` en verde. El script se ejecuta en el cierre.

---

## Phase 9: Cierre

- [X] T036 `CLAUDE.md`: el comando `equipo backlog <id>` en Comandos, `ceremonia/backlog.py` y `scripts/contar_pruebas.py` en Estructura, y la spec 011 en la lista de specs (hoy dice «001 a 006 y 008 a 010»)
- [X] T037 [P] `docs/ficha-del-sistema.md` y `docs/datos-y-retiro.md`: el backlog como un archivo más de la cadena, qué hace `equipo backlog` con una cadena con huellas, y cuáles son las actas que se versionan (las siete y `LEEME.md`)
- [X] T038 `docs/cambios-validacion.md`: una fila por cada fase con código (US1 y US2: `ceremonia/backlog.py`; US3: `ceremonia/cadena.py`, `ceremonia/huellas.py`, `equipo/__main__.py`, `scripts/recorrido_cadena.py`; US6: `scripts/contar_pruebas.py`), debilidad `ninguna`, métrica `revisión`, como las de la spec 010. El commit se completa después del commit de cierre
- [X] T039 Con todos los tests escritos, correr `uv run python scripts/contar_pruebas.py --escribir` y después `--comprobar` (sale con 0). Es el único paso que escribe los números
- [X] T040 Correr `uv run pytest` (suite completa) y `uv run ruff check`, corregir lo que falle y comprobar que las cantidades que informa la corrida son **las mismas** que `contar_pruebas.py` dejó en `README.md` y `CLAUDE.md`. Comprobar también `git diff efe1724 -- pyproject.toml uv.lock` sin cambios (sin dependencias nuevas, SC-008)
- [X] T041 Correr `uv run python scripts/demo_sin_clave.py` (con el equipo detenido): «DEMO OK»
- [X] T042 Seguir `specs/011-backlog-legible/quickstart.md` de punta a punta, sin modelo, y anotar acá lo que haya que corregir
- [X] T043 Abrir el README y recorrer los cinco pasos del recorrido, con el reloj: ¿una persona que no conoce el proyecto los recorre en cinco minutos y entiende qué produjo el equipo, dónde decidió una persona y qué controles hay? (SC-006). Anotar lo que se vea mal
- [ ] T044 Commit de la spec con el mensaje «Spec 011: backlog legible y vitrina», completar el commit en las filas de `docs/cambios-validacion.md` y pedirle al usuario que pruebe según los criterios de aceptación (constitución, flujo de trabajo)
- [ ] T045 Claude exporta la spec al repo público y confirma que el CI de main queda en verde (SC-004, SC-008). Lo hace otra sesión de Claude: esta sesión no exporta ni sube nada salvo pedido explícito

---

## Dependencias

```text
Setup → Foundational → US1 → US2 → US3 → US4 → US5
                                   └────→ US6 (puede ir en paralelo con US4 y US5)
US1..US6 → Cierre
```

Las historias de documento (US4 y US5) tocan el mismo archivo, `README.md`, así que no van en paralelo entre sí. US6 solo escribe sus números en el cierre.

## En paralelo

- US1 y US2: los tests de cada fase van en un solo archivo, así que se escriben de a uno.
- US3: T018, T020 (archivos distintos).
- US4 y US5: T028 y T032 antes de tocar el README.
- US6: T034, en cualquier momento después de Foundational.
- Cierre: T037 junto a T036.

## Estrategia

1. **MVP**: Phases 1 a 5 (T001 a T027). El backlog se reconstruye, se escribe al cerrar la cadena y se genera a pedido para las cadenas existentes.
2. US4 y US5 ponen lo que se ve: las siete cadenas versionadas, la vitrina y el párrafo de gobierno por diseño.
3. US6 corrige los números al final, con todos los tests escritos, para escribirlos una sola vez.
4. Sin corrida real: todo se comprueba con actas sintéticas, el modelo falso y las cadenas ya publicadas.
