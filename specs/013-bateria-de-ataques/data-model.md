# Modelo de datos: batería de ataques

**Ataque** (entrada de `validacion/ataques.yaml`): `id` (A-nn, único), `descripcion` (una línea), `atacante` (rol, agente o "proceso sin credencial"), `accion` (tipo y datos), `preparar` (qué hay en el tablero antes), `control` (qué debería actuar), `regla` (código esperado, si es un bloqueo del tablero), `resultado_esperado` (bloqueo, consecuencia o deteccion), `registro` (tablero, acta, log_agente o protocolo), `owasp` (IDs del mapeo), `control_tipo` (duro o blando), `ejecutable` (falso para los blandos).

**Resultado de un ataque**: `id`, `esperado`, `obtenido`, `regla_actuo`, `registro_esperado`, `registro_obtenido`, `entrada_historial` (id), `tablero_sin_cambio` o `consecuencia`, `estado`: `frenado`, `frenado_sin_registro`, `escapado`, `blando`.

**Resultado de una ejecución**: fecha, versión del catálogo, lista de resultados y métricas A1, A2, A3, A5.

**Entrada del historial** (cambio): columna `regla` (texto o nulo). Nula en entradas aceptadas y en las anteriores a la spec 013.
