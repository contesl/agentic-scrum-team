# Contrato: comandos nuevos

## `uv run python -m tablero.admin verificar`

Lee la base directamente (solo lectura) y las anclas de las cadenas cerradas de `actas/`. No necesita el tablero levantado. Con `--cadena <id_cadena>` compara solo el ancla de esa cadena.

| Resultado | Salida | Código |
|---|---|---|
| Sin alteraciones | `Historial íntegro: N entradas verificadas (M anteriores sin hash). Última: <hash corto>.` | 0 |
| Entrada modificada | `Historial alterado: la entrada <id> no coincide con su hash.` | 1 |
| Entrada borrada o intercalada | `Historial alterado: la cadena se rompe en la entrada <id> (falta o cambió la anterior).` | 1 |
| Hash faltante después de una entrada con hash | `Historial alterado: la entrada <id> perdió su hash.` | 1 |
| Recorte del final (falta la última entrada anclada o su hash cambió, o hay menos entradas) | `Historial recortado o reescrito: la cadena <id> anotó la entrada <n> (<hash corto>) y no está.` | 1 |
| Ancla de otra época (el tablero se reinició después) | `La cadena <id> es de otra época del tablero: su ancla no es comparable.` (aviso, no cambia el código) | — |
| Cadenas cerradas sin ancla (sin `--cadena`) | una sola línea: `Cadenas sin ancla del historial: <id1>, <id2>.` (aviso, no cambia el código) | — |
| Cadena sin ancla (con `--cadena <id>`) | `La cadena <id> no tiene ancla del historial.` (aviso, no cambia el código) | — |

Informa la primera entrada que no cuadra y, aparte, cada ancla que no cuadra. No modifica nada.

## `uv run python -m equipo verificar <id_cadena>`

Lee `actas/<id_cadena>/`. No necesita el equipo levantado.

| Caso | Salida | Código |
|---|---|---|
| Íntegra | `Cadena <id> íntegra: N archivos verificados. cadena.json: <sha256 corto>.` | 0 |
| Archivo modificado, borrado o agregado (`resumen.md` incluido) | una línea por archivo: `modificado: <ruta>`, `falta: <ruta>`, `agregado: <ruta>` | 1 |
| Cadena no cerrada | `La cadena <id> todavía no está cerrada: no hay nada que verificar.` | 1 |
| Cadena anterior a esta spec | `La cadena <id> es anterior a las huellas: no se puede verificar.` | 1 |
| Id inexistente | `No existe la cadena <id>.` | 1 |

Si la cadena tiene `metricas.json`, `metricas.md`, `comparacion.json` o `comparacion.md` en la raíz de su carpeta, agrega la línea `Ignorados (derivados de las actas, se regeneran con equipo medir): <archivos>.`, que no cambia la salida ni el código (ver `integridad.md`).

Después de los archivos, corre `tablero.admin verificar --cadena <id_cadena>` como subproceso y suma su resultado: la cadena solo es "íntegra" si los archivos y el ancla del historial cuadran. Con un ancla de otra época o sin ancla avisa y no falla.

## `uv run python -m equipo cadena aprobar`

Aprueba la cadena que espera aprobación.

1. Valida en disco que hay una cadena `esperando_aprobacion`; si no, `No hay ninguna cadena esperando aprobación.` (código 1, sin cambios).
2. Registra `aprobar_cadena` en el historial a nombre del usuario (`tablero.admin decision-cadena aprobar <id> --eslabon N --espera K`). Si esa espera ya tiene la misma decisión registrada, no escribe otra y avisa: `La decisión ya estaba registrada para esta espera: no se escribió otra.`
3. Le pide al SM que reanude; muestra el avance como `continuar` y sale con su código.

Es idempotente: un reintento (por ejemplo, después de que el SM falló) no duplica la decisión y termina de retomar la cadena.

## `uv run python -m equipo cadena rechazar "<motivo>"`

Igual que aprobar, con motivo obligatorio (si falta: `Indicá el motivo: cadena rechazar "<motivo>".`) y la misma idempotencia. Si esa espera ya tiene una decisión de signo contrario (por ejemplo, una aprobación registrada), no escribe nada y lo explica: `Esta espera ya tiene una aprobación registrada: completala con cadena aprobar o descartá la cadena.` Deja la cadena `cortada` con el motivo y sale con 1.

## `uv run python -m tablero.admin decision-cadena aprobar|rechazar <id_cadena> --eslabon N --espera K [--motivo TEXTO]`

Escribe la entrada del historial del usuario (`intervencion_humana`), dentro de una transacción que antes busca si esa espera (`id_cadena`, `N`, `K`) ya tiene una decisión. Lo usa `equipo`; también se puede correr a mano.

| Caso | Salida | Código |
|---|---|---|
| No había decisión | `Decisión registrada: <aprobar\|rechazar> la cadena <id> (eslabón N, espera K).` | 0 |
| Ya había la misma decisión | `Ya estaba registrada para esta espera: no se escribió otra.` | 10 |
| Ya había una decisión contraria | `Esta espera ya tiene <una aprobación registrada\|un rechazo registrado>: no se puede cambiar.` | 1 |
| Rechazo sin motivo | `Indicá el motivo del rechazo.` | 1 |

## Códigos de salida de `equipo cadena iniciar|continuar|aprobar`

| Código | Significa |
|---|---|
| 0 | La cadena terminó sin observaciones |
| 1 | Terminó con observaciones, quedó cortada, rechazada o descartada, o falló |
| 3 | Quedó esperando aprobación: `equipo cadena aprobar` o `equipo cadena rechazar "<motivo>"` |
