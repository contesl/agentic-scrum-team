# Contrato: comandos de administración (usuario humano)

Módulo `tablero.admin`, con `argparse`. Usan el servicio directamente, no el servidor MCP. Se
pueden correr con el servidor levantado (las escrituras se serializan; ver research R6).

```text
uv run python -m tablero.admin <comando> [opciones]
```

Todos los cambios quedan en el historial con agente `usuario`, rol `Usuario` e
`intervencion_humana = verdadero`. Salida en español, UTF-8. Código de salida 0 si salió bien,
1 si el comando falló (mensaje en stderr), 2 si los argumentos son inválidos (argparse).

| Comando | Argumentos | Efecto | Errores |
|---|---|---|---|
| `cargar-feature` | `archivo` (ruta), `--prioridad N` (1–5, por defecto 3) | Crea la Feature: título = primera línea sin `#`, descripción = texto completo. Muestra el id (`F-n`) | Archivo inexistente, vacío o no UTF-8; título repetido ("ya existe… reiniciá el tablero") |
| `reiniciar` | `--si` (opcional) | Pide confirmación escribiendo `si` (o la salta con `--si`). Vacía el tablero y vuelve los contadores a cero | Confirmación distinta de `si`: no hace nada, código 1 |
| `copia` | — | Guarda `datos/copias/tablero_<AAAA-MM-DD_HH-MM-SS>.db` y muestra la ruta | Error de escritura |
| `resumen` | — | Muestra la cantidad de stories por estado (los 11) y el total | — |
| `recuperar` | `story` (`US-n`), `estado` | Mueve una story de Dropped al estado indicado; no toca otros campos | Story inexistente, no está en Dropped, estado inválido o Dropped |

## Salida de ejemplo

```text
> uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
Feature F-1 cargada: "<título de la primera línea>" (prioridad 3).

> uv run python -m tablero.admin resumen
Draft                  2
Prioritized            1
Refining               0
...
Dropped                1
Total                  4
```
