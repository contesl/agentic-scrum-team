# Implementation Plan: Batería de ataques

**Branch**: `013-bateria-de-ataques` | **Date**: 2026-12-28 | **Spec**: [spec.md](spec.md)

**Input**: [spec.md](spec.md) y la entrada `docs/entradas-specs/013-bateria-de-ataques.md`.

## Resumen

Un catálogo de ataques como datos (`validacion/ataques.yaml`), un ejecutor (`validacion/bateria.py`) que levanta un tablero temporal con el código real y lo ataca por el mismo camino que usan los agentes, y un comando `equipo atacar` que escribe `resultado.json` y `resultado.md` en `ataques/<fecha>/`. Antes, el tablero aprende a decir **qué regla** frenó cada rechazo: un campo `regla` con código estable en las entradas nuevas del historial (decisión 5), sin invalidar las viejas. Lo que se escape no se arregla en esta etapa: se informa y la persona aprueba la lista.

## Technical Context

**Language/Version**: Python 3.13 (uv). **Primary Dependencies**: las existentes (MCP, A2A, uvicorn, starlette, httpx, pyyaml); ninguna nueva. **Storage**: SQLite temporal; el resultado va a archivos. **Testing**: pytest con el proveedor falso; `ruff`. **Constraints**: sin modelo ni cuota; sin tocar `datos/tablero.db` ni `actas/`; sin procesos ni puertos abiertos al terminar; sala limpia; nombres en español sin acentos.

## Constitution Check

| Regla | Resultado |
|---|---|
| Sala limpia | Pasa: los ataques hablan del sistema, no del dominio de la Feature; una métrica (A5) lo comprueba. |
| Corregir en orden (instrucciones, luego código con causa demostrada, prueba y fila en `cambios-validacion.md`) | Pasa: el campo `regla` es instrumentación (fila de registro, prueba); cada hallazgo se corrige solo después de demostrado y con aprobación. |
| Identidad por clave (008), clave de A2A (012), aprobación (009) | No se cambian; la batería los ataca. |
| Sin cuota ni facturación | Pasa. |

## Decisiones de diseño

1. **Ejecutar por el camino real.** Los ataques al tablero van por HTTP con el cliente MCP (los mismos encabezados que usan los agentes); los A2A, a un agente real armado con el proveedor falso. El entorno vive en una carpeta temporal y en hilos de la propia corrida: al terminar se apagan los servidores y se borra la carpeta.
2. **El historial es la prueba.** Un ataque se evalúa con una foto de las tablas antes y después (sin el historial), las entradas nuevas del historial, y para el A2A, el log del agente. No hay simulaciones del tablero.
3. **Campo `regla`.** Columna nueva `regla` en `historial`, migrada como las de hash. Solo entra en el contenido que se hashea cuando no es nula: las entradas viejas y las aceptadas se verifican como antes, y las nuevas rechazadas se verifican con el campo. Cada `Rechazo` lleva un código; una prueba estática impide agregar un `Rechazo` sin código.
4. **Dónde queda registrado** (decisión 4): `tablero` (con `regla`), `log_agente` (A2A y topes del agente), `protocolo` (SDK: tipos inválidos y herramienta inexistente), `acta` (admitido por el catálogo; la batería no corre ceremonias y ningún ataque lo usa hoy).
5. **Frenado** = resultado esperado + tablero sin cambio (o con la consecuencia esperada) + registrado en tablero, acta o log del agente. Los de `protocolo` se cuentan aparte. Los de control blando se listan aparte, sin ejecutar.
6. **El resultado no contamina**: va a `ataques/<fecha>/`, que no se versiona salvo la ejecución de cierre.

## Códigos de regla (estables)

`no_autenticado`, `ceremonia_invalida`, `solo_lectura`, `permiso_rol`, `permiso_campo`, `dueno_dor`, `transicion_no_permitida`, `estado_final`, `estado_incompatible`, `condicion_de_estado`, `bloqueo_por_compromiso`, `regla_de_asignacion`, `valor_invalido`, `dato_faltante`, `largo_maximo`, `no_existe`, `duplicado`.

## Estructura

```text
validacion/ataques.yaml            # NUEVO: el catálogo
validacion/bateria.py              # NUEVO: validar, ejecutar, evaluar, informar
equipo/__main__.py                 # equipo atacar
tablero/servicio.py, servidor_mcp.py, almacen_sqlite.py, integridad.py   # campo regla
tests/test_regla_en_el_historial.py, test_bateria_catalogo.py, test_bateria.py
ataques/<fecha>/resultado.{json,md}
docs/seguridad-owasp.md, registro-de-riesgos.md, cambios-validacion.md, README.md, CLAUDE.md, .github/workflows/ci.yml
```

## Puntos de parada

Tras la primera ejecución completa de `equipo atacar`: se muestra qué ataques no se frenaron y no se arregla nada sin aprobación.
