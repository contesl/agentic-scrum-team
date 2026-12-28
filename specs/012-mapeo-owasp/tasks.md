---

description: "Tareas de la spec 012: mapeo a OWASP"
---

# Tasks: Mapeo a OWASP (LLM y agentes)

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/formato-mapeo.md](contracts/formato-mapeo.md), [quickstart.md](quickstart.md)

**Tests**: se piden por la spec (FR-011, FR-012) y por la regla de la constitución (prueba con proveedor falso para todo cambio de código).

**Formato**: `- [ ] T### [P?] [US?] Descripción con ruta`. `[P]` = se puede hacer en paralelo (archivos distintos, sin dependencias abiertas).

**Decisiones de la persona (28/12/2026)**: se cierran H1 y H4 y se suman las pruebas chicas de H2 y H5; H7, H3, H8 y H9 quedan como residual; H6 es "No aplica". H1 empieza por una prueba que demuestre el hueco y **la implementación se detiene ahí** hasta que la persona vea el resultado.

## Phase 1: Preparación

- [x] T001 Anotar en `docs/cambios-validacion.md` el formato de fila vigente (archivo, debilidad que ataca, métrica que lo comprueba, commit) leyendo las filas existentes, para reutilizarlo en T012, T017 y T021

## Phase 2: Prerrequisito de H1 (bloquea todo lo demás) 🛑

**Objetivo**: demostrar el hueco antes de tocar código. Sin cambiar `agente/` ni `tablero/`.

- [x] T002 Leer `ceremonia/cadena.py`, `agente/bucle.py` y `agente/servidor_a2a.py` para fijar por dónde llega una acción `cadena: aprobar` o `rechazar` desde un mensaje A2A hasta la cadena en pausa, y anotar el hallazgo en `specs/012-mapeo-owasp/research.md` (sección "H1: recorrido de aprobar")
- [x] T003 Escribir en `tests/test_a2a_sin_credencial.py` la prueba que **demuestra** el hueco: con el agente que corre la cadena levantado con el proveedor falso (fixture `levantar_agente` de `tests/conftest.py`) y una cadena en pausa antes del Sprint Planning, un POST A2A **sin** `Authorization` y con metadata `cadena: aprobar` (y otra con `rechazar`) es aceptado y cambia el estado de la cadena. La prueba afirma el comportamiento **deseado** (el pedido sin credencial se rechaza), así que debe **fallar** hoy
- [x] T004 Correr solo `uv run pytest tests/test_a2a_sin_credencial.py` y registrar el resultado literal (qué falló y por qué) en `specs/012-mapeo-owasp/research.md`
- [x] T005 🛑 **PARAR y mostrar a la persona** si la prueba demostró el hueco. Seguir con la Phase 3 solo si lo demostró; si no (por ejemplo, el pedido llega a la acción pero la cadena no cambia de estado, o el recorrido pide algo más), avisar antes de seguir

**Checkpoint**: la prueba de T003 falla por la razón correcta.

## Phase 3: User Story 2 - Cerrar los huecos chicos (Priority: P2, primero por dependencia)

**Meta**: H1 (versión mínima) y H4 cerrados, con las pruebas chicas de H2 y H5. Va antes del documento porque el mapeo cita su resultado.

**Prueba independiente**: cada hueco tiene su prueba, que falla sin el control y pasa con él; cada uno con su fila en `docs/cambios-validacion.md`.

### H1: clave de A2A por levantada

- [x] T006 [US2] Definir en `tablero/claves.py` (junto a `NOMBRE_VARIABLE_AGENTE`) el nombre de la variable de entorno de la clave de A2A y una función que genera la clave, con nombres en español sin acentos
- [x] T007 [US2] Hacer que `equipo/lanzador.py` genere una clave de A2A por levantada y la entregue por el entorno de cada proceso de agente, sin escribirla en disco, actas ni logs (como la spec 008)
- [x] T008 [US2] Exigir en `agente/servidor_a2a.py` (`crear_app`) un `Authorization: Bearer <clave>` en todo POST al agente, con comparación en tiempo constante; responder en español "no autenticado" sin revelar la clave; la tarjeta del agente (`create_agent_card_routes`) queda pública
- [x] T009 [US2] Hacer que `agente/cliente_a2a.py` y `agente/__main__.py` lean la clave del entorno y la envíen en cada consulta entre agentes
- [x] T010 [US2] Hacer que los comandos `equipo` que escriben a un agente (`cadena`, `ceremonia`, `mensaje`) tomen la clave de la levantada y la envíen; revisar que `equipo cadena aprobar` y `rechazar` sigan funcionando (spec 009)
- [x] T011 [US2] Ajustar `tests/conftest.py` y las pruebas existentes que hablan A2A (`tests/test_agente_a2a.py`, `tests/test_aprobacion_cadena.py`, `tests/test_cadena_comando.py`) para que usen la clave; la prueba de T003 debe pasar a verde y debe haber otra que compruebe que **con** la clave correcta el pedido llega
- [x] T012 [P] [US2] Agregar en `tests/test_claves_no_se_filtran.py` el caso de la clave de A2A (no llega a actas, logs ni salida)
- [x] T013 [US2] Fila de H1 en `docs/cambios-validacion.md` (archivos, debilidad, métrica, commit) y nota del residual: el remitente sigue autodeclarado

### H4: largo máximo en los textos del tablero

- [x] T014 [US2] Medir el largo máximo de los campos de texto de las stories en las actas publicadas, sin modelo (`actas/`), y fijar un tope generoso; anotarlo en `specs/012-mapeo-owasp/research.md` (H4)
- [x] T015 [US2] Escribir primero en `tests/test_reglas.py` la prueba que demuestra que hoy un texto enorme se acepta (debe fallar) y la de que un texto dentro del tope se acepta
- [x] T016 [US2] Agregar el tope de largo a los campos de texto en `tablero/reglas.py` (`validar_valor` y los puntos de entrada de `crear_story` y `crear_registro` en `tablero/servicio.py`), con mensaje en español
- [x] T017 [US2] Fila de H4 en `docs/cambios-validacion.md`

### Pruebas chicas de H2 y H5

- [x] T018 [P] [US2] Prueba en `tests/test_topes_de_corrida.py` de que toda agenda de `ceremonias/*.yaml` declara `max_turnos` y todo eslabón de `ceremonias/cadena.yaml` es coherente con ese tope, y que calcula el techo de turnos de la cadena (H2)
- [x] T019 [P] [US2] Prueba en `tests/test_inventario_herramientas.py` que fija las herramientas del tablero por rol (sin ninguna que ejecute código, comandos ni lea archivos), para que sumar una obligue a revisar el mapeo (H5)
- [x] T020 [US2] Filas de H2 y H5 en `docs/cambios-validacion.md`

**Checkpoint**: `uv run pytest -m "not lento"` en verde.

## Phase 4: User Story 1 - Documento de mapeo (Priority: P1)

**Meta**: `docs/seguridad-owasp.md` con tres tablas de diez filas, según [contracts/formato-mapeo.md](contracts/formato-mapeo.md).

**Prueba independiente**: la prueba de la Phase 5 pasa con el documento.

- [x] T021 [US1] Volver a abrir las páginas oficiales y copiar los nombres de cada lista; armar el encabezado de `docs/seguridad-owasp.md` con "autoevaluación", enlaces, "consultada el 28/12/2026", fechas de publicación, la anomalía del botón de descarga 2026 (enlaza al documento descargable de 2025) y la nota de MCP (documento vivo sin versión)
- [x] T022 [US1] Abrir y leer cada evidencia citada por la entrada (`tests/test_entrada_maliciosa.py`, `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`, `docs/datos-y-retiro.md`, `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `uv.lock` y `.github/workflows/ci.yml`, `ceremonia/acta.py`, `ceremonia/observaciones.py`, la negativa de `cadena iniciar` con el tablero usado) y anotar en `specs/012-mapeo-owasp/research.md` qué prueba cada una; lo que no pruebe lo que se afirma pasa a "Parcial"
- [x] T023 [US1] Escribir la tabla de la lista LLM 2026 (LLM01 a LLM10) en `docs/seguridad-owasp.md`, con la nota de LLM08 sobre *System Prompt Leakage* de 2025, sin afirmar renombre
- [x] T024 [US1] Escribir la tabla de agentes 2026 (ASI01 a ASI10), con H1 documentado como **hallazgo del mapeo: encontrado, demostrado y cerrado**, y el remitente autodeclarado como residual
- [x] T025 [US1] Escribir la tabla de MCP Top 10 (MCP01 a MCP10) con el mismo formato
- [x] T026 [US1] Para cada "Parcial" o "No cubierto" (H1 residual, H2, H3, H7 con el escaneo de dependencias en el CI como próximo paso, H8, H9), agregar su fila `R-12` en adelante en `docs/registro-de-riesgos.md` (sin copiar R-03 ni R-04) y citarla en la columna Residual; H6 y H5 van como "No aplica en este alcance" con su condición
- [x] T027 [P] [US1] Enlace cruzado desde `docs/gobierno-ia.md` (sección "Documentos de gobierno") hacia `docs/seguridad-owasp.md`, sin duplicar tablas

## Phase 5: User Story 3 - Prueba de coherencia (Priority: P2)

**Meta**: que el mapeo no se desfase en silencio.

- [x] T028 [US3] Escribir `tests/test_seguridad_owasp.py` según el contrato: diez IDs por lista sin faltantes ni repetidos; siete columnas; estado válido; evidencia obligatoria salvo "No aplica"; archivos citados existentes; cada Parcial/No cubierto con un `R-nn` existente; sin "cumple" ni "certificado"; fecha, enlace y "consultada el 28/12/2026" por lista; enlaces a gobierno y registro. Reutiliza el análisis de tablas de `tests/test_gobierno_ia.py`
- [x] T029 [US3] Agregar pruebas de falla en el mismo archivo (SC-004): sobre una copia del documento en memoria, quitar un ID, usar un estado inválido, citar un archivo inexistente, escribir "cumple" y quitar la fecha; cada una debe hacer fallar la comprobación

## Phase 6: User Story 4 - Vitrina y README (Priority: P3)

- [x] T030 [US4] Reemplazar `<!-- lugar previsto: entregables de la spec 012 -->` en `README.md` por el enlace a `docs/seguridad-owasp.md`
- [x] T031 [US4] Sumar OWASP al párrafo "Gobierno por diseño para agentes de IA" de `README.md`: "mapeados a Responsible AI, al NIST AI RMF, al EU AI Act y a las listas de riesgos de OWASP para LLM y agentes", sin agrandarlo de forma apreciable
- [x] T032 [US4] Ajustar `tests/test_vitrina.py` (hoy prohíbe mencionar OWASP y exige el lugar previsto) para admitir el enlace y la mención, manteniendo la prohibición de promesas de cumplimiento
- [x] T033 [P] [US4] Actualizar `docs/ficha-del-sistema.md` (una mención del mapeo y de la clave de A2A) y `CLAUDE.md` (estructura, spec 012, recuento de pruebas con `scripts/contar_pruebas.py`)

## Phase 7: Cierre

- [x] T034 `uv run ruff check`, `uv run pytest -m "not lento"` y `uv run pytest` en verde, sin `--modelo-real`
- [x] T035 `uv run python scripts/correr_experimento.py` con el proveedor falso, con DEMO OK
- [x] T036 Informe corto de la spec en `docs/informe-validacion.md` o `docs/cambios-validacion.md` con H1 como hallazgo del mapeo (encontrado, demostrado, cerrado) y la lista de residuales
- [ ] T037 Revisar `git status`: nada de `.env`, claves ni datos en lo commiteado; commits con el mensaje de la spec; al cerrar, exportar a main y revisar el CI (acuerdo del proyecto)
- [x] T038 Anotar como última tarea futura la traducción del documento al inglés (fuera de alcance de esta spec)

## Dependencias y orden

- Phase 1 → Phase 2 → 🛑 decisión de la persona → Phase 3.
- Phase 3 antes de Phase 4 (el mapeo cita su resultado); dentro de Phase 3, H1 (T006–T013) en orden; H4 (T014–T017) y H2/H5 (T018–T020) no dependen de H1.
- Phase 5 depende de Phase 4. Phase 6 depende de Phase 4 (el enlace) y T032 de T031. Phase 7 al final.

## Paralelo

- Con H1 hecho: T014–T017 (H4), T018 y T019 pueden correr en paralelo con T012.
- T027 y T033 son independientes entre sí.

## Estrategia

1. Phase 1 y 2: demostrar H1 y **parar**.
2. Con la aprobación: Phase 3 y las demás en el orden de arriba.
3. MVP de valor: Phase 4 + Phase 5 (documento y prueba); H1 es lo más importante en seguridad.

## Resumen

38 tareas: Phase 1: 1; Phase 2: 4; US2: 15; US1: 7; US3: 2; US4: 4; cierre: 5. Todas con ruta de archivo.
