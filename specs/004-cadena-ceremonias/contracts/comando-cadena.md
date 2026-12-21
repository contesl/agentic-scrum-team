# Contrato: `uv run python -m equipo cadena`

Amplía `specs/003-motor-ceremonias/contracts/comando.md`.

## Uso

```text
uv run python -m equipo cadena iniciar --requerimientos <archivo> [--stories N]
uv run python -m equipo cadena continuar
uv run python -m equipo cadena descartar
uv run python -m equipo cadena --detener
```

La Feature se carga antes: `uv run python -m tablero.admin cargar-feature <archivo.md>`.

## Validaciones locales (antes de hablar con el SM)

| Caso | Mensaje (stderr, código 1) |
| --- | --- |
| Sin acción ni `--detener` | `Indicá qué hacer: iniciar --requerimientos <archivo>, continuar, descartar o --detener.` |
| `--detener` con una acción | `--detener no va con iniciar, continuar ni descartar.` |
| `iniciar` sin `--requerimientos` | `Indicá el archivo de requerimientos técnicos: --requerimientos <archivo>.` |
| `--requerimientos` o `--stories` sin `iniciar` | `--requerimientos y --stories van solo con iniciar.` |
| Archivo inexistente | `No existe el archivo de requerimientos técnicos: <ruta>.` |
| No es UTF-8 | `No se pudo leer <ruta>: tiene que ser un archivo de texto en UTF-8.` |
| Vacío | `El archivo de requerimientos técnicos está vacío.` |
| Demasiado largo | `El archivo de requerimientos técnicos tiene <n> caracteres; el máximo es <m> (MAX_CARACTERES_CONTEXTO).` |
| `--stories` < 1 | `--stories tiene que ser un número entero, 1 o más.` |
| `cadena.yaml` inválida | mensajes de contracts/cadena-yaml.md |
| `equipo ceremonia cadena` | `'cadena' no es una ceremonia. Para la cadena: uv run python -m equipo cadena iniciar --requerimientos <archivo>` |

Los errores del SM (contracts/a2a-cadena.md) se muestran en stderr con código 1. SM caído: el
mensaje de la spec 003.

## Salida de `iniciar` y `continuar`

```text
Cadena iniciada: 2026-12-07_10-00-00_cadena
[0/7] Fundamentos técnicos — empieza (2026-12-07_10-00-01_fundamentos)
[Paso 1 Propuesta técnica]
  #1 Tech Architect: …
…
[0/7] Fundamentos técnicos — completa
[1/7] Story Writing #1 — empieza (…)
…
[7/7] Sprint Planning — completa
Cadena 2026-12-07_10-00-00_cadena terminada.
  Compuerta: 4 de 5 candidatas en Ready (80 %): no se cumplió.
  Sprint S-1 "Sprint 1": goal "<goal>", comprometido 21 de 24.
Resumen: actas/2026-12-07_10-00-00_cadena/resumen.md
```

Los turnos se muestran como en `equipo ceremonia`. Si la cadena queda cortada:

```text
[3/7] Backlog Refinement #1 — interrumpida (el modelo dejó de responder (posible límite de uso del proveedor))
Cadena 2026-12-07_10-00-00_cadena cortada en el eslabón 3. Para seguir: uv run python -m equipo cadena continuar
Resumen: actas/2026-12-07_10-00-00_cadena/resumen.md
```

## Códigos de salida

| Código | Caso |
| --- | --- |
| 0 | cadena terminada; `descartar` o `--detener` respondidos |
| 1 | error de validación, error del SM, cadena cortada, SM que deja de responder, Ctrl+C |

Ctrl+C solo deja de mostrar: `La cadena sigue. Para detenerla: uv run python -m equipo cadena --detener. Acta: actas/<id>/`.
