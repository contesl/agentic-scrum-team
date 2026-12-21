---

description: "Lista de tareas de la spec 005: validación y endurecimiento de los agentes"
---

# Tasks: Validación y endurecimiento de los agentes

**Input**: Documentos de diseño de `specs/005-validacion-agentes/`

**Prerequisites**: plan.md, spec.md, research.md (R1–R13), data-model.md, contracts/
(comando-medir.md, metricas.md, agenda.md, contexto-turno.md), quickstart.md

**Tests**: SÍ se incluyen. La constitución 1.2.0 (principio VI a) exige que cada requisito
funcional tenga al menos un test y que cada cambio de código lleve su test con el proveedor falso.
Los tests de cada story se escriben primero y tienen que fallar antes de implementar. Esta spec no
agrega casos con modelo real (FR-033, clarify).

**Organization**: tareas agrupadas por user story. Las cinco son P1. Las fases van en el orden en
que se puede trabajar: medir (US1), clasificar con la medición en la mano (US2), corregir código
(US4), corregir instrucciones y agendas (US3) y comprobar con las corridas (US5). SC-003 pide la
clasificación completa **antes de empezar a corregir**, por eso US2 va antes de US4 y US3.

## Format: `[ID] [P?] [Story] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: user story a la que pertenece (US1…US5)

## Convenciones para todas las tareas

- Las de las specs 003 y 004 siguen valiendo: código en español sin acentos ni eñe; textos de los
  contratos tal cual; `encoding="utf-8"`; funciones que reciben `raiz: Path`; sin dependencias
  nuevas; funciones y `@dataclass`; sin jerarquías de clases.
- `validacion/` no usa red, ningún modelo ni el tablero, y no importa `ceremonia/` ni `agente/`
  salvo la escritura atómica (`ceremonia.acta._reemplazar`) y `ocultar` por parámetro (FR-034).
- Campos nuevos de dataclasses existentes siempre **con valor por defecto**; las actas y los tests
  de las specs 003 y 004 siguen valiendo, salvo lo que esta spec cambia a propósito (umbral de la
  segunda ronda, `max_turnos` del Refinement en `cadena.yaml`).
- Ningún test usa Gemini, Ollama, Claude ni red externa, ni lee `.env`, `datos/`, `logs/`, `actas/`
  ni `experimento/` del repo. Los datos de prueba son los de `tests/datos/` (principio IV).
- **Sala limpia**: nada de lo que leen los agentes (instrucciones, conocimiento, agendas) ni los
  datos de prueba puede tener términos del dominio de la Feature del experimento.
- Cada cambio de instrucciones, agenda o código lleva en su commit la debilidad que ataca y la
  métrica que la comprueba (FR-019), y una fila en `docs/cambios-validacion.md` (T047).
- Tests async con `pytest.mark.anyio`. `uv run pytest` y `uv run ruff check .` se corren como
  comandos sueltos. Durante la implementación se puede usar `uv run pytest -m "not lento"`; una
  tarea no está terminada si `uv run pytest` completo no está en verde, incluidas las specs 001 a
  004.

---

## Phase 1: Setup (infraestructura compartida)

**Purpose**: la línea base de código, el paquete nuevo y la marca de pytest.

- [X] T001 Verificar la línea base (research R3): si el tag `base-experimento-v1` existe (`git tag --list base-experimento-v1`), comprobar con `git diff --stat base-experimento-v1 HEAD -- roles/ ceremonias/ ceremonia/motor.py ceremonia/contexto.py agente/` que apunta a un commit sin cambios de la spec 005 en instrucciones, agendas ni motor (la salida tiene que estar vacía). Si no existe, **avisar al usuario y detenerse**: el tag lo crea el usuario, no esta tarea
- [X] T002 [P] Crear el paquete `validacion/` con `validacion/__init__.py` (solo un docstring: "Medición de corridas: lee actas, sin red ni modelo")
- [X] T003 [P] Escribir `tests/test_modelo_real.py` (FR-033, research R8): `pyproject.toml` registra la marca `modelo_real`; una función `saltear_modelo_real(items, activado)` de `tests/conftest.py` agrega `pytest.mark.skip(reason="usa un modelo real: correr con --modelo-real")` a los items con la marca cuando `activado` es falso y no toca nada cuando es verdadero ni a los items sin la marca (probarla con objetos simples con `iter_markers` y `add_marker`); y `--modelo-real` aparece en `pytest --help`
- [X] T004 Registrar en `pyproject.toml` (`[tool.pytest.ini_options]`, `markers`) la marca `modelo_real: usa un modelo real; no corre por defecto (--modelo-real)` sin pisar la marca `lento`, y en `tests/conftest.py` agregar `pytest_addoption` con `--modelo-real` (`store_true`) y la función `saltear_modelo_real` llamada desde un `pytest_collection_modifyitems` (el de la spec 004 ya existe: sumar la llamada sin romperlo). No usar `addopts = -m ...` porque pisaría `-m "not lento"`. Hace pasar T003

---

## Phase 2: Foundational (prerrequisitos que bloquean las stories)

**Purpose**: los datos de prueba y la lista de términos prohibidos, que usan US1, US2 y US3.

**⚠️ CRITICAL**: ninguna user story puede empezar hasta terminar esta fase.

- [X] T005 [P] Copiar a `tests/datos/actas/2026-12-06_11-32-30_cadena/` solo `cadena.json`, `fundamentos.md` y el `acta.json` de cada carpeta de eslabón de `actas/2026-12-06_11-32-30_cadena/` (la corrida de prueba, Feature neutral; **no** las de la corrida `2026-12-06_11-51-51_cadena`, que llevan texto del dominio, research R9); sin los `acta.md`, `resumen.md` ni `requerimientos.md`. Comprobar a mano que `tests/datos/` no está ignorado por git (`git check-ignore tests/datos/actas` no debe imprimir nada)
- [X] T006 [P] Crear `tests/datos/terminos_prohibidos.txt`: un término por línea, palabras completas en minúsculas, **solo términos inequívocos del dominio** sacados de `experimento/spec-001-entrada.md` (el nombre del producto, quién usa la herramienta y lo que gestiona, que no tengan otro uso en el proceso). Al principio del archivo, en líneas de comentario (`#`), la lista de palabras ambiguas **excluidas** y por qué se excluye cada una (por ejemplo, "turno" es un turno de la ceremonia; "cita" y "citar" se usan como verbo de proceso). Es la única copia de la lista y vive fuera de lo que leen los agentes
- [X] T007 [P] Escribir `tests/test_datos_de_prueba.py`: ningún archivo de `tests/datos/actas/` ni de `tests/actas_sinteticas.py` contiene un término de `tests/datos/terminos_prohibidos.txt` (palabra completa, sin importar mayúsculas) ni una API key con forma de `AIza…` (research R9)
- [X] T008 [P] Escribir `tests/actas_sinteticas.py` (helper de test, textos genéricos de una lista de tareas, sin dominio): funciones que arman en una carpeta temporal una cadena mínima válida, con `cadena.json` y los `acta.json` de sus eslabones, para los casos de `tests/test_metricas_*.py`, `tests/test_informe.py` y `tests/test_medir_comando.py`. Una de ellas, `corrida_1_sintetica(raiz)`, reproduce los valores de referencia de la corrida 1: 3 stories refinadas sin ninguna edición de contenido del PO; estimaciones de primera ronda 5-8-5-5, 3-5-3-3 y 8-8-5-8 sin segunda ronda; 3 turnos con "Respuesta cortada" y `contexto_recortado: ["fundamentos"]`; DoR con el mismo motivo repetido para el criterio 9; fundamentos con 2 preguntas abiertas y un cierre del SM que dice "ninguna". Otras: `cadena_cortada(raiz)`, `sin_refinement(raiz)`, `sin_estimaciones(raiz)` y `acta_de_la_spec_003(raiz)` (sin los campos de la spec 004)
- [X] T008a [P] Escribir `tests/test_nombres_codigo.py` (FR-030): con `ast`, los nombres de módulos, funciones, clases, parámetros y variables de `validacion/*.py` y de los módulos que toca esta spec (`equipo/__main__.py`, `ceremonia/contexto.py`, `ceremonia/motor.py`, `ceremonia/agenda.py`, `ceremonia/cadena.py`, `ceremonia/acta_cadena.py`, `agente/herramientas.py`, `agente/entorno.py`, `scripts/correr_experimento.py`) son ASCII, sin acentos ni eñe; los módulos que todavía no existen se saltean (el test sirve de guardia a medida que se crean). Los textos (strings y comentarios) no se revisan: van en español con acentos

**Checkpoint**: `uv run pytest tests/test_datos_de_prueba.py tests/test_modelo_real.py` en verde.

---

## Phase 3: User Story 1 - Medir una corrida (Priority: P1) 🎯 MVP

**Goal**: `uv run python -m equipo medir <id>` lee las actas de una cadena y escribe `metricas.json`
y `metricas.md` con M1 a M7, sin ningún modelo; con `--contra` compara corridas.

**Independent Test**: correr el comando sobre las actas de ejemplo y comprobar los valores
esperados de cada métrica, dos veces seguidas con el mismo resultado y sin ningún pedido a un modelo.

### Tests para User Story 1 ⚠️

- [X] T009 [P] [US1] Escribir `tests/test_validacion_lector.py` (contracts/comando-medir.md, data-model §2): `leer_cadena(raiz, id)` devuelve el estado de `cadena.json`, la lista de eslabones y el `acta.json` de la última corrida de cada eslabón; una cadena cortada o en curso se lee y marca los eslabones que faltan; una corrida listada sin `acta.json` legible se informa como faltante sin fallar; un acta de la spec 003 (sin `cadena`, `vuelta`, `contexto_recortado`, `compuerta`…) se lee con valores por defecto; un id con formato inválido, una carpeta inexistente y una carpeta sin `cadena.json` legible dan `ErrorMedicion` con los mensajes del contrato de `medir`
- [X] T010 [P] [US1] Escribir `tests/test_metricas_decisiones.py` (research R2, FR-003 a FR-005; datos de T005 y de T008): **M1** cuenta por story refinada los `editar_story` aceptados del PO cuyos `cambios[]` incluyen `titulo`, `descripcion` o `criterios_aceptacion`, el `valor` es la proporción de stories con al menos una, la meta es fija (`{"tipo": "fija", "valor": 1.0, "sentido": "mayor"}`), la corrida 1 sintética da 0 de 3 (`0.0`) y un `editar_story` que solo cambia `prioridad` no cuenta; **M2** cuenta los escenarios ("Dado") y los que traen alguna palabra de la lista fija (rechaza, inválido, error, no se guarda, límite, máximo, mínimo, vacío, fuera de, falla, duplicado; sin importar mayúsculas ni acentos), toma el último `despues` de `criterios_aceptacion` por story, y se marca `aproximacion: true`; **M3** da motivos distintos sobre motivos totales (texto normalizado: minúsculas, sin acentos, espacios colapsados) y cuenta los criterios con `cumplido = false`, y la corrida 1 sintética (mismo motivo repetido) da un valor menor que una con motivos distintos. Cada una informa `no_aplica` cuando no hubo Refinement terminado (`sin_refinement`) en lugar de cero
- [X] T011 [P] [US1] Escribir `tests/test_metricas_procesos.py` (FR-006 a FR-009): **M4** cuenta pares de `crear_registro` de la misma story, y entre ceremonias, con similitud de palabras (conjuntos de palabras en minúsculas sin acentos, Jaccard ≥ 0,6), distingue "dentro de la ceremonia" de "entre ceremonias" y se marca `aproximacion: true`; **M5** suma las apariciones de "Respuesta cortada" en los turnos y las ceremonias con `contexto_recortado` no vacío, meta fija 0 (`{"tipo": "fija", "valor": 0, "sentido": "menor"}`), la corrida 1 sintética da 3 respuestas cortadas y los fundamentos recortados; **M6** cuenta las stories con primera ronda no unánime (valores no nulos distintos) y cuántas tienen 2 rondas, la corrida 1 sintética da 3 no unánimes y 0 con segunda ronda, y `sin_estimaciones` da `no_aplica`; **M7** cuenta las viñetas bajo "Preguntas abiertas y riesgos" de `fundamentos.md` y detecta si el cierre del SM del eslabón de Fundamentos dice "ninguna", la corrida 1 sintética da 2 abiertas con cierre "ninguna", y una cadena sin `fundamentos.md` da `no_aplica`
- [X] T012 [P] [US1] Escribir `tests/test_informe.py` (contracts/metricas.md, FR-001, FR-002, FR-010, FR-011): `metricas.json` tiene `version`, `cadena`, `estado`, `eslabones_medidos`, `codigo`, `proveedor_modelo`, `stories` y las siete métricas en orden M1 a M7, cada una con nombre, definición, valor, aproximación, meta, referencia y detalle; `codigo` es `null` en las cadenas viejas; `metricas.md` sale del JSON, en español, con la tabla `Métrica | Valor | Meta | Referencia` y el aviso "aproximación" en M2 y M4; medir dos veces da archivos idénticos byte a byte; la escritura es atómica (sin `.tmp` sobrantes) y pasa por `ocultar` (una API key de prueba en un id o nombre no aparece en el archivo); la referencia solo aparece cuando se mide con una cadena base; la comparación con varios ids por lado calcula mínimo, máximo y promedio, la diferencia entre promedios y la conclusión `no se distingue` si los rangos se solapan y `mejoró` o `empeoró` según el sentido de la meta si no; las limitaciones de la comparación incluyen "una sola corrida de la versión base" cuando hay una; con distinta cantidad de stories muestra el valor absoluto y el normalizado por story
- [X] T013 [P] [US1] Escribir `tests/test_medir_comando.py` (contracts/comando-medir.md; sin agentes ni red, con `capsys` y `comando.main([...], raiz=...)` sobre una copia temporal de `tests/datos/actas/` en `actas/`): `medir <id>` escribe los dos archivos y devuelve 0; con `--contra` escribe `comparacion.json` y `comparacion.md` en la carpeta de la primera cadena nueva y las métricas de cada cadena nueva; los mensajes de error del contrato, cada uno con código 1 y sin escribir nada (`Indicá la cadena a medir: uv run python -m equipo medir <id_cadena>.`, `--contra necesita al menos un id de cadena base.`, `'<id>' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).`, `No existe actas/<id>/. Cadenas disponibles: <ids>.`, `actas/<id>/ no tiene un cadena.json legible.`, `El id '<id>' está repetido.`); una cadena cortada se mide, lo dice y devuelve 0; el comando no llama a `enviar` ni abre ningún socket (probarlo reemplazando `comando.enviar` por una función que falla); medir la corrida de prueba de `tests/datos/actas/` tarda menos de 10 segundos (SC-001, con margen amplio sobre el minuto de la spec)

### Implementation para User Story 1

- [X] T014 [US1] Implementar `validacion/lector.py`: `ErrorMedicion(Exception)` con los mensajes del contrato, `validar_id(id)` (formato `AAAA-MM-DD_HH-MM-SS_cadena`), `listar_cadenas(raiz)` y `leer_cadena(raiz, id) -> CadenaLeida` (dataclass con `id`, `carpeta`, `estado`, `datos` de `cadena.json`, `eslabones` con sus `acta` leídas o `None`, y `faltan`), usando `ceremonia.acta.leer_acta` para leer sin bloquear el archivo en Windows. Hace pasar T009
- [X] T015 [US1] Implementar en `validacion/metricas.py` la dataclass `Metrica` (campos de data-model §1: `id`, `nombre`, `definicion`, `valor`, `detalle`, `aproximacion`, `meta`, `referencia`, `no_aplica`) y las funciones `m1`, `m2` y `m3` según research R2, con las constantes `PALABRAS_DE_ERROR_O_LIMITE` y la función `normalizar(texto)` (minúsculas, sin acentos, espacios colapsados). Hace pasar T010
- [X] T016 [US1] Implementar en `validacion/metricas.py` `m4`, `m5`, `m6`, `m7` según research R2 (`similitud(a, b)` con conjuntos de palabras; umbral `0.6`; `preguntas_abiertas(texto)` lee las viñetas de la sección "Preguntas abiertas y riesgos") y `medir(cadena, referencia=None) -> list[Metrica]` que devuelve las siete en orden y pone `referencia` si se pasa una cadena base. Hace pasar T011
- [X] T017 [US1] Implementar `validacion/informe.py`: `armar_informe(cadena, metricas) -> dict` (`metricas.json`, data-model §2), `armar_markdown(informe) -> str`, `comparar(nuevas, base) -> dict` (data-model §3: mínimo, máximo, promedio, diferencia, conclusión por solapamiento de rangos, normalizado por story, limitaciones) con su `armar_markdown_comparacion`, y `escribir(carpeta, nombre, datos, markdown, ocultar)` atómico con `ceremonia.acta._reemplazar`. Hace pasar T012
- [X] T018 [US1] Agregar en `equipo/__main__.py` el subcomando `medir` (`ids` con `nargs="+"` y `--contra` con `nargs="+"`), sus validaciones con los mensajes del contrato, la salida por terminal (tabla de métricas con valor, meta y referencia; con `--contra`, la tabla por métrica con base, nueva, diferencia y conclusión) y los códigos 0 y 1; sin hablar con ningún agente. Hace pasar T013

**Checkpoint**: `uv run python -m equipo medir 2026-12-06_11-32-30_cadena` escribe las métricas de
la corrida de prueba, y repetirlo da lo mismo.

---

## Phase 4: User Story 2 - Clasificar las debilidades y fijar una meta por cada una (Priority: P1)

**Goal**: `docs/debilidades-agentes.md` tiene, por cada una de D1 a D19, dónde se corrige, qué se
cambia, métrica, tipo de meta, meta y valor antes; y `docs/cambios-validacion.md` está listo para
registrar cada cambio.

**Independent Test**: un test lee `docs/debilidades-agentes.md` y comprueba que las 19 tienen los
campos completos y una métrica M1 a M7 o "revisión".

### Tests para User Story 2 ⚠️

- [X] T019 [US2] Escribir `tests/test_debilidades_doc.py` (FR-013, FR-014, FR-016, SC-003): lee la tabla de `docs/debilidades-agentes.md`; existen las filas D1 a D19; cada una tiene **dónde se corrige** (uno de `instrucciones`, `agenda`, `motor/contexto`, `límite del modelo`, `no es un defecto`), **qué se cambia** no vacío, **métrica** (`M1` a `M7`, una lista de ellas, o `revisión`), **tipo de meta** (`fija`, `relativa` o `revisión`), **meta** y **valor antes** no vacíos, y **estado** (`abierta`, `corregida`, `mejorada`, `sin cambio, límite del modelo`, `empeoró` o `no es un defecto`; `sin cambio, límite del modelo` es un estado final válido, FR-016); D14 figura como `no es un defecto` (research R7); las métricas con meta fija son solo M1 y M5. No revisa términos prohibidos: este documento no lo leen los agentes. Tiene que fallar con el archivo actual

### Implementation para User Story 2

- [X] T020 [US2] Medir las cadenas de referencia con el comando de T018: `uv run python -m equipo medir 2026-12-06_11-51-51_cadena` (corrida 1) y `uv run python -m equipo medir 2026-12-06_11-32-30_cadena` (corrida de prueba), sobre `actas/` local (ignorado por git). Anotar para el paso siguiente los siete valores de la corrida 1 (el "valor antes" de cada debilidad) y comprobar que coinciden con las referencias conocidas (M1 = 0 de 3; M5 con 3 respuestas cortadas y `fundamentos` recortado; M6 = 3 no unánimes y 0 con segunda ronda). Si no coinciden, corregir el cálculo (T015/T016) antes de seguir
- [X] T021 [US2] Reescribir `docs/debilidades-agentes.md`: pasar la tabla a las columnas `#`, `Qué se vio` (el texto actual, sin cambios), `Dónde se corrige`, `Qué se cambia`, `Métrica`, `Tipo de meta`, `Meta`, `Valor antes` y `Estado`, con la clasificación de D1 a D19 de la entrada (`docs/entradas-specs/005-validacion.md`, Historia 2) y los valores de T020; M1 y M5 con meta fija (M1: al menos una edición de contenido por cada story refinada; M5: cero), las demás relativas respecto de la corrida 1; D14 queda `no es un defecto` con el motivo de research R7; D12 usa M6 y la regla de "cualquier diferencia" (FR-023). Conservar las notas del final. Hace pasar T019
- [X] T022 [P] [US2] Crear `docs/cambios-validacion.md` con una introducción de dos líneas (qué es y que cada cambio de instrucciones, agenda o código lleva su fila) y la tabla vacía `Archivo | Debilidad | Métrica | Commit` (data-model §7, FR-019)

**Checkpoint**: la clasificación está completa y fechada **antes de corregir nada** (SC-003).

---

## Phase 5: User Story 4 - Corregir el motor y el manejo del contexto (Priority: P1)

**Goal**: el modelo recibe lo necesario y no más (recorte sin mandar a un archivo, bloque
`cerradas`, `ver_story` con historial acotado), abre la segunda ronda ante cualquier diferencia, y
el tope de stories nuevas queda probado como por corrida.

**Independent Test**: con el proveedor falso, correr un Refinement con varias stories y comprobar
que el turno trae solo los datos del paso y el resumen de lo cerrado, que no hay documentos
recortados sin aviso, que una diferencia de una posición abre la segunda ronda, y que la suite
sigue en verde.

### Tests para User Story 4 ⚠️

- [X] T023 [P] [US4] Agregar en `tests/test_agente_entorno.py` (data-model §8): `MAX_CARACTERES_CONTEXTO` por defecto 24000 (antes 8000); `MAX_ENTRADAS_HISTORIAL` por defecto 6, entero 1 o más, y con `0` o `mucho` el error nombra la variable (`MAX_ENTRADAS_HISTORIAL en .env no es válida ('0'): tiene que ser un número entero, 1 o más.`); el test que compara `.env.example` con las variables conocidas sigue pasando
- [X] T024 [P] [US4] Agregar en `tests/test_herramientas.py` (contracts/contexto-turno.md, research R4): con `max_entradas_historial=6` y una story de prueba con 20 entradas de historial, el resultado de `ver_story` que recibe el modelo trae solo las últimas 6, un campo `historial_nota` con `historial: últimas 6 de 20 entradas; el resto con ver_historial(story="US-1")`, y conserva `dor`, `registros` y los criterios sin cambios; con 6 o menos entradas el resultado no cambia y no hay nota; sin límite (`None`) no cambia nada; `ver_historial` y las demás herramientas no se tocan; el tablero (MCP) sigue devolviendo el historial completo
- [X] T025 [P] [US4] Agregar en `tests/test_contexto.py` (contracts/contexto-turno.md y agenda.md): con el total sobre `limite`, se recorta primero `features`, después `requerimientos` y al final `fundamentos` (antes era al revés); las marcas son `(recortado por el límite de contexto; leelo con ver_feature)` para features y `(recortado por el límite de contexto)` para los otros dos, sin ruta de archivo; el bloque `cerradas` arma `## Stories ya cerradas en esta ceremonia` con una línea por story (`- US-1 — <título>: Ready, 5 story points` y, si faltan, `; faltan los criterios del DoR 5 y 8`), va en todos los turnos y, sin stories cerradas, no aparece. Ajustar los tests de recorte existentes de la spec 004 al nuevo orden y a las nuevas marcas
- [X] T026 [P] [US4] Agregar en `tests/test_agenda.py` (contracts/agenda.md): `segunda_ronda_desde` entero 1 o más, por defecto 3; con `0`, `"uno"` o `true` da `<ruta>: 'segunda_ronda_desde' tiene que ser un número entero, 1 o más.`; en una agenda sin ningún paso `ronda_independiente` con `estimacion: true` da `<ruta>: 'segunda_ronda_desde' necesita un paso de estimación.`; `cerradas` es un contexto válido y sin un paso `por_story` da `<ruta>: el contexto 'cerradas' necesita un paso por_story.`; `refinement.yaml` real carga con `segunda_ronda_desde == 1` y `cerradas` en su contexto; las demás agendas reales siguen cargando con el valor por defecto
- [X] T027 [P] [US4] Escribir `tests/test_segunda_ronda.py` (FR-023, research R6; motor con participantes y tablero simulados, como `tests/test_motor.py`): con `segunda_ronda_desde = 1`, la primera ronda 5-8-5-5 (una posición de distancia) abre la discusión, donde el más bajo y el más alto explican, y una segunda ronda antes de registrar; con la agenda por defecto (3) esa misma ronda no la abre; una primera ronda unánime nunca la abre; solo hay una ronda extra aunque la segunda tampoco sea unánime; el valor final sigue siendo el más votado (ante empate, el mayor) y solo se toma el máximo y se anota la diferencia si la distancia después de la segunda ronda supera 2 posiciones; con los turnos de la story (`max_turnos` del por_story) justos, la segunda ronda corta como cualquier límite (`limite_story`) sin romper el acta; el texto de la discusión nombra a quien estimó más bajo y más alto
- [X] T027a [P] [US4] Agregar en `tests/test_motor_cadena.py` (H2): en una agenda de prueba con un paso `documento` entre el último paso y el Cierre, ese paso se reserva como el Cierre: con `max_turnos` justo, el timebox corta los pasos anteriores (`limite_ceremonia`, `no_ejecutado`) pero el paso `documento` final y el Cierre se ejecutan igual; `disponibles()` descuenta los turnos reservados; un paso `documento` que no está al final (por ejemplo, el de `fundamentos.yaml`, seguido de otros pasos) no se reserva
- [X] T027b [P] [US4] Agregar en `tests/test_motor_cadena.py` (H3): el turno de un paso `documento` trae siempre el bloque `fundamentos` (leído en ese momento) si la agenda lo declara en `contexto`, aunque no sea el primer turno del agente en la corrida; en los demás pasos los bloques estáticos siguen yendo solo en el primer turno
- [X] T028 [P] [US4] Escribir `tests/test_tope_stories_por_corrida.py` (FR-024, research R7; usa `servidor`, `proyecto`, `usar_tablero` y `cargar_agente` del proyecto de prueba, sin agentes): con dos ids de ceremonia distintos (`2026-12-06_10-00-00_story-writing` y `2026-12-06_10-30-00_story-writing`), se crean 2 stories con el id A como `X-Ceremonia`; el `ver_historial` del tablero que arma `ceremonia.facilitador._tablero(config, id_b)` no cuenta las del A y el del id A sí; con `Parametros(max_stories_nuevas=2)` el motor le informa al PO `max_stories_nuevas = 0` en la corrida A y `2` en la B. Tiene que pasar sin cambiar el motor: es la prueba de que D14 no es un defecto

### Implementation para User Story 4

- [X] T029 [US4] **Causa demostrada (research R4)**: un `ver_story` pesa de 15 500 a 22 000 caracteres (77 % historial) y desborda el contexto de 32 768 tokens; el recorte actual remite a `actas/<id>/fundamentos.md`, que los agentes no pueden abrir (no tienen herramienta de lectura de archivos). En `agente/entorno.py` cambiar el valor por defecto de `MAX_CARACTERES_CONTEXTO` a 24000 y agregar `max_entradas_historial: int` a `Entorno` y `MAX_ENTRADAS_HISTORIAL` a `VARIABLES` (`(6, _entero(1))`); en `.env.example` actualizar el comentario de `MAX_CARACTERES_CONTEXTO` ("Por defecto: 24000") y agregar `MAX_ENTRADAS_HISTORIAL` vacía con el comentario "Entradas de historial que ve el modelo en el resultado de ver_story (1 o más). El resto se pide con ver_historial. Por defecto: 6". Hace pasar T023
- [X] T030 [US4] **Causa demostrada (research R4)**: un `ver_story` pesa de 15 500 a 22 000 caracteres (77 % historial) y desborda el contexto de 32 768 tokens; el recorte actual remite a `actas/<id>/fundamentos.md`, que los agentes no pueden abrir (no tienen herramienta de lectura de archivos). En `agente/herramientas.py` hacer que `herramientas_tablero(config, disponibles, limite_historial: int | None = None)` acote, solo para `ver_story`, el campo `historial` del JSON que devuelve la herramienta (últimas N entradas y `historial_nota` con el texto del contrato), sin tocar el resto del resultado ni las demás herramientas ni el error; y en `agente/__main__.py` (`armar_app`) pasar `entorno.max_entradas_historial`. Valor por defecto `None` (sin límite) para no cambiar los tests de las specs 002 y 003. Hace pasar T024
- [X] T030a [US4] Actualizar `specs/005-validacion-agentes/contracts/agenda.md` (M5) antes de tocar el código: el error `<ruta>: el contexto 'cerradas' necesita un paso por_story.`, el paso `Actualizar fundamentos` (tipo `documento`, TA, `archivo: fundamentos.md`) al final de `refinement.yaml` y `story-writing.yaml`, la reserva de los pasos `documento` finales frente al timebox (H2) y el bloque `fundamentos` en el turno de un paso `documento` (H3); y `contracts/contexto-turno.md` con esta última regla
- [X] T031 [US4] **Causa demostrada (research R4)**: un `ver_story` pesa de 15 500 a 22 000 caracteres (77 % historial) y desborda el contexto de 32 768 tokens; el recorte actual remite a `actas/<id>/fundamentos.md`, que los agentes no pueden abrir (no tienen herramienta de lectura de archivos). En `ceremonia/contexto.py` cambiar el orden de `RECORTABLES` a `("features", "requerimientos", "fundamentos")`, las marcas por las del contrato (sin ruta de archivo; `ruta_cadena` deja de usarse en el aviso), y agregar el bloque `cerradas` (`DatosContexto.cerradas: list[dict]` con `story`, `titulo`, `estado`, `story_points`, `criterios_faltantes`; título `Stories ya cerradas en esta ceremonia`; sin datos no aparece; va en todos los turnos, no en `ESTATICOS`). En `ceremonia/agenda.py` sumar `cerradas` a `CONTEXTOS` y validar `el contexto 'cerradas' necesita un paso por_story.`. Hace pasar T025 y la parte de T026
- [X] T032 [US4] **Causa demostrada (research R6)**: el motor solo abre la segunda ronda con más de 2 posiciones de distancia (`diverge`), y las estimaciones de la corrida 1 (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1: nunca la abrió. En `ceremonia/agenda.py` agregar `segunda_ronda_desde: int = 3` a `Agenda`, su lectura y validación (mensajes de T026; solo con un paso `ronda_independiente` con `estimacion: true`) y `para_vuelta` lo conserva; en `ceremonia/motor.py` guardar el valor en `limites` de la corrida (`limites_efectivos`) para que quede en el acta. Hace pasar T026
- [X] T033 [US4] **Causa demostrada (research R6)**: el motor solo abre la segunda ronda con más de 2 posiciones de distancia (`diverge`), y las estimaciones de la corrida 1 (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1: nunca la abrió. **Causa demostrada (research R4)**: un `ver_story` pesa de 15 500 a 22 000 caracteres (77 % historial) y desborda el contexto de 32 768 tokens; el recorte actual remite a `actas/<id>/fundamentos.md`, que los agentes no pueden abrir (no tienen herramienta de lectura de archivos). **Causa (D8, research R5)**: lo decidido en una ceremonia no vuelve al documento de fundamentos; el paso nuevo `Actualizar fundamentos` lo actualiza al final de cada Story Writing y de cada Refinement, y no tiene que poder cortarlo el timebox. En `ceremonia/motor.py` separar la regla de apertura de la de cierre: nueva `abre_segunda_ronda(valores, desde)` (distancia en posiciones de `STORY_POINTS` ≥ `desde`, con al menos dos valores no nulos) que usa `estimar` para decidir si hay discusión y segunda ronda, y dejar `diverge` (más de 2 posiciones) para decidir si el valor final es el máximo con la diferencia anotada, sin cambios; `texto_divergencia` nombra a quien estimó más bajo y más alto (por su nombre) y les pide que expliquen; alimentar `DatosContexto.cerradas` desde `corrida.resultados` en `cargar_datos` (id, título, estado final, story points y criterios faltantes de cada story ya cerrada); reservar como el Cierre los pasos `documento` que van entre el último paso y el Cierre (`disponibles()` los descuenta y el timebox no los corta, H2); y en `contexto()` incluir siempre el bloque `fundamentos` en el turno de un paso `documento` si la agenda lo declara, aunque no sea el primer turno del agente (H3). Hace pasar T027, T027a y T027b
- [X] T034 [US4] **Causa demostrada (research R6)**: el motor solo abre la segunda ronda con más de 2 posiciones de distancia (`diverge`), y las estimaciones de la corrida 1 (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1: nunca la abrió. En `ceremonias/refinement.yaml` agregar `segunda_ronda_desde: 1` y `cerradas` a `contexto` (`[features, requerimientos, fundamentos, cerradas]`), sin tocar los pasos todavía (el paso `Actualizar fundamentos` lo agrega T044); en `ceremonias/cadena.yaml` subir `max_turnos` de los dos eslabones de Refinement de 140 a 160. **Presupuesto de turnos (H2)**, contando el paso `Actualizar fundamentos` reservado: Refinement con 4 stories = 4 × 31 (con segunda ronda) + 14 + 1 (actualizar fundamentos) = 139 ≤ 160; Story Writing = 1 + 6 + 1 (actualizar fundamentos) + 1 (cierre) = 9 ≤ 20, sin cambiar su `max_turnos`. Anotar estas cuentas en el comentario de `cadena.yaml` y actualizar solo `tests/test_cadena_config.py` (los 140 → 160) y la nota de `docs/diseno.md` si lo cita
- [X] T035 [US4] **Causa demostrada (research R6)**: el motor solo abre la segunda ronda con más de 2 posiciones de distancia (`diverge`), y las estimaciones de la corrida 1 (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1: nunca la abrió. Ajustar los tests de las specs 003 y 004 que fijaban el umbral de la segunda ronda (`tests/test_motor.py`, `tests/test_ceremonia_punta_a_punta.py`, `tests/guiones/refinement.yaml` si hace falta) y el texto de los turnos que ahora trae el bloque `cerradas` en el Refinement (`tests/test_agendas_cadena.py`, `tests/test_motor_cadena.py`), sin cambiar lo que prueban; después correr `uv run pytest -m "not lento"` y dejarlo en verde. Hace pasar T028 sin tocar el motor (si T028 falla, reabrir D14 y avisar)

**Checkpoint**: `uv run pytest` en verde; el recorte nunca manda a un archivo; el `ver_story` que
ve el modelo pesa unos 9 500 caracteres en lugar de unos 22 000.

---

## Phase 6: User Story 3 - Corregir instrucciones y agendas (Priority: P1)

**Goal**: cada rol sabe cómo trabajar mejor (leer la Feature y la story, registrar lo decidido,
verificar antes de registrar, proponer casos límite, registrar lo que no se sabe), con reglas de
proceso y sin ninguna pista del dominio.

**Independent Test**: el test de sala limpia pasa con el contenido corregido y falla al agregar un
término prohibido; cada cambio nombra la debilidad que ataca.

### Tests para User Story 3 ⚠️

- [X] T036 [US3] Escribir `tests/test_sala_limpia.py` (FR-017, FR-018, FR-020, SC-004, research R5): lee los términos de `tests/datos/terminos_prohibidos.txt` (ignorando las líneas de comentario) y busca palabras completas, sin importar mayúsculas, en `roles/*/instrucciones.md`, `roles/*/conocimiento/*.md`, `roles/*/agente.yaml` y `ceremonias/*.yaml`; pasa con el contenido actual; con una copia temporal del repo (`tmp_path`) a la que se le agrega un término a cualquiera de esos archivos, falla y el mensaje nombra el archivo y el término; **un caso con una palabra de proceso excluida** (por ejemplo "turno" o "citar") agregada a una instrucción no dispara el test; no revisa `tests/`, `docs/` ni `specs/`. Quitar de `tests/test_conocimiento.py` las listas sueltas de términos (`PALABRAS_DEL_DOMINIO`) y que use la misma lista del archivo
- [X] T037 [P] [US3] Escribir `tests/test_cambios_validacion.py` (FR-019, FR-020): cada fila de `docs/cambios-validacion.md` nombra una debilidad `D1`…`D19` que existe en `docs/debilidades-agentes.md`, una métrica `M1`…`M7` o `revisión`, y un archivo que existe en el repo; cada debilidad con estado distinto de `abierta` y de `no es un defecto` tiene al menos una fila; **cada rol con instrucciones corregidas** (un `roles/<rol>/instrucciones.md` o `roles/<rol>/conocimiento/*.md` nombrado en alguna fila, o un rol cuyas debilidades clasificadas en `instrucciones` ya no están `abiertas`) tiene al menos una fila con un archivo de ese rol, y el texto de esos archivos no tiene términos de `tests/datos/terminos_prohibidos.txt`. Pasa con la tabla vacía de T022 y queda como guardia para los cambios siguientes
- [X] T038 [P] [US3] Agregar en `tests/test_cadena.py` (D8, research R5): un eslabón (de cualquier ceremonia) cuya corrida produjo un documento `fundamentos.md` reemplaza la copia `actas/<id_cadena>/fundamentos.md` (hoy solo lo hace el eslabón de Fundamentos); si la corrida no produjo documento, la copia anterior queda; el contexto `fundamentos` de los eslabones siguientes lee la copia actualizada
- [X] T038a [P] [US3] Agregar en `tests/test_agendas_cadena.py` (H1): `refinement.yaml` real tiene un paso `Actualizar fundamentos` de tipo `documento`, responsable `ta`, `archivo: fundamentos.md`, **fuera del `por_story`** y justo antes del Cierre; `story-writing.yaml` real tiene el mismo paso justo antes del Cierre. Y en `tests/test_cadena_punta_a_punta.py`: la copia `actas/<id_cadena>/fundamentos.md` final es la del último eslabón que produjo el documento (Refinement #2) y no la de Fundamentos; ajustar `tests/guiones/cadena.yaml` con un turno más del TA (el documento) en cada Story Writing y en cada Refinement

### Implementation para User Story 3

- [X] T039 [US3] En `ceremonia/cadena.py` (`_cerrar_eslabon`) generalizar la copia del documento: copiar a `actas/<id_cadena>/fundamentos.md` cuando `corrida.documento == "fundamentos.md"`, sea cual sea la ceremonia, en lugar de solo para `fundamentos`. Hace pasar T038
- [X] T040 [P] [US3] Corregir `roles/po/instrucciones.md` y `roles/po/conocimiento/` con reglas de oficio sin casos: leer la Feature y la story del tablero antes de escribir (D1); lo que se decide y te corresponde se registra en el tablero en el mismo turno, con `editar_story` (D2, D15); al editar los criterios, partir de los existentes y agregar, sin reemplazar (D11); "si la Feature o los requerimientos involucran datos personales, los fundamentos dicen cómo se protegen y la story se marca sensible" (D17, redactado condicional). Si el conocimiento del rol pasa `MAX_CARACTERES_CONOCIMIENTO`, achicar los textos (también los existentes) antes que subir el límite. Debilidades: D1, D2, D11, D15, D17; métricas: M1, revisión
- [X] T041 [P] [US3] Corregir `roles/qe/instrucciones.md` y `roles/qe/conocimiento/`: antes de consultar sobre una story, mirarla en el tablero y nombrarla (D3); por cada criterio de aceptación proponer al menos un caso límite o de error, o decir por qué no hace falta (D4, D9, D16); un registro por hecho, con la story y el motivo, y la dependencia como dependencia (D19). Debilidades: D3, D4, D9, D16, D19; métricas: M2, M4, revisión
- [X] T042 [P] [US3] Corregir `roles/ta/instrucciones.md` y `roles/ta/conocimiento/`: lo que no está dado se registra como pregunta o riesgo, no se supone (D6); toda pregunta abierta de los fundamentos termina en una decisión o en un dueño, y en el paso `Actualizar fundamentos` cada pregunta resuelta pasa a Decisiones sin perder lo que ya estaba (D7, D8); "si la Feature o los requerimientos involucran datos personales, los fundamentos dicen cómo se protegen y la story se marca sensible" (D17, redactado condicional); un registro por hecho, con la story y el motivo, y la dependencia como dependencia (D19). Debilidades: D6, D7, D8, D17, D19; métricas: M4, M7, revisión
- [X] T043 [P] [US3] Corregir `roles/dev/instrucciones.md` y `roles/dev/conocimiento/` y `roles/sm/instrucciones.md` y `roles/sm/conocimiento/`: verificar en el tablero antes de registrar un criterio del DoR, "no cumplido" es un resultado válido y los criterios de equipo (por ejemplo el 9) se hablan antes de registrarse (D5, D10); el SM no cierra con "ninguna pregunta abierta" si el documento de fundamentos tiene preguntas (D7). Debilidades: D5, D7, D10; métricas: M3, M7
- [X] T044 [US3] Corregir los `se_espera` de `ceremonias/refinement.yaml` (Aclaración: la salida es la story actualizada en el tablero y el QE y el TA proponen al menos un caso límite o de error por criterio, o dicen por qué no hace falta, D2, D4, D9, D15, D16; Definition of Ready: verificar en el tablero antes de registrar, "no cumplido" es válido y los criterios de equipo se hablan primero, D5, D10; Dependencias, riesgos y action items: un registro por hecho con la story y el motivo, D19) y **agregar, fuera del `por_story` y antes del Cierre, el paso `Actualizar fundamentos`** (tipo `documento`, responsable `ta`, `archivo: fundamentos.md`, `se_espera`: "reescribí el documento de fundamentos con lo que se decidió en esta ceremonia: cada pregunta resuelta pasa a Decisiones; conservá lo que ya estaba", D8), sin tocar los campos de T034. Hace pasar la parte de Refinement de T038a
- [X] T045 [P] [US3] Corregir los `se_espera` de `ceremonias/fundamentos.yaml` (cada pregunta abierta termina en una decisión o en un dueño; el cierre del SM no puede decir "ninguna" si hay abiertas; "si la Feature o los requerimientos involucran datos personales, los fundamentos dicen cómo se protegen y la story se marca sensible"; D7, D17) y de `ceremonias/planning.yaml` (los riesgos y dependencias se registran uno por hecho, con la story y el motivo, sin repetir lo ya registrado en el Refinement; D19)
- [X] T046 [P] [US3] Corregir `ceremonias/story-writing.yaml` (leer la Feature y los fundamentos antes de escribir, D1; "si la Feature o los requerimientos involucran datos personales, los fundamentos dicen cómo se protegen y la story se marca sensible", D17) y agregarle, antes del Cierre, el paso `Actualizar fundamentos` de tipo `documento` a cargo del TA con `archivo: fundamentos.md` y el mismo `se_espera` que en `refinement.yaml` (D8; con T039 hace pasar T038 y la parte de Story Writing de T038a); y `ceremonias/prioritization.yaml` (la prioridad parte de la Feature, el motivo de cada Dropped va en la línea del PO). Ajustar `tests/test_agendas_cadena.py` (pasos de las agendas reales) para que siga describiéndolas
- [X] T047 [US3] Registrar en `docs/cambios-validacion.md` una fila por cada archivo cambiado en T040 a T046 y T029 a T034 (archivo, debilidad, métrica, commit) y marcar en `docs/debilidades-agentes.md` el estado `abierta` con "corrección aplicada, falta la corrida 2" donde corresponda (los estados finales los completa T056). Hace pasar T037
- [X] T048 [US3] Correr `uv run pytest tests/test_sala_limpia.py tests/test_conocimiento.py tests/test_cambios_validacion.py` y `uv run pytest -m "not lento"`; si un rol pasa el límite de conocimiento o aparece un término prohibido, achicar o reescribir el texto (nunca sacar el término de la lista ni subir el límite). Hace pasar T036

**Checkpoint**: la sala limpia pasa y falla si se agrega un término; cada cambio nombra su debilidad.

---

## Phase 7: User Story 5 - Segunda corrida y comparación antes/después (Priority: P1)

**Goal**: volver a correr la cadena con la misma entrada y el mismo modelo, medirla y comparar contra
la corrida 1, con las repeticiones si la cuota lo permite.

**Independent Test**: con las actas de la corrida 1 y las de la nueva, `equipo medir <nuevas>
--contra <bases>` arma la tabla antes/después y cada debilidad queda en un estado.

### Tests para User Story 5 ⚠️

- [X] T049 [P] [US5] Agregar en `tests/test_cadena.py` (research R3, data-model §4): `leer_codigo(raiz, ejecutar)` devuelve `{commit, cambios_sin_commitear}` con un `git` simulado (`rev-parse HEAD` y `status --porcelain`), `None` si no hay git o falla, y no levanta excepciones; `crear_estado` guarda `codigo` en `CorridaCadena` y `a_dict`/`desde_dict` lo conservan (un `cadena.json` de la spec 004 sin `codigo` se lee con `None`); continuar una cadena no cambia el `codigo` guardado; `armar_resumen` lo muestra como `- **Código**: <commit abreviado> (con cambios sin commitear)` solo si existe
- [X] T050 [P] [US5] Escribir `tests/test_correr_experimento.py` (research R11; el script no se ejecuta con Gemini): `scripts/correr_experimento.py --help` funciona; la función de armado de comandos devuelve `cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md` **sin** `--stories`, `cadena continuar` con `--continuar` y `medir <id> --contra <base>` con `--contra`; los archivos de entrada apuntan a `experimento/spec-001-entrada.md` y `experimento/requerimientos-tecnicos.md` y existen; `--continuar` no reinicia el tablero

### Implementation para User Story 5

- [X] T051 [US5] Implementar el bloque `codigo`: `CorridaCadena.codigo: dict | None = None` en `ceremonia/acta_cadena.py` (y `desde_dict`/`a_dict`), `leer_codigo(raiz, ejecutar=subprocess.run)` en `ceremonia/cadena.py`, `crear_estado(..., codigo=None)`, y el llamado desde `iniciar_cadena` en `ceremonia/facilitador.py`; agregar la línea de código al `resumen.md` (`armar_resumen`) y, en `validacion/informe.py`, a `metricas.md` y a la comparación (el commit de cada corrida, o "desconocido"). Hace pasar T049
- [X] T052 [US5] Escribir `scripts/correr_experimento.py` (research R11; no es un test; reutiliza `scripts/recorrido_equipo.py` y `scripts/recorrido_cadena.py`): `--continuar` y `--contra <id_base> [<id_base> …]`; copia del tablero, reinicio, carga de `experimento/spec-001-entrada.md`, equipo, `cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md` **sin `--stories`**, y al final `medir <id>` (con `--contra` si se pasó), mostrando la ruta de `metricas.md` y de `comparacion.md`; si la cadena queda cortada por cuota, dice cómo seguir; detiene todo al terminar, también si falla. Hace pasar T050
- [X] T051a [US3] Corregir D7 (causa demostrada): en la ceremonia Fundamentos el turno del Cierre del SM no recibe el documento que el TA escribió en el paso anterior (`texto_cierre()` en `ceremonia/motor.py` llama a `contexto()` sin `siempre`, `fundamentos.yaml` declara `contexto: [features, requerimientos]` y el cierre no incluye turnos anteriores), por eso cierra con "ninguna pregunta abierta" sin verlo. Test primero en `tests/test_motor_cadena.py`; el cierre de una agenda con paso `documento` trae `fundamentos` con el texto más reciente (el escrito en la ceremonia o, si no, la copia de la cadena). Cambio en `ceremonia/motor.py` y `ceremonia/contexto.py`
- [X] T053 [US5] **Parada**: avisar al usuario que está lista la corrida de comprobación y esperar sus corridas. Claude no ejecuta ninguna corrida con modelo real (Suposiciones de la spec). Pasos del usuario, con el `.env` de Gemini (`gemini-3.5-flash-lite`) y sin superar el plan gratuito: (1) versión base: es la corrida 1 ya existente, `actas/2026-12-06_11-51-51_cadena` (misma versión de código que `base-experimento-v1`); no hace falta correrla. Repetirla es opcional: copiar `scripts/correr_experimento.py` fuera del repo antes de `git checkout base-experimento-v1`, volver a copiarlo en `scripts/` después, correrlo y volver con `git checkout 005-validacion-agentes`; (2) versión corregida: `uv run python scripts/correr_experimento.py --contra <ids_de_la_base>`, dos veces si la cuota lo permite, con `--continuar` si una se corta. Cada cadena de 3 stories usa entre 250 y 450 pedidos de los 500 por día: repartir en dos o tres días. Si solo alcanza una corrida por versión, anotarlo como limitación (FR-027)
- [X] T054 [US5] Con los ids de las corridas que haga el usuario, correr `uv run python -m equipo medir <nuevas> --contra <bases>` y guardar `comparacion.md`; comprobar SC-005 (M5 = 0: sin respuestas cortadas ni documentos recortados sin aviso) y SC-006 (M1 = 1.0 y M2 mayor que en la corrida 1)
- [X] T055 [US5] Escribir `docs/informe-validacion.md`: tabla de métricas de la corrida 1 contra las nuevas con mínimo, máximo y promedio, el commit de cada corrida, las limitaciones (repeticiones que no alcanzaron, cuota) y la lectura cualitativa que haga el usuario con Claude contra la spec y la constitución del oráculo (fuera de este repositorio: aquí solo se la referencia, sin copiar su contenido)
- [X] T056 [US5] Completar `docs/debilidades-agentes.md`: para cada debilidad, el valor después y el estado final (`corregida` si la métrica llegó a la meta, `mejorada`, `sin cambio, límite del modelo` o `empeoró`); lo que no mejoró no se vuelve a tocar en esta spec (FR-016); las que empeoraron se revisan con un commit chico que se pueda revertir sin tocar los demás. Actualizar las filas de `docs/cambios-validacion.md` con el resultado

**Checkpoint**: cada una de D1 a D19 tiene estado final y el informe muestra cuánto varía cada
métrica entre repeticiones (SC-007).

---

## Phase 8: Polish y cierre

- [X] T057 [P] Actualizar `docs/diseno.md` con la validación (qué mide `equipo medir`, las metas fijas y relativas, la regla de "se endurece el cómo, no el qué", la segunda ronda ante cualquier diferencia y el límite del historial de `ver_story`), sin dominio de la Feature
- [X] T058 [P] Si cambió algo de los contratos durante la implementación, sincronizar `contracts/` y `data-model.md` con lo construido (la actualización de `contracts/agenda.md` y `contexto-turno.md` ya la hizo T030a)
- [X] T059 Correr `uv run ruff check .`, `uv run ruff format --check .` y `uv run pytest` completos; corregir hasta verde (incluidas las specs 001 a 004). Revisar con `quickstart.md` §3 y §4 que lo que se puede comprobar sin modelo funciona (`equipo medir` dos veces da lo mismo; el test de sala limpia falla con un término agregado)
- [X] T060 Verificar contra la constitución 1.2.0 (tabla del plan): ningún cambio de código sin su test, ninguna instrucción con términos del dominio, cada cambio registrado con debilidad y métrica, la marca `modelo_real` registrada y salteada por defecto, y ninguna dependencia nueva

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias. T001 va **antes** de cualquier cambio de instrucciones,
  agendas o motor (Phases 5 y 6).
- **Foundational (Phase 2)**: depende de Setup; bloquea todas las stories.
- **User Stories (Phases 3–7)**: dependen de Foundational y entre sí según la tabla.
- **Polish (Phase 8)**: depende de todas las stories.

### User Story Dependencies

| Story | Depende de | Motivo |
| --- | --- | --- |
| US1 (medir) | Foundational | Datos de prueba y actas sintéticas |
| US2 (clasificar) | US1 (T018) | El "valor antes" sale de medir la corrida 1 (T020); SC-003: clasificar antes de corregir |
| US4 (motor y contexto) | US2 | No se corrige código antes de la clasificación; independiente de US3 |
| US3 (instrucciones y agendas) | US2; US4 (T033: reserva del paso `documento` y bloque `fundamentos` en su turno); T034 (mismo archivo `refinement.yaml`); T039 antes de T044 y T046 | Las agendas de Story Writing y Refinement actualizan fundamentos: necesitan la copia generalizada y el motor que no corta ese paso |
| US5 (comprobar) | US1, US3, US4 | Mide el código y las instrucciones ya corregidos |

Orden recomendado: US1 → US2 → US4 → US3 → US5.

### Within Each User Story

- Tests primero; tienen que fallar antes de implementar. Se marcan terminados cuando pasan.
- `ceremonia/motor.py` (T033), `ceremonia/contexto.py` (T031), `ceremonia/agenda.py` (T031, T032),
  `tests/test_motor_cadena.py` (T027a, T027b), `contracts/agenda.md` (T030a, T058),
  `ceremonias/refinement.yaml` (T034, T044), `tests/test_cadena.py` (T038, T049),
  `docs/debilidades-agentes.md` (T021, T047, T056) y `docs/cambios-validacion.md` (T022, T047, T056)
  los tocan varias tareas: entre ellas van en secuencia.

### Parallel Opportunities

- Setup: T002 y T003 en paralelo.
- Foundational: T005, T006, T007, T008 y T008a en paralelo.
- US1: T009 a T013 en paralelo (archivos distintos); después T014 a T018 en orden.
- US4: T023 a T028, T027a y T027b en paralelo (T027a y T027b en el mismo archivo, uno después del otro); después T029 y T030; T030a antes de T031 a T033.
- US3: T037, T038 y T038a en paralelo; T040 a T043, T045 y T046 en paralelo (archivos distintos).
- US5: T049 y T050 en paralelo.
- Polish: T057 y T058 en paralelo.

---

## Parallel Example: User Story 1

```text
Task: "T009 tests/test_validacion_lector.py"
Task: "T010 tests/test_metricas_decisiones.py"
Task: "T011 tests/test_metricas_procesos.py"
Task: "T012 tests/test_informe.py"
Task: "T013 tests/test_medir_comando.py"
```

## Parallel Example: User Story 3

```text
Task: "T040 roles/po/instrucciones.md y conocimiento/"
Task: "T041 roles/qe/instrucciones.md y conocimiento/"
Task: "T042 roles/ta/instrucciones.md y conocimiento/"
Task: "T043 roles/dev y roles/sm"
```

---

## Implementation Strategy

### MVP First

1. Phase 1 y Phase 2.
2. US1: el comando `equipo medir` (sin él no se puede decir si algo mejoró). **Parar y validar**:
   `equipo medir` sobre la corrida de prueba y sobre las actas sintéticas.
3. US2: la clasificación con los valores medidos.

### Entrega incremental

1. Foundational → datos de prueba y actas sintéticas.
2. US1 → la medición.
3. US2 → debilidades clasificadas, con la línea base de código ya marcada (T001).
4. US4 → contexto, segunda ronda y tope probados.
5. US3 → instrucciones y agendas corregidas, con la sala limpia comprobada.
6. US5 → las corridas del usuario, el informe y los estados finales.
7. Polish.

---

## Notes

- [P] = archivos distintos, sin dependencias pendientes.
- [USn] mapea cada tarea a su story para trazabilidad.
- T053 es una parada: Claude no ejecuta corridas con Gemini; las hace el usuario.
- **Orden de las fases y principio VI(b)** (hallazgo C1 del análisis, severidad media): el código
  (US4) va antes que las instrucciones y agendas (US3) porque sus causas están demostradas en el
  sistema y cada tarea de código la cita (research R4 y R6, y D8 para la reserva del paso
  `documento`); la corrección de especificaciones y agendas no depende de esos cambios.
- El paso `Actualizar fundamentos` (D8) va al final de cada Story Writing y de cada Refinement,
  reservado como el Cierre (T033, T034, T044, T046); `max_turnos` del Refinement sube a 160 (T034).
- Fuera de alcance (no implementar ni "de paso"): cambiar de modelo o proveedor, un modelo que
  juzgue a otro, Jira, interfaz en vivo, otras ceremonias, casos de prueba con modelo real y
  cualquier conocimiento del dominio en los agentes. Tampoco se sube `COMPATIBLE_CONTEXTO` por
  defecto (research R4).
- Commit después de cada fase o grupo lógico, cuando el usuario lo pida.
