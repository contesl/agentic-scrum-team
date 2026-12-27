# Investigación: Backlog legible y vitrina

Todo lo de acá sale de leer el código y las actas existentes; no se usó el modelo.

## R1. Qué dejan las actas y cómo se ordena el repaso

- Cada `acta.json` tiene `cambios_tablero`: una lista de entradas con `id` (el del historial del tablero, único y creciente), `momento`, `agente`, `ceremonia` (el id de la corrida), `elemento` (`US-n` o `S-n`), `accion`, `cambios` (lista de `{campo, antes, despues}`), `pedido`, `resultado` (aceptado o rechazado) y `motivo_rechazo`. Está en las nueve cadenas de `actas/`.
- Acciones aceptadas que aparecen hoy: `crear_story`, `editar_story`, `estimar_story`, `cambiar_estado`, `registrar_dor`, `crear_registro`, `crear_sprint`, `editar_sprint` y `asignar_sprint`. La entrada de la spec no nombra `editar_sprint`, pero ahí viaja el sprint goal.
- **Decisión:** juntar las entradas aceptadas de **todas las corridas de todos los eslabones** (no solo la última de cada eslabón, que es lo que lee la medición) y aplicarlas ordenadas por `id`. Es el orden en que se aplicaron al tablero, así que una cadena cortada y continuada da lo mismo que una sin cortes (pregunta 1 de la spec). Si una entrada aparece dos veces, se cuenta una vez.
- **Alternativa descartada:** ordenar por eslabón y por hora de cada acta. Depende de relojes y de qué corrida quedó como "última" cuando un eslabón se reintenta.

## R2. Qué se aplica

- Se aplican los `cambios` de cada entrada aceptada, no el `pedido`: el `cambios` ya trae el valor que quedó (`despues`). Los campos son los del tablero (`titulo`, `descripcion`, `criterios_aceptacion`, `estado`, `story_points`, `riesgo`, `prioridad`, `sprint`, `tipo`, `informacion_sensible`, `excepcion_dor`, `motivo_excepcion_dor`, `asignada_a`, `bloqueada`, `motivo_bloqueo`), más `dor criterio N`, `registro R-n` y los del sprint (`nombre`, `inicio`, `fin`, `capacity`, `sprint_goal`).
- Un campo que no se reconoce no se aplica: se cuenta y el backlog dice cuántos cambios no mostró. Así una acción nueva en una spec futura no rompe el generador ni se inventa.
- Lo que no pasa por las actas (por ejemplo `tablero.admin recuperar`) no está en el backlog. Se dice en el pie del documento.
- **Alternativa descartada:** leer el `resultados` de cada acta (estado por story al terminar cada ceremonia). No trae el texto de las stories ni los registros.

## R3. Dónde vive el código

- Un módulo nuevo, `ceremonia/backlog.py`, que lee las actas y arma el Markdown. No va en `validacion/`: la cadena lo necesita al cerrarse y `validacion/` ya importa de `ceremonia/`, así que la dependencia quedaría al revés.
- Lee los archivos con `leer_acta` y `cadena.json`, y escribe con el mismo helper atómico y con `marca_ia` de las actas, para que el archivo salga igual de bien formado (UTF-8, saltos `\n`, sin secretos).
- No agrega dependencias.

## R4. Cuándo se escribe al cerrar la cadena

- `_fin` en `ceremonia/cadena.py` cierra así: `completar_resumen`, observaciones, `cerrar_integridad` (que calcula las huellas de todo lo que haya en la carpeta) y escribir.
- **Decisión:** escribir `backlog.md` justo antes de `cerrar_integridad`, solo si la cadena terminó (con o sin observaciones), que es cuando se guardan huellas. Así entra solo en las huellas, sin tocar el cálculo. Si no se puede escribir, se avisa y el cierre sigue: igual que `completar_resumen`.
- Una cadena descartada o cortada no escribe backlog sola; se pide con el comando.

## R5. Qué hace `equipo backlog` con una cadena que ya tiene huellas (pregunta 2)

`verificar_huellas` marca "agregado" cualquier archivo nuevo en la carpeta. Por eso escribir un `backlog.md` a una cadena ya cerrada la rompería. Se decide por caso:

| Situación de la cadena | Qué hace el comando |
|---|---|
| Sin huellas (anterior a la spec 009) o sin cerrar | Escribe `backlog.md` en su carpeta. |
| Con huellas, y `backlog.md` figura en ellas (cerrada con esta spec) | **No pisa.** Regenera en memoria y lo compara: si es igual, dice "al día"; si difiere, avisa que no coincide y manda a `equipo verificar`. |
| Con huellas, y `backlog.md` no figura (cerrada antes de esta spec) | Escribe `backlog.md` y `verificar` lo trata como un derivado: lo ignora y lo informa, igual que `metricas.md`. |

**Excepción (línea de la retrospectiva):** la línea «Retrospectiva» de «Datos» cuenta lo que decidió la persona, que pasa después del cierre y que, como `decisiones.json`, no está en las huellas. Por eso la huella de `backlog.md` se calcula sin esa línea (`LINEA_RETROSPECTIVA` en `huellas.py`) y `equipo backlog` puede ponerla al día sin romper la cadena. Cualquier otra diferencia se sigue detectando.

Cambio chico en `ceremonia/huellas.py`: un archivo "derivado solo si no está en las huellas". Si estuviera entre los derivados de siempre, se dejaría de comparar también en las cadenas que lo protegen. Es seguro porque el backlog se regenera desde actas que sí están protegidas.

## R6. Dado, Cuando y Entonces (pregunta 3)

Las actas traen los criterios en tres formas: líneas separadas que empiezan con `Dado`, `Cuando` y `Entonces`; un escenario completo en una sola línea; y listas de casos límite con guiones o un título «Casos límite y validaciones:».

- **Regla:** se parte por líneas. Una línea que empieza con `Dado`, `Cuando`, `Entonces`, `Y` o `Pero` se muestra con la palabra en negrita. Una línea con `Dado … Cuando … Entonces …` en ese orden se parte en tres. Una línea con `Escenario:` queda como subtítulo en negrita. Las demás se muestran tal cual, una por línea, con las viñetas que ya traían.
- Si nada se reconoce, el criterio se muestra como vino. Nunca se inventan ni se pierden palabras: la prueba compara el texto sin los marcadores contra el original.

## R7. Markdown que no rompe

- La tabla resumen solo lleva campos cortos (id, título, estado, puntos, prioridad, sprint); `|` se escapa y los saltos de línea se reducen a espacios. No hay HTML.
- Descripción en cita de bloque; criterios, registros y DoR en listas o en la tabla de DoR con las celdas escapadas. Una línea de texto que empiece con `#`, `>`, `-` o `|` se escapa para que no se convierta en un título o una tabla ajena.
- Los enlaces de la tabla resumen son anclas a cada ficha; el ancla sale del id de la story (`US-1` da `#us-1`), que es estable y no depende del título.

## R8. Cadenas ya publicadas (pregunta 4) y publicar en el repositorio de trabajo

- Las cadenas del 06/12 al 27/12 tienen actas con `cambios_tablero`, también las anteriores a la spec 009. Solo cambian los campos de `cadena.json`: `features`, `tramos` y `sprint` existen en todas; `codigo`, `huellas` y `observaciones` no, y el generador no los necesita. No hacen falta ajustes.
- **`.gitignore`:** hoy el del repositorio de trabajo tiene `/actas/`, que ignora todo. Para versionar solo las siete publicadas hay que usar `/actas/*` y una excepción por cadena (`!/actas/<id>/`). Con `/actas/` solo no se podría reincluir una subcarpeta.
- **Riesgo encontrado y resuelto (DU-1):** la prueba de limpieza (`tests/test_limpieza_publica.py`) revisa los archivos versionados y los que no están ignorados. Corrí su detector en modo lectura sobre las carpetas locales: las de `2026-12-09`, `2026-12-10`, `2026-12-26` y `2026-12-27_11-28-53` no tienen hallazgos. Las de `2026-12-06_11-51-51`, `2026-12-07` y `2026-12-08` sí: usan nombres anteriores de ceremonias y de estados, que están en la lista de términos prohibidos (no se repiten acá, para no incumplir la misma prueba). Al versionarlas en el repositorio de trabajo, esa prueba fallaría. No pude ver el repositorio público desde esta sesión (no hay `gh`), así que no sé si allá están con otro texto.
- **Opciones para DU-1:** (a) usar en las tres carpetas el texto que ya tiene el repositorio público, si está limpio; (b) permitir esos términos solo en esos archivos (la prueba ya tiene un mecanismo de permitidos por archivo); (c) publicar solo las cuatro limpias y dejar la validación original fuera de la vitrina. **Recomendación: (a)**, porque es lo que ya está publicado y no cambia la prueba.
- **Resuelto (a), el 27/12/2026:** se clonó el repositorio público en una carpeta temporal (fuera del repositorio, ya borrada) y se copiaron las tres carpetas y `actas/LEEME.md`. El público ya trae el `.gitignore` con `/actas/*` y una excepción por cadena (las cinco de la validación y la del 27/12, más `LEEME.md`); falta la del 26/12, que se suma en los dos. Las carpetas locales anteriores quedaron en `actas_antes_renombre/locales_antes_de_copiar_del_publico/` (esa carpeta ya tenía otras copias de las mismas cadenas, de antes del renombre, y no se tocaron). El detector de la prueba de limpieza no encuentra nada en las siete carpetas ni en `LEEME.md`.
- **Salto de línea:** los archivos del público están guardados con `\n`. Los locales de las cadenas más viejas se escribieron con `\r\n`; al versionarlos, git los guarda con `\n` y quedan iguales a los públicos.
- Después de generar los backlogs, la prueba de limpieza vuelve a recorrer los `backlog.md` nuevos: se comprueba con la prueba, no a ojo.
- **Métricas de la cadena del 27/12:** la copia del público tiene `metricas.json` y `metricas.md` con M7 = 1 (la medición anterior a la corrección); la local los tiene con M7 = 0. Son derivados y `verificar` no los compara; al publicar vale la local (M7 corregido).

## R9. La vitrina y su prueba

- El README ya empieza con título, una frase, insignias, un índice de enlaces y la tabla "En pocas palabras". **Decisión:** el párrafo de gobierno por diseño va justo debajo de la frase del título, y la sección "Vitrina" entre el índice y "En pocas palabras", para que esté cerca del principio.
- **Lugar para la spec 012:** una fila más al final de la tabla de entregables del proyecto, precedida por un comentario HTML invisible en el README (`<!-- lugar previsto: entregables de la spec 012 -->`). El README no es el backlog, así que el comentario no choca con "sin HTML" (que es del backlog).
- **Prueba (`tests/test_vitrina.py`):** toma las secciones del párrafo y de la vitrina, extrae los enlaces relativos, y para cada uno comprueba (1) que el archivo existe y (2) que `git check-ignore` no lo ignora, para que exista en una copia limpia. Comprueba también que el recorrido tiene los cinco pasos y que cada uno enlaza a algo. Los enlaces externos (el CI) se verifican solo por su forma.
- El enlace de la insignia del CI apunta hoy al repositorio público; no cambia.

## R10. Conteos de pruebas

- El README (línea de "Tests") y CLAUDE.md dicen 2439 y 2246. La corrida de hoy da 2253 pasadas con 195 deseleccionadas, es decir 2448 en total.
- **Decisión:** `scripts/contar_pruebas.py` corre `pytest --collect-only -q` dos veces (suite completa y `-m "not lento"`), lee los totales de la salida y reescribe los dos números en los dos archivos (`--comprobar` solo informa si difieren). La recolección da el mismo total que la corrida (pasadas más salteadas más deseleccionadas) y tarda segundos. Al cerrar la spec, la corrida real de las dos suites confirma que coinciden, como parte de la verificación final.
- **Alternativa descartada:** una prueba de CI que compare los números. Cada test nuevo rompería el CI hasta actualizar el README.
- La insignia «tests-2000+» no se toca.

## R11. Uso del modelo y de la cuota

Ninguno. Todo se calcula leyendo archivos; los dos recorridos que corren una cadena (la demo y `scripts/recorrido_cadena.py`) usan el proveedor falso. La corrida real no hace falta: el backlog de ejemplo ya sale de las actas existentes.

## R12. Fuera de esta spec

El README en inglés y la traducción de documentos van después de la spec 012. No se tocan roles, agendas ni agentes.
