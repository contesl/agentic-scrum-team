# Data Model: Validación y endurecimiento de los agentes

Todo son diccionarios y `@dataclass` (principio VII) en `validacion/`. Lo que se guarda va en JSON
(UTF-8) dentro de `actas/<id_cadena>/`. El tablero no cambia. Las actas de las specs 003 y 004 solo
se leen.

## 1. Métrica (`validacion/metricas.py`)

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `id` | str | `M1` … `M7` |
| `nombre` | str | p. ej. "Decisiones registradas en el tablero" |
| `definicion` | str | texto corto de cómo se calcula (R2) |
| `valor` | float \| None | `None` = no aplica (sin datos para calcularla) |
| `detalle` | dict | desglose (por story, por ceremonia, pares encontrados…) |
| `aproximacion` | bool | `True` en M2 y M4 (palabras y similitud) |
| `meta` | dict \| None | `{"tipo": "fija" \| "relativa", "valor": …, "sentido": "mayor" \| "menor"}` |
| `referencia` | float \| None | valor de la corrida de referencia, si se pasó una |
| `no_aplica` | str \| None | motivo, si `valor` es `None` ("no hubo Refinement terminado") |

Las metas fijas son M1 (≥ 1 por story refinada) y M5 (= 0); las demás son relativas a la corrida 1.

| Métrica | `valor` | `detalle` |
| --- | --- | --- |
| M1 | proporción de stories refinadas con al menos una edición de contenido del PO | por story: ediciones |
| M2 | proporción de stories con al menos un escenario de error o límite | por story: escenarios y cuántos son de error o límite |
| M3 | motivos distintos / motivos totales | cantidad de criterios `cumplido = false`; por criterio: motivos repetidos |
| M4 | cantidad de pares de registros casi iguales | pares: ids, story y similitud; dentro de la ceremonia o entre ceremonias |
| M5 | respuestas cortadas + ceremonias con contexto recortado | por ceremonia: bloques recortados |
| M6 | stories con segunda ronda / stories no unánimes | por story: valores de cada ronda |
| M7 | preguntas abiertas al final de la cadena | si el cierre dice "ninguna" con preguntas abiertas |

## 2. Informe de medición (`metricas.json`)

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `version` | int | 1 |
| `cadena` | str | id de la cadena medida |
| `estado` | str | `terminada`, `cortada`, `en_curso` o `descartada` (de `cadena.json`) |
| `eslabones_medidos` | list[int] | eslabones con acta leída; el resto se informa como faltante |
| `eslabones_sin_medir` | list[int] | eslabones sin acta leida; lista vacia si se midieron todos |
| `codigo` | dict \| None | `{commit, cambios_sin_commitear}` de `cadena.json`; `None` en corridas viejas |
| `proveedor_modelo` | list[str] | los de cada tramo |
| `stories` | int | cantidad de stories de la cadena (para normalizar) |
| `metricas` | list[Métrica] | las siete, en orden |

`metricas.md` se arma a partir de este JSON, como `acta.md` a partir de `acta.json`.

## 3. Comparación (`comparacion.json`)

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `version` | int | 1 |
| `nuevas`, `base` | list[str] | ids de cadenas de cada lado (una o varias, FR-027) |
| `limitaciones` | list[str] | p. ej. "una sola corrida de la versión base" (FR-027) |
| `cadenas` | dict | por id: `estado`, `codigo` y `stories` |
| `metricas` | list[Fila] | una por métrica |

**Fila**: `id`, `nombre`, y por cada lado `minimo`, `maximo`, `promedio` y `valores` (uno por
cadena); `diferencia` (promedio nuevo − promedio base); `conclusion` (`mejoró`, `empeoró`, `no se
distingue`, o `no aplica` si un lado no tiene valores); `meta` y `cumple_meta` (`None` en las relativas).

La conclusión es `no se distingue` si los rangos [mínimo, máximo] de los dos lados se solapan;
si no, `mejoró` o `empeoró` según el sentido de la meta de la métrica.

## 4. Bloque `codigo` en `cadena.json` (spec 004, campo nuevo)

`codigo: {commit: str, cambios_sin_commitear: bool} | None`. Lo escribe el SM al iniciar la cadena
y no cambia al continuar (la primera versión del código manda; si el código cambia entre
tramos no se detecta ni se avisa). Las actas anteriores no lo tienen y
`desde_dict` lo lee como `None`.

## 5. Agenda: campo nuevo y bloque de contexto nuevo

- `segunda_ronda_desde: int` (opcional, entero ≥ 1, por defecto 3): distancia en posiciones de la
  escala a partir de la cual se abre la segunda ronda de un paso con `estimacion: true`.
  `refinement.yaml` lo fija en 1. Se guarda en `Agenda` y en `limites` de la corrida (queda en el
  acta).
- Contexto `cerradas` (se suma a la lista fija de bloques de la spec 004): una línea por story ya
  cerrada en la corrida. Solo tiene sentido con un paso `por_story`; un bloque sin datos no
  aparece.

## 6. Debilidad (`docs/debilidades-agentes.md`)

Tabla con una fila por debilidad (D1 a D19): `#`, qué se vio (ya existe), **dónde se corrige**
(`instrucciones`, `agenda`, `motor/contexto`, `límite del modelo`), **qué se cambia**, **métrica**,
**tipo de meta** y **meta**, **valor antes** (de la corrida 1, calculado con `medir`) y **estado**
(`abierta`, `corregida`, `mejorada`, `sin cambio, límite del modelo`, `empeoró`, o `no es un
defecto` para D14).

## 7. Registro de cambios (`docs/cambios-validacion.md`)

Una fila por cambio: archivo, debilidad que ataca, métrica que la comprueba, commit.

## 8. Variables de entorno nuevas o con otro valor

| Variable | Valor | Efecto |
| --- | --- | --- |
| `MAX_CARACTERES_CONTEXTO` | por defecto 24000 (era 8000) | tope de los bloques de contexto del turno |
| `MAX_ENTRADAS_HISTORIAL` | por defecto 6, entero ≥ 1 | entradas de historial que ve el modelo en el resultado de `ver_story` |

## 9. Relaciones

```text
cadena.json ──1──n── eslabones ──► acta.json de cada corrida ──► (lector) ──► Métrica 1..7
                                                                       └──► Informe (metricas.json / .md)
Informe (nueva) + Informe (base) ──► Comparación (comparacion.json / .md)
Debilidad ──► Métrica (la que la comprueba) ──► Meta (fija o relativa)
```
