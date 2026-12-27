# Contrato: `equipo backlog`

```text
uv run python -m equipo backlog <id_cadena> [<id_cadena> ...]
```

Genera el `backlog.md` de cada cadena desde sus actas. No levanta nada, no usa el tablero ni el modelo, y funciona con el equipo detenido o levantado.

## Validaciones (antes de leer nada)

| Caso | Salida | Código |
|---|---|---|
| Sin ids | `Indicá la cadena: uv run python -m equipo backlog <id_cadena>.` | 1 |
| Id con forma inválida | `'<id>' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).` | 1 |
| Id repetido | `El id '<id>' está repetido.` | 1 |
| Id que no existe | `No existe actas/<id>/. Cadenas disponibles: <lista>.` | 1 |

Si algún id falla la validación, no se escribe ningún archivo de ninguna cadena.

## Por cadena

| Situación | Qué hace | Línea que muestra |
|---|---|---|
| Sin huellas, o sin cerrar | Escribe `actas/<id>/backlog.md` | `Backlog de <id>: actas/<id>/backlog.md (<n> stories).` |
| Con huellas, `backlog.md` en ellas, igual a lo regenerado | No escribe | `Backlog de <id>: ya está al día.` |
| Con huellas, `backlog.md` en ellas, igual salvo la línea «Retrospectiva» (la persona decidió después del cierre) | Reescribe solo esa línea | `Backlog de <id>: puesta al día la línea de la retrospectiva.` |
| Con huellas, `backlog.md` en ellas, distinto | No escribe | `El backlog de <id> no coincide con las actas. Revisá: uv run python -m equipo verificar <id>.` (código 1) |
| Con huellas, `backlog.md` no está en ellas | Escribe `actas/<id>/backlog.md` | igual que la primera fila, más `verificar` lo ignora como derivado |

Si se pidieron varias cadenas, procesa todas y el código de salida es 1 si alguna falló.

## Avisos dentro del documento (no son errores)

- Un acta que falta o no se puede leer: figura en la sección «Lo que no se pudo reconstruir».
- Stories sin creación en las actas: figuran en la misma sección.
- Cambios aceptados cuyo campo no se reconoce: cantidad, en el pie.

## Lo que el comando nunca hace

Modificar actas, `cadena.json`, huellas, el tablero o `decisiones.json`.
