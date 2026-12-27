---
description: "Tareas de la spec 010: retrospectiva de la preparación"
---

# Tasks: Retrospectiva de la preparación

**Input**: documentos de `specs/010-retrospectiva-preparacion/`: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: obligatorios (constitución VI(a): cada requisito funcional tiene al menos un test, con el proveedor falso). En cada historia se escriben primero y tienen que fallar antes de implementar.

## Reglas para todas las tareas

- Nombres en el código en español sin acentos ni ñ; textos en español; archivos en UTF-8.
- Sala limpia: agendas, roles y textos que ven los agentes describen solo proceso.
- Sin dependencias nuevas.
- Tests de a un archivo mientras se trabaja: `uv run pytest tests/test_x.py`. La suite completa tarda unos 18 minutos: va al final.
- `[P]`: archivos distintos y sin depender de tareas sin terminar.
- Un commit al cerrar cada fase con código: su hash va en la fila de esa fase en `docs/cambios-validacion.md`.

---

## Phase 1: Setup

- [X] T001 Correr `uv run pytest -m "not lento"` y `uv run ruff check .` en la rama `010-retrospectiva-preparacion` y anotar la cantidad de tests en verde como línea de base (hoy CLAUDE.md dice 2092). **Línea de base** (2026-12-25, commit 3a03f25): 2096 en verde en la suite rápida

---

## Phase 2: Foundational (bloquea las historias)

- [X] T002 [P] Tests en `tests/test_agenda.py`: la agenda acepta los contextos `resumen`, `metricas`, `observaciones` y `archivos`, y el tipo de paso `propuestas` según `contracts/agenda-y-salida.md` (lleva `responsable` y `se_espera`; rechaza `participantes`, dos pasos `propuestas`, uno dentro de `por_story`, y falta de `max_propuestas` entero de 1 o más)
- [X] T003 [P] Tests en `tests/test_cadena_config.py`: `planning` es válido como último eslabón o como penúltimo seguido de `retrospectiva`; se rechaza `retrospectiva` antes de `planning`, repetida, o cualquier otro eslabón después de `planning`; el proyecto temporal del test crea su propia agenda `retrospectiva` mínima y agrega `retrospectiva` al `facilita` del SM, porque la real recién se crea en T015
- [X] T004 En `ceremonia/agenda.py`: agregar la constante `PROPUESTAS = "propuestas"` a `TIPOS`, los cuatro nombres a `CONTEXTOS`, el campo `max_propuestas: int | None = None` a `Agenda` y las validaciones de T002 (un paso `propuestas` se trata como `exposicion`: participa solo el responsable)
- [X] T005 En `ceremonia/contexto.py`: sumar a `DatosContexto` los campos de texto `resumen`, `metricas`, `observaciones` y `archivos`; a `TITULOS` ("Resumen de la cadena", "Métricas", "Observaciones del resultado", "Archivos que se pueden proponer cambiar"); a `ESTATICOS` los cuatro; a `RECORTABLES` agregar al final `resumen` y `archivos`; con tests en `tests/test_contexto.py`
- [X] T006 En `ceremonia/cadena.py`: reemplazar la comprobación "el último eslabón tiene que ser planning" de `cargar_cadena` por la regla de T003 y agregar la constante `RETROSPECTIVA = "retrospectiva"`

**Checkpoint**: `uv run pytest tests/test_agenda.py tests/test_contexto.py tests/test_cadena_config.py` en verde.

---

## Phase 3: User Story 1 - La ceremonia de retrospectiva (P1) 🎯 MVP

**Goal**: el noveno eslabón corre, facilitado por el SM, con el resumen, las métricas y las observaciones a la vista, sin poder cambiar el tablero.

**Independent Test**: cadena con el modelo falso: hay nueve eslabones, el último deja su acta y no cambió ninguna story ni sprint.

### Tests

- [X] T007 [P] [US1] Tests en `tests/test_servicio_estados.py` (o un archivo nuevo `tests/test_solo_lectura.py`): con `ceremonia="2026-12-25_10-00-00_retrospectiva"` se rechazan `crear_story`, `editar_story`, `cambiar_estado`, `estimar_story`, `registrar_dor`, `crear_registro`, `cerrar_registro`, `asignar_sprint`, `crear_sprint` y `editar_sprint` con "La retrospectiva es de solo lectura: no se cambian stories, sprints ni registros."; el rechazo queda en el historial; las lecturas funcionan; con otra ceremonia o `None` todo sigue igual
- [X] T008 [P] [US1] Tests nuevos en `tests/test_retrospectiva.py` de las funciones puras de T011: bloque `resumen` con `E<n>` por eslabón terminado, bloque `metricas` sin las que no tienen valor ni las `M9`, `observaciones` numeradas `O1…`, y `archivos` con `roles/*/instrucciones.md`, `roles/*/conocimiento/*.md` y `ceremonias/*.yaml` (menos `cadena.yaml`), sin `agente.yaml`
- [X] T009 [P] [US1] Tests en `tests/test_cadena.py`: el runner calcula las observaciones antes del eslabón `retrospectiva` y las pasa en `EntradaEslabon.observaciones`; no cambia `estado.estado` al hacerlo; si el tablero falla pasa `None`; el cierre sigue dando el mismo resultado; la retrospectiva corre aunque la compuerta no se cumpla y no corre si la cadena espera o fue rechazada; si se interrumpe, `continuar` corre solo la retrospectiva

### Implementación

- [X] T010 [US1] En `tablero/servicio.py`, función `ejecutar`: si `ceremonia` termina en `_retrospectiva` e `identidad != IDENTIDAD_USUARIO`, levantar `Rechazo` con el texto de T007 dentro del `try`, antes de llamar a `operacion()`, para que quede registrado como los demás rechazos
- [X] T011 [US1] Crear `ceremonia/retrospectiva.py` con funciones puras: un dataclass `Revision` (textos `resumen`, `metricas`, `observaciones`, `archivos`; `referencias: set[str]` válidas; `rutas: set[str]` admitidas; `faltantes: list[str]`) y `armar_revision(raiz, cadena_json: dict, actas: dict, metricas: list, observaciones: list[str] | None)`. `resumen`: por eslabón terminado `E<numero> <título>: <cómo terminó>, <turnos usados>/<máximo> turnos, <n> sin respuesta o con falla, <n> rechazos` y lo que diga la sección "Pendiente" de su cierre (máximo 300 caracteres), más compuerta y sprint. `metricas`: `M2 — <nombre>: <valor>`. `archivos`: una línea por ruta con sus títulos `#`/`##` (Markdown) o los `nombre` de sus pasos (agendas). Lo que no se pueda armar va a `faltantes`
- [X] T012 [US1] En `ceremonia/cadena.py`: separar de `comprobar_resultado_de` una función `observaciones_de(estado, tablero) -> list[str]` (la primera la usa y sigue igual); agregar `observaciones: list[str] | None = None` a `EntradaEslabon`; en `correr_cadena`, antes de correr un eslabón `retrospectiva`, llenarlo (con `None` si falla)
- [X] T013 [US1] En `ceremonia/motor.py`: `ejecutar` recibe `revision: Revision | None = None`; `cargar_datos` copia sus cuatro textos en `DatosContexto` cuando la agenda declara esos contextos; en una agenda con un paso `propuestas`, los turnos de `discusion` y de `propuestas` agregan, en el primer turno de cada agente en ese paso, la sección "Lo dicho en los pasos anteriores:" con los turnos `hablo` de los pasos previos. Tests en `tests/test_motor.py`
- [X] T014 [US1] En `ceremonia/facilitador.py`: en `correr_eslabon`, si es `retrospectiva`, leer la cadena con `validacion.lector.leer_cadena`, medirla con `validacion.metricas.medir` (sin escribir archivos), armar la `Revision` y pasarla a `ejecutar`; cualquier error se anota en `faltantes` y la ceremonia corre igual. En `facilitar`, rechazar la retrospectiva suelta: "La retrospectiva solo corre dentro de la cadena."; test en `tests/test_ceremonia_comando.py`
- [X] T015 [US1] Crear `ceremonias/retrospectiva.yaml`: `nombre: retrospectiva`, `titulo: Retrospectiva de la preparación`, `facilitador: sm`, `participantes: [sm, po, dev-ana, dev-bruno, qe, ta]`, `criterio_entrada: {features: true}`, `contexto: [resumen, metricas, observaciones, archivos]`, `max_turnos: 22`, pasos "Qué salió bien" y "Qué no salió bien" (`ronda_independiente`, los seis), "Qué cambiaríamos" (`discusion`, `max_vueltas: 1`, los seis) y "Cierre" (`cierre`, `sm`). Cada `se_espera`: en pocas líneas, desde el rol, citando `E<n>`, `M<x>` u `O<n>` cuando corresponda, y sin cambiar el tablero. Con test de la agenda real en `tests/test_agendas_cadena.py`: participantes, pasos, facilitador y turnos (FR-002)
- [X] T016 [US1] Agregar `- retrospectiva` a `facilita` en `roles/sm/agente.yaml`
- [X] T017 [US1] Agregar a `ceremonias/cadena.yaml`, después de `planning`, `- {ceremonia: retrospectiva, vuelta: 1}` con un comentario: qué hace, que cuesta de 21 a 45 pedidos al modelo (estimado, sin medir) y que se desactiva comentando la línea
- [X] T018 [US1] Agregar en `tests/guiones/cadena.yaml` (tramo completo) y `tests/guiones/cadena_maliciosa.yaml` las respuestas de los seis agentes para los pasos de la retrospectiva ("Paso: Qué salió bien", "Paso: Qué no salió bien", "Paso: Qué cambiaríamos", "Paso: Cierre"), con textos de prueba propios
- [X] T019 [US1] Actualizar los tests que cargan la cadena real y cuentan ocho eslabones (`tests/test_cadena.py`, `tests/test_cadena_comando.py`, `tests/test_cadena_config.py`, `tests/test_cadena_punta_a_punta.py`, `tests/test_validacion_lector.py`, `tests/test_aprobacion_cadena.py`): nueve, y `planning` sigue siendo el índice 7. Los que arman el `facilita` del SM con su propia lista (`TODAS` o nombres sueltos) para cargar la cadena real suman `retrospectiva`. Los que usan configuración o actas propias no cambian

**Checkpoint**: la cadena con el modelo falso termina con nueve eslabones.

---

## Phase 4: User Story 2 - Propuestas y decisión de la persona (P1)

**Goal**: hasta tres propuestas estructuradas en el acta, que el usuario aprueba o descarta.

**Independent Test**: con una cadena terminada, `ver`, `aprobar`, `descartar` con motivo; `verificar` sigue íntegra y `git status` no muestra cambios en `roles/` ni `ceremonias/`.

**Depende de**: US1.

### Tests

- [X] T020 [P] [US2] Tests en `tests/test_retrospectiva.py` de `leer_propuestas` según `contracts/agenda-y-salida.md`: campos sin distinguir mayúsculas ni acentos, texto en varias líneas, bloque incompleto rechazado, máximo y cantidad fuera, "sin evidencia" sin referencia existente, "no válida" por archivo o dueño no admitido, `Paso`
- [X] T021 [P] [US2] Tests en `tests/test_motor.py` del paso `propuestas`: un turno; una sola corrección si habló y no quedó ninguna; rechazos en `rechazos_motor`; la cadena no se rompe con una respuesta inválida
- [X] T022 [P] [US2] Tests nuevos en `tests/test_propuestas_comando.py` para cada fila de la tabla de `contracts/comandos.md`, más: repetir la misma decisión no escribe otra; la contraria sale 1; el historial queda a nombre del usuario con `intervencion_humana`; ningún archivo de `roles/` ni `ceremonias/` cambia; `equipo verificar` sigue íntegra después de decidir

### Implementación

- [X] T023 [US2] En `ceremonia/acta.py`: dataclass `Propuesta` con los campos de `data-model.md` (`id`, `problema`, `evidencia: list[str]`, `cambio`, `archivo`, `seccion`, `duenio`, `sin_evidencia`, `no_valida: str | None`); en `Corrida`, `propuestas: list[Propuesta] | None = None`, `propuestas_fuera: int = 0` y `faltantes_revision: list[str]`; sección "Propuestas" en `acta.md` solo si `propuestas` no es `None` (estado "pendiente", marcas, cuántas quedaron fuera, qué faltó, o "El equipo no propuso cambios."). Tests en `tests/test_acta.py`
- [X] T024 [US2] En `ceremonia/retrospectiva.py`: `leer_propuestas(texto, maximo, revision) -> (propuestas, rechazos, fuera)` según el contrato; dueños admitidos `sm`, `po`, `ta`, `qe`, `dev`
- [X] T025 [US2] En `ceremonia/motor.py`: ejecutar el paso `propuestas` (turno del responsable con los cuatro bloques vía `siempre`, lo dicho antes, el formato exacto y el máximo), con una corrección como mucho; registrar `no_ejecutado` si se corta; en una agenda con ese paso, `texto_cierre` lista las propuestas en lugar del resultado por story
- [X] T026 [US2] Agregar a `ceremonias/retrospectiva.yaml` `max_propuestas: 3` y el paso "Acciones" (`propuestas`, `responsable: sm`) antes del cierre, y sumar su respuesta en `tests/guiones/cadena.yaml` y `tests/guiones/cadena_maliciosa.yaml` (una propuesta válida con evidencia `E3` y una sin evidencia). Actualizar los pasos esperados en el test de la agenda real de `tests/test_agendas_cadena.py`
- [X] T027 [US2] En `ceremonia/retrospectiva.py`: leer las propuestas de la última corrida del eslabón `retrospectiva` terminado (desde `cadena.json` y `acta.json`), y leer y escribir de forma atómica `actas/<id>/decisiones.json` con el formato de `data-model.md`
- [X] T028 [US2] En `tablero/servicio.py`, `registrar_decision_propuesta(almacen, decision, cadena, corrida, propuesta, motivo)`, igual a `registrar_decision_humana` (acciones `aprobar_propuesta` y `descartar_propuesta`, idempotente por `(corrida, propuesta)`); en `tablero/admin.py`, subcomando `decision-propuesta <aprobar|descartar> <cadena> --corrida --propuesta [--motivo]` con códigos 0, 1 y 10
- [X] T029 [US2] En `equipo/__main__.py`: subcomando `propuestas ver|aprobar|descartar <id_cadena> [P-n] [motivo]` según `contracts/comandos.md`, llamando a `tablero.admin` como `decidir_cadena`; con código 10 escribe `decisiones.json` si faltaba. `aprobar` imprime archivo y sección y recuerda `docs/cambios-validacion.md`
- [X] T030 [US2] En `ceremonia/huellas.py`: excluir `decisiones.json` en `calcular_huellas` y `verificar_huellas`; en `equipo/__main__.py`, `verificar` lo informa aparte: "Ignorado (decisiones del usuario, sin huella; la copia está en el historial): decisiones.json." Tests en `tests/test_huellas_actas.py` y `tests/test_verificar_comando.py`
- [X] T031 [US2] En `equipo/__main__.py`, `_mostrar_resumen_cadena`: si la retrospectiva dejó propuestas, imprimir "N propuestas pendientes: uv run python -m equipo propuestas ver <id>" sin cambiar los códigos de salida

**Checkpoint**: el ciclo completo de proponer y decidir funciona sin modelo real.

---

## Phase 5: User Story 3 - ¿El equipo encuentra lo que ya sabemos? (P1)

**Goal**: M9.a y M9.b según `contracts/metrica-m9.md`.

**Independent Test**: medir una cadena sintética con propuestas que coinciden con actas, solo con métricas, sin evidencia y sin coincidencia.

**Depende de**: US2 (formato de las propuestas).

- [X] T032 [P] [US3] Tests nuevos en `tests/test_metricas_retrospectiva.py`: grupos de términos (uno de cada grupo, sin acentos, principio de palabra; los de 3 letras o menos, palabra entera); M9.a y M9.b disjuntas; una debilidad sostenida de las dos formas cuenta solo en M9.a; sin evidencia no cuenta; "sin datos" sin retrospectiva o en cadenas anteriores; las dos definiciones traen el texto de la diferencia; `validacion/debilidades.yaml` tiene exactamente las filas de `docs/debilidades-agentes.md` cuyo estado no es "no es un defecto", cada una con dos grupos o más
- [X] T033 [US3] Crear `validacion/debilidades.yaml`: para D1–D13 y D15–D21, grupos de términos sacados solo de las columnas "Qué se vio" y "Qué se cambia" (por ejemplo, D5: `[definition of ready, dor]` y `[en bloque, sin verificar, formulari]`). Commitearlo antes de cualquier corrida real y no ajustarlo después de verla
- [X] T034 [US3] En `validacion/metricas.py`: `m9a` y `m9b` con `aproximacion=True`, meta informativa en `METAS`, las definiciones con los textos literales de "La diferencia, como la dice el informe" del contrato, el detalle del contrato, y ambas al final de `METRICAS`
- [X] T035 [US3] Actualizar `tests/test_informe.py` (sumar `M9.a` y `M9.b` a `IDS`, 12 → 14 métricas, 6 → 8 "Aproximación:") y `tests/test_medir_comando.py` (12 → 14)
- [X] T036 [US3] M5 sin la retrospectiva (FR-023): en `validacion/metricas.py`, `m5` excluye el eslabón `retrospectiva` y su definición lo dice; en `validacion/informe.py`, `armar_informe` suma `retrospectiva: {respuestas_cortadas, bloques_recortados}` (`null` si no la hay) y `armar_markdown` lo muestra en "Contexto de la retrospectiva (no entra en M5)", según `contracts/metrica-m9.md`. Tests en `tests/test_metricas_procesos.py` y `tests/test_informe.py`: con recorte solo en la retrospectiva, M5 da 0 y el informe lo muestra aparte; en una cadena anterior M5 da lo mismo que antes

**Checkpoint**: `equipo medir` sobre una cadena vieja muestra M9.a y M9.b "sin datos" y lo demás igual.

---

## Phase 6: User Story 4 - Todo sigue funcionando (P1)

**Goal**: demo, recorridos, integridad y sala limpia con el eslabón nuevo, y sin él.

**Independent Test**: demo sin clave en verde; con la línea comentada, ocho eslabones y el mismo final.

**Depende de**: US1 y US2.

- [X] T037 [P] [US4] Test en `tests/test_cadena_punta_a_punta.py`: con la línea de `retrospectiva` quitada de `cadena.yaml` (en la copia del test), la cadena termina con ocho eslabones, sin propuestas ni contexto nuevo
- [X] T038 [P] [US4] Test en `tests/test_sala_limpia.py`: `ceremonias/retrospectiva.yaml` entra en la revisión, y ningún archivo de `roles/` ni `ceremonias/` menciona `debilidades` (FR-014)
- [X] T039 [US4] En `scripts/recorrido_cadena.py`: sumar `retrospectiva` a las agendas que valida antes de empezar si `cadena.yaml` la incluye, y la comprobación "La retrospectiva dejó su sección de propuestas"; ajustar `tests/test_recorridos_lectura.py` y `tests/test_correr_experimento.py` si cuentan eslabones
- [X] T040 [US4] Correr `uv run python scripts/demo_sin_clave.py` y comprobar nueve eslabones; corregir lo que falle

---

## Phase 7: User Story 5 - Documentación y gobierno (P1)

**Goal**: el ciclo PDCA explicado y la persona a cargo en Act.

**Independent Test**: cada punto de FR-015 a FR-018 y FR-022 está escrito.

**Depende de**: US1 a US3.

- [X] T041 [US5] Tests en `tests/test_gobierno_ia.py`: el README tiene las cuatro etapas y dice que la persona decide (FR-015); las filas MEASURE 3 y MANAGE 4 de `docs/gobierno-ia.md` nombran la retrospectiva y MANAGE 4 sigue "Parcial" (FR-016); la ficha explica aprobar, descartar y desactivar (FR-017); `docs/diseno.md` marca hecha la retrospectiva de la preparación y deja la del sprint en el segundo kit (FR-018); R-06 nombra `decisiones.json` (FR-022); el comentario de la retrospectiva en `ceremonias/cadena.yaml` dice el costo en pedidos (FR-001); y las dependencias de `pyproject.toml` son las mismas de antes de esta spec (FR-021)
- [X] T042 [P] [US5] `README.md`: en "Qué es" o "Cómo fluye", en lenguaje simple, que la retrospectiva cierra el ciclo PDCA, la tabla Plan/Do/Check/Act de `spec.md`, que en Act el equipo propone y la persona decide; la retrospectiva en el diagrama de la cadena; comandos `propuestas`
- [X] T043 [P] [US5] `docs/gobierno-ia.md`: sumar la retrospectiva como evidencia en las filas MEASURE 3 y MANAGE 4 y en el principio de confiabilidad, sin cambiar ningún estado (MANAGE 4 sigue "Parcial")
- [X] T044 [P] [US5] `docs/ficha-del-sistema.md`: qué hace la ceremonia, cómo aprobar o descartar propuestas y cómo desactivarla; en límites, que el equipo ve un resumen de sus actas y no la conversación completa
- [X] T045 [P] [US5] `docs/registro-de-riesgos.md`, fila R-06, columna "Riesgo residual": agregar que `decisiones.json` no tiene huella, así que la verificación no detecta si se lo altera, y que la copia a prueba de alteraciones es la del historial mientras no se vacíe el tablero
- [X] T046 [P] [US5] `docs/diseno.md`: la retrospectiva de la preparación hecha (spec 010), la del sprint sigue en el segundo kit, Jira sin número y la métrica de "Feature verificada" sin número asignado (ya no M9)
- [X] T047 [P] [US5] `CLAUDE.md`: el comando `equipo propuestas`, la retrospectiva en el alcance y la lista de specs
- [X] T048 [US5] `docs/cambios-validacion.md`, como en la 008 y la 009: una fila por cada fase con código (Foundational a US4), con sus archivos, debilidad `ninguna`, métrica `revisión` (el test no admite M9.a ni M9.b) y el commit real de la fase; sumar al pie que la 010 es una función nueva y la comprueban sus tests. Correr `uv run pytest tests/test_cambios_validacion.py tests/test_gobierno_ia.py`

---

## Phase 8: Cierre

- [X] T049 Correr `uv run pytest` (suite completa) y `uv run ruff check .`, corregir lo que falle y actualizar en `CLAUDE.md` la cantidad de tests. Comprobar que `git diff 3feb07f -- pyproject.toml uv.lock` no muestra nada (FR-021)
- [X] T050 Seguir `specs/010-retrospectiva-preparacion/quickstart.md` sin modelo (decidir propuestas, `verificar`, desactivada)
- [X] T051 Commit y pedirle al usuario que pruebe según los criterios de aceptación (constitución, flujo de trabajo)
- [X] T052 Corrida real, **con el visto bueno del usuario** (gasta cuota; solo plan gratuito): `uv run python scripts/correr_experimento.py`, con `validacion/debilidades.yaml` ya commiteado; después `equipo medir` y `equipo propuestas ver`
- [X] T053 `docs/informe-validacion.md`: la corrida de T052, M9.a y M9.b con su diferencia, la lectura a mano de cada coincidencia y su acta, SC-004 cumplido o no, los pedidos usados contra 500 (SC-007) y los turnos de la retrospectiva
- [X] T054 Claude exporta la spec al repo público y confirma que el CI de main queda en verde (SC-006)

---

## Dependencias

```text
Setup → Foundational → US1 → US2 → US3
                              └──→ US4
                       US1..US3 → US5 → Cierre
```

Las historias no son independientes entre sí: US2 necesita la ceremonia y US3 necesita las propuestas.

## En paralelo

- Foundational: T002 y T003.
- US1: T007, T008 y T009 (tests en archivos distintos).
- US2: T020, T021 y T022.
- US4: T037 y T038.
- US5: T042 a T047, después de T041.

## Estrategia

1. **MVP**: Phases 1 a 3. La ceremonia corre y deja su acta, sin propuestas estructuradas.
2. US2 agrega lo que la persona usa; US3, la medición; US4 y US5 cierran.
3. La corrida real va al final, una sola vez, con la métrica ya fijada.
