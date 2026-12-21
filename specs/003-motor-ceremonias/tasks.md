---

description: "Lista de tareas de la spec 003: motor de ceremonias y Backlog Refinement"
---

# Tasks: Motor de ceremonias y Backlog Refinement

**Input**: Documentos de diseño de `specs/003-motor-ceremonias/`

**Prerequisites**: plan.md, spec.md, research.md (R1–R15), data-model.md, contracts/ (agenda.md,
a2a-ceremonia.md, comando.md, acta.md), quickstart.md

**Tests**: SÍ se incluyen. La constitución (principio VI) exige que cada requisito funcional tenga al
menos un test y que los casos salgan de los criterios de aceptación. Todos usan el proveedor falso o
participantes simulados. Los tests de cada story se escriben primero y tienen que fallar antes de
implementar.

**Organization**: tareas agrupadas por user story. Todas las stories son P1 salvo US7; las fases van
en orden de dependencia técnica (el disparo, US1, integra motor, timebox y acta), no por número.

## Format: `[ID] [P?] [Story] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: user story a la que pertenece (US1…US7)

## Convenciones para todas las tareas

- Código en español sin acentos ni ñ; mensajes, acta y logs en español. Los textos que fijan los
  contratos se usan tal cual.
- Archivos siempre con `encoding="utf-8"`. Las funciones reciben `raiz: Path` para probarlas con
  `tmp_path`.
- Sin dependencias nuevas (R1). Funciones y `@dataclass`; inmutables (`frozen=True`) salvo la
  corrida y sus registros, que el motor va completando. Sin jerarquías de clases: cada tipo de paso
  es una función.
- `ceremonia/` no importa `tablero.almacen*` ni `tablero.servicio` (sí `tablero.configuracion` y
  `tablero.reglas`, que son constantes y funciones puras). El motor **no escribe** en el tablero.
- El motor (`ceremonia/motor.py`) no hace red: recibe `hablar` y el lector del tablero por
  parámetro. La red está solo en `ceremonia/facilitador.py`.
- Ningún test usa Gemini, Ollama, Claude ni red externa, ni lee `.env`, `datos/`, `logs/` o `actas/`
  del repo. Textos de prueba propios (sala limpia).
- Tests async con `pytest.mark.anyio`, como en las specs 001 y 002.
- `uv run pytest` y `uv run ruff check .` se corren como comandos sueltos.
- Una tarea no está terminada si `uv run pytest` no está en verde, incluidos los tests de las specs
  001 y 002.

---

## Phase 1: Setup (infraestructura compartida)

**Purpose**: archivos de configuración y esqueleto del paquete.

- [X] T001 [P] Agregar `actas/` a `.gitignore`, en la sección de datos, con un comentario ("Actas de las ceremonias: resultados de corridas, no código")
- [X] T002 [P] Agregar a `.env.example`, después de `TIEMPO_MAXIMO_ARRANQUE`, las variables vacías `TIEMPO_MAXIMO_TURNO` ("Segundos que el SM espera cada turno de una ceremonia (mayor que 0). Por defecto: 600") y `MAX_CARACTERES_CONOCIMIENTO` ("Máximo de caracteres de todos los documentos de roles/<rol>/conocimiento/ de un rol (1 o más). Por defecto: 12000")
- [X] T003 [P] Crear `ceremonia/__init__.py` vacío y la carpeta `ceremonias/` (el archivo de la agenda se crea en US6)

---

## Phase 2: Foundational (prerrequisitos que bloquean todas las stories)

**Purpose**: variables de entorno, modelo de datos de la corrida y helpers de test.

**⚠️ CRITICAL**: ninguna user story puede empezar hasta terminar esta fase.

- [X] T004 [P] Agregar en `tests/test_agente_entorno.py`: `TIEMPO_MAXIMO_TURNO` por defecto 600.0 y mayor que 0 (si no, el error nombra la variable); `MAX_CARACTERES_CONOCIMIENTO` por defecto 12000, entero 1 o más; el test existente que compara `.env.example` con las variables conocidas sigue pasando con las dos nuevas
- [X] T005 Agregar en `agente/entorno.py` los campos `tiempo_maximo_turno: float` y `max_caracteres_conocimiento: int` a `Entorno` y a la tabla `VARIABLES` (`_segundos` y `_entero(1)`). Hace pasar T004
- [X] T006 [P] Escribir en `tests/test_acta.py` los casos del modelo de datos: una `Corrida` recién creada se convierte con `a_dict(corrida)` en un dict con exactamente las claves de `contracts/acta.md` (`version: 1`, `id`, `ceremonia`, `objetivo`, `inicio`, `fin: None`, `proveedor`, `modelo`, `limites`, `como_termino: "en_curso"`, `motivo`, `turnos_usados`, `candidatas`, `no_tratadas`, `pasos`, `resultados`, `cierre`, `cambios_tablero`); un `RegistroPaso` con turnos y estimación y un `ResultadoStory` con DoR se serializan con las claves del ejemplo del contrato (las claves del DoR, como texto: `"5"`); fechas en ISO 8601 con zona horaria; el resultado pasa por `json.dumps(..., ensure_ascii=False)` sin error
- [X] T007 Implementar en `ceremonia/acta.py` las dataclasses de data-model.md: `Corrida`, `RegistroPaso`, `Turno`, `Estimacion`, `ResultadoStory`, `Cierre` (mutables, campos con los tipos y valores del modelo: `como_termino` en `en_curso`, `completa`, `timebox`, `sin_candidatas`, `interrumpida`; `Turno.resultado` en `hablo`, `paso`, `sin_respuesta`, `falla`; `Turno.tipo` en `turno`, `registro`; `RegistroPaso.termino_por` en `completo`, `sin_aportes`, `limite_paso`, `limite_story`, `limite_ceremonia`, `no_ejecutado`), las constantes con esos valores y `a_dict(corrida) -> dict`. Hace pasar T006
- [X] T008 Agregar en `tests/conftest.py`, sin cambiar lo existente: `participantes_simulados(guion: dict[str, list[str | Exception]])`, que devuelve una función `async hablar(agente, texto) -> str` que responde en orden con el guion de cada agente (una `Exception` se levanta; por ejemplo `ErrorConsulta("tiempo", ...)`), guarda `(agente, texto)` en una lista accesible y registra cuántos pedidos estuvieron en curso a la vez; `tablero_simulado(stories, historial=())`, con las funciones async `listar_stories(estados)`, `ver_story(id)` y `ver_historial()` sobre datos en memoria que el test puede cambiar entre pasos; y `escribir_agenda(raiz, nombre, datos)`, que escribe `ceremonias/<nombre>.yaml`

**Checkpoint**: `uv run pytest` en verde; hay variables nuevas, modelo de la corrida y helpers.

---

## Phase 3: User Story 2 - La agenda como dato fijo (Priority: P1)

**Goal**: una agenda en YAML se carga y se valida completa antes de arrancar, con mensajes que
alcanzan para corregirla.

**Independent Test**: una agenda de prueba con los cinco tipos de paso carga; cada error provocado
impide la carga y dice archivo, paso y qué corregir.

### Tests para User Story 2 ⚠️

- [X] T009 [P] [US2] Escribir `tests/test_agenda.py` con la fixture `proyecto` y `escribir_agenda`: una agenda válida con los cinco tipos (exposicion, discusion, ronda_independiente, por_story con pasos adentro, cierre) se carga en `Agenda`/`Paso` con los valores del archivo; en `exposicion` y `cierre` sin `participantes`, quedan solo el responsable; cambiar `se_espera` y volver a cargar da el texto nuevo (US2-3); `listar_ceremonias(raiz)` devuelve los nombres de `ceremonias/*.yaml` ordenados
- [X] T010 [US2] Escribir en `tests/test_agenda.py` los errores, parametrizados, verificando el texto de la tabla de `contracts/agenda.md` (FR-009): archivo inexistente (lista las disponibles); YAML mal formado; falta `objetivo`, `participantes`, `facilitador`, `criterio_entrada`, `criterio_salida`, `max_turnos` o `pasos`; `nombre` distinto del archivo o con mayúsculas; participante que no está en `config/equipo.yaml`; participante repetido; tipo desconocido; responsable o participante de un paso fuera de los de la ceremonia; paso sin `nombre` o sin `se_espera`; nombre de paso repetido en el mismo nivel; `max_vueltas` en un paso que no es `discusion`, o menor que 1; `estimacion` fuera de `ronda_independiente`; `max_turnos` de la ceremonia menor que 2; `max_stories` ausente con un `por_story`, o menor que 1; `por_story` sin pasos, con un `por_story` o un `cierre` adentro; ningún `cierre`, dos, o uno que no es el último; responsable del `cierre` distinto del `facilitador`; estado inválido en `criterio_entrada.estados`. Varios problemas se informan juntos, cada uno con la ubicación del paso (`pasos[3].pasos[2]` y su nombre)
- [X] T011 [P] [US2] Agregar en `tests/test_agenda.py` que ningún módulo de `ceremonia/` importa `tablero.almacen`, `tablero.almacen_sqlite` ni `tablero.servicio` (recorrer los archivos con `ast`, como en la spec 002)

### Implementation para User Story 2

- [X] T012 [US2] Implementar `ceremonia/agenda.py`: `TIPOS = ("exposicion", "discusion", "ronda_independiente", "por_story", "cierre")`; `@dataclass(frozen=True)` `CriterioEntrada(estados)`, `Paso(nombre, tipo, responsable, participantes, se_espera, max_vueltas, estimacion, max_turnos, pasos)` y `Agenda(nombre, objetivo, facilitador, participantes, criterio_entrada, criterio_salida, max_turnos, max_stories, pasos)`; `listar_ceremonias(raiz) -> list[str]`; `cargar_agenda(raiz, nombre, equipo) -> Agenda` que junta todos los problemas en un `ErrorConfiguracion` con los mensajes del contrato y las reglas de data-model.md ("`nombre`: minúsculas, números y guiones, igual al nombre del archivo"; "`participantes`: ids de `config/equipo.yaml`, sin repetir, al menos 1"; "`max_turnos` ≥ 2 (uno reservado para el cierre)"; "`max_stories` ≥ 1; requerido si hay un paso `por_story`"; "exactamente un `cierre`, y es el último"; estados con `tablero.reglas.validar_estado`). La verificación de `facilita` del facilitador se agrega en US1. Hace pasar T009–T011

**Checkpoint**: las agendas se cargan y validan; los errores son claros.

---

## Phase 4: User Story 3 - El SM facilita y los agentes participan por turnos (Priority: P1)

**Goal**: el motor recorre la agenda y da la palabra en orden fijo, con el contexto de lo dicho; pasar,
no responder y fallar quedan registrados y la ceremonia sigue.

**Independent Test**: una discusión de tres participantes, uno habla, otro pasa, otro falla, con
participantes simulados: orden, contexto, corte por vuelta sin aportes y registro de cada caso.

### Tests para User Story 3 ⚠️

- [X] T013 [P] [US3] Escribir `tests/test_motor.py` con `participantes_simulados`, `tablero_simulado` y una agenda de prueba (sin límites que corten): `exposicion` da un turno al responsable; `discusion` da los turnos en el orden de `participantes`, termina con `termino_por="sin_aportes"` cuando en una vuelta completa todos pasan y con `limite_paso` al llegar a `max_vueltas × participantes`; el texto de cada turno sigue `contracts/a2a-ceremonia.md` §3 (ceremonia e id, `Paso: <nombre> (<n> de <total>)`, story en curso dentro de un `por_story`, `Qué se espera`, responsable, solo lo dicho **desde el último turno de ese agente** en ese paso, `(pasó)`, `(no respondió)`, `(Todavía no habló nadie en este paso.)` y la última línea con `Paso.`); `es_paso` acepta `Paso.`, ` paso `, `PASO`, `Paso` y rechaza `Paso a explicar...`; texto vacío → `paso`; `ErrorConsulta` de tipo `tiempo` o `no_disponible` → `sin_respuesta` y de tipo `error` → `falla`, con el motivo como texto, y sigue el siguiente (FR-015); los números de turno son globales y consecutivos; `ronda_independiente` (sin `estimacion`) manda a todos a la vez (el helper registra pedidos simultáneos), ningún texto incluye respuestas de los otros, y las respuestas se agregan en el orden de la agenda; `por_story` repite sus pasos para cada candidata del tablero simulado; `cierre` le habla al facilitador; `al_cambiar(corrida)` se llama después de cada turno y de cada fin de paso; dos corridas con el mismo guion dan la misma secuencia de `(paso, story, agente, resultado)` (SC-002)

### Implementation para User Story 3

- [X] T014 [US3] Implementar `ceremonia/motor.py` (R5, R6): `@dataclass(frozen=True) Tablero(listar_stories, ver_story, ver_historial)` con funciones async; `es_paso(texto) -> bool` con `^\s*paso\s*\.?\s*$` sin importar mayúsculas; `armar_turno(...) -> str` con la plantilla del contrato; `async ejecutar(agenda, corrida, hablar, tablero, al_cambiar)` que recorre `agenda.pasos` y llama a una función por tipo (`_exposicion`, `_discusion`, `_ronda`, `_por_story`, `_cierre`); un `_turno(agente, texto)` común que llama a `hablar`, convierte la respuesta o la `ErrorConsulta` en un `Turno` y lo agrega al `RegistroPaso`. El texto del cierre lleva el resultado por story leído del tablero y pide las secciones "Decisiones" y "Pendiente" (contrato §3). Hace pasar T013

**Checkpoint**: una agenda de prueba corre de punta a punta con participantes simulados.

---

## Phase 5: User Story 4 - Timebox y criterios de entrada y salida (Priority: P1)

**Goal**: la ceremonia nunca supera sus límites, cierra lo que corresponde, registra lo pendiente y
toma el resultado del tablero.

**Independent Test**: agentes que nunca pasan cortan en cada límite; un tablero sin candidatas da un
acta sin discusión.

### Tests para User Story 4 ⚠️

- [X] T015 [P] [US4] Agregar en `tests/test_motor.py`, con agentes que nunca pasan: al llegar a `max_turnos` de la ceremonia se deja de dar turnos, el cierre se ejecuta igual con el turno reservado, `turnos_usados <= max_turnos` (SC-003), `como_termino == "timebox"` con motivo, los pasos que faltaban quedan con `termino_por="no_ejecutado"` o `limite_ceremonia` y las stories sin tratar en `no_tratadas`; al llegar a `max_turnos` del bloque por story, los subpasos que faltan quedan `limite_story`/`no_ejecutado`, el `ResultadoStory.pendiente` los nombra y se pasa a la story siguiente; con más candidatas que `max_stories` se tratan las primeras por prioridad y luego por número de id (`US-9` antes que `US-10`) y las demás quedan en `no_tratadas`; `limites_efectivos(agenda, stories)` solo achica `max_stories` (`stories` mayor que el de la agenda no cambia nada); sin stories en los estados de `criterio_entrada` → `como_termino == "sin_candidatas"`, cero turnos y ninguna llamada a `hablar` (FR-019); las candidatas se vuelven a leer antes del `por_story` (si el tablero simulado cambia durante el ajuste, manda el cambio; si queda vacío, se pasa directo al cierre); el `ResultadoStory` sale de `ver_story` aunque los agentes digan otra cosa, con `criterios_faltantes` = del 1 al 10 no cumplidos o sin registrar (FR-020); una story que cambia de estado durante la ceremonia figura con el estado del tablero al final; una `ronda_independiente` de 4 participantes con solo 3 turnos disponibles (descontado el reservado para el cierre) no se pide a nadie y queda con `limite_story` o `limite_ceremonia`, y lo mismo una re-estimación que no entra (research R10)

### Implementation para User Story 4

- [X] T016 [US4] Agregar en `ceremonia/motor.py` (R9, R10): `limites_efectivos(agenda, stories=None) -> dict` con los límites que se guardan en `Corrida.limites`; contador de turnos con un turno reservado para el cierre; una ronda independiente se hace solo si entran todos sus turnos (y el de registro, si es de estimación); corte por límite de paso, de story y de ceremonia con el `termino_por` que corresponde; lectura de candidatas (`listar_stories` por cada estado de `criterio_entrada`, unidas y ordenadas por prioridad y número de id) al arrancar y antes de cada `por_story`; `sin_candidatas` sin turnos; `ResultadoStory` desde `ver_story` al cerrar cada story y otra vez al final. Hace pasar T015

**Checkpoint**: los límites y los criterios de entrada y salida se cumplen siempre.

---

## Phase 6: User Story 5 - El acta (Priority: P1)

**Goal**: cada corrida deja `actas/<id>/acta.json` y `acta.md`, escritos a medida que avanza, sin
secretos, también si se interrumpe.

**Independent Test**: una corrida completa con participantes simulados deja las dos versiones con
todas las secciones; otra interrumpida a mitad deja un acta marcada como interrumpida.

### Tests para User Story 5 ⚠️

- [X] T017 [P] [US5] Agregar en `tests/test_acta.py`: `escribir_acta(carpeta, corrida, ocultar)` deja `acta.json` igual a `a_dict(corrida)` y `acta.md` con las secciones 1 a 7 de `contracts/acta.md` en orden (título, datos de la corrida, resultado por story y no tratadas, decisiones y pendiente, conversación con un subtítulo por paso y los formatos `**#n Nombre**: texto`, `_(pasó)_`, `_(no respondió: <motivo>)_`, `_(falla: <motivo>)_` y la tabla de estimaciones, DoR por story, cambios en el tablero con `aceptado` o `rechazado: <motivo>`); con `cierre.disponible = False` el texto `Resumen no disponible: el Scrum Master no respondió. El resultado de arriba sale del tablero.`; una corrida `sin_candidatas` solo tiene las secciones 1, 2 y el párrafo del contrato; una API key puesta en el texto de un turno, en el resumen y en una entrada del historial no aparece en ninguno de los dos archivos (FR-023); no quedan archivos `.tmp`; si `os.replace` falla dos veces con `PermissionError` (monkeypatch) se reintenta y escribe; ambos archivos en UTF-8
- [X] T018 [P] [US5] Agregar en `tests/test_motor.py`: con `al_cambiar` que escribe el acta, después de cada turno el `acta.json` ya tiene ese turno (escritura a medida que avanza); una tarea de `ejecutar` cancelada a mitad (`task.cancel()` mientras un participante simulado espera) termina con `como_termino == "interrumpida"`, `motivo` recibido, `fin` puesto, los turnos hechos hasta ese momento y `cambios_tablero` leídos si el tablero responde (FR-024); una excepción no prevista dentro de un paso da lo mismo con el motivo de la excepción; si el facilitador no responde el cierre, `cierre.disponible = False` y el acta se completa igual con el tablero (FR-025); al final `cambios_tablero` es lo que devuelve `ver_historial` tal cual, aceptados y rechazados

### Implementation para User Story 5

- [X] T019 [US5] Agregar en `ceremonia/acta.py` (R7): `armar_markdown(datos: dict) -> str` con las secciones del contrato; `escribir_acta(carpeta, corrida, ocultar)`, que aplica `ocultar` a todo texto, escribe `acta.json.tmp` y `acta.md.tmp` y los reemplaza con `os.replace`, reintentando hasta 5 veces con 0,1 s ante `PermissionError`. Hace pasar T017
- [X] T020 [US5] Completar `ejecutar` en `ceremonia/motor.py`: `try/except asyncio.CancelledError/Exception/finally` que marca `interrumpida` con el motivo (`detenida por el usuario` o `se detuvo el SM` los pasa quien cancela; si no, el de la excepción), pone `fin`, relee resultados e historial si el tablero responde y llama a `al_cambiar` por última vez (y vuelve a levantar la cancelación); cierre que falla → `Cierre(disponible=False, resumen=None)`. Hace pasar T018

**Checkpoint**: toda corrida deja un acta legible y procesable, aun interrumpida.

---

## Phase 7: User Story 1 - Disparar una ceremonia (Priority: P1) 🎯 MVP

**Goal**: con el equipo levantado, un comando le pide al SM que facilite una ceremonia, muestra el
avance y termina indicando el acta.

**Independent Test**: con el equipo levantado y el modelo falso, disparar una agenda de prueba y ver
el avance y el acta; repetir con una ceremonia inexistente y con el equipo apagado.

### Tests para User Story 1 ⚠️

- [X] T021 [US1] Actualizar la fixture `proyecto` en `tests/conftest.py`: copia `ceremonias/` del repo si existe (o deja la carpeta vacía) y agrega `facilita: [prueba]` a `roles/sm/agente.yaml` con una agenda `ceremonias/prueba.yaml` mínima (exposición, discusión de dos participantes, cierre)
- [X] T022 [P] [US1] Agregar en `tests/test_agente_configuracion.py`: `facilita` es opcional y, si está, es una lista de nombres; un nombre sin `ceremonias/<nombre>.yaml` da `roles/<rol>/agente.yaml: la ceremonia '<nombre>' de 'facilita' no existe en ceremonias/.`; `ConfigAgente.facilita` es una tupla; un agente con `facilita` cuya agenda es inválida no arranca: `agente.__main__.main` devuelve 1 y muestra los problemas de la agenda junto con los demás (validación al arrancar el SM, `contracts/agenda.md`); en el repo real solo `roles/sm/agente.yaml` tiene `facilita: [refinement]` (este caso pasa recién con T034: hasta entonces se marca `pytest.mark.skip` con el motivo "la agenda se crea en T034", que T034 quita). Y en `tests/test_agenda.py`: un `facilitador` cuyo rol no tiene esa ceremonia en `facilita` da el mensaje del contrato
- [X] T023 [P] [US1] Agregar en `tests/test_agente_a2a.py`: `leer_pedido` lee `facilitar` (texto), `stories` (entero ≥ 1, aunque llegue como `float`) y `detener_ceremonia` (bool); valores inválidos → `InvalidParams` con `'stories' tiene que ser un número entero, 1 o más.` y equivalentes; un agente sin `facilita` que recibe `facilitar` o `detener_ceremonia` responde `Solo el Scrum Master facilita ceremonias.` sin llamar al modelo (FR-004); un mensaje sin esa metadata se atiende igual que en la spec 002
- [X] T024 [P] [US1] Escribir `tests/test_ceremonia_comando.py`, parte facilitador, con `levantar_agente` (SM y los participantes de `prueba` con guiones propios) y el tablero de la fixture `servidor`: ceremonia que el SM no facilita → `No facilito la ceremonia 'x'. Ceremonias que facilito: prueba.`; un participante caído → `No están levantados: <nombre> (<id>). ...` y no se crea `actas/`; pedido válido → la respuesta tiene exactamente las dos líneas del contrato §1, el id pasa `validar_ceremonia`, la carpeta existe y la ceremonia termina en segundo plano con `como_termino == "completa"`; un segundo `facilitar` mientras corre → `Ya hay una ceremonia en curso: <id>. ...` (FR-005); `detener_ceremonia` durante una corrida → `Ceremonia <id> detenida. Acta: actas/<id>/` y el acta queda `interrumpida` con motivo `detenida por el usuario`; `detener_ceremonia` sin corrida → `No hay ninguna ceremonia en curso.`; los turnos llegan a cada agente con `contextId` `<id>/<agente>` y metadata `ceremonia` = id y `remitente` = `sm` (también los del SM a sí mismo); un cambio que un agente hace en el tablero durante la corrida aparece en `ver_historial(ceremonia=id)` y en `cambios_tablero` del acta (US1-2); apagar el SM (detener su servidor) durante una corrida deja el acta `interrumpida` con motivo `se detuvo el SM`; un participante con un guion demorado más que `TIEMPO_MAXIMO_TURNO` (corto en el `.env` del test) queda con su turno `sin_respuesta` y la ceremonia sigue (FR-015); al levantar el SM con un `actas/<id>/acta.json` previo en `en_curso` (escrito por el test, con turnos), el acta queda `interrumpida` con motivo `el SM se cerró sin terminar`, `fin` = momento del último turno y `acta.md` regenerado; las actas ya terminadas no se tocan (FR-024, research R4)
- [X] T025 [US1] Agregar en `tests/test_ceremonia_comando.py`, parte comando, con `equipo.__main__.main(argv, raiz)`: `ceremonia retro` → código 1 y `La ceremonia 'retro' no existe. Ceremonias disponibles: prueba.` sin mandar nada (FR-003); agenda inválida → los problemas y código 1; `--detener` junto con un nombre o con `--stories`, y `--stories 0` → error de argumentos; SM no levantado → el mensaje del contrato con el comando para levantar el equipo y código 1; con el equipo de prueba levantado: muestra `Ceremonia iniciada: <id>`, los turnos con el formato del contrato (`[Paso ...]`, `#n Nombre: texto`, `(pasó)`, `(no respondió)`) y el resumen final con estado de cada story y la ruta de `acta.md`, código 0; una corrida `interrumpida` termina con código 1; Ctrl+C mientras sigue el avance (simular `KeyboardInterrupt` en la espera) muestra `La ceremonia sigue. Para detenerla: ...` y código 1, y la ceremonia sigue; el acta sin cambios y el SM sin responder durante `TIEMPO_MAXIMO_TURNO` (corto en el `.env` del test) → `El Scrum Master dejó de responder. ...` y código 1

### Implementation para User Story 1

- [X] T026 [US1] Agregar en `agente/configuracion.py` el campo opcional `facilita` de `agente.yaml` (lista de textos; cada uno con `ceremonias/<nombre>.yaml`) y `ConfigAgente.facilita: tuple[str, ...]`; en `cargar()` de `agente/__main__.py`, cargar con `cargar_agenda` cada ceremonia de `facilita` y sumar sus problemas a los demás (la agenda se valida al arrancar el SM); en `ceremonia/agenda.py`, verificar que el rol del `facilitador` tenga la ceremonia en `facilita`. **No** se toca `roles/sm/agente.yaml`: el `facilita` real se agrega en T034, junto con la agenda, para que `uv run pytest` siga en verde. Hace pasar T022 (salvo el caso del repo real, en skip hasta T034)
- [X] T027 [US1] Agregar en `agente/servidor_a2a.py` y `agente/bucle.py`: `Pedido.facilitar: str | None = None`, `Pedido.stories: int | None = None`, `Pedido.detener_ceremonia: bool = False`, leídos y validados en `leer_pedido` (R12). En `agente/__main__.py`, si `config.facilita` está vacío, envolver `procesar` para que un pedido con `facilitar` o `detener_ceremonia` levante `InvalidParamsError("Solo el Scrum Master facilita ceremonias.")`. Hace pasar T023
- [X] T028 [US1] Implementar `ceremonia/facilitador.py` (R3, R4, R5, R9, R11): `crear_facilitador(config, entorno, proveedor, raiz, procesar, registro)` que devuelve `procesar` envuelto y una función `apagar()`. Con `facilitar`: valida que esté en `config.facilita` y carga la agenda; rechaza si hay una corrida en curso; pide en paralelo la Agent Card de cada participante (5 s) y rechaza con los que faltan; genera el id con la hora local (`%Y-%m-%d_%H-%M-%S_<nombre>`); crea `actas/<id>/`; arma `Corrida` (proveedor y modelo del SM, `limites_efectivos`); `hablar(agente, texto)` con `enviar(url, texto, conversacion=f"{id}/{agente}", metadata={"ceremonia": id, "remitente": config.identidad.agente}, tiempo=entorno.tiempo_maximo_turno)`; `Tablero` con `conectar_tablero(config.url_tablero, id_sm, ceremonia=id)` y las herramientas `listar_stories`, `ver_story` y `ver_historial` (lee el JSON del resultado); `al_cambiar` = `escribir_acta(..., registro.ocultar)`; lanza `ejecutar` como `asyncio` task y responde el texto del contrato §1. Con `detener_ceremonia`: cancela la tarea con motivo `detenida por el usuario`, la espera y responde. `apagar()` cancela con motivo `se detuvo el SM` y espera el `finally`. Al crearse, el facilitador recorre `actas/*/acta.json` y marca como `interrumpida` toda acta en `en_curso` (motivo `el SM se cerró sin terminar`, `fin` = momento del último turno o `inicio`), reescribiendo `acta.json` y `acta.md` con `escribir_acta`/`armar_markdown` (research R4). Muestra en la terminal del SM, con `registro.evento`, el inicio, cada paso y el fin de la corrida. Los demás pedidos pasan a `procesar` sin cambios
- [X] T029 [US1] En `agente/__main__.py`, si `config.facilita` no está vacío, envolver `procesar` con `crear_facilitador` y registrar `apagar` en el apagado de la app de Starlette (`on_shutdown` o lifespan en `crear_app` de `agente/servidor_a2a.py`). Con T028 hace pasar T024
- [X] T030 [US1] Agregar en `equipo/__main__.py` el subcomando `ceremonia` (`nombre` opcional, `--stories N`, `--detener`) según `contracts/comando.md`: valida argumentos y agenda localmente; manda `facilitar` al SM con `enviar(..., tiempo=60)`; sigue el avance leyendo `actas/<id>/acta.json` cada segundo (reintenta si está a medio escribir o bloqueado), imprime los turnos nuevos y los fines de paso, y al terminar el resumen; maneja Ctrl+C y el SM que deja de responder como dice el contrato; `--detener` manda `detener_ceremonia` y muestra la respuesta. Hace pasar T025

**Checkpoint**: MVP. Con el modelo falso, `uv run python -m equipo ceremonia prueba` (en el proyecto de
test) corre una ceremonia de punta a punta y deja su acta.

---

## Phase 8: User Story 6 - La agenda del Backlog Refinement (Priority: P1)

**Goal**: `ceremonias/refinement.yaml` fiel al proceso, con planning poker y su regla de divergencia,
corre con los seis agentes.

**Independent Test**: la agenda real coincide con el contrato; un Refinement de 1 story con el
tablero real y los seis agentes con guiones deja la story en Ready.

### Tests para User Story 6 ⚠️

- [X] T031 [P] [US6] Agregar en `tests/test_motor.py` la estimación (R8): `leer_estimacion(texto)` acepta `Estimación: 5`, `estimacion:8`, `ESTIMACIÓN : 13` (en cualquier línea) y da `None` sin la línea o con un valor fuera de `1, 2, 3, 5, 8, 13, 21` (p. ej. 4), que queda en el acta como sin estimación; divergencia: 2 y 8 divergen, 3 y 8 no, 1 y 5 sí; sin divergencia el valor final es el más votado y ante empate el mayor; si diverge: una vuelta de discusión con los mismos participantes y una sola re-estimación, cuyo texto incluye las estimaciones anteriores; si sigue divergente, el final es el mayor y `diferencia_anotada` nombra a los extremos; con una sola estimación válida no hay divergencia; sin ninguna válida, `final = None` y no hay turno de registro; con valor final, un turno `tipo="registro"` para el primer participante del paso que tenga `estimar_story` (parámetro `puede_estimar` del motor) con el texto del contrato; los textos de la ronda no incluyen las respuestas de los otros y piden no registrar en el tablero (FR-027)
- [X] T032 [P] [US6] Agregar en `tests/test_agenda.py` los casos de la agenda **real**: `ceremonias/refinement.yaml` carga sin problemas con la configuración real; participantes `po, sm, ta, qe, dev-ana, dev-bruno`; `criterio_entrada.estados == ("Prioritized", "Refining")`; `max_turnos == 60`, `max_stories == 3`; pasos, tipos, responsables, orden de participantes y límites exactamente como la tabla de `contracts/agenda.md` (escrita a mano en el test); el `se_espera` del paso DoR nombra a los dueños exclusivos con sus criterios (QE 5 y 8, TA 7, SM 10), verificados contra `tablero.reglas.DUENOS_DOR` (los criterios de un solo rol); que los Devs registren 1 a 4, 6 y 9 es una decisión del proceso (`contracts/agenda.md`) y no se compara con el tablero; ningún texto menciona el producto (`psicocms`, `psicólog`, `paciente`, sin distinguir mayúsculas; FR-028)

### Implementation para User Story 6

- [X] T033 [US6] Agregar la estimación en `ceremonia/motor.py`: `leer_estimacion`, `diverge(valores)` con la distancia en posiciones de `tablero.reglas.STORY_POINTS`, `valor_final(valores)`, el flujo ronda → (discusión + re-estimación si diverge) → turno de registro, guardando todo en `Estimacion`; el facilitador pasa `puede_estimar` = ids cuyo `agente.yaml` tiene `estimar_story` (leído con `cargar_agente`). Hace pasar T031
- [X] T034 [US6] Escribir `ceremonias/refinement.yaml` según `contracts/agenda.md`, con textos de `se_espera` solo de proceso, a partir de `docs/diseno.md` §4 y §5 y `docs/user-stories-y-estados.md` (qué hace cada uno en el paso, qué herramientas del tablero usar, cuándo pasar). Agregar `facilita: [refinement]` en `roles/sm/agente.yaml` y quitar el `skip` del caso del repo real de T022. Con T026 hace pasar T032 y ese caso
- [X] T035 [US6] Escribir `tests/guiones/refinement.yaml` (modelo falso, los seis agentes, usando `cuando` con los nombres de los pasos) para un Refinement de 1 story: el PO presenta y pasa `US-1` y `US-2` de Prioritized a Refining; en la aclaración un Dev pregunta y los demás pasan; estimación divergente (2 y 8), discusión, re-estimación convergente y registro por Dev Ana; el TA crea un riesgo; en el DoR el QE registra 5 y 8, el TA 7, los Devs 1 a 4, 6 y 9 y el SM el 10; un Dev intenta pasar la story a Ready antes de que esté el DoR completo y el tablero lo rechaza; el SM la pasa a Ready; el SM responde el cierre con "Decisiones" y "Pendiente". Textos de prueba propios
- [X] T036 [US6] Escribir `tests/test_ceremonia_punta_a_punta.py`: en el proyecto de test (fixture `proyecto`), copiar `ceremonias/refinement.yaml` del repo y agregar `refinement` a `facilita` de `roles/sm/agente.yaml` (la fixture solo trae `prueba`); tablero real (fixture `servidor`) con una Feature de prueba y dos stories en Prioritized; los seis agentes en hilos con `levantar_agente` y `tests/guiones/refinement.yaml`; `main(["ceremonia", "refinement", "--stories", "1"], raiz)` termina con código 0; el acta tiene todos los pasos de la agenda; `US-1` termina en Ready con 8 story points y DoR completo, igual que `ver_story` (SC-005); `US-2` figura en `no_tratadas`; `cambios_tablero` es igual a `ver_historial(ceremonia=id)` e incluye el rechazo (SC-004); `turnos_usados <= 60`; ningún archivo del acta contiene la API key de prueba del `.env`

**Checkpoint**: el Refinement real corre de punta a punta con el modelo falso.

---

## Phase 9: User Story 7 - Conocimiento de proceso para los roles (Priority: P2)

**Goal**: cada rol conoce el DoR, el formato de user story y lo que se espera de él en el Refinement,
dentro de un límite de tamaño.

**Independent Test**: cada rol tiene sus documentos, sin dominio y bajo el límite; superar el límite
impide arrancar.

### Tests para User Story 7 ⚠️

- [X] T037 [P] [US7] Escribir `tests/test_conocimiento.py` sobre el repo real: cada carpeta `roles/<rol>/conocimiento/` tiene `definition-of-ready.md`, `formato-user-story.md` y `refinement-<rol>.md`; `definition-of-ready.md` nombra los criterios 1 a 10 y, para el 5, 7, 8 y 10, a su dueño según `tablero.reglas.DUENOS_DOR`; el total de caracteres de cada rol es ≤ 12000 (valor por defecto); ningún documento menciona el producto (`psicocms`, `psicólog`, `paciente`, sin distinguir mayúsculas). Y en `tests/test_agente_configuracion.py`: con `MAX_CARACTERES_CONOCIMIENTO` menor que el conocimiento de un rol, `agente.__main__.main` devuelve 1 con `roles/<rol>/conocimiento/ tiene <total> caracteres; el máximo es <límite> (MAX_CARACTERES_CONOCIMIENTO).` (FR-030)

### Implementation para User Story 7

- [X] T038 [US7] Agregar `ConfigAgente.caracteres_conocimiento: int` en `agente/configuracion.py` (suma de los textos leídos) y la verificación contra `entorno.max_caracteres_conocimiento` en `cargar` de `agente/__main__.py`, junto con los demás problemas. Hace pasar la parte de configuración de T037
- [X] T039 [P] [US7] Escribir los documentos de `roles/<rol>/conocimiento/` (po, sm, ta, qe, dev; R14): `definition-of-ready.md` (los 10 criterios, quién los valida y quién los registra en el tablero) y `formato-user-story.md` (formato, campos y quién mueve cada estado), iguales para todos, a partir de `docs/diseno.md` §5 y `docs/user-stories-y-estados.md`; y `refinement-<rol>.md`, lo que se espera de ese rol en cada paso del Refinement (por ejemplo: el PO presenta, aclara y edita; los Devs estiman y registran los criterios 1 a 4, 6 y 9; el QE 5 y 8; el TA 7 y dependencias; el SM el 10 y el paso a Ready). Solo proceso; quitar `conocimiento/.gitkeep`. Hace pasar T037

**Checkpoint**: todos los roles tienen su conocimiento de proceso dentro del límite.

---

## Phase 10: Polish & cross-cutting

**Purpose**: prueba final del usuario, cobertura y verificación de toda la spec.

- [X] T040 [P] Implementar `scripts/recorrido_ceremonia.py` (quickstart, sección 4), siguiendo `scripts/recorrido_equipo.py`: verifica que el equipo no esté levantado; con `compatible`, verifica la key y el modelo antes de tocar nada; guarda una copia del tablero, lo reinicia y carga una Feature de prueba propia con `tablero.admin`; levanta el equipo; le pide al PO que cree y apruebe 2 stories; dispara `equipo ceremonia refinement --stories 1` mostrando el avance; comprueba y muestra OK/FALLA para: acta creada con todos los pasos, al menos un criterio del DoR registrado, cada story tratada en Ready o en Refining con lo faltante, la API key ausente de `acta.md` y `acta.json`; detiene todo siempre; muestra la ruta de la copia del tablero y cómo volver a ella; código 0 o 1. No es un test de pytest
- [X] T041 Recorrer la spec y anotar en `specs/003-motor-ceremonias/checklists/cobertura.md` qué test cubre cada FR (001–030), SC (001–008; SC-006 y SC-008 se verifican en la prueba del usuario) y edge case; escribir los tests que falten en el archivo que corresponda de `tests/`
- [X] T042 Correr `uv run ruff check .`, `uv run ruff format --check .` y `uv run pytest` 5 veces seguidas; corregir cualquier test inestable (los de segundo plano y tiempos cortos son los candidatos)
- [X] T043 Ejecutar la sección 3 de [quickstart.md](quickstart.md) con el modelo falso en una carpeta temporal (copia de `config/`, `roles/`, `ceremonias/`, `tests/guiones/` y un `.env` propio), sin tocar el tablero, el `.env` ni `actas/` del usuario; corregir `specs/003-motor-ceremonias/quickstart.md` si algo no coincide
- [X] T044 **PARADA**: pedirle al usuario que haga la prueba final con Gemini (`uv run python scripts/recorrido_ceremonia.py`, sección 4 de [quickstart.md](quickstart.md)), que lea el acta y revise la agenda y el conocimiento de `roles/`. Con esa corrida de 1 story se verifica SC-008 (entra en la cuota diaria del plan gratuito) y SC-006 (el acta se entiende sin la terminal). Claude no ejecuta esta prueba. La spec se cierra con su confirmación **Hecha por el usuario con Gemini (`gemini-3.5-flash-lite`): ceremonia completa, acta `actas/2026-12-05_13-42-02_refinement` (37 turnos, US-1 en Ready con 3 story points). Corregidos después: la comprobación de pasos del script (sin el contenedor por_story) y el WinError 5 al reemplazar el acta mientras el comando la leía.**

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias.
- **Foundational (Phase 2)**: depende de Setup; bloquea todas las stories.
- **User Stories (Phases 3–9)**: dependen de Foundational y entre sí según la tabla.
- **Polish (Phase 10)**: depende de todas las stories.

### User Story Dependencies

| Story | Depende de | Motivo |
|---|---|---|
| US2 (agenda) | Foundational | — |
| US3 (turnos) | US2 | El motor recorre una `Agenda` |
| US4 (timebox y criterios) | US3 | Agrega límites y lecturas al motor |
| US5 (acta) | Foundational; T018 y T020 necesitan US3 | `escribir_acta` solo usa el modelo de la corrida |
| US1 (disparo) | US2, US3, US4, US5 | Integra todo en el SM y el comando |
| US6 (Refinement) | US1 (T026 para `facilita`, T036 usa el comando); T031 y T033 solo US3 | La agenda real se carga con `facilita`; T034 agrega el `facilita` real del SM |
| US7 (conocimiento) | Foundational (T005) | Independiente del motor |

Orden recomendado: US2 → US3 → US4 → US5 → US1 → US6 → US7.

### Within Each User Story

- Tests primero; tienen que fallar antes de implementar. Se marcan terminados cuando pasan.
- `ceremonia/motor.py`, `tests/test_motor.py`, `tests/test_agenda.py`, `tests/conftest.py` y
  `agente/__main__.py` los tocan varias stories: entre stories, esas tareas van en secuencia.
- T009 y T010, T024 y T025, T027 y T029 tocan el mismo archivo: van en secuencia.

### Parallel Opportunities

- Setup: T001–T003 en paralelo.
- Foundational: T004 y T006 en paralelo; T008 independiente.
- US5: T017 (y T019) se puede adelantar apenas termina Foundational, en paralelo con US2–US4.
- US7: completa en paralelo con US2–US6 (T037, T038, T039).
- US6: T031 y T032 en paralelo; T033 se puede adelantar después de US3.
- Polish: T040 en paralelo con T041.

---

## Parallel Example: después de Foundational

```text
Task: "T009 tests/test_agenda.py (US2)"
Task: "T017 tests/test_acta.py (US5)"
Task: "T037 tests/test_conocimiento.py (US7)"
```

## Parallel Example: User Story 6

```text
Task: "T031 estimación en tests/test_motor.py"
Task: "T032 agenda real en tests/test_agenda.py"
```

---

## Implementation Strategy

### MVP First

1. Phase 1 y Phase 2.
2. US2 → US3 → US4 → US5: el motor completo, probado sin red.
3. US1: el disparo real con una agenda de prueba.
4. **Parar y validar**: en el proyecto de test, `equipo ceremonia prueba` deja un acta completa.

### Entrega incremental

1. US2 + US3 → una agenda corre con participantes simulados.
2. US4 + US5 → con límites y acta (principios III y V).
3. US1 → disparo desde la terminal y agentes reales con el modelo falso.
4. US6 → el Refinement real, punta a punta.
5. US7 → conocimiento de proceso para los roles.
6. Polish y parada para la prueba del usuario antes de la spec 004.

---

## Notes

- [P] = archivos distintos, sin dependencias pendientes.
- [USn] mapea cada tarea a su story para trazabilidad.
- T044 es una parada: Claude no ejecuta la prueba con Gemini.
- Fuera de alcance (no implementar ni "de paso"): otras ceremonias (Fundamentos técnicos, Story
  Writing, Prioritization, Sprint Planning), la cadena completa, validación de agentes, comparación
  del experimento, participación del usuario como stakeholder (AG-UI), ceremonias en paralelo,
  streaming A2A.
- Commit después de cada fase o grupo lógico, cuando el usuario lo pida.
