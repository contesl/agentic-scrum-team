# Implementation Plan: Backlog legible y vitrina

**Branch**: `011-backlog-legible` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/011-backlog-legible/spec.md`

## Summary

Un `backlog.md` por cadena con cada story tal como quedó, reconstruido solo desde las actas (sin base y sin modelo); un comando para generarlo para cualquier cadena existente; una vitrina y un párrafo de gobierno por diseño en el README, con una prueba que verifica sus enlaces; y los conteos de pruebas corregidos con un script que los toma de la recolección de pytest.

Se apoya en lo que ya existe: el `cambios_tablero` de cada `acta.json`, `leer_acta`, `marca_ia` y la escritura atómica de las actas, las huellas de la spec 009 y el patrón de comandos de `equipo` (`medir`, `verificar`). El orden del repaso sale del `id` del historial de cada entrada, que es el orden en que se aplicaron al tablero.

También versiona en el repositorio de trabajo las siete cadenas publicadas y `actas/LEEME.md`, para que la vitrina funcione igual en los dos repositorios.

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: las actuales. Ninguna nueva.

**Storage**: archivos: lee `cadena.json` y `acta.json`; escribe `backlog.md` en la carpeta de la cadena. No toca el tablero ni la base.

**Testing**: pytest con el proveedor falso (`tests/guiones/`) y actas sintéticas (`tests/actas_sinteticas.py`); Ruff.

**Target Platform**: Windows, en la PC del usuario y en el CI.

**Project Type**: CLI y agentes locales; documentación en Markdown.

**Performance Goals**: generar el backlog de una cadena en menos de un segundo y el de las siete publicadas en una pasada.

**Constraints**: sin modelo ni cuota; sin dependencias nuevas; UTF-8 con saltos `\n`; sin secretos; sala limpia (ni agentes ni agendas cambian); Markdown sin HTML en el backlog.

**Scale/Scope**: un módulo nuevo (`ceremonia/backlog.py`), un script, un comando, un cambio chico en el cierre de la cadena y en las huellas, una sección del README, dos números en dos documentos y el `.gitignore`.

## Constitution Check

| Principio | Cómo se cumple | Estado |
|---|---|---|
| I. Agentes independientes | No hay agente ni protocolo nuevo; solo se lee lo que ya dejaron en las actas | Pasa |
| II. Permisos por rol | No se tocan permisos ni herramientas del tablero | Pasa |
| III. Proceso fijo, decisiones libres | No cambian agendas ni ceremonias | Pasa |
| IV. Sala limpia | No hay contenido nuevo para los agentes. Publicar actas en el repositorio de trabajo está sujeto a la prueba de limpieza: las siete carpetas la pasan (DU-1 resuelta, abajo) | Pasa |
| V. Trazabilidad | El backlog se reconstruye de las actas, sin secretos, y entra en las huellas al cerrar; no reemplaza ningún acta | Pasa |
| VI. Dos niveles de prueba | Tests con el proveedor falso y actas sintéticas; SC-001 compara con el tablero de una cadena corrida con el modelo falso | Pasa |
| VII. Simple y por etapas | Funciones y datos, sin clases nuevas más allá de dataclasses simples; lo declarado fuera de alcance (inglés, editar el backlog) no se hace | Pasa |
| VIII. Seguridad y costo | Cero pedidos al modelo; no hay secretos; el texto pasa por `ocultar` | Pasa |
| Idioma y codificación | Nombres de código en español sin acentos ni ñ; documentos en español; UTF-8 | Pasa |
| Cambios por la causa del sistema | Es una función nueva, no una corrección de una debilidad: filas en `docs/cambios-validacion.md` con debilidad "ninguna", como la spec 010 | Pasa |

**Decisión del usuario (DU-1), resuelta con la opción (a):** las carpetas locales de `2026-12-06_11-51-51`, `2026-12-07_13-39-09` y `2026-12-08_11-21-34` usaban nombres anteriores de ceremonias y de estados que la prueba de limpieza prohíbe. Se reemplazaron por las del repositorio público (que normalizó esos nombres, como dice su `actas/LEEME.md`), y las locales quedaron en `actas_antes_renombre/locales_antes_de_copiar_del_publico/`. Con eso las siete carpetas y `LEEME.md` (191 archivos) no tienen hallazgos de la prueba de limpieza. Detalle en `research.md`, R8.

Después del diseño, la comprobación se mantiene: ninguno de los artefactos cambia el resultado de la tabla.

## Project Structure

### Documentation (this feature)

```text
specs/011-backlog-legible/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── comando-backlog.md
│   ├── backlog-md.md
│   └── vitrina.md
├── checklists/requirements.md
└── tasks.md             # lo genera /speckit-tasks
```

### Source Code (repository root)

```text
ceremonia/
├── backlog.py           # NUEVO: lee las actas, reconstruye y arma el Markdown
├── cadena.py            # escribe backlog.md en _fin, antes de cerrar_integridad
└── huellas.py           # backlog.md: derivado solo si no figura en las huellas

equipo/
└── __main__.py          # comando `backlog`

scripts/
├── contar_pruebas.py    # NUEVO: cuenta con pytest --collect-only y reescribe README y CLAUDE.md
└── recorrido_cadena.py  # comprueba backlog.md y `verificar` íntegra en el recorrido

tests/
├── test_backlog.py            # NUEVO: reconstrucción, formato, SC-001
├── test_backlog_comando.py    # NUEVO: comando y casos con huellas
├── test_vitrina.py            # NUEVO: enlaces de la vitrina y del párrafo
├── test_contar_pruebas.py     # NUEVO: el reemplazo de los números
└── test_huellas_actas.py      # casos de backlog.md con y sin huellas

README.md                # párrafo de gobierno por diseño, Vitrina, conteo de pruebas
CLAUDE.md                # conteos de pruebas y el comando `backlog`
.gitignore               # /actas/* y una excepción por cadena publicada
actas/<7 cadenas>/       # se versionan, con actas/LEEME.md; cada cadena con su backlog.md
docs/cambios-validacion.md   # filas de los cambios de código, debilidad "ninguna"
```

**Structure Decision**: el generador va en `ceremonia/` porque lo usan el cierre de la cadena y el comando, y porque `validacion/` ya depende de `ceremonia/`. El comando sigue el patrón de `medir` y `verificar` en `equipo/__main__.py`.

## Complexity Tracking

Sin violaciones que justificar.
