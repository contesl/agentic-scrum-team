# Contrato: `uv run python -m equipo medir`

Amplía `specs/003-motor-ceremonias/contracts/comando.md` y `specs/004-cadena-ceremonias/contracts/comando-cadena.md`.

## Uso

```text
uv run python -m equipo medir <id_cadena>
uv run python -m equipo medir <id_nueva> [<id_nueva> …] --contra <id_base> [<id_base> …]
```

No levanta nada, no habla con ningún agente ni con el tablero y no usa ningún modelo: lee
`actas/<id>/cadena.json` y los `acta.json` de sus eslabones. Es gratuito y repetible (FR-001).

## Qué escribe y qué muestra

| Caso | Archivos | Terminal |
| --- | --- | --- |
| Una cadena | `actas/<id>/metricas.json` y `metricas.md` | tabla de M1 a M7: valor, meta, referencia (si hay) |
| Con `--contra` | `comparacion.json` y `comparacion.md` en `actas/<primera id_nueva>/`, y las métricas de cada cadena nueva | tabla por métrica: base, nueva, diferencia, conclusión |

Con varios ids por lado: mínimo, máximo y promedio por métrica, y la conclusión "mejoró",
"empeoró" o "no se distingue" (R10). Cada archivo se escribe de forma atómica y con `ocultar`.

## Validaciones y mensajes (stderr, código 1, no escribe nada)

| Caso | Mensaje |
| --- | --- |
| Sin ids | `Indicá la cadena a medir: uv run python -m equipo medir <id_cadena>.` |
| `--contra` sin ids | `--contra necesita al menos un id de cadena base.` |
| Id con formato inválido | `'<id>' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).` |
| La carpeta no existe | `No existe actas/<id>/. Cadenas disponibles: <ids>.` |
| Sin `cadena.json` legible | `actas/<id>/ no tiene un cadena.json legible.` |
| Un id repetido | `El id '<id>' está repetido.` |

Una cadena cortada o en curso **no es un error**: se mide lo que haya, se informa qué eslabones
faltan y las métricas sin datos salen "no aplica".

## Códigos de salida

| Código | Caso |
| --- | --- |
| 0 | medición o comparación escrita |
| 1 | error de validación o actas ilegibles |
