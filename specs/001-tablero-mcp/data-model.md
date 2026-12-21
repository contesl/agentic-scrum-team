# Data Model: Tablero del equipo (spec 001)

Modelo lógico. Las tablas SQLite de `almacen_sqlite.py` siguen esta estructura; la interfaz
`almacen.py` la expone sin nombrar tablas (FR-005). Nombres en español sin acentos (constitución).

## Constantes (en `tablero/reglas.py`)

| Nombre | Valores |
|---|---|
| `ESTADOS` | Draft, Prioritized, Refining, Ready, Committed, Building, To Test, Testing, Verified, Done, Dropped |
| `ESTADOS_FINALES` | Done, Dropped |
| `ESTADOS_COMPROMETIDOS` | Committed, Building, To Test, Testing, Verified, Done |
| `ROLES` | PO, SM, TA, QE, Dev |
| `DEV_TEAM` | TA, QE, Dev |
| `PRIORIDADES` | 1-Critical, 2-High, 3-Medium (por defecto), 4-Low, 5-Very Low |
| `STORY_POINTS` | 1, 2, 3, 5, 8, 13, 21 |
| `RIESGOS` | 1-High, 2-Medium, 3-Low |
| `TIPOS_STORY` | Business, Enabler |
| `TIPOS_REGISTRO` | riesgo, dependencia, action item |
| `DUENOS_DOR` | 5 → {QE}, 7 → {TA}, 8 → {QE}, 10 → {SM}; 1–4, 6, 9 → {SM} ∪ DEV_TEAM |

## Entidades

### Feature

| Campo | Tipo | Reglas |
|---|---|---|
| `id` | texto `F-n` | Asignado por el tablero; contador propio; vuelve a `F-1` al reiniciar |
| `titulo` | texto | Primera línea del archivo sin `#` ni espacios; único en el tablero |
| `descripcion` | texto (Markdown) | Texto completo del archivo; no vacío |
| `prioridad` | entero 1–5 | Por defecto 3 |
| `creada` | fecha y hora ISO | |

Solo la crea el comando de administración. Los agentes solo la leen (FR-008).

### Story

| Campo | Tipo | Reglas / quién lo cambia |
|---|---|---|
| `id` | texto `US-n` | Asignado; contador que no retrocede salvo al reiniciar (FR-012) |
| `feature` | `F-n` | Obligatorio; Feature existente |
| `titulo`, `descripcion`, `criterios_aceptacion` | texto no vacío | PO. `descripcion` y `criterios_aceptacion` no se cambian desde Committed (FR-023b) |
| `estado` | uno de `ESTADOS` | Arranca en Draft; solo cambia por transiciones válidas |
| `tipo` | Business / Enabler / vacío | PO |
| `informacion_sensible` | booleano | PO; por defecto falso |
| `prioridad` | entero 1–5 | PO; por defecto 3 |
| `story_points` | uno de `STORY_POINTS` / vacío | Dev Team; fijo desde Committed (FR-023c) |
| `riesgo` | entero 1–3 / vacío | Dev Team |
| `sprint` | `S-n` / vacío | SM o Dev Team; sprint existente; desde Committed se puede cambiar pero no vaciar |
| `asignada_a` | id de agente / vacío | Dev Team, solo a sí mismo; soltar solo si la tiene él |
| `bloqueada` | booleano | Dev Team o SM |
| `motivo_bloqueo` | texto | Obligatorio si `bloqueada` es verdadero; se vacía al desbloquear |
| `excepcion_dor` | booleano | Lo pone la transición Refining → Committed |
| `motivo_excepcion_dor` | texto | Obligatorio en esa transición |
| `creada`, `actualizada` | fecha y hora ISO | |

En Done o Dropped los agentes no pueden cambiar ningún campo.

### ResultadoDoR (uno por story y criterio)

| Campo | Tipo | Reglas |
|---|---|---|
| `story` | `US-n` | |
| `criterio` | entero 1–10 | Fuera de rango: rechazo con los valores válidos |
| `cumplido` | booleano | |
| `motivo` | texto no vacío | Obligatorio en ambos casos |
| `agente`, `rol` | texto | Quién lo registró; el rol tiene que estar en `DUENOS_DOR[criterio]` |
| `registrado` | fecha y hora ISO | |

Registrar un criterio ya registrado lo reemplaza (el anterior queda en el historial). Si el PO
cambia `descripcion` o `criterios_aceptacion` en Ready, se borran todos los
resultados de esa story (FR-023a).

### Registro (riesgo / dependencia / action item)

| Campo | Tipo | Reglas |
|---|---|---|
| `id` | texto `R-n` | Asignado |
| `story` | `US-n` | Story existente |
| `tipo` | uno de `TIPOS_REGISTRO` | |
| `descripcion` | texto no vacío | |
| `responsable` | texto no vacío | Un rol (`PO`…) o un id de agente de `config/equipo.yaml` |
| `estado` | abierto / cerrado | Arranca abierto; cerrar uno cerrado es un rechazo |
| `creado`, `cerrado` | fecha y hora ISO | |

Cualquier rol lo crea y lo cierra. No se edita.

### Sprint

| Campo | Tipo | Reglas |
|---|---|---|
| `id` | texto `S-n` | Asignado |
| `nombre` | texto no vacío | |
| `inicio`, `fin` | fecha ISO (`AAAA-MM-DD`) | `fin` ≥ `inicio` |
| `capacity` | entero > 0 | Story points; SM |
| `sprint_goal` | texto / vacío | SM |

Vista calculada: stories del sprint, `comprometido` = suma de sus story points, `capacity`,
`disponible` = capacity − comprometido (puede ser negativo: el tablero no impide superarla).

### EntradaHistorial

| Campo | Tipo | Reglas |
|---|---|---|
| `id` | entero autoincremental | Orden de los eventos |
| `momento` | fecha y hora ISO | |
| `agente`, `rol` | texto | `usuario` / `Usuario` para los comandos de administración |
| `ceremonia` | texto / vacío | Del encabezado `X-Ceremonia` |
| `elemento` | `US-n`, `F-n`, `S-n`, `R-n` / vacío | Vacío si el pedido no identificó un elemento válido |
| `accion` | texto | p. ej. `crear_story`, `cambiar_estado`, `editar_story`, `registrar_dor` |
| `cambios` | lista de {campo, antes, después} (JSON) | Vacía en los rechazos |
| `pedido` | JSON | Parámetros recibidos (sin secretos) |
| `resultado` | aceptado / rechazado | |
| `motivo_rechazo` | texto / vacío | Mismo mensaje que recibió el agente |
| `intervencion_humana` | booleano | Verdadero en los cambios hechos con comandos de administración |

Un pedido aceptado que produce varios cambios (p. ej. el PO edita la descripción en Ready
→ vuelve a Refining y se borra el DoR) genera **una entrada** con todos los
cambios de esa operación.

### Contadores

Un contador por prefijo (`F`, `US`, `S`, `R`). Se incrementa dentro de la misma transacción que
crea el elemento; el reinicio los vuelve a cero.

### Identidad (no se guarda en la base)

Leída de `config/equipo.yaml`: `id` (`sm`, `po`, `ta`, `qe`, `dev-ana`, `dev-bruno`), `nombre`
("Dev Ana") y `rol`. Ver [contracts/configuracion.md](contracts/configuracion.md).

## Transiciones de estado

```text
Draft ──PO──> Prioritized ──PO──> Refining ──SM/DevTeam [DoR 10/10 + SP]──> Ready
                                     │                                        │
                                     │ DevTeam [excepción DoR + motivo        │ DevTeam
                                     │          + SP + sprint]                │ [SP + sprint]
                                     ▼                                        │
                                  Committed <─────────────────────────────────┘
                                     │ Dev
                                     ▼
                                  Building ──Dev──> To Test
                                     ▲                 │ QE
                                     │                 ▼
                                     └──QE (falló)── Testing
                                                       │ QE
                                                       ▼
                                                    Verified ──PO──> Done

Cualquier estado salvo Done y Dropped ──PO──> Dropped
Dropped ──(solo comando de administración, intervención humana)──> cualquier estado salvo Dropped
```

Efectos automáticos:

- Refining → Committed (excepción): `excepcion_dor = verdadero`, guarda el motivo.
- PO cambia `descripcion` o `criterios_aceptacion` en Ready: `estado` ← Refining
  y se borran los ResultadoDoR, en la misma transacción y la misma entrada de
  historial.
- Recuperar desde Dropped: no toca campos ni DoR (supuesto de la spec).

## Orden de validación de un pedido (determina el mensaje de error)

1. Identidad válida (encabezado presente y agente conocido).
2. Formato de la ceremonia, si viene.
3. Elemento existente (story, Feature, sprint, registro).
4. Estado final (Done/Dropped) para cualquier cambio de un agente.
5. Rol autorizado para la operación o el campo.
6. Valores permitidos.
7. Condiciones de la transición o del campo (DoR, story points, sprint, motivo, bloqueo por
   estado comprometido).

Se informa el primer motivo que falla; en las condiciones de una transición se listan **todas**
las que faltan (p. ej. "faltan story points y sprint").
