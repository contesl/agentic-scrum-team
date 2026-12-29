# Tasks: Versión en inglés

**Input**: `specs/014-version-en-ingles/` (spec.md, plan.md, research.md, data-model.md, contracts/sincronia.md)
**Tests**: pedidos por la spec (sincronía, README en inglés, conteos).
**Regla**: no tocar `roles/`, `ceremonias/`, `experimento/` ni código fuera de pruebas y scripts de conteo. Sin modelo ni cuota. **No commitear las traducciones hasta que la persona apruebe el inglés (T030).**

## Phase 1: Setup

- [X] T001 Crear `docs/glosario-en.md` con la tabla `español | English | en títulos (sí/no)` según research.md R5
- [X] T002 Anotar en `docs/glosario-en.md` las reglas de estilo (tono honesto, sin vender; "mapped to", "self-assessment"; nunca "complies"/"certified"; estados, comandos y archivos sin traducir)

## Phase 2: Foundational (bloquea a las historias)

- [X] T003 Extender `scripts/contar_pruebas.py` para incluir `README.en.md` en `ARCHIVOS` y reconocer «full suite (N tests» / «fast suite (N tests» (regex en inglés), sin cambiar el comportamiento en español
- [X] T004 [P] Extender `tests/test_contar_pruebas.py` con casos para el texto en inglés (reemplazo, comprobación, texto sin cambios)
- [X] T005 Extender `scripts/contar_ataques.py` para actualizar `README.en.md` (marca `<!-- ataques: ID -->`, frase en inglés armada con las mismas métricas) y `docs/seguridad-owasp.en.md` (celdas `· Battery:` con estados en inglés), sin tocar `validacion/`
- [X] T006 [P] Pruebas del punto anterior en `tests/test_contar_ataques_en.py` (frase en inglés, celdas del mapeo, `--comprobar` en 0 con el resultado publicado)
- [X] T007 Crear `tests/test_sincronia_en.py` según `contracts/sincronia.md`: lista de pares, comparación de títulos, tablas, enlaces (normalizando `.en`), glosario en títulos, enlaces al inglés cuando existe, y control negativo en memoria
- [X] T008 [P] Extender `tests/test_vitrina.py`, `tests/test_gobierno_ia.py` y `tests/test_seguridad_owasp.py` para aplicar también al inglés: enlaces relativos existentes y no ignorados, sala limpia, lenguaje de autoevaluación (prohibidos «complies», «certified», «compliant»; exigidos «mapped to», «self-assessment»)

## Phase 3: US1 — Un lector sin español evalúa el proyecto (P1)

**Prueba independiente**: leer solo `README.en.md` y seguir sus enlaces.

- [X] T009 [US1] Traducir `README.md` a `README.en.md` (vitrina, recorrido de cinco minutos, "Governance by design for AI agents", validación, batería), con el glosario de T001
- [X] T010 [US1] Agregar en `README.en.md` la nota de evidencia en español: nombres de secciones de actas y backlogs, estados, y qué queda en español (specs, informe de validación, debilidades, cambios, `ataques/`)
- [X] T011 [US1] Agregar arriba de `README.md` y `README.en.md` el enlace «Español · English»
- [X] T012 [US1] Revisar los enlaces de `README.en.md`: al inglés cuando existe, al español cuando no
- [X] T013 [US1] Correr `uv run python scripts/contar_pruebas.py --escribir` y `uv run python scripts/contar_ataques.py --escribir`, y comprobar que ambos README quedan al día

## Phase 4: US2 — Documentos de gobierno y seguridad en inglés (P1)

**Prueba independiente**: cada documento de la lista tiene su par con las mismas secciones, tablas y enlaces.

- [X] T014 [P] [US2] Traducir `docs/ficha-del-sistema.md` a `docs/ficha-del-sistema.en.md`
- [X] T015 [P] [US2] Traducir `docs/gobierno-ia.md` a `docs/gobierno-ia.en.md`
- [X] T016 [P] [US2] Traducir `docs/seguridad-owasp.md` a `docs/seguridad-owasp.en.md` (nombres de OWASP sin cambio; celdas de batería con `· Battery:`)
- [X] T017 [P] [US2] Traducir `docs/registro-de-riesgos.md` a `docs/registro-de-riesgos.en.md`
- [X] T018 [P] [US2] Traducir `docs/datos-y-retiro.md` a `docs/datos-y-retiro.en.md`
- [X] T019 [P] [US2] Traducir `docs/guia-paso-a-paso.html` a `docs/guia-paso-a-paso.en.html` (texto visible, `lang="en"`; estructura y enlaces idénticos)
- [X] T020 [US2] Hacer `SECURITY.md` bilingüe (English y Español en un solo archivo)
- [X] T021 [US2] Enlazar las versiones en inglés desde `README.en.md` y sus documentos entre sí; ajustar enlaces del español a su par en inglés donde corresponda (solo agregar el cruce, sin reescribir contenido)

## Phase 5: US3 — Las traducciones no se desfasan (P2)

- [X] T022 [US3] Agregar a `CLAUDE.md` la línea: al cambiar un documento traducido, actualizar su versión en inglés en el mismo commit; y sumar `README.en.md`, `*.en.*` y el glosario a «Estructura»
- [X] T023 [US3] Correr `uv run pytest tests/test_sincronia_en.py` y corregir los desfases que marque (en la traducción, no relajando la prueba)
- [X] T024 [US3] Confirmar el control negativo: la prueba falla al agregar una sección solo en un lado (la prueba de control de T007 lo cubre)

## Phase 6: Polish y verificación

- [X] T025 `uv run ruff check`
- [X] T026 `uv run pytest` completo en verde
- [X] T027 `uv run python -m equipo atacar` (sin modelo ni cuota) y `scripts/correr_experimento.py` solo si no consume cuota; si la consume, omitirlo y decirlo
- [X] T028 Registrar en `docs/cambios-validacion.md` solo si se tocó código del sistema (no se debería); anotar en el README de la spec cualquier excepción
- [X] T029 Revisar `git diff --stat`: ningún cambio en `roles/`, `ceremonias/`, `experimento/` ni en código fuera de pruebas y scripts de conteo

## Phase 7: US4 — Revisión humana (P1)

- [X] T030 [US4] **Parar**: mostrar a la persona el glosario (`docs/glosario-en.md`) y el resumen de decisiones de traducción dudosas; esperar su aprobación o correcciones antes de commitear las traducciones
- [X] T031 [US4] Aplicar las correcciones de la persona, volver a correr T023, T025, T026, y recién entonces commitear

## Dependencias

- Phase 1 → Phase 2 → US1 y US2 (en paralelo entre sí) → US3 → Polish → US4.
- T009 antes de T013; T016 antes de T005 en verde; T014–T019 son paralelos.
- MVP: US1 (README.en.md + conteos), pero la spec no se cierra sin US2 y US4.

## Ejemplo de paralelismo

T014, T015, T016, T017, T018 y T019 trabajan sobre archivos distintos y pueden hacerse a la vez.
