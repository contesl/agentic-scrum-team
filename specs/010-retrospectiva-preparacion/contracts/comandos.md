# Contrato: comandos

No necesitan el equipo levantado.

```text
uv run python -m equipo propuestas ver <id_cadena>
uv run python -m equipo propuestas aprobar <id_cadena> <P-n>
uv run python -m equipo propuestas descartar <id_cadena> <P-n> "<motivo>"
```

## `ver`

Lista las propuestas de la última corrida de la retrospectiva de esa cadena: id, estado, marcas, dueño, archivo y sección, problema, evidencia, cambio y, si se decidió, cuándo y por qué. Sale 0.

## `aprobar` y `descartar`

1. Comprueban en disco que la cadena existe, que la retrospectiva terminó y que la propuesta existe.
2. Escriben en el historial con `tablero.admin decision-propuesta`.
3. Escriben `decisiones.json`.

`aprobar` imprime el archivo y la sección que la persona tiene que editar, y recuerda registrar el cambio en `docs/cambios-validacion.md`. No edita nada.

| Caso | Salida |
|---|---|
| Decisión escrita, o repetida igual | 0 |
| Sin cadena, sin retrospectiva terminada o propuesta inexistente | 1, con el motivo |
| Ya decidida al revés | 1 |
| `descartar` sin motivo | 1 |
| `aprobar` una propuesta no válida | 1 |

## Cambios en comandos existentes

| Comando | Cambio |
|---|---|
| `equipo cadena …` | al terminar, si hay propuestas: "N propuestas pendientes: uv run python -m equipo propuestas ver <id>". Los códigos de salida no cambian |
| `equipo ceremonia retrospectiva` | se rechaza: solo corre dentro de la cadena |
| `equipo verificar` | `decisiones.json` figura como ignorado, con su aclaración |
| `equipo medir` | suma M9.a y M9.b |
| `tablero.admin decision-propuesta <aprobar\|descartar> <cadena> --corrida <id> --propuesta <P-n> [--motivo]` | nuevo; mismos códigos que `decision-cadena` (0, 1, 10 ya registrada) |
