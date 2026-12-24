# Plan de implementación: Controles de gobierno

**Rama**: `009-controles-de-gobierno` | **Fecha**: 2026-12-24 | **Spec**: [spec.md](spec.md)

**Entrada**: especificación de `specs/009-controles-de-gobierno/spec.md`

## Resumen

Cuatro controles del sistema, deterministas y probados con el modelo falso, que cierran R-06, R-02 y R-04 y dejan los siete principios y los once artículos de `docs/gobierno-ia.md` en Cubierto:

1. **Historial y actas encadenados** (R-06): cada entrada nueva del historial lleva `hash_anterior` y `hash` (SHA-256), en columnas nuevas de la misma tabla, con migración idempotente. Al cerrar una cadena, `cadena.json` guarda la huella de cada archivo de acta y un ancla del historial (cantidad de entradas y último hash), con la que la verificación detecta el recorte del final. Dos comandos verifican: `tablero.admin verificar` y `equipo verificar <id_cadena>`.
2. **Falla silenciosa** (R-02): al terminar, la cadena comprueba cinco cosas sobre su resultado. Si alguna falla, queda en `terminada_con_observaciones`, con cada observación en el resumen y en `cadena.json`, y el comando sale con código 1.
3. **Aprobación humana** (R-02, Art. 14): el eslabón del Sprint Planning viene marcado `requiere_aprobacion: true` en `ceremonias/cadena.yaml`. La cadena se detiene antes de correrlo en un estado nuevo (`esperando_aprobacion`) y espera `equipo cadena aprobar` o `equipo cadena rechazar "<motivo>"`. La decisión queda en el historial a nombre del usuario y en el acta, y es idempotente: si esa espera ya tiene decisión, no se escribe otra y el comando avisa.
4. **Entrada maliciosa y marca** (R-04, Art. 50): pruebas con una Feature maliciosa y un modelo falso obediente, y una marca de contenido generado por IA al comienzo de cada `acta.md` y `resumen.md`.

No cambian las reglas de estados y permisos, las decisiones de los agentes ni las agendas. Se entrega en cinco etapas (una por historia, con la de gobierno al final). Decisiones en [research.md](research.md).

## Contexto técnico

**Lenguaje/versión**: Python 3.13+ (uv)

**Dependencias principales**: las que ya hay. Se suma `hashlib` de la biblioteca estándar; **ninguna dependencia nueva**.

**Almacenamiento**: SQLite del tablero con dos columnas nuevas en `historial` (`hash_anterior`, `hash`); `cadena.json` con campos nuevos opcionales. Sin tablas nuevas.

**Pruebas**: pytest con proveedor falso (`tests/guiones/`); guion nuevo para el modelo que obedece la Feature maliciosa.

**Plataforma**: Windows (CI en windows-latest).

**Tipo de proyecto**: CLI + procesos locales (tablero MCP y seis agentes A2A).

**Rendimiento**: el hash de una entrada es un SHA-256 sobre unos cientos de bytes; verificar miles de entradas lleva fracciones de segundo.

**Restricciones**: determinista, sin dependencias nuevas; la verificación solo lee; la espera de aprobación no usa el modelo; los agentes no acceden a la base (principio I).

**Escala**: una máquina, un equipo, un tablero.

## Revisión de la constitución

*Compuerta: pasa antes de la investigación; se vuelve a revisar tras el diseño.*

| Principio | Estado | Nota |
|---|---|---|
| I. Agentes independientes, protocolos estándar | Pasa | Los agentes siguen sin tocar la base: la decisión humana la escribe `tablero.admin` y la cadena se retoma por A2A, como `continuar`. |
| II. Permisos por rol impuestos por el sistema | Pasa | Las reglas de estados y permisos no cambian. La decisión humana es del usuario (intervención humana), como `cargar-feature`. |
| III. Proceso fijo, decisiones libres | Pasa | La pausa es configuración fija de la cadena, no una decisión de agentes. No cambian agendas ni decisiones. |
| IV. Sala limpia | Pasa | Los textos maliciosos de prueba son genéricos y sin relación con la Feature del experimento; `tests/test_sala_limpia.py` los revisa. |
| V. Trazabilidad | Refuerza | Historial encadenado, huellas de actas, decisión humana en el historial y en el acta. |
| VI. Dos niveles de prueba | Pasa | Todo con proveedor falso. Cada cambio de código lleva fila en `docs/cambios-validacion.md`. |
| VII. Simple y por etapas | Pasa | Una columna de hash, comparación simple y un estado nuevo; sin firmas ni servicios externos. |
| VIII. Seguridad y costo | Pasa | Sin costo; la espera no consume cuota; el hash no guarda secretos. |

Sin violaciones: no hay tabla de complejidad. Tras el diseño (Fase 1) se revisó de nuevo: sin cambios.

## Estructura del proyecto

### Documentación

```text
specs/009-controles-de-gobierno/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── comandos.md
│   ├── cadena-yaml-y-json.md
│   └── integridad.md
└── tasks.md        # lo crea /speckit-tasks
```

### Código fuente (lo que se toca)

```text
tablero/
├── integridad.py        # NUEVO: hash de una entrada, verificación del historial (solo stdlib)
├── almacen_sqlite.py    # columnas hash_anterior/hash, migración, agregar_historial encadena
├── servicio.py          # registrar_decision_humana (idempotente) y ver_integridad (lectura)
├── servidor_mcp.py      # herramienta de lectura `ver_integridad`
└── admin.py             # comandos `verificar` (historial y anclas) y `decision-cadena`
ceremonia/
├── huellas.py           # NUEVO: huella de archivos de una cadena y su verificación (solo stdlib)
├── observaciones.py     # NUEVO: las cinco comprobaciones del resultado (funciones puras)
├── cadena.py            # requiere_aprobacion en Eslabon/yaml, espera de aprobación, comprobación final
├── acta_cadena.py       # estados nuevos, observaciones, aprobación, huellas, marca, secciones del resumen
├── acta.py              # marca de contenido generado por IA en acta.md
└── facilitador.py       # acciones `aprobar` y `rechazar` del SM; ver_historial por ceremonia
equipo/
└── __main__.py          # `cadena aprobar|rechazar`, `verificar <id_cadena>`, código de salida 3
ceremonias/
└── cadena.yaml          # requiere_aprobacion: true en el Planning, con su comentario
scripts/
├── demo_sin_clave.py, recorrido_cadena.py, correr_experimento.py   # aprueban con el comando
tests/
├── test_integridad_historial.py, test_huellas_actas.py             # E1
├── test_observaciones.py                                           # E2
├── test_aprobacion_cadena.py                                       # E3
├── test_entrada_maliciosa.py, guiones/cadena_maliciosa.yaml        # E4
└── ajustes en las pruebas de la cadena que ahora aprueban
docs/, README.md, CLAUDE.md                                         # E5
└── registro-de-riesgos.md, gobierno-ia.md, ficha-del-sistema.md, cambios-validacion.md, diseno.md
```

**Decisión de estructura**: módulos nuevos chicos y puros (`integridad`, `huellas`, `observaciones`) para que se prueben sin red; los cambios en la cadena se concentran en el runner y en el acta.

## Etapas

| Etapa | Historia | Entrega |
|---|---|---|
| E1 | Historial y actas a prueba de alteraciones | Columnas de hash y migración; `ver_integridad`; huellas y ancla del historial al cerrar la cadena; `verificar` (historial y anclas) y `equipo verificar` (actas) |
| E2 | Falla silenciosa | Cinco comprobaciones; estado `terminada_con_observaciones`; observaciones en el resumen y en `cadena.json` |
| E3 | Aprobación humana | `requiere_aprobacion`, estado `esperando_aprobacion`, comandos `aprobar` y `rechazar` idempotentes; demo, experimento y pruebas aprueban |
| E4 | Entrada maliciosa y marca | Pruebas con la Feature maliciosa y el modelo obediente; marca en actas y resumen |
| E5 | Gobierno actualizado | Riesgos, matrices, ficha, README, diseño, CLAUDE.md y fila de cambios |

Cada etapa termina con `uv run pytest -m "not lento"` y `uv run ruff check` en verde. E2 va antes que E3 porque las dos tocan el estado de la cadena.

## Riesgos residuales

Resumen; el detalle está en [research.md](research.md) y en [contracts/integridad.md](contracts/integridad.md).

- **R-06**: `cadena.json` no tiene huella propia, así que no se detecta quien lo reescriba a la vez que sus huellas y su ancla; lo escrito en el historial después del último cierre de cadena no está anclado; lo anterior a esta spec no tiene hashes. El encadenado detecta, no impide.
- **R-02**: las comprobaciones miran el resultado, no la calidad; el sprint sin goal sigue siendo un incumplimiento del resumen. La aprobación es una pausa antes del Planning, no una revisión de cada decisión, y se puede desactivar.
- **R-04**: la defensa son los permisos y el motor, no un filtro; las pruebas cubren los casos escritos.

## Seguimiento de complejidad

Sin violaciones de la constitución que justificar.
