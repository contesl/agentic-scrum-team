# Modelo de datos: Backlog legible y vitrina

No hay tablas ni columnas nuevas. Todo se arma en memoria desde archivos que ya existen y se escribe un archivo de texto.

## Entradas (lo que se lee)

| Fuente | Qué se usa |
|---|---|
| `actas/<id>/cadena.json` | `id`, `estado`, `features` (id, título, prioridad), `eslabones` (número, ceremonia, vuelta, título, corridas, estado), `tramos` (proveedor y modelo, para la marca de contenido generado por IA), `huellas` (si hay) |
| `actas/<id>/<corrida>/acta.json`, de **todas** las corridas de cada eslabón | `cambios_tablero`: lista de entradas del historial del tablero |

Una **entrada** tiene: `id` (único y creciente en todo el tablero), `momento`, `agente`, `rol`, `ceremonia` (id de la corrida), `elemento` (`US-n` o `S-n`), `accion`, `cambios` (lista de `campo`, `antes`, `despues`), `resultado` (`aceptado` o `rechazado`) y `motivo_rechazo`.

## Entidades (lo que se arma)

### BacklogDeCadena

| Campo | Qué es |
|---|---|
| `cadena` | id de la cadena |
| `estado_de_la_cadena` | terminada, terminada con observaciones, descartada, cortada o en curso (de `cadena.json`) |
| `features` | las de `cadena.json` |
| `sprint` | `SprintReconstruido` o nada |
| `stories` | lista de `StoryReconstruida`, en orden de id |
| `faltan` | corridas cuyo acta no se pudo leer (eslabón, corrida) |
| `sin_creacion` | stories vistas en las actas cuya creación no figura en ninguna |
| `no_mostrados` | cantidad de cambios aceptados cuyo campo no se reconoce |
| `rechazos_sin_story` | rechazos que no son de una story (del sprint, por ejemplo) |

### StoryReconstruida

| Campo | Qué es |
|---|---|
| `id`, `titulo`, `descripcion`, `criterios_aceptacion` | texto de la story, tal como quedó |
| `tipo`, `informacion_sensible`, `prioridad`, `story_points`, `riesgo`, `estado`, `sprint` | campos de gestión |
| `excepcion_dor`, `motivo_excepcion_dor` | excepciones del DoR |
| `asignada_a`, `bloqueada`, `motivo_bloqueo` | quién la tiene y si está bloqueada (el tablero las escribe al comprometer la story) |
| `dor` | por número de criterio: `cumplido`, `motivo`, `agente` y `rol` del último registro |
| `registros` | riesgos, dependencias y action items (`R-n`): tipo, descripción, responsable y estado |
| `creada_en`, `lista_en` | ceremonia en que se creó (la entrada `crear_story`) y en que quedó Ready (el último `cambiar_estado` a Ready), con el título del eslabón, por ejemplo «Story Writing #1» |
| `rechazos` | cantidad de entradas rechazadas de esa story |

### SprintReconstruido

`id`, `nombre`, `inicio`, `fin`, `capacity`, `sprint_goal`, y la lista de stories con `sprint` igual a su id. `comprometido` es la suma de sus story points (no se guarda: se calcula).

## Reglas de aplicación

1. Reunir las entradas aceptadas de todas las corridas de todos los eslabones y ordenarlas por `id`. Si un `id` se repite, vale una sola vez.
2. Para una entrada con `elemento` `US-n`: por cada `cambios.campo`:
   - un campo de story (`titulo`, `descripcion`, `criterios_aceptacion`, `estado`, `story_points`, `riesgo`, `prioridad`, `sprint`, `tipo`, `informacion_sensible`, `excepcion_dor`, `motivo_excepcion_dor`, `asignada_a`, `bloqueada`, `motivo_bloqueo`, `feature`) → se asigna `despues`;
   - `dor criterio N` → se guarda en `dor[N]` el valor `despues`;
   - `registro R-n` → se guarda o se reemplaza el registro con ese valor;
   - cualquier otro → suma a `no_mostrados`.
3. Para una entrada con `elemento` `S-n`: los campos `nombre`, `inicio`, `fin`, `capacity` y `sprint_goal` se asignan al sprint; otros suman a `no_mostrados`.
4. `crear_story` define `creada_en`. `cambiar_estado` con `despues` igual a `Ready` define `lista_en` (la última vez). Las dos toman el título del eslabón que tiene esa corrida.
5. Una story que aparece en alguna entrada sin que haya un `crear_story` suyo se agrega a `sin_creacion`, con lo que se sepa.
6. Una entrada rechazada no cambia nada; suma a `rechazos` de su story.
7. Si un acta no se puede leer, el eslabón va a `faltan` y el resto sigue.

## Estados del archivo `backlog.md` en una cadena

| Estado | Cuándo |
|---|---|
| ausente | cadena cerrada antes de esta spec, o cadena descartada o cortada |
| al día | existe y es igual a lo que se regenera |
| difiere | existe y no es igual: en una cadena con huellas lo detecta `verificar` |

## Verificación de integridad

`backlog.md` entra en las huellas de la cadena si estaba cuando se cerró. Si no estaba, `verificar` lo ignora como a los demás derivados (ver `research.md`, R5). No hay cambios en el historial del tablero.

## Vitrina

No es un dato, es una sección del README. Su estructura y las reglas de sus enlaces están en `contracts/vitrina.md`.
