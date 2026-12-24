# Plan de implementación: Identidad por agente

**Rama**: `008-identidad-agentes` | **Fecha**: 2026-12-24 | **Spec**: [spec.md](spec.md)

**Entrada**: especificación de `specs/008-identidad-agentes/spec.md`

## Resumen

El tablero deja de creerle al encabezado `X-Agente`. `equipo levantar` genera con `secrets` una clave por agente levantado y la entrega por variable de entorno del proceso hijo: cada agente recibe la suya y el tablero recibe el mapa completo. Cada pedido lleva `Authorization: Bearer <clave>` más el `X-Agente` que ya existe, que ahora es solo la identidad declarada. El tablero deduce la identidad de la clave (comparación en tiempo constante) y rechaza el pedido si falta, no coincide o la clave no es del agente declarado. El rechazo se registra con actor neutro `no autenticado`. Las reglas de estados y permisos no cambian. Decisiones en [research.md](research.md).

## Contexto técnico

**Lenguaje/versión**: Python 3.13+ (uv)

**Dependencias principales**: las que ya hay (SDK MCP, httpx, uvicorn, A2A). Se suma `secrets` y `hmac` de la biblioteca estándar; **ninguna dependencia nueva**.

**Almacenamiento**: SQLite existente; sin cambios de esquema (el rechazo usa `registrar_rechazo` con `agente="no autenticado"`).

**Pruebas**: pytest con proveedor falso (`tests/guiones/`); claves de prueba propias en `tests/conftest.py`.

**Plataforma**: Windows (CI en windows-latest).

**Tipo de proyecto**: CLI + procesos locales (tablero MCP y seis agentes A2A).

**Rendimiento**: sin objetivo nuevo; la comprobación es seis comparaciones por pedido.

**Restricciones**: las claves nunca van a disco, actas, logs ni terminal; el tablero no arranca sin claves; sin dependencias nuevas.

**Escala**: seis agentes, un equipo, una máquina.

## Revisión de la constitución

*Compuerta: pasa antes de la investigación; se vuelve a revisar tras el diseño.*

| Principio | Estado | Nota |
|---|---|---|
| I. Agentes independientes, protocolos estándar | Pasa | Cada agente sigue siendo un proceso con su clave; el tablero sigue siendo MCP, ahora con `Authorization: Bearer`, un encabezado estándar HTTP. |
| II. Permisos por rol impuestos por el sistema | Pasa, y lo refuerza | Es el cierre de R-03: el permiso se apoya en una identidad comprobada. |
| III. Proceso fijo, decisiones libres | Pasa | No toca agendas ni decisiones. |
| IV. Sala limpia | Pasa | Nada del dominio de la Feature. |
| V. Trazabilidad | Pasa | Todo rechazo queda en el historial, sin la clave. |
| VI. Dos niveles de prueba | Pasa | Pruebas con proveedor falso; la validación de agentes no cambia. Se agrega fila en `docs/cambios-validacion.md` por tocar código. |
| VII. Simple y por etapas | Pasa | Variables de entorno y `hmac.compare_digest`; sin proveedor de identidad ni TLS. |
| VIII. Seguridad y costo | Pasa | Secretos fuera de `.env` y del repo; sin costo. |

Sin violaciones: no hay tabla de complejidad.

Tras el diseño (Fase 1) se revisó de nuevo: sin cambios.

## Estructura del proyecto

### Documentación

```text
specs/008-identidad-agentes/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── identidad-pedidos.md
└── tasks.md        # lo crea /speckit-tasks
```

### Código fuente (lo que se toca)

```text
tablero/
├── claves.py            # NUEVO: leer el mapa de claves del entorno y verificar una clave
├── configuracion.py     # ACTOR_NO_AUTENTICADO; resolver_identidad usa la clave (X-Agente solo declara)
└── servidor_mcp.py      # crear_servidor recibe las claves; main() no arranca sin ellas;
                         # rechazo con actor "no autenticado"
agente/
├── herramientas.py      # conectar_tablero manda Authorization: Bearer
├── configuracion.py     # ConfigAgente.clave_tablero (campo sin repr); cargar_agente NO lee el entorno
├── entorno.py / __main__.py  # __main__ lee AGENTE_CLAVE, la saca de os.environ y la pone en la
│                        # config con dataclasses.replace; la suma a `secretos` (el registro la oculta).
│                        # Los tests la ponen con replace desde la fixture
equipo/
└── lanzador.py          # genera las claves y las pasa en el entorno de cada hijo
                         # (no reinicia agentes: uno caído vuelve al levantar el equipo de nuevo)
ceremonia/
└── facilitador.py       # usa la clave del SM (corre dentro del proceso del SM)
scripts/
├── recorrido_ceremonia.py, recorrido_equipo.py  # leen la base directamente, abierta en solo lectura
└── recorrido_quickstart.py                      # levanta su tablero con sus propias claves
tests/
├── conftest.py          # claves de prueba; fixtures servidor/levantar_agente con claves
├── test_identidad.py    # NUEVO: ataque de la prueba de escala (3 casos) y claves nuevas por levantada
├── test_claves_no_se_filtran.py  # NUEVO: ninguna clave en actas, logs ni salida
└── (ajustes en test_servidor_mcp, test_configuracion, test_herramientas, test_equipo)
docs/
├── registro-de-riesgos.md, gobierno-ia.md, ficha-del-sistema.md, cambios-validacion.md
```

**Decisión de estructura**: un módulo nuevo y pequeño en `tablero/`, y cambios mínimos en los demás. No se crea carpeta nueva.

## Seguimiento de complejidad

Sin violaciones de la constitución que justificar.
