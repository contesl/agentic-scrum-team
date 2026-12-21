# Research: Validación y endurecimiento de los agentes

Decisiones del plan. "(entrada)" = viene de `docs/entradas-specs/005-validacion-plan.md`;
"(verificado)" = la entrada se contrastó con el código el 6 de diciembre y coincide; "(cambia)" = el
código mostró algo distinto y el plan decide otra cosa, con su motivo; "(decisión)" = la toma este
plan. Las referencias R-n de las specs 003 y 004 están en sus `research.md`.

## R1. Un paquete chico y un comando; sin dependencias nuevas (entrada, verificado)

- **Decision**: paquete `validacion/` en la raíz, al lado de `ceremonia/`, con funciones puras sobre
  diccionarios leídos de disco: `lector.py` (lee `cadena.json` y el `acta.json` de cada corrida),
  `metricas.py` (una función por métrica, M1 a M7) e `informe.py` (arma `metricas.json` y
  `metricas.md`, y compara). Sin red, sin modelo y sin importar el tablero (FR-034). El comando es
  `equipo medir` en `equipo/__main__.py` (FR-012, resuelto en el clarify). Sin dependencias nuevas:
  `json`, `re`, `difflib`/conjuntos de palabras de la biblioteca estándar.
- **Rationale**: principio VII (simple) y el patrón de la spec 004: lógica en un paquete, comando
  fino. Separar `validacion/` de `ceremonia/` evita que el motor dependa del medidor.
- **Alternatives considered**: script aparte → descartado en el clarify. Medir dentro de
  `ceremonia/acta_cadena.py` → mezcla escritura de actas con análisis.

## R2. De dónde sale cada métrica (verificado en las actas del 6 de diciembre)

Todas las fuentes existen en `cadena.json` y en los `acta.json`. Los valores de referencia se
calculan con este mismo código sobre las actas guardadas, nunca a mano.

| Métrica | Fuente | Definición operativa |
| --- | --- | --- |
| M1 | `cambios_tablero[]` del acta de cada Refinement y `resultados[].story` | por story refinada, cantidad de `editar_story` aceptados del PO que cambian `titulo`, `descripcion` o `criterios_aceptacion` (campos de `cambios[]`). Meta fija: ≥ 1 por story refinada |
| M2 | `cambios_tablero[]` de `crear_story` y `editar_story` (último `despues` de `criterios_aceptacion` por story) | escenarios = apariciones de "Dado"; con caso de error o límite = el escenario contiene alguna palabra de una lista fija de proceso (rechaza, inválido, error, no se guarda, límite, máximo, mínimo, vacío, fuera de, falla, duplicado). Aproximación declarada. Meta relativa |
| M3 | `resultados[].dor[n]` (`cumplido`, `motivo`) | motivos distintos (texto normalizado) sobre motivos totales, y cantidad de criterios con `cumplido = false`. Meta relativa |
| M4 | `cambios_tablero[]` con `accion = crear_registro` (`pedido.descripcion`, `elemento`, `pedido.tipo`) | pares con similitud de palabras (Jaccard ≥ 0,6) dentro de la misma story y entre ceremonias de la cadena. Meta relativa (menos pares) |
| M5 | `contexto_recortado[]` de cada acta y el texto "Respuesta cortada" en los turnos | suma por cadena. Meta fija: 0 |
| M6 | `pasos[].estimacion.rondas` | stories con primera ronda no unánime (valores no nulos distintos) y, de ellas, cuántas tienen 2 rondas. Meta relativa (más segundas rondas entre las no unánimes; ver R6) |
| M7 | `fundamentos.md` de la carpeta de la cadena y el `cierre` del acta de Fundamentos | viñetas bajo "Preguntas abiertas y riesgos" y si el cierre dice "ninguna" con preguntas abiertas. Meta relativa |

- **Metas (FR-015, resuelto en el clarify)**: valor fijo en M1 y M5; mejora relativa respecto de la
  corrida 1 en las demás. Cada debilidad declara cuál usa.
- **Casos borde**: sin Refinement terminado → M1, M3, M6 se informan "no aplica", no cero; cadena
  cortada → se mide lo que haya y se lo dice; actas sin campos de la spec 004 → valores por defecto.
- **Comparación de dos cadenas con distinta cantidad de stories**: se muestra el valor absoluto y
  el normalizado por story.

## R3. Versión del código de cada corrida (entrada, decisión de detalle)

- **Decision**: `cadena.json` guarda un bloque `codigo` con el commit (`git rev-parse HEAD`) y si
  había cambios sin commitear; vacío si no hay git. Cambio chico en `ceremonia/cadena.py` y
  `ceremonia/acta_cadena.py`, con test con un git falso. El informe muestra el commit de cada
  corrida. Las corridas viejas no lo tienen: el informe dice "desconocido".
- **Línea base**: tag `base-experimento-v1` en el commit de la spec 004 ya terminada, **antes** de
  tocar instrucciones, agendas o motor. **Lo crea el usuario**; la implementación solo verifica (T001)
  que existe y que apunta a un commit sin cambios de la spec 005 en `roles/`, `ceremonias/`, el motor
  ni el agente, y si no existe avisa y se detiene. Al hacer el plan no había tags y HEAD no tenía
  cambios de código de la spec 005. La versión base es la corrida 1 ya existente,
  `actas/2026-12-06_11-51-51_cadena` (misma versión de código que el tag). Repetirla es opcional:
  copiar `scripts/correr_experimento.py` fuera del repo (el tag no lo tiene) antes de
  `git checkout base-experimento-v1`, volver a copiarlo en `scripts/` después, correr y volver con
  `git checkout 005-validacion-agentes`. `.env`, `datos/` y `actas/` no se pierden (ignorados).
  `medir` lee actas: mide corridas viejas con el código nuevo.
- **Rationale**: el clarify dejó abierto cómo identificar el código de la corrida anterior para la
  segunda repetición de la versión base (FR-027).

## R4. Contexto del modelo (entrada, parte verificada y parte cambia)

Verificado en el código el 6 de diciembre:

1. **Los agentes no pueden leer archivos** (verificado). `agente/herramientas.py` arma solo las
   herramientas del tablero (las que lista el servidor MCP según `agente.yaml`) y `consultar_<id>`.
   No hay herramienta de lectura de archivos. Consecuencia: el aviso de recorte actual
   ("el texto completo está en `actas/<id>/fundamentos.md`", `ceremonia/contexto.py`) manda a leer
   algo inalcanzable. Los requerimientos y los fundamentos solo existen en el turno; las Features
   se pueden volver a leer con `ver_feature` (todos los roles la tienen).
2. **Peso de `ver_story` (verificado, la hipótesis de la entrada se confirma)**. Medido sobre el
   tablero de la corrida 1 con la misma función del servicio: 15 543 a 22 086 caracteres por story
   (unos 5 000 a 7 400 tokens), de los cuales el **historial es el 77 %** (12 000 a 17 000
   caracteres, 18 a 23 entradas de unos 730 caracteres; la mitad son `registrar_dor`). El DoR pesa
   unos 2 400 y los registros 1 000. Con el sistema del SM en unos 3 400 tokens y el historial de
   conversación topado a la mitad del contexto (`preparar_historial`, `contexto // 2` = 16 000
   tokens), un solo `ver_story` de 7 000 tokens deja el pedido en el límite de 32 768 tokens: de ahí
   las respuestas cortadas del SM al pasar stories a Ready.
3. **MAX_CARACTERES_CONTEXTO**: por defecto 8000, y la entrada del experimento ocupa casi todo.

Decisiones:

- **Recorte (decisión de la entrada, ajustada)**: el orden pasa a ser primero las Features (se
  pueden releer con `ver_feature`), después los requerimientos y los fundamentos al final. El aviso
  ya **no manda a un archivo**: dice "(recortado por el límite de contexto)" y, para las Features,
  "léelas con ver_feature". El acta de la corrida sigue registrando `contexto_recortado`.
- **Subir `MAX_CARACTERES_CONTEXTO` a 24000 por defecto** (entrada). Los bloques estáticos van solo
  en el primer turno de cada agente, así que el costo es de una vez por agente y por corrida.
- **Historial de `ver_story` acotado en el agente (cambia)**. La entrada propone "devolver menos
  historial por defecto" sin decir dónde. Se hace **en el programa de agente**
  (`agente/herramientas.py`), no en el tablero: el contrato MCP de la spec 001 no cambia (principios
  I y II) y el motor, que lee `ver_story` por MCP, sigue recibiendo todo. El resultado que ve el
  modelo conserva las últimas N entradas del historial (variable `MAX_ENTRADAS_HISTORIAL`, por
  defecto 6) y agrega una línea "historial: últimas N de M; el resto con ver_historial(story=…)".
  `ver_historial` ya filtra por story. Con N = 6 el resultado baja de unos 22 000 a unos 9 500 caracteres (de 7 400 a 3 200
  tokens).
- **No subir `COMPATIBLE_CONTEXTO` por defecto (cambia)**. La entrada propone 65 536. La causa
  demostrada del desborde es el peso de `ver_story`, que se corrige arriba. Duplicar el contexto
  aumenta los tokens por minuto (el plan gratuito da 250 000) y la corrida 1 ya iba cerca. Se sube
  solo si, aplicado lo anterior, M5 sigue en más de cero, y se mira la cuota (429) en la corrida 2.
- **Bloque "cerradas" (FR-021, decisión)**: nuevo bloque de contexto `cerradas` para agendas con
  `por_story`: una línea por story ya cerrada en la corrida (id, título, estado, story points,
  criterios del DoR que faltan), tomada del tablero. Va en cada turno, es chico y reemplaza la
  necesidad de que cada agente recuerde las stories anteriores. El resto del turno ya trae solo los
  datos del paso ("lo dicho desde tu último turno").
- **Alternatives considered**: una conversación nueva por story (más corto el historial pero repite
  los bloques estáticos de ~8 000 tokens por agente y por story). Resumir con un modelo (viola
  FR-034 y gasta cuota). Subir el contexto sin atacar la causa (más tokens por minuto, mismo
  desperdicio).

## R5. Instrucciones y agendas (entrada)

- Los cambios van en `roles/<rol>/instrucciones.md` y `conocimiento/` y en el `se_espera` de las
  agendas de `ceremonias/`, redactados como reglas de oficio sin casos del dominio. La asignación de
  cada debilidad (D1 a D19) a archivo, métrica y meta es la tabla de la entrada y va a
  `docs/debilidades-agentes.md` como parte de la Historia 2.
- **Sala limpia comprobada por test**: `tests/test_sala_limpia.py` busca los términos de
  `tests/datos/terminos_prohibidos.txt` (palabras completas, para no fallar con palabras de proceso)
  en `roles/**`, `ceremonias/**` y los `agente.yaml`. Esa carpeta no la leen los agentes. El test se
  escribe primero y pasa con el contenido actual. Reemplaza las listas sueltas de
  `tests/test_conocimiento.py`.
- **Registro de cambios (FR-019)**: `docs/cambios-validacion.md`, una fila por cambio: archivo,
  debilidad, métrica, commit. Un test (FR-020) comprueba que cada rol con instrucciones corregidas
  tiene su fila y que su texto no tiene términos prohibidos.
- **Lista de términos prohibidos**: solo términos inequívocos del dominio; las palabras ambiguas
  (por ejemplo "turno", "citar") se excluyen y el archivo documenta por qué. Un caso del test
  comprueba que una palabra de proceso excluida no lo dispara.
- **Regla de datos personales (D17)**, redactada condicional para que sea de oficio y no empuje una
  decisión: "si la Feature o los requerimientos involucran datos personales, los fundamentos dicen
  cómo se protegen y la story se marca sensible".
- **Actualizar fundamentos (D8, decisión)**: al final de cada Story Writing y de cada Refinement,
  fuera del `por_story` y antes del Cierre, un paso `Actualizar fundamentos` (tipo `documento`,
  responsable el TA, `archivo: fundamentos.md`) reescribe el documento con lo decidido. Para que
  funcione hacen falta tres cambios de código chicos, con su test:
  1. el runner copia a `actas/<id_cadena>/fundamentos.md` el documento de **cualquier** eslabón que
     lo produjo (hoy solo el de Fundamentos), y los eslabones siguientes lo reciben;
  2. el motor reserva ese paso como el Cierre: el timebox no lo corta (si no, justo la ceremonia con
     más discusión perdería la actualización). Presupuesto: Refinement con 4 stories = 4 × 31 + 14 +
     1 = 139 de 160; Story Writing = 9 de 20;
  3. el turno de un paso `documento` trae siempre el bloque `fundamentos` actualizado, aunque no sea
     el primer turno del agente: el TA reescribe sobre el texto vigente, no de memoria (riesgo de
     perder contenido, como en D11).
  La entrada clasifica D8 en la agenda de Fundamentos sin decir qué paso lo implementa; esto lo
  resuelve dentro de las ceremonias donde se decide.
- **Rationale**: constitución 1.2.0, principio VI(b): primero se corrigen las especificaciones y las
  agendas, y cada corrección registra la debilidad y la métrica.

## R6. Segunda ronda del planning poker, D12 (entrada, ajustada)

- **Decision**: abrir la segunda ronda ante **cualquier diferencia** entre los valores de la primera
  (FR-023). Hoy `diverge` en `ceremonia/motor.py` exige más de 2 posiciones de distancia en la
  escala; las corridas de referencia (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1 posición y nunca abrieron
  segunda ronda.
- **Campo de agenda `segunda_ronda_desde`** (posiciones de distancia a partir de las cuales se abre
  la segunda ronda; por defecto 3, que equivale al comportamiento actual y no rompe las agendas ni
  los tests de las specs 003 y 004). `refinement.yaml` lo fija en 1. La entrada lo llama
  `divergencia`; se prefiere un nombre que diga qué hace.
- **El valor final no cambia**: sigue siendo el más votado (ante empate, el mayor); solo si después
  de la segunda ronda la distancia sigue siendo mayor a 2 se toma el máximo y se anota la
  diferencia. Así abrir la ronda antes no endurece la regla de cierre.
- **Presupuesto de turnos**: la segunda ronda suma unos 8 turnos por story (4 de discusión y 4 de
  re-estimación). Con 4 stories por Refinement los 140 turnos actuales quedan justos
  (4 × 31 + 14): el eslabón de Refinement de `cadena.yaml` sube a `max_turnos: 160`. Una sola ronda
  extra, igual que hoy (tope de cuota).
- Se actualizan los tests de la spec 003 que fijaban el umbral, como se hizo en la 004.

## R7. Tope de stories nuevas, D14 (cambia: no es un defecto)

- **Hallazgo**: la entrada y `docs/debilidades-agentes.md` dicen que `restante_nuevas` cuenta los
  `crear_story` de todo el historial. Verificado: el motor lee el historial con el filtro
  `ceremonia = <id de la corrida>` (`_tablero(config, id)` en `ceremonia/facilitador.py` pasa el id de
  cada eslabón, y `almacen.listar_historial` filtra por igualdad). **El tope ya es por corrida de
  Story Writing**, como dice el comentario de `ceremonias/cadena.yaml`; el Story Writing #2 no
  hereda lo creado en el #1.
- **Decision**: no se cambia código. Se agrega el test que lo demuestra (dos corridas seguidas en
  el mismo tablero con ids de ceremonia distintos) y se reclasifica D14 como "no es un defecto; ya
  cumple" en `docs/debilidades-agentes.md`. Si en la corrida 2 apareciera un bloqueo real, se
  reabre.

## R8. Marca de pytest para modelo real (entrada)

- **Decision**: marca `modelo_real` registrada en `pyproject.toml`; los tests marcados se saltean
  salvo con la opción `--modelo-real`, implementado en `tests/conftest.py` (`pytest_addoption` y
  `pytest_collection_modifyitems`). No se usa `addopts = -m ...` porque `-m "not lento"` (spec 004)
  lo pisaría. Esta spec no agrega casos con esa marca (aclaración 4 del clarify, FR-033); un test
  chico comprueba que un test marcado se saltea por defecto.

## R9. Datos de prueba (entrada, cambia)

- **Hallazgo**: la entrada propone copiar a `tests/datos/actas/` las actas de las corridas del 6 de
  diciembre. Verificado: no tienen la API key, pero las de la corrida 1 del experimento tienen texto
  del dominio de la Feature (6 de sus archivos). El principio IV prohíbe sumar al repositorio el
  material de comparación del experimento.
- **Decision**: se copian al repo solo las actas de la **corrida de prueba** (`2026-12-06_11-32-30_cadena`,
  Feature neutral, sin términos del dominio, comprobado), recortadas a `cadena.json`, los
  `acta.json` y `fundamentos.md`. Los valores de la corrida 1 se **reproducen con actas sintéticas
  chicas** armadas a mano con la misma estructura y textos genéricos (3 stories, 0 ediciones del PO;
  estimaciones 5-8-5-5, 3-5-3-3, 8-8-5-8; contexto recortado). Medir la corrida 1 real es
  `equipo medir <id>` sobre `actas/` local, que está ignorado por git. Un test verifica que los
  datos de prueba no contienen términos prohibidos ni la API key.
- Además, actas mínimas a mano para los casos borde (sin Refinement, sin estimaciones, cadena
  cortada, acta sin campos de la 004).

## R10. Salida de `medir` y comparación (decisión)

- `equipo medir <id>` escribe `metricas.json` y `metricas.md` en `actas/<id>/` (atómico, con los
  reintentos de Windows; se aplica `ocultar` por costumbre aunque no cita texto de los agentes) y
  muestra un resumen en la terminal.
- `equipo medir N1 [N2 …] --contra B1 [B2 …]`: acepta varios ids por lado (las repeticiones de
  FR-027). Con varios muestra mínimo, máximo y promedio por lado y la diferencia entre promedios, y
  escribe `comparacion.json` y `comparacion.md` en la carpeta de la primera cadena nueva. La
  conclusión por métrica es "mejoró / empeoró / no se distingue" según si los rangos de los dos
  lados se solapan (R12 de la entrada).
- Contrato: `contracts/comando-medir.md` y `contracts/metricas.md`.

## R11. Correr el experimento sin pasos manuales (entrada)

- `scripts/correr_experimento.py` (no es un test; lo corre el usuario): reutiliza las funciones de
  `scripts/recorrido_equipo.py` y `scripts/recorrido_cadena.py`: copia del tablero, reinicio, carga de
  `experimento/spec-001-entrada.md`, equipo, `cadena iniciar --requerimientos
  experimento/requerimientos-tecnicos.md` **sin `--stories`**, y al final `medir`. `--continuar` sigue
  una cadena cortada por cuota. `--contra <id>` agrega la comparación.

## R12. Pruebas (decisión)

1. `test_validacion_lector.py`, `test_metricas.py` (una clase por métrica con actas sintéticas y las
   de la corrida de prueba, casos borde incluidos), `test_informe.py` (escritura, atomicidad, sin
   secretos, comparación y rangos).
2. `test_medir_comando.py`: argumentos, mensajes de error, varios ids, códigos de salida.
3. `test_sala_limpia.py`: lista, falla al agregar un término (con una carpeta temporal), no cubre
   `tests/`.
4. `test_contexto.py` (existente): orden de recorte, aviso sin ruta, bloque `cerradas`.
5. `test_herramientas.py` (existente): `ver_story` acota el historial y avisa; sin el límite no
   cambia; `ver_historial` no se toca.
6. `test_motor_cadena.py` / `test_motor.py`: `segunda_ronda_desde`, segunda ronda ante diferencia de
   una posición, valor final sin cambios; tope por corrida con dos corridas.
7. `test_cadena.py`: bloque `codigo` con un git falso.
8. Marca `modelo_real`: se saltea por defecto.

## R13. Riesgos (entrada, ampliada)

- **Variación entre corridas**: un solo modelo gratuito varía solo. Dos corridas por versión y
  rangos; conclusiones "mejoró / no se distingue del ruido".
- **Cuota**: una cadena de 3 stories usa entre 250 y 450 pedidos (estimación de la spec 004). Con la
  segunda ronda en todas las estimaciones no unánimes suma unos 20 a 40 pedidos por story. Cuatro
  corridas no caben en un día: se reparten en dos o tres, con `--continuar`.
- **Tokens por minuto**: el contexto más grande de los bloques estáticos y la segunda ronda suben el
  consumo; vigilar 429 en la corrida 2.
- **M2 aproximada**: las palabras clave no ven el sentido; se declara y la lectura cualitativa la
  hace una persona con Claude.
- **Corrección que empeora una métrica**: cada cambio es un commit chico con su debilidad, así se
  revierte sin tocar los demás.
