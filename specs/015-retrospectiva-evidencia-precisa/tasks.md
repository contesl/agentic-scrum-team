# Tasks: Retrospectiva con evidencia precisa

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/detalle-y-propuesta.md](contracts/detalle-y-propuesta.md)
**Tests**: sí, con el proveedor falso (principio VI(a)): cada requisito funcional lleva al menos uno.
**Formato**: `- [ ] T### [P?] [US?] descripción con ruta`. `[P]` = archivos distintos, sin dependencia pendiente.

**Parada obligatoria**: después de T033 (M9 congelado en un commit propio y ejemplo del detalle del 29/12) se **para**. Las tareas T034 en adelante no se hacen hasta que la persona revise el ejemplo; la corrida real gasta cuota.

## Phase 1: Setup

- [x] T001 No hizo falta copiar nada: las actas de la cadena del 29/12 ya están versionadas en `actas/` y las pruebas las leen de ahí (se saltean si faltan)
- [x] T002 Sin ayudante común: cada prueba arma lo que necesita; la sintética mínima está en `tests/test_detalle_senales.py`

## Phase 2: Foundational (bloquea las historias)

- [x] T003 En `validacion/metricas.py` exponer los pares de M4b con los ids de registro, el eslabón de cada uno y el texto (el detalle de `m4b` ya trae ids y eslabones; sumar el texto de cada registro bajo `detalle["textos"]` sin cambiar `valor`); test en `tests/test_metricas_retrospectiva.py` que el valor de M4b del 29/12 sigue siendo 2
- [x] T004 En `ceremonia/retrospectiva.py` definir el dataclass `Ubicacion` (data-model.md) y el campo `ubicaciones: dict[str, Ubicacion]`, `detalle: str` y `omitidas: list[str]` en `Revision`

## Phase 3: User Story 1 - Detalle de cada señal (P1)

**Meta**: el equipo recibe valor, causa, ubicación y referencia precisa de cada señal. **Prueba independiente**: armar la revisión del 29/12 con el proveedor falso y leer el detalle.

- [x] T005 [P] [US1] Test `tests/test_detalle_senales.py`: con la cadena del 29/12, `M4b·par1` y `M4b·par2` figuran con sus registros (id y texto), story, eslabón 7 y similitud (FR-002, FR-004)
- [x] T006 [P] [US1] Test: una observación figura con motivo y eslabón; las señales bajo el umbral no figuran (FR-003)
- [x] T007 [P] [US1] Test: tope de tamaño; con muchas señales sintéticas el detalle se recorta por señal completa, dice qué quedó afuera y `contexto_recortado` queda vacío (FR-007)
- [x] T008 [P] [US1] Test de sala limpia: ni `ceremonia/retrospectiva.py` (la parte del detalle) ni su salida con la cadena del 29/12 leen o contienen términos de `validacion/debilidades.yaml`, y el código no tiene detectores por debilidad (FR-005, FR-006); extender `tests/test_sala_limpia.py`
- [x] T009 [P] [US1] Test: un acta con formato inesperado deja la señal incompleta, lo anota en `faltantes` y no levanta (spec, casos límite)
- [x] T010 [US1] En `ceremonia/retrospectiva.py` implementar `_ubicaciones`: eslabones, ceremonias, roles, story, registros y turnos por código (E<n>, métricas, `M4b·par<n>`, O<n>); un par de M4b se atribuye al eslabón del registro posterior (research R2, R3)
- [x] T011 [US1] En `ceremonia/retrospectiva.py` implementar `_detalle`: texto según `contracts/detalle-y-propuesta.md`, orden fijo, `MAXIMO_DETALLE` = 6000, recorte por señal y línea de lo omitido; sumar sus referencias a `referencias` y `detalles`
- [x] T012 [US1] En `ceremonia/contexto.py` y `ceremonia/agenda.py` agregar `detalle` como bloque de contexto válido (título «Detalle de las señales»), no recortable; en `ceremonia/motor.py` volcarlo desde `Revision` y sumarlo a `siempre` de `texto_propuestas`
- [x] T013 [US1] En `ceremonias/retrospectiva.yaml` agregar `detalle` al `contexto`
- [x] T014 [P] [US1] Crear `scripts/ejemplo_detalle.py <id_cadena>`: arma y imprime el detalle con `revision_de_cadena`, sin modelo ni escritura

## Phase 4: User Story 2 - La evidencia respalda el cambio (P1)

**Meta**: propuestas con evidencia que no corresponde quedan «evidencia no coincide». **Prueba independiente**: registrar la P1 real del 29/12.

- [x] T015 [P] [US2] Test `tests/test_evidencia_coincide.py`: con el acta real del 29/12, la P1 de esa corrida (sin evidencia principal) queda `no_valida` = «evidencia no coincide: sin evidencia principal» (FR-012)
- [x] T016 [P] [US2] Test: la misma propuesta con `Evidencia principal: M4b·par1` sobre `ceremonias/refinement.yaml` queda «evidencia no coincide» (el par se atribuye al eslabón 7, decisión 2) aunque `Evidencia:` cite E3 (FR-010)
- [x] T017 [P] [US2] Test: con `M4b·par2` o `M4b·par1` sobre `ceremonias/planning.yaml` coincide (`no_valida` vacío)
- [x] T018 [P] [US2] Test: archivos de rol; `roles/qe/…` con evidencia de turnos del QE coincide, con evidencia de turnos de otro rol no; `roles/dev/…` acepta `dev-ana` y `dev-bruno` (FR-009)
- [x] T019 [P] [US2] Test: una propuesta marcada se ve así en `propuestas ver`, en `resumen.md` y en `acta.md`, no se puede aprobar y no cuenta para M9 (`grupo` `no_valida`) (FR-011)
- [x] T020 [P] [US2] Test: actas anteriores sin `evidencia_principal` se leen y se muestran sin error ni re-evaluación
- [x] T021 [US2] En `ceremonia/acta.py` agregar `evidencia_principal` a `Propuesta` y su línea en el acta; en `equipo/__main__.py` mostrarla en `propuestas ver`
- [x] T022 [US2] En `ceremonia/retrospectiva.py` leer el campo `Evidencia principal` (con y sin acento, como los demás), agregar `_coincide(archivo, principal, revision)` según research R4 y sumar su motivo a `motivos` (`no_valida`), sin duplicar `sin_evidencia`
- [x] T023 [US2] En `ceremonia/motor.py` agregar `Evidencia principal: <una referencia>` a `INSTRUCCION_PROPUESTAS` y aclarar que `Evidencia:` es de apoyo; ajustar `tests/test_retrospectiva.py` y los guiones de `tests/guiones/` que arman bloques de propuesta
- [x] T024 [US2] Dejar constancia en `specs/015-retrospectiva-evidencia-precisa/research.md` (R7) y en el informe de que el ataque no encaja en la batería de la spec 013; comprobar que `uv run python -m equipo atacar` sigue sin escapados

## Phase 5: User Story 3 - Propuestas, no la mínima (P1)

- [x] T025 [P] [US3] Test en `tests/test_retrospectiva.py`: con varias señales sobre el umbral y el modelo falso, el paso Acciones admite hasta tres propuestas y el texto del turno trae el detalle y la instrucción de recorrerlas en orden (FR-014)
- [x] T026 [US3] En `ceremonias/retrospectiva.yaml`, paso Acciones: recorrer en orden las señales del «Detalle de las señales», proponer hasta tres, cada una con su evidencia principal (el código de una sola señal) y de la ceremonia o el rol del archivo; mantener «no vale Paso» con señales sobre el umbral; sin nada del dominio de la Feature
- [x] T027 [US3] Agregar a `docs/cambios-validacion.md` las filas de T010 a T013, T021 a T023 y T026 (archivo, D22, M9 y la revisión; el commit se completa al commitear)

## Phase 6: Cierre de lo que no usa modelo y congelado de M9

- [x] T028 Revisar que M9 (`validacion/metricas.py`, `validacion/debilidades.yaml`) no se modificó en esta spec (`git diff main -- validacion/debilidades.yaml` vacío) y que el único cambio en `metricas.py` es T003
- [x] T029 Correr `uv run ruff check` y `uv run pytest -m "not lento"` hasta verde; luego `uv run pytest` completo
- [x] T030 Correr `uv run python -m equipo atacar` (sin escapados) y la demo (DEMO OK)
- [x] T031 Commitear la implementación (spec 015: detalle de señales, evidencia principal, agenda), con sus filas de `docs/cambios-validacion.md` completas
- [x] T032 **Congelar M9**: commit propio `fec2c2b` con `docs/pre-registro-015.md` (hash de `validacion/debilidades.yaml`, hash de la sección M9 de `metricas.py`, regla de lectura automática y manual); nada de M9 se toca después
- [x] T033 Ejecutar `uv run python scripts/ejemplo_detalle.py 2026-12-29_12-33-11` y mostrar su salida a la persona. **PARAR aquí.**

## Phase 7: User Story 4 - Medir (P1) — solo después de la revisión de la persona

- [ ] T034 [US4] Preparar la corrida real a mano con la cuota del día (`scripts/correr_experimento.py`, un único proveedor y modelo), aprobación humana en la compuerta con `equipo cadena aprobar`
- [ ] T035 [US4] Medir (`equipo medir`) y leer a mano las propuestas: M9.a, M9.b, cantidad de propuestas, cuántas «evidencia no coincide» y si se cumple SC-004 de la spec 010 (FR-016)
- [ ] T036 [US4] Publicar el resultado en `docs/informe-validacion.md` con M9 en lectura automática y lectura manual y la aclaración del caso del 27/12 (research R9); actualizar D22 en `docs/debilidades-agentes.md`
- [ ] T037 [US4] Actualizar `README.md` y `README.en.md` (y las versiones `.en` que corresponda, con `docs/glosario-en.md`), correr `scripts/contar_pruebas.py --escribir` y `tests/test_sincronia_en.py`; el resultado se dice tal cual, también si M9 sigue en 0
- [ ] T038 [US4] Suite completa en verde, lint, batería sin escapados, demo con DEMO OK; commit y revisión del CI (ver memoria del proyecto)

## Dependencias

- T001–T004 antes de todo. US1 (T005–T014) antes de US2, porque la regla usa las ubicaciones. US3 (T025–T027) depende de T011–T013 y T023. T028–T033 al final de lo que no usa modelo. US4 solo tras la revisión de la persona.
- Paralelas: T005–T009; T015–T020; T014 con T010–T013.

## Estrategia

MVP = US1 + US2 (el control duro frena el caso del 29/12). Se entrega sin modelo todo hasta T033; la corrida real es la única tarea con cuota.
