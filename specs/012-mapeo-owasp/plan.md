# Implementation Plan: Mapeo a OWASP (LLM y agentes)

**Branch**: `012-mapeo-owasp` | **Date**: 2026-12-28 | **Spec**: [spec.md](spec.md)

**Input**: [spec.md](spec.md) y la entrada `docs/entradas-specs/012-mapeo-owasp.md`.

## Resumen

Un documento nuevo, `docs/seguridad-owasp.md`, con tres tablas (LLM 2026, Agentes 2026 y MCP Top 10), una fila por riesgo y siete columnas, más una prueba de coherencia que lo vigila. El resto es cableado: vitrina, README, ficha, CLAUDE.md, registro de riesgos. El trabajo de código solo existe si la persona aprueba cerrar algún hueco; el plan los levanta leyendo el código (tabla de abajo) y **se detiene antes de `tasks` para que la persona decida la lista**.

## Technical Context

**Language/Version**: Python 3.13 (uv); documentos en Markdown, en español.

**Primary Dependencies**: ninguna nueva. La prueba usa solo la biblioteca estándar y pytest, como `tests/test_gobierno_ia.py`.

**Storage**: archivos del repositorio; no toca el tablero ni las actas.

**Testing**: pytest con proveedor falso; suite rápida y completa; `uv run ruff check`. Sin `--modelo-real`.

**Target Platform**: la del repositorio (Windows y CI en Linux).

**Project Type**: documentación verificable + pruebas (y, si se aprueban, cambios chicos en `agente/` o `tablero/`).

**Performance Goals**: N/A.

**Constraints**: sin cuota ni cambio de modelo; sala limpia; lenguaje "mapeado a / autoevaluación", nunca "cumple" ni "certificado"; nombres en el código en español sin acentos.

**Scale/Scope**: 30 filas (3 listas × 10), 5 documentos tocados, 1 prueba nueva y 1 prueba existente ajustada.

## Constitution Check

*GATE: antes de la investigación y después del diseño.* Fuente: `.specify/memory/constitution.md` (leída hasta el principio III) y el resumen de reglas de `CLAUDE.md`.

| Regla | Resultado |
|---|---|
| Sala limpia (no negociable) | Pasa: el mapeo habla del sistema y de OWASP; nada del dominio de PsicoCMS. Las nuevas pruebas no citan la Feature. |
| Corregir en orden: instrucciones y agendas, y solo después el código con causa demostrada, prueba con proveedor falso y fila en `cambios-validacion.md` | Aplica a cualquier hueco que se cierre con código (H1, H4): cada uno necesita primero una prueba que **demuestre** la falla y su fila de registro. Ver tabla. |
| Identidad por clave (spec 008), aprobación humana (spec 009) | El hueco H1 las toca: no se cambia la regla, se agrega un control debajo. Requiere cuidado: no debe romper `equipo cadena aprobar`. |
| Nombres en español sin acentos | Se respeta (`test_nombres_codigo.py` lo vigila). |
| Sin facturación ni cuota | Pasa: todo con proveedor falso. |
| Tarea terminada solo con `uv run pytest` en verde | Se cumple al cierre; la demo debe terminar con DEMO OK. |

Sin violaciones. **Aviso**: no leí los principios IV a VIII completos de la constitución; el chequeo del principio V (trazabilidad) y VI (dos niveles de prueba) se repite en `tasks`.

## Project Structure

### Documentación (esta spec)

```text
specs/012-mapeo-owasp/
├── spec.md
├── plan.md              # este archivo
├── research.md          # decisiones y tabla completa de huecos candidatos
├── data-model.md        # fila de mapeo, estados, columnas
├── quickstart.md        # cómo comprobar el resultado
├── contracts/formato-mapeo.md   # el formato que la prueba de coherencia hace cumplir
└── checklists/requirements.md
```

### Código y documentos (raíz del repositorio)

```text
docs/seguridad-owasp.md            # NUEVO: el mapeo (tres tablas)
docs/registro-de-riesgos.md        # filas R-12 en adelante para cada Parcial / No cubierto
docs/gobierno-ia.md                # enlace cruzado (sin duplicar tablas)
docs/ficha-del-sistema.md          # una mención
docs/cambios-validacion.md         # una fila por hueco cerrado con código
README.md                          # lugar previsto de la vitrina + párrafo de gobierno
CLAUDE.md                          # estructura, spec 012, recuento de pruebas (sale de scripts/contar_pruebas.py)
tests/test_seguridad_owasp.py      # NUEVO: prueba de coherencia
tests/test_vitrina.py              # ajustar: hoy prohíbe mencionar OWASP
# solo si la persona aprueba cerrar huecos: agente/servidor_a2a.py, agente/cliente_a2a.py,
# equipo/lanzador.py, tablero/reglas.py y sus pruebas (ver tabla de huecos)
```

**Decisión de estructura**: un solo documento con tres secciones y la misma forma de tabla que `docs/gobierno-ia.md`, para que la prueba nueva pueda copiar el análisis de tablas de `tests/test_gobierno_ia.py`.

## Decisiones ya tomadas por la persona (28/12/2026)

1. MCP Top 10 se incluye, como documento vivo sin versión, con la fecha de consulta.
2. Los nombres se citan desde las páginas oficiales con su enlace y "consultada el 28/12/2026", no desde los documentos descargables. **Anomalía a anotar en el documento**: el botón "Download Guide" de la página de la lista 2026 enlaza al documento descargable de 2025.
3. LLM08 *Hidden Context Exposure* se mapea como figura en 2026, con la nota de que en 2025 ese lugar era *System Prompt Leakage*, sin afirmar si es un renombre.

## Huecos candidatos: lo que encontré en el código

Leí el código citado; no ejecuté nada. "Esfuerzo" es una estimación mía, en tamaño relativo de cambio (chico: una función y sus pruebas; medio: varios archivos y pruebas; grande: diseño propio). Lo que no verifiqué está dicho en la columna "Sin verificar".

| # | Riesgos | Qué encontré | Propuesta | Esfuerzo | Sin verificar |
|---|---|---|---|---|---|
| H1 | ASI07, MCP07, ASI03, LLM03 | El servidor A2A de cada agente (`agente/servidor_a2a.py`, `crear_app`) **no autentica a quien le escribe**: no hay middleware ni lectura de credencial. `leer_pedido` toma `remitente` y la acción `cadena` (incluidas `aprobar` y `rechazar`) de la metadata del mensaje, y solo comprueba que el remitente sea un nombre conocido. Los agentes escuchan en 127.0.0.1, pero cualquier proceso local puede escribirles. La clave por agente de la spec 008 protege al tablero, no a los agentes. Consecuencia posible: un proceso local podría mandar `cadena: aprobar` al agente que corre la cadena y saltear la pausa humana. | **Cerrar en esta spec, versión mínima**: una clave de A2A generada por levantada y entregada por el entorno (igual que la 008), exigida como `Authorization: Bearer` en todo POST al agente; `cliente_a2a`, el lanzador y los comandos `equipo` la envían. El remitente seguiría autodeclarado: queda como residual. Primero una prueba que **demuestra** que hoy un POST sin credencial se acepta. | Medio (4 o 5 archivos más pruebas; hay que cuidar `equipo cadena aprobar` y los recorridos) | Cómo el agente que corre la cadena procesa `aprobar` (no leí `ceremonia/cadena.py` ni el manejo en `bucle.py` de punta a punta); si algún hook externo manda mensajes sin pasar por `cliente_a2a` |
| H2 | LLM06 | Hay topes por mensaje (`MAX_LLAMADAS_HERRAMIENTAS`=10, `MAX_TOKENS_RESPUESTA`, tiempos), por ceremonia (`max_turnos` en cada agenda y en la cadena), por corrida (`max_stories_nuevas`, `max_fallidos_seguidos`=6, `max_stories`). **No hay un contador de pedidos al modelo por cadena ni por día**; el tope diario es el del proveedor (R-10). El máximo de la cadena existe solo como consecuencia de multiplicar los otros. | **Parcial; residual declarado.** Cierre chico y útil: una prueba que compruebe que toda agenda y todo eslabón declaran `max_turnos`, y el cálculo del techo documentado en el mapeo. El contador duro por cadena queda como residual (fila nueva en el registro de riesgos). | Chico (prueba y documento); medio si se quisiera el contador duro | El número real de pedidos al modelo por turno; solo cito el comentario de `ceremonias/cadena.yaml` (210 a 300 por cadena de 3 stories) |
| H3 | LLM08 | `roles/` y `ceremonias/` están versionados en un repositorio público: el contenido de las instrucciones no es secreto por diseño. `ceremonia/acta.py` no imprime instrucciones (no hay coincidencias de "instrucciones" o "prompt" en `acta.py` ni `acta_cadena.py`). | **Residual declarado**, sin código: "no es secreto, y la sala limpia impide que haya secretos ahí". Estado propuesto: Parcial, con la condición que lo reactivaría (instrucciones con datos privados). | Ninguno (documento) | Qué verifican exactamente `tests/test_sala_limpia.py` y `tests/test_limpieza_publica.py`; si una respuesta de un agente puede citar sus instrucciones y quedar en un acta |
| H4 | LLM10, MCP05 | `tablero/reglas.py` valida tipos y valores enumerados (estado, tipo, prioridad, puntos, riesgo, fechas, capacity) y que los textos no estén vacíos; **no hay largo máximo** en los campos de texto. El backlog escapa `|` y `<` al renderizar (`ceremonia/backlog.py`, `_escapar`). | **Cerrar en esta spec**: un tope de largo en los campos de texto, con un valor generoso (las stories reales miden unos cientos de caracteres) y su prueba. | Chico (una función y pruebas) | Cómo escapan las actas (`acta.py`) el texto de los agentes; el tope justo (hay que medirlo en las actas publicadas, sin gastar cuota) |
| H5 | ASI05, MCP05 | Las herramientas de un agente son las del tablero (`servidor_mcp.py`, sin ejecución de comandos ni acceso a archivos) más las de consulta a otros agentes (`consultar_*`). | **No aplica en este alcance**, con condición: agregar una herramienta que ejecute código, comandos o lea archivos. Cierre chico opcional: una prueba que fije el inventario de herramientas por rol, para que sumar una obligue a revisar este mapeo. | Chico | La lista exacta de herramientas por rol (la saca la prueba) |
| H6 | LLM09 | No hay RAG ni embeddings: el conocimiento de los roles son archivos de texto cargados en el contexto (`MAX_CARACTERES_CONOCIMIENTO`). | **No aplica en este alcance**, con condición: incorporar recuperación de documentos o una base vectorial. | Ninguno | — |
| H7 | LLM04, ASI04, MCP04 | `uv.lock` y `uv sync --locked` en el CI (`.github/workflows/ci.yml`). No encontré escaneo de vulnerabilidades ni actualizaciones automáticas de dependencias. | **Parcial; residual declarado.** Sumar un escaneo al CI es posible, pero no se prueba con el proveedor falso y cambia el CI del repositorio público: lo dejo a tu decisión. | Chico, fuera del criterio "se comprueba con pruebas locales" | Si el lock lleva hashes; si hay otro escaneo configurado fuera de `.github/` |
| H8 | ASI06, LLM05 | El historial encadenado y las huellas detectan alteraciones, no envenenamiento: un texto malicioso de la Feature puede entrar al tablero dentro del rol y de ahí al contexto de otros agentes. Ya está en R-04 como residual. | **Parcial; residual declarado** (referencia a R-04, sin duplicarlo). | Ninguno | — |
| H9 | MCP09, MCP03 | Los agentes se conectan a la URL del tablero de la configuración; no verifican la identidad del servidor (el puerto lo ocupa quien levante primero; el lanzador comprueba que esté libre). Las descripciones de las herramientas viven en el código. | **Parcial; residual declarado**, atado al residual de R-03 ("otro programa del mismo usuario"). | Ninguno | Si el lanzador falla de forma segura cuando el puerto ya está ocupado (lo vi mencionado, no lo probé) |

**Propuesta de lista a cerrar con código**: H1 (versión mínima) y H4, más las dos pruebas chicas de H2 y H5. El resto queda como residual declarado con su fila en el registro de riesgos. H1 es lo único que cambia el comportamiento de los procesos y lo que más conviene que revises: toca la parte de identidad de la spec 008 y la pausa de la 009.

**Residuales que se agregarían al registro de riesgos** (a partir de R-12): H1 (si no se aprueba, o su parte restante: remitente autodeclarado), H2 (contador duro), H3, H7, H8 y H9. H8 y H9 remiten a R-04 y R-03 sin copiar sus tablas.

## Decisión de la persona sobre los huecos (28/12/2026)

- **Se cierran**: H1 (versión mínima), H4, y las pruebas chicas de H2 y H5.
- **H1 empieza por una prueba que demuestre el hueco**: un pedido A2A sin credencial que hoy llegue a aprobar o rechazar la cadena. Si la prueba no lo demuestra, se avisa a la persona antes de seguir. Después, la clave de A2A por levantada (como la spec 008) y la misma prueba en verde. El remitente autodeclarado queda como residual.
- H1 se documenta, en el informe y en el mapeo, como **hallazgo del mapeo: encontrado, demostrado y cerrado**.
- **H7 queda como residual**, declarado como próximo paso: escaneo de dependencias en el CI.
- **H3, H6, H8 y H9**, como se propuso: H3, H8 y H9 como residual con su fila en el registro de riesgos; H6 como "No aplica".
- La implementación **para después de la prueba de H1** y sigue solo si esa prueba demostró el hueco.

## Tareas de documentación (independientes de la decisión)

1. `docs/seguridad-owasp.md`: encabezado con "autoevaluación", fuentes con enlace y "consultada el 28/12/2026", la anomalía del documento descargable de 2026, tres tablas de 10 filas, las notas de LLM08 y de MCP (documento vivo).
2. Cada evidencia citada se **abre y se lee** antes de marcar "Cubierto" (R-04, 008, claves, historial, `uv.lock`, marca de IA, `terminada_con_observaciones`, "`cadena iniciar` se niega con el tablero usado").
3. Filas en el registro de riesgos para cada Parcial y No cubierto; enlace cruzado en `gobierno-ia.md`.
4. `tests/test_seguridad_owasp.py` según [contracts/formato-mapeo.md](contracts/formato-mapeo.md); ajuste de `tests/test_vitrina.py`.
5. Vitrina, README, ficha, CLAUDE.md; recuento de pruebas con `scripts/contar_pruebas.py`.
6. Última tarea: traducción al inglés (fuera de alcance de esta spec, queda anotada).

## Estado de las fases

- Fase 0: [research.md](research.md) listo.
- Fase 1: [data-model.md](data-model.md), [contracts/formato-mapeo.md](contracts/formato-mapeo.md) y [quickstart.md](quickstart.md) listos.
- **Siguiente**: la persona decide la lista de huecos a cerrar; recién entonces `/speckit-tasks`.
