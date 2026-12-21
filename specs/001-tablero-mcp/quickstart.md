# Quickstart: validar el tablero (spec 001)

Guía para comprobar de punta a punta que la spec 001 funciona. Los detalles de cada herramienta
y comando están en [contracts/](contracts/); los del modelo, en [data-model.md](data-model.md).

## Requisitos

- Windows con CMD o PowerShell, `uv` instalado, Python 3.13 disponible para uv.
- En CMD, para ver bien los acentos: `chcp 65001`.
- Desde la raíz del repo: `uv sync` (instala `mcp`, `pyyaml`, `pytest`, `ruff`).
- `config/sistema.yaml` y `config/equipo.yaml` presentes (ver
  [contracts/configuracion.md](contracts/configuracion.md)).

## 1. Tests automáticos

```text
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Esperado: todo en verde. Incluye la matriz 11 × 11 × 5 de transiciones (SC-001), los permisos
por campo (SC-002), historial de aceptados y rechazados (SC-003) y los tests de punta a punta del
servidor con identidad por encabezado (SC-006, SC-007).

## 2. Preparar el tablero (usuario humano) — US1, US9

```text
uv run python -m tablero.admin reiniciar --si
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m tablero.admin resumen
```

Esperado:

- El reinicio deja el tablero vacío.
- La primera carga muestra `Feature F-1 cargada: "..."`, con el título de la primera línea del
  archivo y sin `#`.
- La segunda carga falla: ya existe una Feature con ese título; sugiere reiniciar.
- El resumen muestra los 11 estados en 0.
- Medir el tiempo de copia + reinicio + carga: menos de 1 minuto (SC-005).

## 3. Levantar el servidor

```text
uv run python -m tablero.servidor_mcp
```

Esperado: mensaje en español con la URL `http://127.0.0.1:8100/mcp` (o el puerto configurado).

## 4. Probar como agentes

Con cualquier cliente MCP que permita enviar encabezados HTTP (p. ej. MCP Inspector:
`npx @modelcontextprotocol/inspector`, transporte "Streamable HTTP", agregando el encabezado
`X-Agente`). Recorrido mínimo:

| Paso | `X-Agente` | Herramienta | Esperado |
|---|---|---|---|
| 1 | (ninguno) | `ver_resumen` | Rechazo: no se indicó qué agente lo hace |
| 2 | `dev-ana` | `crear_story` | Rechazo: solo el PO crea stories |
| 3 | `po` | `crear_story` (F-1, título, descripción, AC) | `US-1` en Draft, prioridad 3 |
| 4 | `po` | `cambiar_estado` US-1 → Ready | Rechazo: transición no permitida desde Draft |
| 5 | `po` | `cambiar_estado` US-1 → Prioritized, luego → Refining | Aceptados |
| 6 | `dev-ana` | `registrar_dor` US-1, criterio 7 | Rechazo: el criterio 7 lo registra el TA |
| 7 | `ta`/`qe`/`sm`/`dev-ana` | `registrar_dor` los 10 criterios cumplidos, cada uno con su dueño | Aceptados |
| 8 | `sm` | `cambiar_estado` US-1 → Ready | Rechazo: falta story points |
| 9 | `dev-bruno` | `estimar_story` US-1, 5 SP; luego `sm` → Ready | Aceptados |
| 10 | `sm` | `crear_sprint` (capacity 32); `dev-ana` `asignar_sprint` y `cambiar_estado` → Committed | Aceptados; `ver_sprint` muestra 5 / 32 |
| 11 | `dev-ana` | `estimar_story` US-1, 8 SP | Rechazo: estimación fija desde Committed |
| 12 | `po` | `crear_story` US-2 y `cambiar_estado` → Dropped; luego → Prioritized | El segundo se rechaza: Dropped es final |
| 13 | `po` | `listar_stories` con `feature=F-1` | US-1 y US-2, cada una con su estado (incluida la Dropped) |
| 14 | `sm` | `ver_historial` con `story=US-1` | Todos los cambios y rechazos, con agente, rol y momento |

Repetir un paso con el encabezado `X-Ceremonia: 2026-11-13_10-00-00_refinement` y verificar que
`ver_historial` con `ceremonia=...` devuelve solo esos cambios.

## 5. Administración final — US9

```text
uv run python -m tablero.admin recuperar US-2 Prioritized
uv run python -m tablero.admin copia
uv run python -m tablero.admin reiniciar
```

Esperado:

- US-2 pasa a Prioritized y el historial lo muestra como intervención humana.
- La copia queda en `datos/copias/tablero_<fecha_hora>.db`.
- El reinicio pide confirmación; con `si`, deja el tablero vacío. La próxima story creada es
  `US-1`.
