---
description: "Tareas de la spec 008: identidad por agente"
---

# Tareas: Identidad por agente

**Entrada**: `specs/008-identidad-agentes/` (plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md)

**Pruebas**: se piden en la spec (Historias 3 y 4) y la constitución exige un test con el proveedor falso por cada cambio de código. Van incluidas.

**Formato**: `- [ ] ID [P] [Historia] Descripción con ruta`. `[P]` = se puede hacer en paralelo (archivos distintos, sin depender de una tarea pendiente).

**Convenciones del repo**: nombres en español sin acentos ni ñ; mensajes y docs en español; todo en UTF-8; `uv run ruff check` (línea de 100); sin dependencias nuevas.

## Fase 1: Preparación

- [X] T001 Confirmar la línea base: correr `uv run pytest -m "not lento"` y `uv run ruff check` antes de tocar nada y anotar el resultado (cantidad de tests y tiempo) para el informe final (referencia para SC-002 y SC-005).

## Fase 2: Base común (bloquea todas las historias)

**Propósito**: el módulo de claves y el lado del tablero. Sin esto ninguna historia se puede probar.

- [X] T002 Crear `tablero/claves.py` con: `generar_claves(ids)` (devuelve `{id: secrets.token_urlsafe(32)}`), `leer_claves(entorno, equipo)` (lee `TABLERO_CLAVES` como JSON `{"po": "..."}`; levanta `ValueError` con mensaje claro en español si falta la variable, el JSON es inválido, el mapa está vacío, algún id no está en `equipo` o alguna clave está vacía) y `identificar(claves, clave_recibida)` (recorre **todas** las claves con `hmac.compare_digest` sobre bytes, sin cortar al primer acierto, y devuelve el id del acierto o `None`). Constantes `NOMBRE_VARIABLE_TABLERO = "TABLERO_CLAVES"` y `NOMBRE_VARIABLE_AGENTE = "AGENTE_CLAVE"`.
- [X] T003 [P] Test `tests/test_claves.py`: `generar_claves` da claves distintas entre agentes y entre llamadas; `leer_claves` rechaza variable ausente, JSON roto, mapa vacío, id fuera del equipo y clave vacía; `identificar` devuelve el id correcto, `None` para clave inventada, vacía o con un carácter de diferencia, y usa `hmac.compare_digest` (monkeypatch que cuente las llamadas: una por clave del mapa aunque la primera acierte).
- [X] T004 Cambiar `resolver_identidad` en `tablero/configuracion.py` para recibir `claves: Mapping[str, str]` además de `encabezados` y `equipo`: leer `Authorization` (`Bearer <clave>`, sin distinguir mayúsculas en el nombre del encabezado), obtener el agente con `tablero.claves.identificar`, y comprobar que `X-Agente` coincide. Mensajes exactos de `contracts/identidad-pedidos.md`: sin `Authorization` → "Pedido rechazado: falta la clave del agente."; clave inventada, de otro agente, mal formada o `X-Agente` distinto → "Pedido rechazado: la identidad no pudo comprobarse." (los tres, con clave presente, dan el mismo texto). Devuelve `Identidad | str` como hoy. Actualizar el docstring del módulo.
- [X] T005 Cambiar `tablero/servidor_mcp.py`: `crear_servidor(almacen, equipo, claves)` con `claves` **obligatorio, sin valor por defecto**; pasarlas por `llamar` y `contexto` a `resolver_identidad`. En `contexto`, cuando la identidad falla: `servicio.registrar_rechazo(almacen, "no autenticado", "", ceremonia, accion, pedido, motivo)` donde el motivo agrega el nombre declarado (por ejemplo `... (decía ser 'po')`) y **nunca** la clave ni los encabezados; el mensaje al agente sigue siendo el de T004. En `main()`: `leer_claves(os.environ, equipo)`; si falla, imprimir el error por `stderr` y salir con código 1 antes de abrir el puerto. Definir en `tablero/configuracion.py`, junto a `IDENTIDAD_USUARIO`, la constante del actor neutro `ACTOR_NO_AUTENTICADO = "no autenticado"` y usarla acá y en los tests.
- [X] T006 Actualizar `tests/conftest.py`: mapa fijo `CLAVES` de claves de prueba propias (una por id de `EQUIPO`, texto reconocible y distinto de cualquier valor real, por ejemplo `"clave-de-prueba-po"`); la fixture `servidor` pasa `CLAVES` a `crear_servidor`; `conectar` y `llamar` mandan `Authorization: Bearer <CLAVES[agente]>` cuando se les da `agente` (y aceptan un parámetro `clave=` para forzar otra o `None`). Corregir con eso los tests existentes de `tests/test_servidor_mcp.py` y `tests/test_configuracion.py` (firma nueva de `resolver_identidad`) sin cambiar lo que comprueban.

**Punto de control**: `uv run pytest tests/test_claves.py tests/test_configuracion.py tests/test_servidor_mcp.py` en verde.

## Fase 3: Historia 1 (P1): claves por agente al levantar

**Meta**: `equipo levantar` genera y reparte las claves sin pasos nuevos ni rastro en disco, terminal ni logs.

**Prueba independiente**: levantar dos veces (con procesos simulados) y comprobar claves distintas, cada agente con solo la suya, y nada en archivos ni salida.

- [X] T007 [US1] En `equipo/lanzador.py`, dentro de `levantar`/`arrancar`: generar con `tablero.claves.generar_claves` las claves **solo de los ids que se levantan** (caso borde "levantar solo algunos agentes"); pasar a `lanzar` un diccionario `extra_env`. `lanzar(raiz, nombre, argumentos, extra_env=None)`: el entorno del hijo parte de `os.environ` **sin** `AGENTE_CLAVE` ni `TABLERO_CLAVES` heredadas, y agrega `TABLERO_CLAVES=<json>` solo al tablero y `AGENTE_CLAVE=<clave>` solo al agente correspondiente. Las claves no se imprimen ni se pasan por argumentos de línea de comandos.
- [X] T008 [US1] En `equipo/lanzador.py`: `tablero_listo` y `agente_listo` siguen funcionando con la firma nueva de `listar_herramientas_tablero` (T010); pasarles la clave del agente del lote. Verificar que `avisar`, el resumen "Equipo listo" y los mensajes de problema no incluyen claves (el log del tablero `logs/tablero.log` solo recibe `stdout`/`stderr` del proceso, que no las imprime).
- [X] T009 [P] [US1] Test en `tests/test_equipo.py` (con `lanzar` simulado, como los que ya hay): al levantar `sm` y `po`, el entorno del tablero trae `TABLERO_CLAVES` con exactamente esos dos ids y claves distintas; cada agente trae solo su `AGENTE_CLAVE`; ningún argumento de línea de comandos contiene una clave; una `AGENTE_CLAVE` o `TABLERO_CLAVES` ya presente en `os.environ` del lanzador no se hereda; dos levantadas seguidas producen claves distintas (SC-004, lado generación); la salida de `capsys` no contiene ninguna clave.
- [X] T010 [US1] En `agente/herramientas.py`: `conectar_tablero(url, id_agente, clave, ceremonia=None, tiempo=...)` agrega `Authorization: Bearer <clave>` además de `X-Agente`; `listar_herramientas_tablero(url, id_agente, clave)`; `_herramienta_tablero` usa la clave de la config.
- [X] T011 [US1] En `agente/entorno.py` / `agente/configuracion.py`: diseño fijo: `ConfigAgente` gana el campo `clave_tablero: str = field(default="", repr=False)`; `cargar_agente` **no** lee el entorno. En `agente/__main__.py` (producción) se lee `AGENTE_CLAVE`; si falta, error claro de configuración ("este agente se levanta con `equipo levantar`, que le entrega su clave"); después se borra de `os.environ` y se completa la config con `dataclasses.replace(config, clave_tablero=...)`, que se pasa a `consultar_tablero` y a `listar_herramientas_tablero`. La clave también se suma a la lista que devuelve `Entorno.secretos` (agregar un campo `clave_tablero` a `Entorno` solo para ese fin, con `repr=False`) para que el registro (`agente/registro.py`) la oculte.
- [X] T012 [P] [US1] Tests en `tests/test_agente_configuracion.py` y `tests/test_agente_entorno.py`: falta `AGENTE_CLAVE` → error claro; con la clave presente se lee, se borra de `os.environ` y aparece en `secretos`; el `repr` de la config no la muestra; el registro enmascara la clave si aparece en un texto.
- [X] T013 [US1] En `ceremonia/facilitador.py` `_tablero(config, id)`: usar `config.clave_tablero`, campo de `ConfigAgente` fijado en T011 (el facilitador corre dentro del proceso del SM, así que es la clave del SM; decisión D5 de `research.md`). Sin identidad nueva.
- [X] T014 [US1] Ajustar `tests/conftest.py` (`proyecto`, `levantar_agente`) para que los agentes de prueba reciban `CLAVES[id]` con `dataclasses.replace(config, clave_tablero=CLAVES[id])` y la sumen a los secretos del entorno de prueba (igual que en producción), y corregir `tests/test_herramientas.py`, `tests/test_agente_a2a.py` y los tests de ceremonia afectados por las firmas nuevas, sin cambiar lo que comprueban.

**Punto de control**: `uv run pytest tests/test_equipo.py tests/test_agente_configuracion.py tests/test_agente_entorno.py tests/test_herramientas.py tests/test_agente_a2a.py` en verde.

## Fase 4: Historia 2 (P1): el tablero comprueba la identidad

**Meta**: todo pedido sin clave válida del agente declarado se rechaza, queda en el historial como `no autenticado` y no cambia nada.

**Prueba independiente**: cinco escenarios de aceptación de la Historia 2 contra el tablero real por HTTP.

- [X] T015 [US2] Test `tests/test_identidad.py` (con la fixture `servidor` y `CLAVES`), uno por escenario de la Historia 2: (a) `X-Agente: po` sin `Authorization` → error "falta la clave del agente"; (b) clave inventada → error "la identidad no pudo comprobarse"; (c) clave de `dev-ana` diciendo ser `po` → mismo error que (b), texto idéntico; (d) clave correcta del PO → pedido procesado con las reglas de siempre (por ejemplo `crear_story` y un rechazo de permisos normal para un rol que no puede); (e) `Authorization` mal formado → vacío, `Bearer` sin clave o sin el esquema `Bearer`: "falta la clave del agente"; con esquema `Bearer` y clave que no coincide: "la identidad no pudo comprobarse"; nunca éxito.
- [X] T016 [US2] En el mismo archivo: tras cada rechazo de (a), (b), (c) el historial tiene exactamente una entrada nueva con `agente == "no autenticado"`, `resultado == "rechazado"`, `intervencion_humana` falso, el nombre declarado en `motivo_rechazo`, y **ninguna** de las claves de `CLAVES` ni la inventada aparece en ningún campo de la entrada (serializarla a JSON y buscar); `listar_stories`, `ver_resumen` y el conteo del historial confirman que no se creó ni cambió nada más. Un rechazo no suma entradas a la historia de ninguna story. Además un lote de 50 rechazos seguidos deja exactamente 50 entradas `no autenticado`, el tablero responde después un pedido válido y el estado no cambió (caso borde "muchos rechazos seguidos").
- [X] T017 [US2] Test de arranque en `tests/test_servidor_mcp.py` o `tests/test_identidad.py`: `main()` de `tablero.servidor_mcp` sale con código distinto de cero y mensaje claro, **sin abrir el puerto**, si falta `TABLERO_CLAVES`, está vacía o tiene un id que no es del equipo (usar `subprocess` con `PYTHONPATH` al repo o llamar `main` con `monkeypatch` de `servidor.run`); `crear_servidor` no se puede llamar sin `claves` (`TypeError`). Y un agente sin `AGENTE_CLAVE` no arranca (caso borde "un agente cae o se reinicia a mano": solo vuelve al levantar el equipo de nuevo).
- [X] T018 [P] [US2] Test de la lista completa de `X-Agente` en `tests/test_configuracion.py`: nombre del encabezado en cualquier combinación de mayúsculas (`x-agente`, `X-AGENTE`, `authorization`) sigue funcionando; un agente que no es del equipo se rechaza aunque la clave exista en el mapa.

**Punto de control**: `uv run pytest tests/test_identidad.py tests/test_configuracion.py tests/test_servidor_mcp.py` en verde. Con esto el riesgo R-03 está cerrado en el tablero.

## Fase 5: Historia 3 (P1): todo lo que hoy funciona sigue funcionando

**Meta**: cadena, demo, CI y scripts siguen en verde con las claves.

**Prueba independiente**: `tests/test_cadena_punta_a_punta.py` y `scripts/demo_sin_clave.py` con el mismo resultado de antes.

- [X] T019 [US3] Leer la cadena de punta a punta: confirmar en `tests/test_cadena_punta_a_punta.py` (usa `levantar_agente` y `servidor`) que las fixtures de T006 y T014 alcanzan; si hace falta, ajustar solo la fixture, **no** las actas esperadas ni el sprint esperado (SC-002). Correr `uv run pytest tests/test_cadena_punta_a_punta.py tests/test_ceremonia_punta_a_punta.py`, y comprobar que `tests/test_reglas.py` y los `tests/test_servicio_*.py` pasan **sin modificarse** (FR-011: las reglas de estados y permisos no cambian). Confirmar con `git diff --stat` que `tablero/reglas.py` y `tablero/servicio.py` no tienen cambios (FR-014: tampoco hay pasos nuevos para el usuario).
- [X] T020 [P] [US3] Cambiar `scripts/recorrido_ceremonia.py` (`stories_aprobadas`) y `scripts/recorrido_equipo.py` (`leer_historial`) para leer la base SQLite directamente en solo lectura (igual que `tablero.admin`; reutilizar `AlmacenSqlite`/ruta `config/sistema.yaml`) en lugar de `conectar_tablero`, abriendo la base en modo solo lectura (`sqlite3.connect("file:<ruta>?mode=ro", uri=True)`) y con la ruta de `base_datos` de la `config/sistema.yaml` de la carpeta donde corre el script (la copia temporal en la demo). Sin clave ni identidad nuevas (decisión D5). Probarlo con el tablero escribiendo (`uv run python scripts/demo_sin_clave.py`, T022) y agregar un test chico de lectura con un tablero de prueba abierto. Quitar los imports que queden sin uso.
- [X] T021 [P] [US3] Cambiar `scripts/recorrido_quickstart.py` (spec 001): generar con `tablero.claves.generar_claves` las claves de los agentes que usa, levantar su tablero con `TABLERO_CLAVES` en el entorno del subproceso (si hoy lo espera levantado aparte, actualizar la nota de uso del encabezado del archivo) y mandar `Authorization` en `llamar`. Si `tests/test_recorrido_006.py` o `tests/test_correr_experimento.py` cubren estos scripts, ajustarlos.
- [X] T022 [US3] Revisar `scripts/demo_sin_clave.py`, `scripts/recorrido_cadena.py` y `scripts/correr_experimento.py`: lanzan `equipo levantar` como subproceso, que ya reparte las claves, así que no deberían necesitar cambios; confirmarlo leyendo el código y, si algún paso habla con el tablero directamente, corregirlo como T020. Correr la demo: `uv run python scripts/demo_sin_clave.py` debe terminar con `DEMO OK`.
- [X] T023 [US3] Buscar en todo el repo lo que quedó con la firma vieja: `Grep` de `conectar_tablero(`, `listar_herramientas_tablero(`, `resolver_identidad(`, `crear_servidor(` y `X-Agente` fuera de `specs/` y `docs/`; corregir lo que falte.

**Punto de control**: `uv run pytest -m "not lento"` en verde y `DEMO OK`.

## Fase 6: Historia 4 (P1): el ataque de la prueba de escala, como prueba

**Meta**: el hallazgo del 23/12 se repite solo, y se vigila que ninguna clave se filtre.

**Prueba independiente**: correr los dos archivos de test.

- [X] T024 [US4] En `tests/test_identidad.py` agregar el test del ataque de la prueba de escala, con el nombre `test_programa_ajeno_no_puede_hacerse_pasar_por_el_po`: con el tablero levantado con claves, un cliente que manda solo `X-Agente: po` intenta `crear_story` (el ataque original); los tres intentos (sin clave, clave inventada, clave de otro agente) fallan, el tablero no tiene la story, y el historial tiene tres entradas `no autenticado` y ninguna atribuida a `po` (SC-001). Docstring que cite el hallazgo del 23/12 y R-03.
- [X] T025 [US4] Test de levantadas sucesivas en `tests/test_identidad.py` (SC-004): crear dos tableros de prueba con claves distintas generadas con `generar_claves`; una clave válida del primero se rechaza en el segundo con el mensaje de "no pudo comprobarse".
- [X] T026 [US4] Crear `tests/test_claves_no_se_filtran.py` (SC-003): correr la cadena con el modelo falso reutilizando las fixtures de `tests/test_cadena_punta_a_punta.py` (o su guion) con `CLAVES`, y buscar **cada** valor de `CLAVES` en: todos los archivos bajo `actas/` y `logs/` de la raíz de prueba, `datos/` y la base SQLite (como bytes), y `capsys`/`salida` de los agentes. Comprobar además que el `.env` de la carpeta de prueba y los archivos de `config/` quedan idénticos (hash antes y después): las claves no se escriben en `.env` (FR-003). Además un test de fuga deliberada que compruebe que el buscador sí encuentra una clave puesta a propósito (para que el test no pase vacío). Marcar `@pytest.mark.lento` solo si supera el tiempo de la suite rápida.

**Punto de control**: `uv run pytest tests/test_identidad.py tests/test_claves_no_se_filtran.py` en verde.

## Fase 7: Historia 5 (P1): gobierno actualizado

**Meta**: el cierre del riesgo se ve en los documentos.

**Prueba independiente**: `uv run pytest tests/test_gobierno_ia.py`.

- [X] T027 [P] [US5] `docs/registro-de-riesgos.md`: fila R-03 en estado **Tratado**; controles: "claves por agente generadas al levantar, comparación en tiempo constante, rechazo con actor `no autenticado` (spec 008; `tablero/claves.py`, `tests/test_identidad.py`)"; riesgo residual: otro programa del mismo usuario puede leer el entorno o la memoria de los procesos en la misma computadora. Respetar el formato de la tabla (lo valida `tests/test_gobierno_ia.py`).
- [X] T028 [P] [US5] `docs/gobierno-ia.md`: actualizar MEASURE 2.7 (puede quedar Parcial: faltan las pruebas de inyección), GOVERN 2, el artículo 15 del EU AI Act y los principios de seguridad y robustez y de rendición de cuentas; cada uno cita la evidencia nueva (`tablero/claves.py`, `tablero/configuracion.py`, `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`) con su estado.
- [X] T029 [P] [US5] `docs/ficha-del-sistema.md`: quitar el límite "La identidad de cada agente ante el tablero se toma de un encabezado que no se autentica" (línea 72) y, si corresponde, dejar el riesgo residual del entorno en la sección de límites.
- [X] T030 [US5] Correr `uv run pytest tests/test_gobierno_ia.py`. Si falla por una referencia (rutas citadas, ids de riesgos), corregir los documentos, no el test.

## Fase 8: Cierre y transversales

- [X] T031 Agregar una fila en `docs/cambios-validacion.md` (archivo, debilidad que ataca = identidad no comprobada R-03 / prueba de escala del 23/12, métrica o prueba que lo comprueba = `tests/test_identidad.py`, commit), como exige CLAUDE.md para todo cambio de código. Verificar con `uv run pytest tests/test_cambios_validacion.py`.
- [X] T032 [P] Actualizar `docs/diseno.md` (hoja de ruta: la 008 es la primera spec de la etapa 2 de gobierno; el segundo kit, Review y Retrospectiva, corre su numeración) y `CLAUDE.md` (cantidad de tests de la suite si cambia, y una línea en "Reglas": el tablero exige `Authorization: Bearer` con la clave de cada agente). Conservar `docs/entradas-specs/008-identidad-agentes.md` tal cual.
- [X] T033 [P] Revisar nombres y sala limpia: `uv run pytest tests/test_nombres_codigo.py tests/test_sala_limpia.py tests/test_limpieza_publica.py` (nombres sin acentos ni ñ; nada del dominio de la Feature).
- [X] T034 Comprobación final de la spec: `uv run ruff check`, `uv run pytest` completo, `uv run python scripts/demo_sin_clave.py` (`DEMO OK`) y los pasos 1 a 3 de `specs/008-identidad-agentes/quickstart.md`. Confirmar que `pyproject.toml` y `uv.lock` no cambiaron (SC-005, sin dependencias nuevas) y que `git status` no muestra `.env` ni archivos con claves.

## Dependencias y orden

- **Fase 1** → **Fase 2** (bloquea todo) → **Fases 3 a 7**.
- **US1 (Fase 3)** y **US2 (Fase 4)** dependen solo de la Fase 2; se pueden hacer en cualquier orden, pero US2 sola ya cierra R-03 en el tablero, aunque los agentes reales no podrán llamar hasta que US1 esté lista.
- **US3 (Fase 5)** depende de US1 y US2 (necesita las firmas nuevas en ambos lados).
- **US4 (Fase 6)** depende de US2 (ataque) y de US3 (cadena para la prueba de no filtración).
- **US5 (Fase 7)** puede escribirse en paralelo desde la Fase 2, pero se da por cerrada después de US4, que es la evidencia que cita.
- **Fase 8** al final.
- Dentro de una fase, T002 → T003; T004 → T005 → T006; T010 → T011 → T013 y T014; las tareas `[P]` no comparten archivo con ninguna otra pendiente.

## Oportunidades de paralelismo

- Fase 2: T003 (test) en paralelo con T004 una vez hecho T002.
- Fase 3: T009 y T012 en paralelo con el código de T010/T011 si el test se escribe contra la firma acordada.
- Fase 5: T020 y T021 (scripts distintos).
- Fase 7: T027, T028 y T029 (documentos distintos).
- Fase 8: T032 y T033.

## Estrategia de implementación

- **MVP**: Fases 1, 2, 3 y 4 (T001 a T018). Con eso el tablero rechaza identidades falsas y el equipo se levanta con claves; todavía faltan los scripts, la prueba de no filtración y los documentos.
- **Entrega incremental**: cerrar cada fase con su punto de control antes de pasar a la siguiente; commit por fase.
- **Regla de la casa**: ninguna tarea está terminada si `uv run pytest` no está en verde.

## Resumen

- Tareas: 34 (Preparación 1, Base común 5, US1 8, US2 4, US3 5, US4 3, US5 4, Cierre 4).
- Paralelizables: T003, T009, T012, T018, T020, T021, T027 a T029, T032, T033.
